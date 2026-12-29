#!/bin/bash
set -eu
cd "$(dirname "$0")"
if [[ ! -f SOS.sas || ! -f run.sh ]]; then
    echo "Place Run_SOS.command beside SOS.sas in the extracted SOS folder."
    exit 1
fi
echo "SOS | Statistical Open System"
if [[ "$(uname -s)" == Darwin ]]; then
    active=$(/usr/bin/xcode-select -p 2>/dev/null || true)
    unset SDKROOT CPATH CPLUS_INCLUDE_PATH C_INCLUDE_PATH LIBRARY_PATH DEVELOPER_DIR TOOLCHAINS MACOSX_DEPLOYMENT_TARGET
    mkdir -p build
    log="$PWD/build/toolchain.log"
    : > "$log"
    tmp=$(mktemp -d /tmp/sos.XXXXXXXX)
    trap 'rm -f "$tmp/check" "$tmp/cxx" "$tmp/check.cpp"; rmdir "$tmp" || true' EXIT
    cat > "$tmp/check.cpp" <<'CPP'
#include <algorithm>
#include <iostream>
#include <regex>
#include <cmath>
int main(){return std::max(1,2)==2 ? 0 : 1;}
CPP
    cat > "$tmp/cxx" <<'WRAPPER'
#!/bin/bash
args=()
if [[ -n "$SOS_HEADERS" ]]; then args=(-isystem "$SOS_HEADERS"); fi
exec "$SOS_COMPILER" -isysroot "$SDKROOT" -stdlib=libc++ "${args[@]}" "$@"
WRAPPER
    chmod +x "$tmp/cxx"
    export CXX="$tmp/cxx"
    found=no
    for dev in "$active" /Applications/Xcode.app/Contents/Developer /Library/Developer/CommandLineTools; do
        [[ -n "$dev" && -d "$dev" ]] || continue
        export DEVELOPER_DIR="$dev"
        echo "Checking $dev" | tee -a "$log"
        SDKROOT=$(/usr/bin/xcrun --sdk macosx --show-sdk-path 2>>"$log") || continue
        export SDKROOT
        SOS_COMPILER=$(/usr/bin/xcrun --sdk macosx --find clang++ 2>>"$log") || continue
        export SOS_COMPILER
        "$SOS_COMPILER" --version >>"$log" 2>&1 || continue
        for headers in "" "$SDKROOT/usr/include/c++/v1" "$(dirname "$SOS_COMPILER")/../include/c++/v1" "$dev/usr/include/c++/v1"; do
            [[ -z "$headers" || -f "$headers/algorithm" ]] || continue
            export SOS_HEADERS="$headers"
            echo "SDK $SDKROOT | headers ${headers:-default}" >>"$log"
            if "$CXX" -std=c++17 "$tmp/check.cpp" -o "$tmp/check" >>"$log" 2>&1 && "$tmp/check"; then
                found=yes
                break 2
            fi
        done
    done
    if [[ "$found" != yes ]]; then
        echo "No working Apple C++17 toolchain. See $log"
        echo "Run xcode-select --install if missing. If installed, check System Settings > General > Software Update for Command Line Tools or update Xcode, then retry."
        tail -12 "$log"
        exit 1
    fi
    echo "C++17 test passed. Headers: ${SOS_HEADERS:-compiler default}"
fi
if ! python3 -c 'import sys; sys.exit(sys.version_info < (3,8))' >/dev/null 2>&1; then
    echo "Install Python 3.8+ from https://www.python.org/downloads/macos/ then retry."
    exit 1
fi
sh run.sh
echo "Verified report: $PWD/results/report.csv"
if [[ "$(uname -s)" == Darwin ]]; then
    open results/report.csv || open -R results/report.csv
fi
