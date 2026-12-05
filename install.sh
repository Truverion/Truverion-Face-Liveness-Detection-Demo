#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"
. /etc/os-release

if [[ "${ID:-}" != ubuntu || "${VERSION_ID:-}" != 22.04 ]]; then
  echo "This native SDK installer targets Ubuntu 22.04. Detected: ${PRETTY_NAME:-unknown}." >&2
  exit 1
fi

missing=()
[[ -f engine/header.py ]] || missing+=(engine/header.py)
[[ -d engine/bin ]] || missing+=(engine/bin/)
[[ -r dependency/libimutils.so_for_ubuntu22 && -f dependency/libimutils.so_for_ubuntu22 ]] ||
  missing+=(dependency/libimutils.so_for_ubuntu22)
if (( ${#missing[@]} )); then
  printf 'Missing SDK path: %s\n' "${missing[@]}" >&2
  echo "Extract engine/ and dependency/ from your Truverion Face Liveness SDK into $ROOT." >&2
  exit 2
fi

sudo apt-get update -y
sudo apt-get install -y python3 python3-pip python3-venv libcurl4-openssl-dev libssl-dev libtbb-dev
sudo cp -f dependency/libimutils.so_for_ubuntu22 /usr/lib/libimutils.so
if [[ -d dependency/openvino ]]; then
  sudo cp -rf dependency/openvino /usr/lib/
fi

python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt

echo "Setup complete. Set FL_LICENSE_KEY or add your authorized license.txt."
echo "Run ./run_all.sh -s for Streamlit or ./run_all.sh -f for FastAPI."
