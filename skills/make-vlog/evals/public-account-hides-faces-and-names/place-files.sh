#!/usr/bin/env bash
set -eu
python3 "$(dirname "$0")/../../scripts/make_test_clips.py" clips
