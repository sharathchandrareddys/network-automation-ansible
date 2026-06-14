import os
import shutil
import datetime
from simulation.backup import get_latest_backup

# ── Configuration ──────────────────────────────────────────────────────
SAMPLE_DEVICES_DIR = "sample_devices"
BACKUPS_DIR        = "backups"

# ── Restore device config from latest backup ───────────────────────────
def restore_backup(device_name):
    backup_path = get_latest_backup(device_name)

    if not backup_path:
        raise FileNotFoundError(
            f"No backup found for {device_name} "
            f"in {BACKUPS_DIR}/"
        )

    device_config_path = os.path.join(
        SAMPLE_DEVICES_DIR, f"{device_name}.txt"
    )

    # Read the backup
    with open(backup_path, "r") as f:
        backup_config = f.read()

    # Overwrite current config with backup
    with open(device_config_path, "w") as f:
        f.write(backup_config)

    return backup_path

# ── Save a record of the rollback ─────────────────────────────────────
def log_rollback(device_name, backup_path, reason):
    timestamp  = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file   = os.path.join(BACKUPS_DIR, "rollback_log.txt")
    log_entry  = (
        f"[{timestamp}] ROLLBACK executed\n"
        f"  Device  : {device_name}\n"
        f"  Backup  : {backup_path}\n"
        f"  Reason  : {reason}\n"
        f"  Status  : Config restored successfully\n"
        f"{'-' * 50}\n"
    )
    with open(log_file, "a") as f:
        f.write(log_entry)

    print(f"  Rollback logged to: {log_file}")

# ── Main rollback function ─────────────────────────────────────────────
def run_rollback(device_name, reason="Verification failed"):
    print("\n" + "=" * 55)
    print(" STAGE 4 — ROLLBACK")
    print("=" * 55)
    print(f"\n  Reason: {reason}")
    print(f"  Device: {device_name}")
    print(f"\n  Looking for latest backup...")

    try:
        backup_path = get_latest_backup(device_name)

        if not backup_path:
            print(
                f"  [!!] CRITICAL: No backup found for "
                f"{device_name} — cannot rollback"
            )
            print(
                f"  Manual intervention required"
            )
            return False

        print(f"  Found backup: {backup_path}")
        print(f"  Restoring config...")

        restored_path = restore_backup(device_name)

        print(f"  [OK] Config restored from: {restored_path}")

        log_rollback(device_name, backup_path, reason)

        print(f"\n  [OK] Rollback complete")
        print(
            f"  Device {device_name} is back to "
            f"pre-change state"
        )
        return True

    except FileNotFoundError as e:
        print(f"  [!!] ERROR: {e}")
        return False
    except Exception as e:
        print(f"  [!!] Unexpected error during rollback: {e}")
        return False


if __name__ == "__main__":
    run_rollback("router2", "Manual test of rollback")