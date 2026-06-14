import os
import yaml
import datetime

# ── Configuration ──────────────────────────────────────────────────────
SAMPLE_DEVICES_DIR = "sample_devices"
CONFIGS_DIR        = "configs"

# ── Load a config definition YAML file ────────────────────────────────
def load_config(config_type):
    config_file = os.path.join(CONFIGS_DIR, f"{config_type}.yml")
    if not os.path.exists(config_file):
        raise FileNotFoundError(
            f"No config definition found: {config_file}"
        )
    with open(config_file, "r") as f:
        return yaml.safe_load(f)

# ── Generate CLI commands from config definition ───────────────────────
def generate_commands(config_type, config_data):
    commands = []

    if config_type == "bgp":
        bgp = config_data["bgp"]
        commands.append(f"router bgp {bgp['as_number']}")
        commands.append(f" bgp router-id {bgp['router_id']}")
        commands.append(f" bgp log-neighbor-changes")
        for neighbor in bgp.get("neighbors", []):
            commands.append(
                f" neighbor {neighbor['neighbor_ip']} "
                f"remote-as {neighbor['remote_as']}"
            )
            commands.append(
                f" neighbor {neighbor['neighbor_ip']} "
                f"description {neighbor['description']}"
            )
        commands.append(" address-family ipv4")
        for neighbor in bgp.get("neighbors", []):
            if neighbor.get("activate"):
                commands.append(
                    f"  neighbor {neighbor['neighbor_ip']} activate"
                )
        for network in bgp.get("networks", []):
            commands.append(
                f"  network {network['prefix']} "
                f"mask {network['mask']}"
            )
        commands.append(" exit-address-family")

    elif config_type == "ospf":
        ospf = config_data["ospf"]
        commands.append(f"router ospf {ospf['process_id']}")
        commands.append(f" router-id {ospf['router_id']}")
        if ospf.get("auto_cost_reference_bandwidth"):
            commands.append(
                f" auto-cost reference-bandwidth "
                f"{ospf['auto_cost_reference_bandwidth']}"
            )
        if ospf.get("default_route"):
            commands.append(" default-information originate")
        for area in ospf.get("areas", []):
            for network in area.get("networks", []):
                commands.append(
                    f" network {network['prefix']} "
                    f"{network['wildcard']} "
                    f"area {area['area_id']}"
                )
        for intf in ospf.get("passive_interfaces", []):
            commands.append(f" passive-interface {intf}")
        if ospf.get("authentication"):
            auth = ospf["authentication"]
            commands.append(
                f" area {auth['area']} authentication "
                f"message-digest"
            )

    elif config_type == "acl":
        for acl in config_data.get("acls", []):
            commands.append(
                f"ip access-list {acl['type']} {acl['name']}"
            )
            for rule in acl.get("rules", []):
                line = f" {rule['sequence']} {rule['action']} "
                line += f"{rule['protocol']} "
                line += f"{rule['source']} "
                if rule.get("source_wildcard"):
                    line += f"{rule['source_wildcard']} "
                line += f"{rule.get('destination', 'any')} "
                if rule.get("dst_port"):
                    line += f"eq {rule['dst_port']} "
                if rule.get("log"):
                    line += "log"
                commands.append(line.rstrip())
            for intf in acl.get("interfaces", []):
                commands.append(f"interface {intf['name']}")
                commands.append(
                    f" ip access-group {acl['name']} "
                    f"{intf['direction']}"
                )

    elif config_type == "ntp":
        ntp = config_data["ntp"]
        for server in ntp.get("servers", []):
            line = f"ntp server {server['ip']}"
            if server.get("prefer"):
                line += " prefer"
            commands.append(line)
        if ntp.get("update_calendar"):
            commands.append("ntp update-calendar")
        if ntp.get("authenticate"):
            commands.append("ntp authenticate")
            for key in ntp.get("authentication_keys", []):
                commands.append(
                    f"ntp authentication-key {key['key_id']} "
                    f"md5 {key['key_value']}"
                )
            for trusted in ntp.get("trusted_keys", []):
                commands.append(f"ntp trusted-key {trusted}")
        if ntp.get("source_interface"):
            commands.append(
                f"ntp source {ntp['source_interface']}"
            )
        tz = ntp.get("timezone")
        if tz:
            commands.append(
                f"clock timezone {tz['name']} "
                f"{tz['offset_hours']} {tz['offset_minutes']}"
            )
        st = ntp.get("summer_time")
        if st:
            commands.append(
                f"clock summer-time {st['name']} recurring"
            )

    elif config_type == "port_security":
        ps = config_data["port_security"]
        for intf in ps.get("interfaces", []):
            commands.append(f"interface {intf['name']}")
            commands.append(f" switchport mode {intf['mode']}")
            commands.append(
                f" switchport access vlan {intf['vlan']}"
            )
            commands.append(" switchport port-security")
            commands.append(
                f" switchport port-security maximum "
                f"{intf['max_mac_addresses']}"
            )
            commands.append(
                f" switchport port-security violation "
                f"{intf['violation']}"
            )
            if intf.get("sticky"):
                commands.append(
                    " switchport port-security "
                    "mac-address sticky"
                )
            aging = intf.get("aging", {})
            if aging:
                commands.append(
                    f" switchport port-security aging "
                    f"time {aging['time']}"
                )
                commands.append(
                    f" switchport port-security aging "
                    f"type {aging['type']}"
                )
        if ps.get("recovery"):
            commands.append(
                f"errdisable recovery cause psecure-violation"
            )
            commands.append(
                f"errdisable recovery interval "
                f"{ps['recovery']['interval']}"
            )

    return commands

# ── Apply commands to device config file ──────────────────────────────
def apply_commands(device_name, commands):
    config_file = os.path.join(
        SAMPLE_DEVICES_DIR, f"{device_name}.txt"
    )
    with open(config_file, "r") as f:
        existing = f.read()

    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_lines  = (
        f"\n! --- Changes deployed {timestamp} ---\n"
    )
    new_lines += "\n".join(commands) + "\n"
    new_lines += "! --- End of changes ---\n"

    updated_config = existing + new_lines

    with open(config_file, "w") as f:
        f.write(updated_config)

    return updated_config

# ── Main deploy function ───────────────────────────────────────────────
def run_deploy(device_name, config_type):
    print("\n" + "=" * 55)
    print(f" STAGE 2 — DEPLOY {config_type.upper()} CONFIG")
    print("=" * 55)

    try:
        print(f"\n  Loading {config_type} config definition...")
        config_data = load_config(config_type)

        print(f"  Generating CLI commands...")
        commands = generate_commands(config_type, config_data)

        print(f"\n  Commands to be deployed to {device_name}:")
        print("  " + "-" * 45)
        for cmd in commands:
            print(f"  {cmd}")
        print("  " + "-" * 45)

        print(f"\n  Applying config to {device_name}...")
        apply_commands(device_name, commands)
        print(f"  [OK] Config deployed successfully")
        return True, commands

    except FileNotFoundError as e:
        print(f"  [!!] ERROR: {e}")
        return False, []
    except Exception as e:
        print(f"  [!!] Unexpected error: {e}")
        return False, []


if __name__ == "__main__":
    run_deploy("router2", "bgp")