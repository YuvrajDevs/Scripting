#!/bin/sh
# Usage: ./add_song.sh <idol-audio-file>   (any audio file of BTS "IDOL")
# Takes the song from 0:37 to 0:50 (13 s) and puts it under the edit.
set -e
cd "$(dirname "$0")"
ffmpeg -y -ss 37 -t 13 -i "$1" -i idol_edit_no_audio.mp4 -map 1:v -map 0:a -c:v copy -c:a aac -b:a 192k -af "afade=t=out:st=12.4:d=0.6" -shortest idol_edit.mp4
echo "Done: idol_edit.mp4"
