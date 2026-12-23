# Montaj Pencapaian Utama MCORP 2026 — v2 (Draf 5)

Projek Remotion 4.0.550 (React/TypeScript): 1920×1080, 30 fps, 3861 frame (128.7 s).
Render terkini ada di `out/Draf5_Montaj_MCORP_2026.mp4`.

## Preview & render

```bash
npm install
npx remotion studio            # preview dalam browser
npx remotion render Montaj out/Draf_baru.mp4 --codec=h264 --crf=20 --concurrency=$(nproc)
```

Komposisi utama ialah `Montaj`. Folder "Babak" dalam Studio ada komposisi setiap babak (Hook, NilaiAset, projek).

## Struktur

- `src/Montaj.tsx`: data babak (PROJECTS, TVET), garis masa TransitionSeries, dan trek audio `public/audio/mix.wav`
- `src/scenes/Special.tsx`: Hook, TitleCard, AssetScene, TvetDivider, TvetStat, Closing, EndCard
- `src/scenes/ProjectScene.tsx`: susun atur babak projek
- `src/components.tsx`: ShotStack (crossfade + Ken Burns), Grade, Bug (logo penjuru), Calendar, FactChip, Timeline, StatCard, Swipe
- `src/theme.ts`: palet dan font
- `public/clips`: klip H.264 1080p tanpa audio. Klip MIP dan Maya dicrop untuk buang watermark dan sarikata.
- `public/img`: foto dan logo (`logo.png` warna asal)

## Font

Montserrat variable (400–900) dimuatkan secara tempatan dari `public/fonts/Montserrat-latin.woff2` guna `@remotion/fonts`.
Kita tak guna Google Fonts kerana ia gagal dalam Chromium headless di sebalik proksi.

## Masa babak (frame @30fps; peralihan swipe 24f sebagai overlay, fade 14f)

| Babak | Mula (s) | Tempoh (f) |
|---|---|---|
| Hook | 0.0 | 180 |
| Tajuk | 6.0 | 120 |
| Nilai Aset | 10.0 | 270 |
| 01 FAIX | 19.0 | 435 |
| 02 MIP | 33.5 | 375 |
| 03 MHH 2.0 | 46.0 | 330 |
| 04 GTP | 57.0 | 300 |
| 05 Maya Resort | 67.0 | 270 |
| 06 Geopark | 76.0 | 300 |
| Pembuka TVET | 86.0 | 135 |
| TVET 1–4 | 90.5 / 96.0 / 101.6 / 107.1 | 180 setiap satu (fade 14f) |
| TVET 5 | 112.6 | 200 |
| Penutup | 118.8 | 160 |
| Kad akhir | 123.7 | 150 (fade ke hitam pada frame 3841–3861) |

Tempoh FAIX, MIP, Maya, TVET 5 dan Penutup dilaraskan ikut VO sebenar. Jumlah frame tak berubah, jadi drop lagu kekal pada 86.0 s.

## Audio (`public/audio/mix.wav`)

Campuran siap: lagu yang diedit dan VO, dinormalkan ke −14 LUFS dengan true peak −1.5 dB. Bahan sumber dan skrip ada dalam `audio-src/`.
Semua skrip menerima satu argumen `<S>`, iaitu folder kerja; guna `audio-src/` sebagai S.

1. **Edit lagu** ("SATU VISI SATU DESTINASI", 258 s, ~129 BPM): `tools/mix3.py`
   - Grid beat ada dalam `song_beats.npy` (dari librosa, `tools/analyze.py`).
   - Susunan potongan: `[0, beat15=7.15s]`, kemudian `[beat287=134.40s, beat527=243.65s]`, kemudian `[beat531, hujung]`. Setiap sambungan guna crossfade equal-power 120 ms.
   - Hasilnya, drop lagu (213.3 s dalam lagu) jatuh tepat pada pembuka TVET (86.0 s), dan penamat asal lagu jatuh pada hujung video.
   - mix3.py membaca `song/song48.wav`. Jana fail itu dulu: `ffmpeg -i song/song.mp3 -ar 48000 -ac 2 song/song48.wav`.
2. **VO** (rakaman asal: `uservo/vo.mp4`):
   - Tukar kepada wav: `ffmpeg -i uservo/vo.mp4 -ac 1 -ar 48000 uservo_raw.wav`
   - Buang bising: `tools/denoise.py` (noisereduce, guna sampel senyap 0.7–4.8 s) menghasilkan `uservo_dn.wav`
   - Susun frasa: `tools/assemble.py` guna `uvo_chunks/bounds.json` (sempadan frasa) dan menghasilkan `vo/uvo_track_raw.wav`.
     - Take terbaik dipilih: MIP guna chunk 13 (take penuh). Chunk 9–12 ialah take yang salah atau terputus.
     - Jeda asal antara frasa dikekalkan, dan paras suara diseragamkan bagi setiap babak.
     - Bunyi bilik (room tone) ditambah di latar.
   - Rantaian suara: `tools/vo_chain.sh` (EQ, de-esser, compressor, limiter) menghasilkan `vo/uvo_track_proc.wav`. Fail ini disertakan.
3. **Campuran**: `python3 tools/mix3.py audio-src`, kemudian `ffmpeg -i vo/mix_user_raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:a pcm_s16le mix.wav`
   - Muzik dikekalkan pada satu paras rendah yang tetap sepanjang VO, ikut permintaan pengguna (tiada ducking naik-turun). Frekuensi 1.2–4.5 kHz muzik dikurangkan 5 dB supaya suara lebih jelas.
   - Selepas VO terakhir (sekitar 122 s), muzik naik perlahan untuk kad akhir, kemudian fade cos² dari 126.7 s hingga 128.7 s.
   - VO purata ~12 dB lebih kuat daripada muzik.

Fail lain dalam `tools/` ialah skrip kerja daripada drafts terdahulu, iaitu TTS Gemini dan semakan transkripsi melalui Gemini API (`gem_*.py`, `gen_*`). Skrip-skrip itu tak diperlukan untuk mix akhir.

## Soalan terbuka

- **Muzik di kad akhir:** sekarang muzik naik sedikit selepas VO penutup (~122 s), sebelum fade di hujung. Pengguna belum memilih sama ada mahu kekalkan begini, atau kekalkan muzik rendah hingga habis. Untuk pilihan kedua, dalam `mix3.py` set `env` = 1 hingga hujung dan buang ramp selepas `last`.
- **Data:**
  - Video promo MIP menyebut ~18,000 TEU, manakala draf docx menyebut 12,600 TEU. Kita guna angka docx.
  - Tarikh pecah tanah MIP (6 Julai 2026) tiada dalam docx, jadi tak dimasukkan.
