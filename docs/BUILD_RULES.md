# FarmComm Build Rules (permanent)

## Cloud-first builds (protect Kali 5.7 GiB RAM)
- **Always build Android APKs & Release APKs via GitHub Actions CI — NOT locally on Kali.**
- Local builds are limited to lightweight edits/git/ADB; heavy Gradle/test builds run on GitHub Actions (free standard runners).
- Release APKs MUST be produced as a **GitHub Actions Artifact / Release asset**.

## Signing (never commit secrets)
- Use **GitHub Secrets** for signing. **Never commit keystores, passwords, or key material to git.**
- Required repository secrets (set in the farmcomm repo, not here):
  - `FARMCOMM_STORE_BASE64`  — base64 of the signing `.jks`/`.keystore`
  - `FARMCOMM_STORE_PASSWORD`
  - `FARMCOMM_KEY_PASSWORD`
  - `FARMCOMM_KEY_ALIAS`
- If any signing secret is missing, the workflow builds an **unsigned / clearly-flagged** release and says so — it does not silently produce a signed APK.

## Guardrails
- **Never push to `element-hq/element-android.git`** (it is `upstream` only).
- **No merge to `master` or `develop`.**
- Milestone/tags are **read-only**: `git tag -l | wc -l` must remain `0`.
- Do not commit: `*.keystore`, `*.jks`, `.env`, `.farmcomm-e2e-creds.json`, `*.hprof`, `*.apk` (build outputs stay in Actions artifacts).

## Protected folders (do not modify)
- `/home/pummy/element-android-wl`
- `/home/pummy/farmcomm-testing`
