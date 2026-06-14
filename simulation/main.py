import sys
import datetime
from simulation.backup import run_backup
from simulation.deploy import run_deploy
from simulation.verify import run_verify
from simulation.rollback import run_rollback

# ── Supported config types ─────────────────────────────────────────────
VALID_CONFIG_TYPES = [
    "bgp",
    "ospf",
    "acl",
    "ntp",
    "port_security"
]

# ── Print workflow header ──────────────────────────────────────────────
def print_header(device_name, config_type):
    print("\n" + "#" * 55)
    print("  NETWORK AUTOMATION — BACKUP / DEPLOY / VERIFY")
    print("#" * 55)
    print(f"  Device      : {device_name}")
    print(f"  Config type : {config_type}")
    print(
        f"  Started     : "
        f"{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    print("#" * 55)

# ── Print final summary ────────────────────────────────────────────────
def print_summary(device_name, config_type, outcome):
    print("\n" + "#" * 55)
    print("  WORKFLOW SUMMARY")
    print("#" * 55)
    print(f"  Device      : {device_name}")
    print(f"  Config type : {config_type}")
    print(f"  Outcome     : {outcome}")
    print(
        f"  Completed   : "
        f"{datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
    )
    print("#" * 55 + "\n")

# ── Main workflow ──────────────────────────────────────────────────────
def run_workflow(device_name, config_type):
    print_header(device_name, config_type)

    # ── Stage 1: Backup ────────────────────────────────────────────────
    backup_ok = run_backup(device_name)
    if not backup_ok:
        print_summary(
            device_name, config_type,
            "ABORTED — backup failed"
        )
        return False

    # ── Stage 2: Deploy ────────────────────────────────────────────────
    deploy_ok, commands = run_deploy(device_name, config_type)
    if not deploy_ok:
        print_summary(
            device_name, config_type,
            "ABORTED — deploy failed"
        )
        return False

    # ── Stage 3: Verify ────────────────────────────────────────────────
    verify_ok = run_verify(device_name, config_type)

    # ── Stage 4: Rollback if verify failed ────────────────────────────
    if not verify_ok:
        print(
            "\n  Verification failed — "
            "initiating automatic rollback..."
        )
        rollback_ok = run_rollback(
            device_name,
            reason=f"Verification failed after {config_type} deploy"
        )
        if rollback_ok:
            print_summary(
                device_name, config_type,
                "ROLLED BACK — config restored to pre-change state"
            )
        else:
            print_summary(
                device_name, config_type,
                "CRITICAL — rollback failed, manual intervention needed"
            )
        return False

    # ── All stages passed ──────────────────────────────────────────────
    print_summary(
        device_name, config_type,
        "SUCCESS — change deployed and verified"
    )
    return True


# ── Entry point ────────────────────────────────────────────────────────
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("\nUsage: python -m simulation.main <device> <config_type>")
        print(f"\nValid config types: {', '.join(VALID_CONFIG_TYPES)}")
        print("\nExamples:")
        print("  python -m simulation.main router2 bgp")
        print("  python -m simulation.main router2 ospf")
        print("  python -m simulation.main router2 acl")
        print("  python -m simulation.main router2 ntp")
        print("  python -m simulation.main router2 port_security")
        sys.exit(1)

    device_name = sys.argv[1]
    config_type = sys.argv[2]

    if config_type not in VALID_CONFIG_TYPES:
        print(f"\nERROR: Invalid config type '{config_type}'")
        print(f"Valid types: {', '.join(VALID_CONFIG_TYPES)}")
        sys.exit(1)

    success = run_workflow(device_name, config_type)
    sys.exit(0 if success else 1)