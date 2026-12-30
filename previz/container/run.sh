#!/bin/bash
# run.sh film|sound COMMAND... : one command inside the container, as you, CPU and memory capped.
#   film  = the Bloodshot checkout, with the graphics card. sound = the Bloodsynth checkout, no network, no card.
set -e
P="$(cd "$(dirname "$0")/.." && pwd)"; W="${PREVIZ_WORK:-$P/work}"; K=$1; shift; IMG=${PREVIZ_IMAGE:-rex-previz}
mkdir -p "$W/home"; CLANG=/usr/lib/llvm20/bin/clang-20
A=(--rm --cpus "${CPUS:-8}" --cpu-shares 512 --memory "${MEM:-24g}" -u "$(id -u):$(id -g)" -e HOME=/home/me -e CC=$CLANG -e BLOOD_CC=$CLANG -v "$W/home:/home/me" -v "$P/render:/tools:ro" -w /work)
if [ "$K" = film ]; then
  [ -e /dev/dri/renderD128 ] && A+=(--device /dev/dri --group-add "$(stat -c %g /dev/dri/renderD128)")
  exec docker run "${A[@]}" -e WGPU_HOME=/nonexistent -e XDG_RUNTIME_DIR=/tmp -e BLOODSHOT_SPP -v "$W/bloodshot:/work" -v "$W/models:/rex:ro" "$IMG" "$@"
else
  TC=$(ls -d "$W"/bloodshot/.toolchain/blood-* | head -1)
  exec docker run "${A[@]}" --network none -e BLOOD_OFFLINE=1 -v "$W/bloodsynth:/work" -v "$TC:/tc:ro" "$IMG" "$@"
fi
