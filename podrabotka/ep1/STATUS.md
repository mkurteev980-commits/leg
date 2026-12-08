# Подработка · Часть 1 «Паспорт в сейфе»

- `podrabotka_seriya1.mp4` — 73 с, 1080×1920, 30 fps, −14,6 LUFS, **с озвучкой**.
- `podrabotka_seriya1.html` — тот же ролик, видео встроено в файл; кнопка «▶ Смотреть со звуком», `?t=12.5` — стоп-кадр.
- Рендер на Python + Cairo (не Canvas): `src/pilot.py` (19 планов, правила с мини-сценами), персонажи `src/pilot_chars2.py`,
  фоны `src/pilot_assets.py` + `src/pilot_bg2.py`, базовые помощники `src/scene2.py`, `src/scene3.py`, звук `src/audio_pilot.py`.
- Сборка: `cd src && python3 pilot.py && python3 audio_pilot.py && ffmpeg -i pilot_video.mp4 -i pilot_mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.5 -c:a aac -b:a 192k -shortest out.mp4`
  (нужен `pip install pycairo` и шрифт Inter).
- Озвучка: флоу ElevenLabs `t3IDKits6kkRyzcvHdbf` (1283 кр.), mp3 в `src/vo/`. Нури — рассказчик; Артур — Mishka Yaponcik `RLRdvNFwJJct2XZOgfzy`; ты — Egor Young `g1G73EpCIdK4HUyDiLYF`; Тимур — Motya Sugar `LPf2cDNk9zbJ4Ldj29gC`; охранник — Sergey Koshkin `Q4o6QChfqZBZNW3dSH6O`.
- `src/voice_tl.py` — нарезка голосов по страницам субтитров и растяжка планов под речь (выход 73 с из исходных 71 с); рты по громкости голоса.
- Сборка с голосом: `cd src && for f in narr artur timur hero guard final; do ffmpeg -i vo/$f.mp3 -ac 1 -ar 44100 vo/$f.wav; done && python3 audio_pilot_voice.py && VOICE=1 python3 pilot.py`, затем mux `pilot_video.mp4` + `pilot_mix.wav` с loudnorm.
