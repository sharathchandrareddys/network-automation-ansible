import os
import yaml

# ── Configuration ──────────────────────────────────────────────────────
SAMPLE_DEVICES_DIR = "sample_devices"

# ── Verification checks per config type ───────────────────────────────
def verify_bgp(config, config_data):
    results = []
    bgp = config_data["bgp"]

    # Check AS number
    check = f"router bgp {bgp['as_number']}"
    results.append({
        "check":  f"BGP AS {bgp['as_number']} configured",
        "result": "PASS" if check in config else "FAIL"
    })

    # Check router ID
    check = f"bgp router-id {bgp['router_id']}"
    results.append({
        "check":  f"BGP router-id {bgp['router_id']}",
        "result": "PASS" if check in config else "FAIL"
    })

    # Check each neighbor
    for neighbor in bgp.get("neighbors", []):
        check = (
            f"neighbor {neighbor['neighbor_ip']} "
            f"remote-as {neighbor['remote_as']}"
        )
        results.append({
            "check":  f"BGP neighbor {neighbor['neighbor_ip']}",
            "result": "PASS" if check in config else "FAIL"
        })

    # Check networks
    for network in bgp.get("networks", []):
        check = f"network {network['prefix']} mask {network['mask']}"
        results.append({
            "check":  f"BGP network {network['prefix']}",
            "result": "PASS" if check in config else "FAIL"
        })

    return results


def verify_ospf(config, config_data):
    results = []
    ospf = config_data["ospf"]

    # Check process ID
    check = f"router ospf {ospf['process_id']}"
    results.append({
        "check":  f"OSPF process {ospf['process_id']}",
        "result": "PASS" if check in config else "FAIL"
    })

    # Check router ID
    check = f"router-id {ospf['router_id']}"
    results.append({
        "check":  f"OSPF router-id {ospf['router_id']}",
        "result": "PASS" if check in config else "FAIL"
    })

    # Check networks
    for area in ospf.get("areas", []):
        for network in area.get("networks", []):
            check = (
                f"network {network['prefix']} "
                f"{network['wildcard']} "
                f"area {area['area_id']}"
            )
            results.append({
                "check":  f"OSPF network {network['prefix']} area {area['area_id']}",
                "result": "PASS" if check in config else "FAIL"
            })

    # Check passive interfaces
    for intf in ospf.get("passive_interfaces", []):
        check = f"passive-interface {intf}"
        results.append({
            "check":  f"OSPF passive-interface {intf}",
            "result": "PASS" if check in config else "FAIL"
        })

    return results


def verify_acl(config, config_data):
    results = []
    for acl in config_data.get("acls", []):
        check = f"ip access-list {acl['type']} {acl['name']}"
        results.append({
            "check":  f"ACL {acl['name']} exists",
            "result": "PASS" if check in config else "FAIL"
        })
        for intf in acl.get("interfaces", []):
            check = f"ip access-group {acl['name']} {intf['direction']}"
            results.append({
                "check":  f"ACL {acl['name']} applied to {intf['name']}",
                "result": "PASS" if check in config else "FAIL"
            })
    return results


def verify_ntp(config, config_data):
    results = []
    ntp = config_data["ntp"]
    for server in ntp.get("servers", []):
        check = f"ntp server {server['ip']}"
        results.append({
            "check":  f"NTP server {server['ip']}",
            "result": "PASS" if check in config else "FAIL"
        })
    if ntp.get("authenticate"):
        results.append({
            "check":  "NTP authentication enabled",
            "result": "PASS" if "ntp authenticate" in config else "FAIL"
        })
    if ntp.get("update_calendar"):
        results.append({
            "check":  "NTP update-calendar",
            "result": "PASS" if "ntp update-calendar" in config else "FAIL"
        })
    return results


def verify_port_security(config, config_data):
    results = []
    ps = config_data["port_security"]
    for intf in ps.get("interfaces", []):
        check = f"interface {intf['name']}"
        results.append({
            "check":  f"Port security on {intf['name']}",
            "result": "PASS" if (
                check in config and
                "switchport port-security" in config
            ) else "FAIL"
        })
        check = (
            f"switchport port-security maximum "
            f"{intf['max_mac_addresses']}"
        )
        results.append({
            "check":  f"Max MACs {intf['max_mac_addresses']} on {intf['name']}",
            "result": "PASS" if check in config else "FAIL"
        })
        check = (
            f"switchport port-security violation "
            f"{intf['violation']}"
        )
        results.append({
            "check":  f"Violation mode {intf['violation']} on {intf['name']}",
            "result": "PASS" if check in config else "FAIL"
        })
    return results


# ── Load device config ─────────────────────────────────────────────────
def get_device_config(device_name):
    config_file = os.path.join(
        SAMPLE_DEVICES_DIR, f"{device_name}.txt"
    )
    with open(config_file, "r") as f:
        return f.read()


# ── Load config definition ─────────────────────────────────────────────
def load_config_definition(config_type):
    config_file = os.path.join("configs", f"{config_type}.yml")
    with open(config_file, "r") as f:
        return yaml.safe_load(f)


# ── Main verify function ───────────────────────────────────────────────
def run_verify(device_name, config_type):
    print("\n" + "=" * 55)
    print(f" STAGE 3 — VERIFY {config_type.upper()} CONFIG")
    print("=" * 55)

    verify_functions = {
        "bgp":           verify_bgp,
        "ospf":          verify_ospf,
        "acl":           verify_acl,
        "ntp":           verify_ntp,
        "port_security": verify_port_security,
    }

    if config_type not in verify_functions:
        print(f"  [!!] No verify function for {config_type}")
        return False

    try:
        config      = get_device_config(device_name)
        config_data = load_config_definition(config_type)
        verify_fn   = verify_functions[config_type]
        results     = verify_fn(config, config_data)

        passes = 0
        fails  = 0
        print(f"\n  Verification results for {device_name}:")
        print("  " + "-" * 45)
        for r in results:
            status = "OK" if r["result"] == "PASS" else "!!"
            print(f"  [{status}] {r['check']}: {r['result']}")
            if r["result"] == "PASS":
                passes += 1
            else:
                fails += 1

        print("  " + "-" * 45)
        print(f"  PASS: {passes}  FAIL: {fails}")

        if fails > 0:
            print(f"  [!!] Verification FAILED — rollback required")
            return False

        print(f"  [OK] Verification PASSED — change successful")
        return True

    except Exception as e:
        print(f"  [!!] ERROR during verification: {e}")
        return False


if __name__ == "__main__":
    run_verify("router2", "bgp")