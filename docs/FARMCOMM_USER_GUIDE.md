# FarmComm User Guide

FarmComm is a Matrix-based secure messaging/calls app (Element Android fork) with a
lightweight `arm64-v8a` build. This guide covers install, setup, and troubleshooting.

## Install the APK
1. Download the Release APK (from the GitHub Release asset or Actions artifact).
2. Enable "Install unknown apps" for your file manager/browser when prompted.
3. Open the APK and install. (Android may warn about unknown sources — accept for this app only.)
4. First launch: let it verify the app signature / complete any self-check, then proceed.

## Permissions
- Allow **Notifications** (messages/calls), **Contacts** (optional, for contact sync),
  **Microphone + Camera** (for A/V calls), and **Storage** only if prompted for file/attachment features.
- Deny what you don't need; core messaging works without Contacts/Camera.

## Server / connection (zero VPN, zero Tailscale, zero Gmail)
- Server URL: `https://kali-box.tailf8ceae.ts.net` on port **443**.
- This build is configured for **direct 443 access with no VPN/Tailscale and no Gmail** needed.
- If the app asks for a homeserver, use the above URL. Default port 443.

## Web setup (app.element.io)
- You can also use the web client at `app.element.io` pointing at the same homeserver
  (if the server allows federated/guest web access). Use the same account/credentials.

## E2EE device verification
- On first login, Element may ask to verify devices (emoji/safety numbers).
- Verify your primary device(s) to enable end-to-end encrypted messaging with confidence.
- Compare the emoji/safety number with your other device(s) in a trusted channel.

## Chat & A/V calls
- **Chat:** create/join rooms, send messages, files, and reactions. E2EE applies to encrypted rooms.
- **Voice/Video calls:** start a call from a room/DM; allow mic/camera when prompted.
- Calls use the Matrix call signaling; both parties need a working connection to the server.

## Health endpoints
- Server/health checks (if exposed by the deployment) can be hit at the server root/health path
  (e.g. `/health` or the Matrix `/_matrix/client/versions` endpoint) to confirm availability.
- If the app can't connect, check the URL/port (443), DNS, and that the server is up.

## Troubleshooting
- **"Unauthorized" / needs re-auth:** log in again; check clock/timezone.
- **Can't reach server:** confirm `https://kali-box.tailf8ceae.ts.net` (443) resolves and is reachable;
  no VPN/Tailscale required for this build.
- **No calls:** grant mic/camera permissions; check both parties online.
- **Slow/large downloads:** prefer Wi-Fi; the build is `arm64-v8a` (use a 64-bit device).
- **App crashes on start:** clear cache (not data) and retry; report the log if persistent.

## Notes
- No passwords are stored in this guide. Keep credentials in the app's secure storage / your password manager.
- This is a research/self-hosted build; use at your own risk. "Protected by pummy rajput".
