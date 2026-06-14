# Network Automation — Backup, Deploy, Verify, Rollback

A Python-based network automation framework that simulates
enterprise-grade Ansible workflows for Cisco device configuration
management. Supports BGP, OSPF, ACL, NTP, and port security.

---

## Problem it solves

Making configuration changes to network devices is risky.
A failed change can take down critical services. This tool
enforces a safe change workflow — always backup before
changing, always verify after, always rollback automatically
if verification fails.

---

## Workflow

    Stage 1 — Backup    Save running config before any change
    Stage 2 — Deploy    Push config change from YAML definition
    Stage 3 — Verify    Check change was applied correctly
    Stage 4 — Rollback  Restore backup automatically if verify fails

---

## Config types supported

    bgp            eBGP neighbors, networks, timers, local preference
    ospf           Process, areas, networks, authentication, timers
    acl            Extended named ACLs, interface application
    ntp            Servers, authentication, timezone, update-calendar
    port_security  Sticky MAC, violation modes, aging, auto-recovery

---

## How to run

Install dependencies inside a virtual environment:

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt

Deploy a BGP change to router2 and verify automatically:

    python -m simulation.main router2 bgp

Deploy OSPF config:

    python -m simulation.main router2 ospf

Deploy ACL config:

    python -m simulation.main router2 acl

Deploy NTP config:

    python -m simulation.main router2 ntp

Deploy port security config:

    python -m simulation.main router2 port_security

Test automatic rollback:

    python -m simulation.test_rollback

---

## Sample output — successful deployment

    #######################################################
      NETWORK AUTOMATION — BACKUP / DEPLOY / VERIFY
    #######################################################
      Device      : router2
      Config type : bgp
      Started     : 2026-06-14 19:24:21
    #######################################################

    STAGE 1 — BACKUP
      [OK] Backup saved: backups/router2_20260614_192421.txt
      Summary: 1/1 devices backed up

    STAGE 2 — DEPLOY BGP CONFIG
      Commands to be deployed to router2:
      router bgp 65001
       bgp router-id 2.2.2.2
       neighbor 10.0.0.6 remote-as 65002
      [OK] Config deployed successfully

    STAGE 3 — VERIFY BGP CONFIG
      [OK] BGP AS 65001 configured: PASS
      [OK] BGP router-id 2.2.2.2: PASS
      [OK] BGP neighbor 10.0.0.6: PASS
      PASS: 6  FAIL: 0
      [OK] Verification PASSED

    Outcome: SUCCESS — change deployed and verified

---

## Sample output — automatic rollback

    STAGE 3 — VERIFY BGP CONFIG
      [!!] BGP AS 65001 configured: FAIL
      PASS: 0  FAIL: 1
      [!!] Verification FAILED — rollback required

    STAGE 4 — ROLLBACK
      Found backup: backups/router2_20260614_192421.txt
      [OK] Config restored from backup
      Rollback logged to: backups/rollback_log.txt
      [OK] Device router2 is back to pre-change state

    Outcome: ROLLED BACK — config restored to pre-change state

---

## Project structure

    simulation/
      backup.py          Stage 1 — save config before change
      deploy.py          Stage 2 — generate and push CLI commands
      verify.py          Stage 3 — check change was applied
      rollback.py        Stage 4 — restore backup on failure
      main.py            Orchestrates all four stages
      test_rollback.py   End-to-end rollback test

    configs/
      bgp.yml            BGP config definition
      ospf.yml           OSPF config definition
      acl.yml            ACL config definition
      ntp.yml            NTP config definition
      port_security.yml  Port security config definition

    sample_devices/
      router1.txt        Core router — simulated device config
      router2.txt        Branch router — simulated device config

    backups/
      router2_*.txt      Auto-generated timestamped backups
      rollback_log.txt   Permanent audit trail of all rollbacks

    playbooks/
      backup.yml         Real Ansible playbook for live devices
      deploy.yml         Real Ansible playbook for live devices
      rollback.yml       Real Ansible playbook for live devices

---

## Technologies used

    Python 3.12       Core scripting language
    PyYAML 6.0.3      YAML config file parsing
    Ansible 9.2.0     Real playbooks for live device deployment
    cisco.ios 5.3.0   Cisco IOS collection for Ansible

---

## Skills demonstrated

    Network automation design — backup before change, verify after
    YAML-driven config management — define desired state in YAML
    Automatic rollback — self-healing on deployment failure
    Audit logging — permanent record of every change and rollback
    Multi-protocol support — BGP, OSPF, ACL, NTP, port security
    Python modular design — each stage is independent and reusable
    Ansible architecture — inventory, playbooks, cisco.ios collection

---

## Real Ansible playbooks

The playbooks/ folder contains production-ready Ansible playbooks
that replace the simulation scripts when real devices are available.
The YAML config definitions in configs/ work with both the
simulation and the real Ansible playbooks without any changes.

---

## Next steps

    Connect to real devices via GNS3 or physical lab
    Add Juniper and Arista support
    Add Ansible Vault for credential encryption
    Add HTML report output with change history
    Add scheduling for automated compliance checks