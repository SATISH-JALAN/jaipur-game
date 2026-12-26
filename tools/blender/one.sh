# dress and photograph people, one Blender at a time
cd /c/projects/tests/tools-blender; . scripts/env.sh
for k in "$@";do bl --python scripts/b3.py -- $k | grep -E "^DRESS|^LOOP|Error:|line [0-9]"; bl --python scripts/b4.py -- $k | grep -E "^SHOTS|Error:|line [0-9]";done
