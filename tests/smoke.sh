#!/bin/bash
# tests/smoke.sh: proves a build works. It plays from the start into an arcade race with no person
# and no window (SDL's offscreen driver), the game's own AI driving the player's car, and exits 0 only
# when the run ends by itself at its frame limit, a race was driven and the car moved.
#   TDOR3_BIN=<the program>   (default build/tdor3)
#   GAME=<the game's folder>  (the one holding TDOR3.exe; default ~/.local/share/tdor3-native/game)
#   SMOKE_USER=<settings and saves folder for the run> (default: a new folder under SMOKE_OUT)
#   SMOKE_OUT=<folder for the log and the screenshot> (default work/smoke)
#   SMOKE_SECS=<time limit> (default 600: a frozen game is stopped, and that fails)
B=${TDOR3_BIN:-build/tdor3}; G=${GAME:-$HOME/.local/share/tdor3-native/game}
out=${SMOKE_OUT:-work/smoke}; secs=${SMOKE_SECS:-600}
fail() { echo "smoke: FAIL: $*"; exit 1; }
[ -x "$B" ] || fail "no program at $B"
[ -e "$G/TDOR3.exe" ] || fail "no game at $G (TDOR3.exe)"
mkdir -p "$out" || fail "can't make $out"
u=${SMOKE_USER:-$out/user}
rm -rf "$out/user" "$out/smoke.log" "$out/race.png"
mkdir -p "$u" || fail "can't make $u"
# intro movies off, as a player can choose in Options; settings written only if the folder has none
[ -e "$u/options.txt" ] || printf 'intro_videos = off\n' > "$u/options.txt"
# Return through the title, main menu (Arcade), car and track choices; the race starts near frame
# 2100 and the AI drives from there. The throttle and the steering are the race scene's (work/bl).
K="400:RETURN,1050:RETURN,1400:RETURN,1750:RETURN"
P="2100:RT=32767*1400,2300:LX=-20000*80,2500:LX=25000*120,2800:LX=-32767*60,3000:LT=30000*40"
SDL_VIDEODRIVER=${SDL_VIDEODRIVER:-offscreen} TDOR3_KEYS="$K" TDOR3_PAD="$P" TDOR3_AUTOPILOT=1 TDOR3_CAR_LOG=1 \
    timeout -k 10 "$secs" "$B" --game "$G" --user "$u" --test --frames 3600 --shot 3590 "$out/race.png" \
    --logfile /dev/stdout 2> >(head -c 10M > "$out/smoke.out") | head -c 50M > "$out/smoke.log"   # (capped: a game in a loop)
rc=${PIPESTATUS[0]}
[ "$(stat -c %s "$out/smoke.log")" -ge 52428800 ] && fail "the log passed 50 MB: the game repeats something without end ($out/smoke.log)"
[ "$rc" = 124 ] || [ "$rc" = 137 ] && fail "the game didn't finish in $secs s (a freeze?): $out/smoke.log"
[ "$rc" = 0 ] || fail "the game exited with $rc ($out/smoke.log, $out/smoke.out)"
grep -q "frame limit 3600 reached" "$out/smoke.log" || fail "the game ended before its frame limit ($out/smoke.log)"
grep -q "autopilot: the AI drives" "$out/smoke.log" || fail "no race started ($out/smoke.log)"
# the player's car each physics step: its position is the 2nd-4th numbers
sed -n 's/.*\] car [0-9]*: [^ ]* \([^ ]*\) [^ ]* \([^ ]*\) |.*/\1 \2/p' "$out/smoke.log" > "$out/car.txt"
n=$(wc -l < "$out/car.txt"); [ "$n" -ge 600 ] || fail "the car was logged on only $n physics steps"
d=$(awk 'NR==1{x=$1;z=$2} {dx=$1-x; dz=$2-z; m=sqrt(dx*dx+dz*dz); if(m>d)d=m} END{printf "%d", d}' "$out/car.txt")
[ "$d" -ge 20 ] || fail "the car moved only $d units in $n steps"
[ -s "$out/race.png" ] || fail "no picture of the race ($out/race.png)"
echo "smoke: PASS (a race driven for $n physics steps, the car up to $d units from its start; $out/race.png)"
