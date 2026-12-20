#!/bin/bash

# Copyright (c) FIRST and other WPILib contributors.

# Builds .blocks_lib files.
#
# Usage: tools/build.sh [--force] [dir ...]
# Builds every library in the given directories. A library is a directory that has a metadata.json.
# With no directories, everything in libraries/ is built. The examples are only built when they are
# asked for, like tools/build.sh examples or tools/build.sh examples/pid_tools.
# A library whose .blocks_lib is newer than everything it is built from is skipped, unless --force
# is given.
#
# Each library directory has metadata.json, and optional toolboxes/, components/, python_data/,
# locales/, and samples/ directories, and an optional python_toolbox.json. The wheels are built from a
# python package in python/, and/or downloaded for the robot from the packages listed in
# requirements.txt. The output is build/<name>.blocks_lib.
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
# The version of the robotpy installer, which downloads the wheels that are built for the robot.
INSTALLER_REQUIREMENTS="$SCRIPT_DIR/installer_requirements.txt"
INSTALLER_VENV="$SCRIPT_DIR/venv"
# Every library is built into this one directory.
BUILD_DIR="$ROOT_DIR/build"

# Creates the venv with the robotpy installer, and updates it when the requirements have changed.
ensure_installer() {
    if ! cmp -s "$INSTALLER_REQUIREMENTS" "$INSTALLER_VENV/installed_requirements.txt"; then
        echo "Installing the robotpy installer..."
        python3 -m venv "$INSTALLER_VENV"
        "$INSTALLER_VENV/bin/python3" -m pip install --quiet -r "$INSTALLER_REQUIREMENTS"
        cp "$INSTALLER_REQUIREMENTS" "$INSTALLER_VENV/installed_requirements.txt"
    fi
}

# Prints the directory of each library in the given directory, which can be a library itself. Doesn't
# look inside of libraries.
find_libraries() {
    if [ -f "$1/metadata.json" ]; then
        echo "$1"
        return
    fi
    local DIR
    for DIR in "$1"/*/; do
        DIR="${DIR%/}"
        if [ -d "$DIR" ] && [ "$(basename "$DIR")" != venv ]; then
            find_libraries "$DIR"
        fi
    done
}

FORCE=false
if [ "$1" = "--force" ]; then
    FORCE=true
    shift
fi

if [ $# -eq 0 ]; then
    set -- "$ROOT_DIR/libraries"
fi

LIBRARY_DIRS=()
for DIR in "$@"; do
    # This is separate so that the script stops here if the directory doesn't exist.
    ABSOLUTE_DIR="$(cd "$DIR" && pwd)"
    FOUND="$(find_libraries "$ABSOLUTE_DIR")"
    if [ -z "$FOUND" ]; then
        echo "No libraries found in $DIR: there is no metadata.json." >&2
        exit 1
    fi
    while IFS= read -r LIBRARY_DIR; do
        LIBRARY_DIRS+=("$LIBRARY_DIR")
    done <<< "$FOUND"
done

# Libraries with the same name would overwrite each other in build/, and in Blocks.
python3 - "${LIBRARY_DIRS[@]}" <<'EOF'
import json, sys
dirs_by_name = {}
# A directory can be listed twice, if the directories given to this script overlap.
for library_dir in dict.fromkeys(sys.argv[1:]):
    with open(library_dir + '/metadata.json') as f:
        dirs_by_name.setdefault(json.load(f)['name'], []).append(library_dir)
duplicates = {name: dirs for name, dirs in dirs_by_name.items() if len(dirs) > 1}
for name, dirs in duplicates.items():
    print(f'More than one library is named "{name}" in metadata.json:', file=sys.stderr)
    for library_dir in dirs:
        print(f'  {library_dir}', file=sys.stderr)
sys.exit(1 if duplicates else 0)
EOF

for LIBRARY_DIR in "${LIBRARY_DIRS[@]}"; do
    NAME="$(python3 -c 'import json, sys; print(json.load(open(sys.argv[1]))["name"])' "$LIBRARY_DIR/metadata.json")"
    STAGING_DIR="$BUILD_DIR/.staging-$NAME"
    DOWNLOAD_DIR="$BUILD_DIR/.download-$NAME"
    OUTPUT="$BUILD_DIR/$NAME.blocks_lib"

    if ! $FORCE && [ -f "$OUTPUT" ] && [ -z "$(find "$LIBRARY_DIR" "${BASH_SOURCE[0]}" "$INSTALLER_REQUIREMENTS" \
            \( -name __pycache__ -o -name venv -o -name .DS_Store \) -prune -o -newer "$OUTPUT" -print | head -1)" ]; then
        echo "$NAME is up to date, skipping."
        continue
    fi

    echo "Building $NAME..."
    rm -rf "$STAGING_DIR" "$DOWNLOAD_DIR" "$OUTPUT"
    mkdir -p "$STAGING_DIR/wheels"

    if [ -d "$LIBRARY_DIR/python" ]; then
        python3 -m pip wheel --quiet --no-deps "$LIBRARY_DIR/python" -w "$STAGING_DIR/wheels"
        # pip leaves build artifacts next to the source.
        rm -rf "$LIBRARY_DIR/python/build" "$LIBRARY_DIR/python/"*.egg-info
    fi
    if [ -f "$LIBRARY_DIR/requirements.txt" ]; then
        ensure_installer
        "$INSTALLER_VENV/bin/robotpy" installer download --no-deps \
            -r "$LIBRARY_DIR/requirements.txt" --cache-root "$DOWNLOAD_DIR"
        cp "$DOWNLOAD_DIR/pip_cache/"*.whl "$STAGING_DIR/wheels/"
        rm -rf "$DOWNLOAD_DIR"
    fi

    cp "$LIBRARY_DIR/metadata.json" "$STAGING_DIR/"
    ENTRIES=(metadata.json wheels)
    for DIR in toolboxes components python_data locales; do
        if [ -d "$LIBRARY_DIR/$DIR" ]; then
            mkdir -p "$STAGING_DIR/$DIR"
            cp "$LIBRARY_DIR/$DIR/"*.json "$STAGING_DIR/$DIR/"
            ENTRIES+=("$DIR")
        fi
    done
    if [ -f "$LIBRARY_DIR/python_toolbox.json" ]; then
        cp "$LIBRARY_DIR/python_toolbox.json" "$STAGING_DIR/"
        ENTRIES+=(python_toolbox.json)
    fi
    if [ -d "$LIBRARY_DIR/samples" ]; then
        cp -R "$LIBRARY_DIR/samples" "$STAGING_DIR/"
        ENTRIES+=(samples)
    fi

    (cd "$STAGING_DIR" && python3 -m zipfile -c "$OUTPUT" "${ENTRIES[@]}")
    rm -rf "$STAGING_DIR"
    echo "  Created $OUTPUT"
done
