cd /c/projects/tests/tools-blender; . scripts/env.sh
for k in $1;do bl --python scripts/b3.py -- $k | grep -E "^DRESS|Error:|line [0-9]";done
for k in $2;do bl --python scripts/export12.py -- $k > work/x_$k.log; grep -E "^SIZE|^OUT skin|Error:|line [0-9]" work/x_$k.log;done
python scripts/ship12.py
