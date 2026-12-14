# DBQO Local Runner for macOS (Apple Silicon)

This package is for Apple Silicon Macs (M1/M2/M3/M4, `arm64`) and Docker
Desktop for Mac. It is a local-only bridge between the DBQO course page and the
PostgreSQL course container. It listens only on `127.0.0.1:17890` by default;
this is the browser-to-runner control port, not the PostgreSQL port.

## Student use

1. Install and start Docker Desktop for Mac.
2. Download and extract `DBQO-Local-Runner-macOS-arm64.zip`.
3. Double-click `Install-DBQO-Local-Runner.command` once. It copies `DBQO
   Local Runner.app` to `~/Applications` and registers the `dbqo://` protocol
   for the current macOS user; it needs no administrator permission.
4. Return to the HTTPS course page and click **一键连接本地容器**. The runner
   consumes a one-time enrollment code and starts the course image with the
   fixed 2 CPU / 4 GiB limits.

The first release is ad-hoc signed, not notarized. If macOS blocks the first
open, control-click the installer and choose **Open**, then confirm once in
System Settings. Verify the teacher-published SHA-256 before installing.

## Troubleshooting (macOS 15+ & Chrome/Edge)

- Check connector logs at `~/Library/Logs/DBQO-Local-Runner.log`.
- Make sure Docker Desktop (or OrbStack / Rancher Desktop) is running before clicking **一键连接本地容器**. The packaged `.app` automatically searches `/usr/local/bin`, `/opt/homebrew/bin`, `/Applications/Docker.app/Contents/Resources/bin`, `~/.docker/bin`, `~/.orbstack/bin`, and `~/.rd/bin` for `docker`.
- On **macOS 15 Sequoia+**, open **System Settings → Privacy & Security → Local Network** and make sure your browser (Chrome/Edge) is allowed.
- On **Chrome / Edge 142+**, if the course page is served over plain `http://` (not HTTPS), Chrome's Local Network Access policy may block `fetch('http://127.0.0.1:17890')` with `Failed to fetch`. Open `chrome://flags/#local-network-access-check` (or `edge://flags/#local-network-access-check`), set it to **Disabled**, and relaunch Chrome — or use Safari / Firefox.

## Manual fallback

For troubleshooting, start the app executable from Terminal and keep that
Terminal window open:

```bash
"$HOME/Applications/DBQO Local Runner.app/Contents/MacOS/DBQO Local Runner" \
  serve --student s001 --platform-url https://course.example.edu
```

The platform URL must exactly match the browser address. A different local
runner port is only needed when a teacher deliberately tests multiple accounts
on one Mac.

## Teacher build

Run this **on an Apple Silicon Mac**, not on the Linux course server:

```bash
chmod +x scripts/build_local_runner_macos.sh
scripts/build_local_runner_macos.sh
```

The resulting ZIP and SHA-256 are placed in `outputs/local-runner/macos/`.
For a student release, set `DBQO_MACOS_CODESIGN_IDENTITY` to a Developer ID
certificate and notarize the ZIP before publishing it.
