#!/usr/bin/env bash
# Run from any directory. Requires Debian 12+/Ubuntu 24.04+ on x86-64-v3.
set -euo pipefail
cd -- "$(dirname -- "$0")"
root="$PWD"
export LC_ALL=C.UTF-8 PYTHONUTF8=1
unset PYTHONHOME PYTHONPATH PYTHONOPTIMIZE BLOOD_CC BLOOD_STD_STORE CAPTURE NODE_OPTIONS
fail() { printf '\nStopped: %s\n' "$*" >&2; exit 1; }
retry() {
    local answer
    until "$@"; do
        printf '\nSetup paused. Resolve the error or restore connectivity.\n'
        read -r -p "Press Enter to retry or S to save and exit: " answer || exit 3
        [[ "$answer" != [sS]* ]] || exit 3
    done
}
echo 'BloodBench 1.1.0   |   Linux x86-64   |   Blood 0.0.25'
echo '[1/6] Checking this machine and the source manifest'
[[ $(uname -sm) == "Linux x86_64" ]] || fail "Use a Linux x86-64 host."
[[ -r /sys/fs/cgroup/cpu.stat ]] || fail "The study requires cgroup v2 CPU counters."
for feature in avx2 bmi1 bmi2 f16c fma movbe popcnt sse4_2; do
    grep -qw "$feature" /proc/cpuinfo || fail "Missing x86-64-v3 feature: $feature"
done
(( $(df -Pk . | awk 'END {print $4}') >= 4194304 )) || fail "Free at least 4 GiB here."
sha256sum --quiet -c SHA256SUMS || fail "File verification failed. Extract a fresh ZIP."
need=()
for spec in gcc:build-essential g++:build-essential make:build-essential clang:clang rustc:rustc node:nodejs npm:npm python3:python3 curl:curl lscpu:util-linux tar:tar; do
    command -v "${spec%:*}" >/dev/null || need+=("${spec#*:}")
done
[[ -f /usr/include/stdio.h ]] || need+=(libc6-dev)
[[ -s /etc/ssl/certs/ca-certificates.crt ]] || need+=(ca-certificates)
if ! python3 -c "import ensurepip, venv" >/dev/null 2>&1; then need+=(python3-venv); fi
if ! python3 -c 'import ctypes; ctypes.CDLL("libSDL2-2.0.so.0")' >/dev/null 2>&1; then need+=(libsdl2-2.0-0); fi
if (( ${#need[@]} )); then
    printf 'Missing system packages: %s\n' "${need[*]}"
    command -v apt-get >/dev/null || fail "Install the listed packages and rerun."
    read -r -p "Allow installation via apt-get? [y/N] " reply || exit 3
    [[ "$reply" == [Yy]* ]] || fail "Install the listed packages and rerun."
    elevate=()
    if (( EUID != 0 )); then
        command -v sudo >/dev/null || fail "Ask your administrator to install the listed packages."
        elevate=(sudo)
    fi
    retry "${elevate[@]}" apt-get update
    retry "${elevate[@]}" apt-get install -y --no-install-recommends "${need[@]}"
fi
python3 -c 'import os,sys
if not (3,11)<=sys.version_info[:2]<=(3,14): sys.exit("Use Python 3.11 through 3.14")
if len(os.sched_getaffinity(0)) < 4: sys.exit("Allow at least four logical CPUs")'
node -e 'process.exit(Number(process.versions.node.split(".")[0])<18 ? 1 : 0)' || fail "Use Node.js 18 or newer."
(cd engine && python3 -B customize.py "$root" --check)
echo '[2/6] Preparing the local Blood compiler and Python tools'
cache="$root/.setup"
mkdir -p "$cache"
archive="$cache/blood-0.0.25.tar.gz"
sha=0c5e90877eda2a174500dbe02f37b35b0c5e771a7e60919b3eb42cb517fd7e84
url=https://github.com/anomalyco/blood/releases/download/v0.0.25/blood-0.0.25-linux-x86_64.tar.gz
valid() { [[ -f "$1" ]] && printf '%s  %s\n' "$sha" "$1" | sha256sum --quiet -c -; }
download() {
    if ! valid "$archive.part" 2>/dev/null; then
        curl --proto '=https' --proto-redir '=https' -fL --progress-bar --connect-timeout 25 \
             --speed-limit 500 --speed-time 60 -C - -o "$archive.part" "$url" || {
            code=$?
            if (( code == 33 || code == 22 )); then rm -f -- "$archive.part"; fi
            return 1
        }
        valid "$archive.part" || { rm -f -- "$archive.part"; return 1; }
    fi
    mv -- "$archive.part" "$archive"
}
if ! valid "$archive"; then retry download; fi
unpacked=$(mktemp -d "$cache/compiler.XXXXXX")
trap 'rm -rf -- "$unpacked"' EXIT
tar --no-same-owner -xzf "$archive" -C "$unpacked"
binary=$(find "$unpacked" -type f -name blood -print -quit)
[[ -n "$binary" && -x "$binary" ]] || fail "No executable blood in verified archive."
export PATH="$(dirname -- "$binary"):$PATH"
blood --version | grep -F '0.0.25' || fail "Blood compiler could not start. Check your glibc version."
python3 -m venv "$cache/venv"
export PATH="$cache/venv/bin:$PATH"
retry python3 -m pip install --disable-pip-version-check --only-binary=:all: "numpy==2.3.5" "Pillow==12.1.1"
echo '[3/6] Installing locked Koffi and building the measurement and SDL helpers'
mkdir -p "$root/results"
work=$(mktemp -d "$root/.work.XXXXXXXX")
echo "Working directory: $work"
cp engine/*.{py,c,json} engine/setup.sh "$work/"
cd "$work"
retry npm ci --no-audit --no-fund --prefer-offline --fetch-retries=2
mkdir -p data src bin
gcc -O2 measure.c -o measure
gcc -O3 -shared -fPIC screen.c -o libscreen.so -l:libSDL2-2.0.so.0
python3 -u session.py "$root"
cd "$root"
rm -rf -- "$work"
