export BLENDER_USER_RESOURCES="C:/projects/tests/tools-blender/home"
bl(){ "/c/Program Files/Blender Foundation/Blender 5.3/blender.exe" --background --python-exit-code 1 "$@" 2>&1; }
