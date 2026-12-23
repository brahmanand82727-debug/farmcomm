# FarmComm Phase History (0–8)

Summary of development phases through the current head commit `fdf9626` on branch
`feat/farmcomm-clean-verify`.

## Option B — lightweight arm64-v8a build
- Build variant: `arm64-v8a` (lightweight, 64-bit only).
- Version code: `225770362` (`vC 225770362`).
- Networking: Tailscale Funnel (443, no VPN), Ipv4FirstDns fallback.

## Test results
- `Ipv4FirstDnsTest`: **3/3 passing**.
- Phone↔Phone messaging verified.
- Phone↔PC (Element) verified.
- Web `@kali-server` verified.

## Phases
- **Phase 0–8:** iterative build/config/test/verification of the FarmComm arm64-v8a
  release pipeline, DNS/IPv4-first fallbacks, and end-to-end device checks.
- Head commit `fdf9626` — `feat(farmcomm): Option B lightweight arm64-v8a build via
  Tailscale Funnel (443, no VPN), Ipv4FirstDns fallback+tests, versionCode 225770362, hybrid loop`.

## Build rule (from here on)
- All future builds & Release APKs run via **GitHub Actions CI** (see
  `.github/workflows/farmcomm-release-apk.yml` and `docs/BUILD_RULES.md`). No local heavy builds on Kali.
