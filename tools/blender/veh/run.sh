#!/bin/bash
# run.sh KIND...: builds vehicles, each in its own Blender, three at a time
cd "$(dirname "$0")";export BLENDER_USER_RESOURCES="C:/projects/tests/tools-blender/home"
printf '%s\n' "$@" | xargs -P 3 -I{} sh -c '"/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --factory-startup --python-exit-code 1 --python build.py -- C:/projects/tests/jaipur/assets/vehicles {} 2>&1 | grep -E "^PART body|^BUILT|Error|line [0-9]+|LOST" | sed "s/^/{}: /"'
