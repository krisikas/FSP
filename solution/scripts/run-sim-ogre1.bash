#!/usr/bin/env bash
set -e

scripts_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
source "$scripts_dir/source-clover2.sh"

# Resolve the Ogre 1 variants first, then use the original assets for everything else.
export GZ_SIM_RESOURCE_PATH="$scripts_dir/../ogre1/models:$scripts_dir/../clover2_gz_sim/models${GZ_SIM_RESOURCE_PATH:+:$GZ_SIM_RESOURCE_PATH}"
export CLOVER2_GZ_SIM_RENDER_ENGINE=ogre
unset LIBGL_ALWAYS_SOFTWARE

# Use a temporary shadow-free SDF at the installed path that the ROS launch expects.
world_path="$(ros2 pkg prefix --share clover2_gz_sim)/worlds/clover2_aruco.sdf"
world_path="$(readlink -f -- "$world_path")"
temporary_world="$(mktemp --suffix=.sdf)"
trap 'rm -f -- "$temporary_world"' EXIT

sed -e 's|<shadows>true</shadows>|<shadows>false</shadows>|g' \
    -e 's|<cast_shadows>true</cast_shadows>|<cast_shadows>false</cast_shadows>|g' \
    "$world_path" > "$temporary_world"

bwrap --dev-bind / / --ro-bind "$temporary_world" "$world_path" -- \
    ros2 launch clover2_sim gz_simple.launch.py enable_front_camera:=true "$@"
