cd /c/projects/tests/tools-blender; . scripts/env.sh
for k in "$@";do bl --python scripts/b3.py -- $k | grep -E "^DRESS|Error:|line [0-9]"; bl --python scripts/b4.py -- $k | grep -E "^SHOTS|Error:|line [0-9]"; bl --python scripts/export12.py -- $k > work/x_$k.log; grep -E "^SIZE|^OUT skin|Error:|line [0-9]|^MORPH" work/x_$k.log;done
