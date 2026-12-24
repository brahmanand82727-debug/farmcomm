# FarmComm — Lightweight Android Matrix client

> **Download (GitHub Releases):** [⬇️ FarmComm v0.1.0-ci — vector-fdroid-release.apk + sha256sum.txt](https://github.com/brahmanand82727-debug/farmcomm/releases/tag/v0.1.0-ci)
> SHA-256: `5fea9a14af62dfee4b77904c2109fadedaaeb4481988cc1d071547961a7caa78`
> CI-built on GitHub Actions (cloud-first) · arm64-v8a · fdroid release.

### Install
1. Download `vector-fdroid-release.apk` from the [Releases page](https://github.com/brahmanand82727-debug/farmcomm/releases/tag/v0.1.0-ci) and verify: `sha256sum vector-fdroid-release.apk`.
2. Install on your device (allow "install unknown apps" for your browser/file manager).
3. On first launch, sign in with your existing Matrix ID / set up the account.

### Pre-filled server / config (Option B)
- Server: `https://kali-box.tailf8ceae.ts.net` (port **443** via Tailscale Funnel).
- **No VPN/Tailscale/Gmail required** — Funnel serves 443 publicly.
- Web client: https://app.element.io (can use `@kali-server` as the user id).

> Note: this build is CI-signed with an ephemeral keystore (NOT for distribution). Set `FARMCOMM_*` repo secrets for production signing.

---

# Element Android

Element Classic Android is a previous-generation [Matrix](https://matrix.org/) client provided by [Element](https://element.io/). The app can be run on every Android devices with Android OS Lollipop and more (API 21). This client is still supported and receives security updates but no new features or usability enhancements are made. It is recommended to use [Element X](https://github.com/element-hq/element-x-android) that is the next-generation mobile app.

[<img src="resources/img/google-play-badge.png" alt="Get it on Google Play" height="60">](https://play.google.com/store/apps/details?id=im.vector.app)
[<img src="resources/img/f-droid-badge.png" alt="Get it on F-Droid" height="60">](https://f-droid.org/app/im.vector.app)


# New Android SDK

Element is based on a new Android SDK fully written in Kotlin (like Element). In order to make the early development as fast as possible, Element and the new SDK currently share the same git repository.

At each Element release, the SDK module is copied to a dedicated repository: https://github.com/matrix-org/matrix-android-sdk2. That way, third party apps can add a regular gradle dependency to use it. So more details on how to do that here: https://github.com/matrix-org/matrix-android-sdk2.

# Roadmap

The version 1.0.0 of Element still misses some features which was previously included in Riot-Android.
The team will work to add them on a regular basis.

# Releases to app stores

There is some delay between when a release is created and when it appears in the app stores (Google Play Store and F-Droid). Here are some of the reasons:

* Not all versioned releases that appear on GitHub are considered stable. Each release is first considered beta: this continues for at least two days. If the release is stable (no serious issues or crashes are reported), then it is released as a production release in Google Play Store, and a request is sent to F-Droid too.
* Each release on the Google Play Store undergoes review by Google before it comes out. This can take an unpredictable amount of time. In some cases it has taken several weeks.
* In order for F-Droid to guarantee that the app you receive exactly matches the public source code, they build releases themselves. When a release is considered stable, Element staff inform the F-Droid maintainers and it is added to the build queue. Depending on the load on F-Droid's infrastructure, it can take some time for releases to be built. This always takes at least 24 hours, and can take several days.

Releases are published on the [GitHub Releases page](https://github.com/brahmanand82727-debug/farmcomm/releases). Install the latest APK from there and verify its SHA-256.

> **In-App Update:** FarmComm checks the GitHub Releases `latest` automatically (throttled to once per 6h) and shows a non-blocking "Update Available" prompt. **For a zero-data-loss upgrade you must install over your current build with the same signing key** — an ephemeral CI-signed build cannot update a production-signed install. Set `FARMCOMM_*` repo secrets for production signing.

## Contributing

Please refer to [CONTRIBUTING.md](./CONTRIBUTING.md) if you want to contribute on Matrix Android projects!

Come chat with the community in the dedicated Matrix room.

Also [this documentation](./docs/_developer_onboarding.md) can hopefully help developers to start working on the project.

## Triaging issues

Issues are triaged by community members and the Android App Team, following the [triage process](https://github.com/element-hq/element-meta/wiki/Triage-process).

We use [issue labels](https://github.com/element-hq/element-meta/wiki/Issue-labelling) to sort all incoming issues.

## Copyright and License

Copyright (c) 2018 - 2025 New Vector Ltd

This software is dual licensed by New Vector Ltd (Element). It can be used either:

(1) for free under the terms of the GNU Affero General Public License (as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version); OR

(2) under the terms of a paid-for Element Commercial License agreement between you and Element (the terms of which may vary depending on what you and Element have agreed to).

Unless required by applicable law or agreed to in writing, software distributed under the Licenses is distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied. See the Licenses for the specific language governing permissions and limitations under the Licenses.
