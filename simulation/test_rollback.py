import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from simulation.backup import run_backup
from simulation.rollback import run_rollback

SAMPLE_DEVICES_DIR = "sample_devices"

def corrupt_config(device_name):
    """Simulate a failed deployment by corrupting the config"""
    config_file = os.path.join(
        SAMPLE_DEVICES_DIR, f"{device_name}.txt"
    )
    with open(config_file, "r") as f:
        config = f.read()

    # Remove BGP section to simulate failed deployment
    lines = config.split("\n")
    filtered = [
        line for line in lines
        if "router bgp" not in line
        and "bgp router-id" not in line
        and "bgp log-neighbor" not in line
        and "neighbor" not in line
        and "address-family" not in line
        and "exit-address-family" not in line
        and "network 192.168" not in line
    ]
    corrupted = "\n".join(filtered)

    with open(config_file, "w") as f:
        f.write(corrupted)

    print(f"  [!!] Config corrupted — BGP section removed")
    return True

def verify_bgp_missing(device_name):
    """Check BGP is actually missing from config"""
    config_file = os.path.join(
        SAMPLE_DEVICES_DIR, f"{device_name}.txt"
    )
    with open(config_file, "r") as f:
        config = f.read()
    return "router bgp" not in config

def verify_bgp_restored(device_name):
    """Check BGP is back after rollback"""
    config_file = os.path.join(
        SAMPLE_DEVICES_DIR, f"{device_name}.txt"
    )
    with open(config_file, "r") as f:
        config = f.read()
    return "router bgp" in config

def run_rollback_test(device_name="router2"):
    print("\n" + "#" * 55)
    print("  ROLLBACK TEST")
    print("#" * 55)
    print(f"  Device: {device_name}")
    print("#" * 55)

    # Step 1 — backup current config
    print("\n  Step 1 — Taking backup before corruption...")
    backup_ok = run_backup(device_name)
    if not backup_ok:
        print("  [!!] Backup failed — cannot proceed")
        return False
    print("  [OK] Backup taken successfully")

    # Step 2 — corrupt the config
    print("\n  Step 2 — Simulating failed deployment...")
    corrupt_config(device_name)

    # Step 3 — verify corruption worked
    if verify_bgp_missing(device_name):
        print("  [OK] Confirmed — BGP missing from config")
    else:
        print("  [!!] Corruption did not work")
        return False

    # Step 4 — run rollback
    print("\n  Step 3 — Running automatic rollback...")
    rollback_ok = run_rollback(
        device_name,
        reason="Simulated failed deployment — BGP config corrupted"
    )
    if not rollback_ok:
        print("  [!!] Rollback failed")
        return False

    # Step 5 — verify restoration
    print("\n  Step 4 — Verifying config restored...")
    if verify_bgp_restored(device_name):
        print("  [OK] BGP config restored successfully")
    else:
        print("  [!!] Config NOT restored — rollback failed")
        return False

    print("\n" + "#" * 55)
    print("  ROLLBACK TEST RESULT: PASSED")
    print("  Config was corrupted and automatically restored")
    print("#" * 55 + "\n")
    return True

if __name__ == "__main__":
    run_rollback_test()