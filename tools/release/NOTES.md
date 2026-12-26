# Test Drive Off-Road 3: Recompiled 0.1.0-alpha

The first release: Test Drive Off-Road 3 (1999) as a native Linux game, with Vulkan graphics, controller
support and widescreen. You need your own copy of the PC CD version; nothing of the game is in this download.

## Setting it up
Make the AppImage executable and run it. The first time, it asks for your copy of the game. Choose one folder
that holds both the installed game (the folder the game's own installer made, with TDOR3.exe in it) and a copy
of the CD's files (the game reads its movies and tracks from the CD): that is the way that has been tried. The
CD on its own may be enough, but nobody has tried that yet. Setup checks every file and builds the game on
your computer (a few minutes, once).

It needs a 64-bit PC, a graphics driver with Vulkan 1.3, Linux from 2020 or later, and about 1.2 GB of free
space to set up (setup asks for 1 GB beyond its 165 MB copy of the game's files; it needs less than that, and
clears its working files when it's done). There is no Windows download yet.

The CD's music is audio tracks, which a computer can't read as files, so setup can't copy it. To hear it, rip the
tracks to OGG files (`Track02.ogg` ... `Track11.ogg`) and, after setup, put them in a folder named `MUSIC` in
`~/.local/share/tdor3-native/game/`. Without them the game plays silently between its sound effects.

## What works
- Arcade races and World Tour (buying and selling cars, cups, saving and loading), pausing, the menus.
- Any resolution, window or full screen (Alt+Enter), widescreen without stretching, the race HUD at the
  screen's edges, anti-aliasing and anisotropic filtering, smooth motion at any refresh rate.
- Keyboard and controllers: triggers for the pedals, the stick to steer, hot-plugging, rumble on knocks,
  Xbox button names in the prompts.
- The movies, and skipping them with any key or button; the intro can be turned off.
- Options > More Options holds the port's settings; Options > Cheat Menu has all ten of the game's cheats.

## Known gaps
- No network play (it is turned off) and no Windows download.

## Not tried by anyone yet
- Earlier builds were played; this one has been checked by automated runs only (scripted races, every
  frame compared with the original code). Expect bugs, and please report them.
- Two-player split screen; a whole World Tour from start to finish; whether high scores are kept between runs.
- Controllers other than an Xbox one, and any graphics card but AMD's (NVIDIA and Intel should work, but
  haven't been tried).

Settings, saves and a log of the last run are in ~/.local/share/tdor3-native.
