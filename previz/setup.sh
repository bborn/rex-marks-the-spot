#!/bin/bash
# setup.sh : downloads everything the drafts need into previz/work (about 9 GB with the container image). Safe to run again.
set -euo pipefail
P="$(cd "$(dirname "$0")" && pwd)"; W="${PREVIZ_WORK:-$P/work}"; IMG=${PREVIZ_IMAGE:-rex-previz}
BLOODSHOT=aeab5edf200be44e9558d8a2119d9c6a9e727bc1; BLOODGRIP=8cb4d2a13c1831cd258a53f34178ef218a4eb5ec
BLOODSYNTH=dee673e5ee1f8ddbce69034b3a476ea050fd155a; FACEKIT=da5f95a607f5e6b37755b38d3385d7f2853732e5
R2=https://pub-97d84d215bf5412b8f7d32e7b9047c54.r2.dev
for c in docker git curl python3 ffmpeg flock; do command -v $c >/dev/null || { echo "install $c first"; exit 1; }; done
mkdir -p "$W"/{models,out}
pin(){ # URL DIR COMMIT
  [ -d "$2/.git" ] || git clone -q --filter=blob:none "$1" "$2"
  [ "$(git -C "$2" rev-parse HEAD)" = "$3" ] || { git -C "$2" fetch -q origin "$3"; git -C "$2" checkout -q "$3"; }; }
get(){ # PATH NAME SHA256
  local f="$W/models/$2"; [ -s "$f" ] && echo "$3  $f" | sha256sum -c --status 2>/dev/null && return
  curl -fsSL -o "$f" "$R2/$1"; echo "$3  $f" | sha256sum -c --quiet; }
echo "== models"
get 3d-models/characters/mia/animations/mia_walking.glb mia_walking.glb 84f38cf9e0fcc73d9fa3fb0d68ab7923b9be7dfef9ad6e7a98a5bc2470bb33d6
get 3d-models/characters/leo/leo_meshy.glb leo_meshy.glb a576f5c37263e3a732e364a832e5b5cdd8996d8a3068e36e6750f81198c6e76f
get asset-bible/locations/swamp.png swamp.png 74b13ba6c703a6c5457033e5ca88c0c6762fb10e2f34984702a901bad07b5bc9
echo "== tools"
pin https://github.com/anomalyco/bloodshot "$W/bloodshot" $BLOODSHOT
pin https://github.com/IchoTolotos/bloodgrip "$W/bloodshot/src/examples/studies/bloodgrip" $BLOODGRIP
pin https://github.com/LordEmonad/bloodsynth "$W/bloodsynth" $BLOODSYNTH
pin https://github.com/USC-ICT/ICT-FaceKit "$W/facekit" $FACEKIT
# Local change: only the meshes that moved are rebuilt, so skinned characters render fast on Linux.
git -C "$W/bloodshot" apply --reverse --check "$P/container/bloodshot-linux.patch" 2>/dev/null || git -C "$W/bloodshot" apply "$P/container/bloodshot-linux.patch"
mkdir -p "$W/bloodsynth/cli"; cp "$P"/sound/cli/*.blood "$W/bloodsynth/cli/"
grep -q '"cli"' "$W/bloodsynth/workspace.blood" || sed -i 's/"resonance", /"resonance", "cli", /' "$W/bloodsynth/workspace.blood"
echo "== python"
[ -x "$W/venv/bin/python" ] || python3 -m venv "$W/venv"
"$W/venv/bin/pip" -q install -r "$P/requirements.txt"
echo "== container"
docker image inspect "$IMG" >/dev/null 2>&1 || docker build -q -t "$IMG" "$P/container"
[ -n "$(ls "$W"/bloodshot/.toolchain 2>/dev/null)" ] || "$P/container/run.sh" film ./scripts/bloodshot setup --no-oidn
[ -d "$W/bloodsynth/sound/records12" ] || "$P/container/run.sh" sound /tc/bin/blood run --release tools/pack12.blood -- prepare
[ -x "$W/bloodsynth/target/foley" ] || { mkdir -p "$W/bloodsynth/target"; "$P/container/run.sh" sound /tc/bin/blood build cli.main --release -o target/foley; }
echo "ready: ./previz/previz all"
