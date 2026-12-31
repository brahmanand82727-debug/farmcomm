# FarmComm — Master Resume Reference (v1.0.0)

> Single-file resume doc for any future Hermes/AI session. ZERO secret values in this file.
> Paths are given; secret **names only** (values live in vaults / GitHub Secrets, never here).
> Last updated: 2026-12-31 (Phase 22)

---

## 1. Project Snapshot

| Field | Value |
|---|---|
| App / package | `com.farmcomm.chat` (Element Android fork) |
| Public repo | https://github.com/brahmanand82727-debug/farmcomm |
| Active branch | `feat/farmcomm-clean-verify` |
| Live release | **v1.0.0** (Production — FCM Push + Sygnal) |
| versionCode | **225770364** |
| versionName | **1.0.0** |
| CI run | **52896437720** (green) |
| Commit | **0ed504fe20** (`fix(ci): verify gplay APK version via build-tools aapt2 path fallback`) |
| APK SHA-256 | `8c8b3b22b65c2faef5b23fef7d8e6e97d0fbddc35227ee11c8fb04a9ab6236ce` |
| Public cert SHA-256 (CN=FarmComm Production) | `5dce70cf0502e0a664215eafd0274b2348ae48a5feadfa76f6eb549be16a4b03` |
| APK size | 111,308,312 bytes |
| Upgrade target | in-place over v0.1.0-ci (versionCode 225770363) — verified, no uninstall |
| Latest release API | `/releases/latest` → tag `v1.0.0`, assets `vector-gplay-release.apk` + `sha256sum.txt`, `versionCode: 225770364` present in body |

Release URL: https://github.com/brahmanand82727-debug/farmcomm/releases/tag/v1.0.0

---

## 2. Architecture & Live Endpoints

- Build flavor: **gplay** — arm64-v8a, **R8 enabled**, FCM + self-hosted matrix-sygnal.
- Public homeserver / push path: Tailscale Funnel :443 → Caddy :8444 (`https://kali-box.tailf8ceae.ts.net`).
  - `/_matrix/client/versions` → 200
  - `/.well-known/matrix` → delegated
  - `/_matrix/push/v1/notify` → `matrix-sygnal:5000` (verified POST `{}` → 400, i.e. Sygnal reachable & validating)
  - `/` → Element Web
- Services (all healthy as of 2026-12-31): `matrix-synapse`, `matrix-postgres`, `matrix-coturn`, `matrix-coturn-ts`, `matrix-sygnal`, `matrix-caddy`.
  - `matrix-sygnal` healthcheck = bash `/dev/tcp` TCP connect (no `curl` in image); status: healthy.
  - `matrix-coturn-ts` is the TS-reachable coturn; **`Sampark` removed** (no Sampark dependency).
- Matrix homeserver: `https://kali-box.tailf8ceae.ts.net/_matrix/client/versions` → 200.

---

## 3. Exact Local & Vault Paths (values NEVER in this file)

- Repo: `/home/pummy/farmcomm`
- Matrix stack: `/home/pummy/matrix-stack`
- Signing vault: `/home/pummy/.farmcomm-signing/` (JKS + creds.env, chmod 600)
- Firebase vault: `/home/pummy/.farmcomm-fcm/` (`google-services.json`, `fcm-service-account.json`, chmod 600)
- E2E test creds: `/home/pummy/.farmcomm-e2e-creds.json` (chmod 600)

### GitHub Secrets (names only — values are NOT here)
`FARMCOMM_STORE_BASE64`, `FARMCOMM_STORE_PASSWORD`, `FARMCOMM_KEY_PASSWORD`, `FARMCOMM_KEY_ALIAS`,
`FARMCOMM_GOOGLE_SERVICES_JSON_B64`, `FARMCOMM_FCM_SERVICE_ACCOUNT_JSON_B64`

### HDD Backup (verified — recorded after Step 2 backup)
- Mountpoint: `/media/pummy/hdd` (`/dev/sdb1`, ext4, 452G / ~295G free at backup time)
- Backup folder: `/media/pummy/hdd/Backups/FarmComm_v1.0.0_2026-12-31`
- Contents: `repo_bundle/`, `matrix_stack/`, `release_apk/`, `OFFLINE_VAULTS_DO_NOT_UPLOAD/`, `BACKUP_SHA256SUMS.txt`
- Integrity: `BACKUP_SHA256SUMS.txt` covers 23 files — all verified OK (`sha256sum -c`)
- Vault archive: `OFFLINE_VAULTS_DO_NOT_UPLOAD/offline_vaults_2026-12-31.tar.gz` (chmod 600, contains `DO_NOT_UPLOAD_TO_GIT.txt`)

### APK hash reconciliation (IMPORTANT — two builds of the same commit)
Same commit `0ed504fe20`, same version `225770364`/`1.0.0`, same production cert (`5dce70cf…`), but **two distinct CI runs produced two APK builds**:

| Artifact | CI run | SHA-256 | Size |
|---|---|---|---|
| APK installed on phone + verified in Phase 21C | 52896437720 | `8c8b3b22b65c2faef5b23fef7d8e6e97d0fbddc35227ee11c8fb04a9ab6236ce` | 111,308,312 |
| APK attached to live GitHub Release v1.0.0 | 52909718048 | `4b931824be3a97151e84c01efd6af77672b226f067d15eb716bb811e645e3f4c` | 111,308,296 |

Both are production-signed with cert SHA-256 `5dce70cf0502e0a664215eafd0274b2348ae48a5feadfa76f6eb549be16a4b03` and versionCode 225770364 / versionName 1.0.0 / arm64-v8a. **The live release body's `apk_sha256` (`8c8b3b22…`) does not match its own attached asset (`4b931824…`)** — release is self-consistent only between asset and its `sha256sum.txt` (both `4b931824…`). If the release must carry the exact verified/installed APK hash, the release must be re-created or its body corrected.

---

## 4. Verified Key Fixes & Lessons Learned

1. **fdroid → gplay:** The `fdroid` flavor's `GuardAndroidService` hit Android 15/16 `ForegroundServiceStartNotAllowedException` (dataSync 6h FGS quota) → offline missed calls + "FarmComm keeps stopping". gplay removes it and uses FCM + self-hosted Sygnal; lock-screen wake-up verified on-device (14/14 FCM pushes HTTP 200, 0 FATAL, 0 FGS-start exceptions).
2. **CI google-services.json:** The Google Services plugin reads the tracked placeholder at `vector-app/src/gplay/release/google-services.json`. The CI decode step must write the decoded secret to **BOTH** `vector-app/google-services.json` AND `vector-app/src/gplay/release/google-services.json` (plugin reads the source-set path). Real google-services.json must **never** be committed — it exists only as a CI runtime decode from `FARMCOMM_GOOGLE_SERVICES_JSON_B64`.
3. **CI decode hardening:** strip whitespace before `base64 -d` (`tr -d '[:space:]'`) so a trailing newline/line-wrapped secret can't fail decoding with `base64: error: invalid input`.
4. **APK verification fallback:** runners may lack `aapt2`/`aapt`/`apkanalyzer` on PATH; resolve `build-tools/36.0.0/aapt2` by explicit path with fallbacks, then hard-fail if `versionCode`/`versionName` mismatch.
5. **Updater contract:** `FarmCommUpdater.kt` parses `versionCode: <N>` from `/releases/latest` body — release notes MUST contain that exact line.
6. **matrix-sygnal health:** the image has no `curl` and `/health` is not a sygnal route; use a bash `/dev/tcp` TCP-connect healthcheck on the listener port.

---

## 5. Strict Guardrails

- Never print/echo/write secrets (private keys, passwords, tokens, service-account JSON, base64 secrets) into docs, commits, or logs.
- Branch: `feat/farmcomm-clean-verify` only. Local tags MUST stay **0** (no `git tag`, no `git fetch --tags`).
- Never push to `upstream` (`element-hq/element-android`). Origin = `brahmanand82727-debug/farmcomm`.
- NO local Gradle builds (5.7 GiB RAM OOM risk) — build only via GitHub Actions CI.
- Only commit the requested files; leave `exact paths/` and `farmcomm_user_guide.md` untracked/untouched unless asked.
- HDD backups: only to a **mounted** external/secondary disk; if none is mounted, STOP and flag `HDD_NOT_MOUNTED`.

---

## 6. Next Roadmap Options

- **VPS 24/7 migration** of the Matrix/Sygnal stack off this laptop (Synapse, Sygnal, Postgres, Coturn, Caddy/Funnel).
- **Daily Broadcast Channel bot** (scheduled Matrix push/announcement via Sygnal → FCM).
- **v1.0.1+ release flow:** commit → CI (`farmcomm-release-apk.yml`) → verify green → create/update GitHub Release with `versionCode: <N>` → phone in-place upgrade → lock-screen wake-up retest.

---

## 7. HDD Backup Record (Step 2 output — VERIFIED)

- HDD mountpoint: `/media/pummy/hdd` (`/dev/sdb1` ext4, ~295 GB free at backup time)
- Backup folder: `/media/pummy/hdd/Backups/FarmComm_v1.0.0_2026-12-31`
- Total size: **265 MB** across **24 files**
- Contents: `repo_bundle/` (bundle + 13 `develop` patches + 3 docs/STATUS), `matrix_stack/` (configs tar), `release_apk/` (live v1.0.0 asset + sha256sum.txt + CI artifact from run 52909718048), `OFFLINE_VAULTS_DO_NOT_UPLOAD/` (vault tar, chmod 600), `BACKUP_SHA256SUMS.txt`
- Integrity: `BACKUP_SHA256SUMS.txt` covers 23 files; `sha256sum -c BACKUP_SHA256SUMS.txt` -> **all OK** (manifest excludes itself)
- Note: repo lineage `HEAD`/`origin/feat/farmcomm-clean-verify` is bundled complete; `develop` (contains object `76ba2da0` with missing parent `cfcd3e0c`) is backed up as 13 patches instead, so nothing is lost.

---

## 8. New Chat Bootstrap Prompt (copy-paste)

You are continuing the FarmComm project (Android Matrix app, package `com.farmcomm.chat`, public repo
`brahmanand82727-debug/farmcomm`, branch `feat/farmcomm-clean-verify`). Live release v1.0.0
(versionCode 225770364, versionName 1.0.0, CI run 52896437720, commit 0ed504fe20, APK SHA-256
8c8b3b22b65c2faef5b23fef7d8e6e97d0fbddc35227ee11c8fb04a9ab6236ce).

Before doing anything:
1. Read this file and `/home/pummy/farmcomm/STATUS.txt`.
2. Verify environment: `git -C /home/pummy/farmcomm status --short`, `git -C /home/pummy/farmcomm tag | wc -l` (must be 0), `docker ps` (matrix services healthy), `df -h /media/pummy/hdd` (HDD backup target).
3. Respect guardrails: no secrets in docs/logs/commits; branch `feat/farmcomm-clean-verify` only; tags stay 0; never push upstream; no local Gradle builds; only commit what was asked.
4. If a task involves an HDD backup: check a secondary HDD is mounted first; if not, STOP and report `HDD_NOT_MOUNTED`.
5. Report actual command output (PASS/FAIL with evidence) — never fabricate results.

Current known-good state: v1.0.0 published; sygnal healthy; versions:200 and push:400 verified on the public homeserver; phone has v1.0.0 installed with FCM wake-up proven.