#!/bin/bash
# tests/toolkit-move.sh OUTDIR: the full check of a new toolkit release (DESIGN.md decision 9): build
# both programs, the smoke, the scenes (compare their pictures with the last release's) and lockstep
# over the scripted race (the translation against the original code, every frame's memory).
# GAME=<the game's folder> (default ~/.local/share/tdor3-native/game, as in the README); JOBS=<compilers at once>.
O=${1:-work/move-check}; G=${GAME:-$HOME/.local/share/tdor3-native/game}; export GAME="$G"
export SDL_VIDEODRIVER=${SDL_VIDEODRIVER:-offscreen}
mkdir -p "$O"; rc=0
make -j"${JOBS:-${T7_JOBS:-8}}" GAME="$G" build/tdor3 build/tdor3_ref > "$O/build.log" 2>&1 || { tail -20 "$O/build.log"; echo "build: FAIL"; exit 1; }
echo "build: ok ($(grep -c warning "$O/build.log") warning lines)"
TDOR3_BIN=build/tdor3 SMOKE_OUT="$O/smoke" tests/smoke.sh || rc=1
tests/scenes.sh build/tdor3 "$O/scenes"
mkdir -p "$O/lock_user"; printf 'intro_videos = off\n' > "$O/lock_user/options.txt"
.venv/bin/python tools/lockstep.py --game "$G" --user "$O/lock_user" --frames 3600 --work "$O/lock" \
    --keys "400:RETURN,1050:RETURN,1400:RETURN,1750:RETURN" \
    --pad "2100:RT=32767*1400,2300:LX=-20000*80,2500:LX=25000*120,2800:LX=-32767*60,3000:LT=30000*40" |
    tee "$O/lockstep.txt"
grep -q IDENTICAL "$O/lockstep.txt" || rc=1
exit $rc
