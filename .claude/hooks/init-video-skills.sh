#!/bin/bash
# Download the video-skill submodules if they are missing (fresh clone / new session).
cd "${CLAUDE_PROJECT_DIR:-$(dirname "$0")/../..}" || exit 0
if git submodule status 2>/dev/null | grep -q '^-'; then
  GIT_LFS_SKIP_SMUDGE=1 git submodule update --init --depth 1 --jobs 4 >/dev/null 2>&1 \
    || echo "video-skills: submodule download failed" >&2
fi
exit 0
