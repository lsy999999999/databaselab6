#!/usr/bin/env bash
# Install the DBQO macOS .app for the current user and register dbqo://.
set -euo pipefail

script_dir="$(cd "$(dirname "$0")" && pwd)"
source_app="${script_dir}/DBQO Local Runner.app"
destination_dir="${HOME}/Applications"
destination_app="${destination_dir}/DBQO Local Runner.app"
runner="${destination_app}/Contents/MacOS/DBQO Local Runner"

if [[ ! -d "${source_app}" ]]; then
  echo "DBQO Local Runner.app was not found next to this installer." >&2
  echo "Extract the whole ZIP, then run this installer again." >&2
  exit 1
fi

# Stop any previous DBQO Local Runner instance so port 17890 is handed cleanly to the new build.
pkill -f "DBQO Local Runner.app/Contents/MacOS/DBQO Local Runner" 2>/dev/null || true
sleep 1

mkdir -p "${destination_dir}"
rm -rf "${destination_app}"
ditto "${source_app}" "${destination_app}"
xattr -dr com.apple.quarantine "${destination_app}" 2>/dev/null || true
"${runner}" install

echo ""
echo "Installation complete. Return to the DBQO course page and click 一键连接本地容器。"
echo "Logs will be written to: ${HOME}/Library/Logs/DBQO-Local-Runner.log"
echo ""
export PATH="${PATH}:/usr/local/bin:/opt/homebrew/bin:/Applications/Docker.app/Contents/Resources/bin:${HOME}/.docker/bin:${HOME}/.orbstack/bin:${HOME}/.rd/bin"
if command -v docker >/dev/null 2>&1; then
  echo "Detected docker CLI: $(command -v docker)"
else
  echo "Warning: docker CLI not found yet. Please install and start Docker Desktop before connecting."
fi
echo ""
echo "macOS 15+ & Chrome/Edge note:"
echo "  1. Ensure Docker Desktop is running."
echo "  2. In System Settings -> Privacy & Security -> Local Network, allow your browser (Chrome/Edge)."
echo "  3. If Chrome/Edge blocks HTTP -> 127.0.0.1 with 'Failed to fetch', open:"
echo "     chrome://flags/#local-network-access-check (or edge://flags/#local-network-access-check)"
echo "     set it to Disabled and relaunch, or use Safari / Firefox."
