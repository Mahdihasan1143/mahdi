#!/usr/bin/env bash
# Mix VO + music (music ducks under the voice) and mux with the silent render.
# Usage: ./mix.sh <work_dir>   (work_dir holds music.wav, vo/l*.mp3, video_silent.mp4)
set -euo pipefail
W="$1"
V="$W/vo"

# VO cue sheet: file  start-seconds
#   l1 "অন্ধকারকে আর ভয় নয়।"                       street lights on
#   l6 "কারণ সূর্য প্রতিদিন ওঠে ..."                 grandma / saree shop
#   l3 "কাজ থামবে না।"                               saree shop
#   l2 "পড়া থামবে না।"                               child
#   l7 "সোলার হোম সিস্টেম থেকে মেগাওয়াট প্ল্যান্ট ..." bulb + line-up
#   l8 "ইফাদা সোলার, রোদের শক্তি, ঘরে ঘরে।"          logo
ffmpeg -y -v error \
  -i "$W/music.wav" \
  -i "$V/l1.mp3" -i "$V/l6.mp3" -i "$V/l3.mp3" -i "$V/l2.mp3" -i "$V/l7.mp3" -i "$V/l8.mp3" \
  -filter_complex "
    [1]adelay=31600|31600[a1];
    [2]adelay=37600|37600[a2];
    [3]adelay=43400|43400[a3];
    [4]adelay=46500|46500[a4];
    [5]adelay=49800|49800[a5];
    [6]adelay=56200|56200[a6];
    [a1][a2][a3][a4][a5][a6]amix=inputs=6:normalize=0,aformat=channel_layouts=stereo,volume=1.6,apad=whole_dur=60[vo];
    [vo]asplit[vo1][vo2];
    [0][vo1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[ducked];
    [ducked][vo2]amix=inputs=2:normalize=0,atrim=0:60,loudnorm=I=-14:TP=-1.5:LRA=11[out]" \
  -map "[out]" -ar 48000 -c:a pcm_s16le "$W/mix.wav"

ffmpeg -y -v error -i "$W/video_silent.mp4" -i "$W/mix.wav" \
  -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$W/IFADA_TVC_60s.mp4"
echo "wrote $W/IFADA_TVC_60s.mp4"
