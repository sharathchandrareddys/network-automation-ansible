import os
import yaml
import shutil
import datetime

# ── Configuration ──────────────────────────────────────────────────────
SAMPLE_DEVICES_DIR = "sample_devices"
BACKUPS_DIR        = "backups"

# ── Load device list from inventory ───────────────────────────────────
def load_inventory(filepath="inventory.yml"):
    with open(filepath, "r") as f:
        inventory = yaml.safe_load(f)

    devices = []
    groups = inventory.get("all", {}).get("children", {})
    for group_name, group_data in groups.items():
        hosts = group_data.get("hosts", {})
        for hostname, host_data in hosts.items():
            devices.append({
                "name":     hostname,
                "ip":       host_data.get("ansible_host"),
                "group":    group_name
            })
    return devices

# ── Simulate pulling config from a device ─────────────────────────────
def get_device_config(device_name):
    config_file = os.path.join(SAMPLE_DEVICES_DIR, f"{device_name}.txt")
    if not os.path.exists(config_file):
        raise FileNotFoundError(
            f"No sample config found for {device_name} "
            f"at {config_file}"
        )
    with open(config_file, "r") as f:
        return f.read()

# ── Save config to backups folder with timestamp ───────────────────────
def save_backup(device_name, config):
    os.makedirs(BACKUPS_DIR, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_filename = f"{device_name}_{timestamp}.txt"
    backup_path = os.path.join(BACKUPS_DIR, backup_filename)
    with open(backup_path, "w") as f:
        f.write(config)
    return backup_path

# ── Get the most recent backup for a device ───────────────────────────
def get_latest_backup(device_name):
    if not os.path.exists(BACKUPS_DIR):
        return None
    backups = [
        f for f in os.listdir(BACKUPS_DIR)
        if f.startswith(device_name) and f.endswith(".txt")
    ]
    if not backups:
        return None
    backups.sort(reverse=True)
    return os.path.join(BACKUPS_DIR, backups[0])

# ── Main backup function ───────────────────────────────────────────────
def run_backup(device_name=None):
    print("\n" + "=" * 55)
    print(" STAGE 1 — BACKUP")
    print("=" * 55)

    try:
        devices = load_inventory()
    except FileNotFoundError:
        print("ERROR: inventory.yml not found")
        return False

    if device_name:
        devices = [d for d in devices if d["name"] == device_name]

    if not devices:
        print("ERROR: No devices found in inventory")
        return False

    success_count = 0
    failed_devices = []

    for device in devices:
        name = device["name"]
        ip   = device["ip"]
        print(f"\n  Backing up {name} ({ip})...")

        try:
            config      = get_device_config(name)
            backup_path = save_backup(name, config)
            print(f"  [OK] Backup saved: {backup_path}")
            success_count += 1
        except FileNotFoundError as e:
            print(f"  [!!] ERROR: {e}")
            failed_devices.append(name)
        except Exception as e:
            print(f"  [!!] Unexpected error on {name}: {e}")
            failed_devices.append(name)

    print(f"\n  Summary: {success_count}/{len(devices)} devices backed up")

    if failed_devices:
        print(f"  Failed: {', '.join(failed_devices)}")
        return False

    print("  Backup stage complete")
    return True


if __name__ == "__main__":
    run_backup()