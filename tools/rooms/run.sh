#!/bin/bash
# run.sh ROOM preview|bake [samples] [views...]   Stills land in .cache/rooms/out, the log in .cache/ROOM.log
cd "$(dirname "$0")/../.."; r=$1; shift; mkdir -p .cache/rooms
ROOM_CACHE=$PWD/.cache/rooms GLTF_MODULES=$PWD/.cache/npm ROOM_THREADS=${ROOM_THREADS:-$(nproc)} PYTHONDONTWRITEBYTECODE=1 .cache/venv/bin/python tools/rooms/$r.py "$@" > .cache/$r.log 2>&1; c=$?
grep -E "^\[|rror|Saved" .cache/$r.log | tail -20; exit $c
