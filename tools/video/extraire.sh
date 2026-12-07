#!/usr/bin/env bash
# extraire.sh DIR (ex. run/tiktok) : images JPEG des plans pour le montage
for f in "$1"/*.mp4; do n=$(basename "$f" .mp4); mkdir -p "$(dirname "$0")"/montage/frames/$n; ffmpeg -loglevel error -y -i "$f" -q:v 2 "$(dirname "$0")"/montage/frames/$n/%05d.jpg; echo "$n $(ls "$(dirname "$0")"/montage/frames/$n | wc -l)"; done
