#!/bin/bash
# Сборка серии 1 «Свидетель». Запускать из этой папки (src/).
set -e
cd svid/vo && for f in narr mama liza gleb; do ffmpeg -v error -y -i $f.mp3 -ac 1 -ar 44100 $f.wav; done && cd ../..
python3 svid_audio.py                      # музыка, эмбиент, звуки + голоса -> svid_mix.wav
python3 svid_ep1.py                         # кадры -> svid_video.mp4   (стоп-кадры: python3 svid_ep1.py 12.5 30 …)
ffmpeg -v error -y -i svid_video.mp4 -i svid_mix.wav -map 0:v -map 1:a -c:v copy \
  -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 44100 -c:a aac -b:a 192k -shortest svidetel_seriya1.mp4
# HTML: взять ../ep1/svidetel_seriya1.html и заменить base64 после 'base64,' на сжатое (crf 27) видео
