---
title: NAS Backup Runbook
subtitle: Restic snapshots to offsite object storage
author:
  - Your Name
organization: Example Corp
version: "1.3"
status: Draft
date: 2026-01-01
footer-text: Internal — ops documentation
abstract: >-
  How nightly backups are produced, verified and restored. Use this runbook
  during incidents and for the quarterly restore drill.
---

## Overview

This runbook covers the nightly backup of the NAS to offsite storage. The
job runs at **02:00** local time and keeps 30 daily, 12 weekly and 24 monthly
snapshots. See the [restic documentation](https://restic.readthedocs.io/) for
background on `forget` and `prune` policies.[^retention]

[^retention]: Retention is enforced by `restic forget --prune` after each run.

> [!NOTE]
> Snapshots are encrypted client-side. Losing the repository password means
> losing every backup — keep it in the password manager **and** on paper.

![Request path from client to service](architecture.png)

### Components

| Component     | Host        | Port  | Owner    | Notes                         |
|---------------|-------------|------:|----------|-------------------------------|
| restic        | nas01       |     — | ops      | Runs from a systemd timer     |
| MinIO gateway | storage01   |  9000 | ops      | S3-compatible endpoint        |
| Healthchecks  | monitor01   |  8000 | platform | Dead-man switch for the job   |
| Tailscale     | all         |  — | platform | Private network between hosts |

### Prerequisites

- [x] Repository initialised with `restic init`
- [x] `RESTIC_PASSWORD_FILE` readable only by the backup user
- [ ] Quarterly restore drill scheduled

## Procedure

### Run a manual backup

1. SSH to the NAS over Tailscale.

2. Export the environment and start the job:

   ```bash
   export RESTIC_REPOSITORY="s3:https://storage.example.com:9000/backups"
   export RESTIC_PASSWORD_FILE=/etc/restic/password
   restic backup /volume1/data --exclude-file=/etc/restic/excludes.txt --tag manual --verbose
   ```

3. Confirm the snapshot exists with `restic snapshots --latest 1`.

> [!WARNING]
> Do not run `prune` while another backup is in progress; restic will hold an
> exclusive lock and the scheduled job will fail.

### Restore a single directory

```bash
restic restore latest --target /tmp/restore --include /volume1/data/projects
diff -rq /tmp/restore/volume1/data/projects /volume1/data/projects
```

> [!TIP]
> Restore to `/tmp` first and compare before overwriting live data.

<!-- pagebreak -->

## Verification

Run an integrity check monthly. Reading a 5% sample keeps the check under
an hour on a 4 TB repository:

```yaml
# /etc/systemd/system/restic-check.service (excerpt)
ExecStart: restic check --read-data-subset=5%
Nice: 10
IOSchedulingClass: idle
```

> [!CAUTION]
> A failed `check` means the repository may be corrupt. Stop scheduled
> pruning immediately and open an incident.

### Expected timings

| Step            | Typical | Alert threshold |
|-----------------|--------:|----------------:|
| Backup          |  12 min |          45 min |
| Forget + prune  |   6 min |          30 min |
| Check (5%)      |  40 min |          90 min |

> The best backup is the one you have actually restored from.
