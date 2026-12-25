#!/bin/bash
# tests/scenes.sh BINARY OUTDIR: the scenes a toolkit move is checked on, each a memory hash every frame
# plus screenshots: boot (legal screen, intro, main menu), race (an arcade race on a scripted pad),
# race_plain (the same with the port's hooks off, TDOR3_PLAIN=1) and menus (Options > More Options, the
# Cheat Menu). Compare the pictures with an earlier release's; memory hashes only within one toolkit.
# GAME=<the game's folder> (default ~/.local/share/tdor3-native/game, as in the README).
B=$1; O=$2; G=${GAME:-$HOME/.local/share/tdor3-native/game}; mkdir -p "$O"
export SDL_VIDEODRIVER=${SDL_VIDEODRIVER:-offscreen}
run() { name=$1; shift; rm -rf "$O/u_$name"; mkdir -p "$O/u_$name"; [ -n "$OPTS" ] && printf "$OPTS" > "$O/u_$name/options.txt"
  timeout 1500 "$B" --game "$G" --user "$O/u_$name" --test --hash "$O/$name.hash" --logfile /dev/stdout "$@" 2> >(head -c 10M > "$O/$name.err") | head -c 50M > "$O/$name.log"
  echo "$name exit ${PIPESTATUS[0]}"; }   # (logs capped at 50 MB: a game in a loop)
# boot: legal screen and intro played, movies on (the timer trap), into the main menu
OPTS="" run boot --frames 4400 --shot 600 "$O/boot_legal.png" --shot 2000 "$O/boot_intro.png" --shot 4390 "$O/boot_menu.png"
# race: intro off, arcade race driven by a scripted pad
P="2100:RT=32767*1400,2300:LX=-20000*80,2500:LX=25000*120,2800:LX=-32767*60,3000:LT=30000*40"
K="400:RETURN,1050:RETURN,1400:RETURN,1750:RETURN"
OPTS="intro_videos = off\n" TDOR3_KEYS="$K" TDOR3_PAD="$P" run race --frames 3600 --shot 1450 "$O/race_car.png" --shot 3590 "$O/race_end.png"
OPTS="intro_videos = off\n" TDOR3_PLAIN=1 TDOR3_KEYS="$K" TDOR3_PAD="$P" run race_plain --frames 3600
# menus: Options > More Options (two rows changed), then the Cheat Menu (a row toggled)
K2="400:DOWN,420:DOWN,440:RETURN,620:UP,700:RETURN,900:UP,915:UP,930:UP,945:RIGHT,960:UP,975:RIGHT,1100:ESCAPE,1250:DOWN,1265:DOWN,1280:DOWN,1295:DOWN,1330:RETURN,1500:DOWN,1515:DOWN,1530:RIGHT"
OPTS="intro_videos = off\n" TDOR3_KEYS="$K2" run menus --frames 1650 --shot 1090 "$O/menus_more.png" --shot 1640 "$O/menus_cheats.png"
