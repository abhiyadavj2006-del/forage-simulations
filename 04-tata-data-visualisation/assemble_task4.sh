#!/bin/bash
set -e
cd ~/workspace/forage-tata-viz
A=task4-audio; S=task4-slides; G=task4-segments
declare -a pairs=(
  "slide0-title.png sec00-title.mp3"
  "slide1-intro.png sec01-intro.mp3"
  "slide2-q1.png sec02-q1.mp3"
  "slide3-q2.png sec03-q2.mp3"
  "slide4-q3.png sec04-q3.mp3"
  "slide5-q4.png sec05-q4.mp3"
  "slide6-conclusion.png sec06-conclusion.mp3"
)
rm -f "$G"/seg*.mp4 "$G"/concat.txt
i=0
for p in "${pairs[@]}"; do
  set -- $p
  img="$S/$1"; aud="$A/$2"
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$aud")
  segdur=$(python3 -c "print(f'{$dur + 0.5:.3f}')")
  ffmpeg -y -v error -loop 1 -framerate 30 -i "$img" -i "$aud" \
    -filter_complex "[1:a]apad=pad_dur=0.5,aresample=44100[a]" \
    -map 0:v -map "[a]" -t "$segdur" \
    -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -r 30 \
    -c:a aac -b:a 128k "$G/seg$i.mp4"
  echo "file 'seg$i.mp4'" >> "$G/concat.txt"
  echo "seg$i: $1 + $2 dur=$dur segdur=$segdur"
  i=$((i+1))
done
ffmpeg -y -v error -f concat -safe 0 -i "$G/concat.txt" -c copy task4-presentation.mp4
echo "ASSEMBLED"
ffprobe -v error -show_entries format=duration,size,bit_rate -of default=noprint_wrappers=1 task4-presentation.mp4
