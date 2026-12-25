#!/bin/bash
# tools/release/build.sh TARGET STAGE: Test Drive Off-Road 3's hook for the AntTools packager (AntTools release/hooks/antistatic.sh)
set -euo pipefail
TK=third_party/antistatic
PROGRAM=tdor3
RT_OBJS=("build/obj/as_*.o" "build/obj/rt_*.o")
HEADERS=($TK/runtime/cpu/*.h $TK/runtime/win32/runtime.h runtime/port.h)
BUILDS=(builds/tdor3.py)
INCLUDES=(runtime $TK/runtime/win32 $TK/runtime/cpu $TK/runtime/rewrite)
GEN_FLAGS="-frounding-math -O2 -w -DCPU_FAST_MEM"
MAKE_ARGS=('LDFLAGS=-rdynamic $(SDL3)/lib/libSDL3.a $(FFMPEG_LIBS) -pthread -lm -ldl -lz')     # (the packager's FFmpeg, not the system's)
LINK_LIBS=(-lz)
. "$ANT_REL_HOOKS/antistatic.sh"
