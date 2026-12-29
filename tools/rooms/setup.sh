#!/bin/bash
# Prepares a fresh Linux machine to build rooms: Blender as a Python package, the model packer, a cache folder.
# Usage: tools/rooms/setup.sh      then: tools/rooms/run.sh ROOM preview 12 enter   or   tools/rooms/run.sh ROOM bake 24
set -e
cd "$(dirname "$0")/../.."; mkdir -p .cache/npm
command -v uv > /dev/null || pip install -q uv
[ -x .cache/venv/bin/python ] || uv venv -q --python 3.13 .cache/venv
uv pip install -q --python .cache/venv/bin/python bpy==5.2.6 pillow numpy
[ -d .cache/npm/node_modules/meshoptimizer ] || (cd .cache/npm && npm init -y > /dev/null && npm i --silent @gltf-transform/core @gltf-transform/extensions @gltf-transform/functions meshoptimizer)
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tools/rooms .cache/venv/bin/python -c "import bpy, numpy as np, denoise; denoise.clean(np.ones((64, 64, 3), 'f')); print('Blender', bpy.app.version_string, 'ready')"
