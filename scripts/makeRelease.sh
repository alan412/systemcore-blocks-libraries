#!/usr/bin/env bash

# Copyright (c) FIRST and other WPILib contributors.

# This is for MAINTAINERS only.
#
# Usage: scripts/makeRelease.sh <version> [message ...]
# Like scripts/makeRelease.sh 1.0.0

# Make sure no silent failures
set -euo pipefail

version="${1:-}"
if [[ ! "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+([-.a-zA-Z0-9]*)$ ]]; then
  echo "Usage: $0 <version> [message ...], where the version is like 1.0.0" >&2
  exit 1
fi
shift
tag="v${version}"

# Ensure we're on main
current_branch=$(git rev-parse --abbrev-ref HEAD)
if [[ "$current_branch" != "main" ]]; then
  echo "Error: must be on main branch (currently on '$current_branch')" >&2
  exit 1
fi

# Build tag message
message="Release ${tag}"
if [[ $# -gt 0 ]]; then
  message="${message} - $*"
fi

echo "Creating tag ${tag}: \"${message}\""
if ! git tag -a "${tag}" -m "${message}"; then
  echo "Error: failed to create tag ${tag} — not pushing." >&2
  exit 1
fi

echo "Pushing ${tag} to upstream"
git push upstream "${tag}"
