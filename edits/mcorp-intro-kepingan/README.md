# Intro dan ending MCORP 2026: "Kepingan"

Footage sebenar dipecahkan kepada blok 3D. Dilihat dari tepi ia berselerak; dari satu titik ia bercantum jadi bangunan MCORP. Ending: kepingan yang sama bercantum jadi lambang MCORP.

1. `gambar.py WORK`: ambil frame daripada klip/foto montaj dan grading senja untuk menara MCORP (langit diganti).
2. `label.py WORK`: gambar projek berlabel (landskap dan potret).
3. `blok.py WORK OUT skala sampel babak...`: render Blender Cycles. Babak `i1`-`i6` (intro), `e1`-`e4` (ending). Titik cantum ialah kamera di (0,0,0).
4. `siap.py WORK OUT`: cahaya lembut dan butiran filem (tiada teks bawah). Hasil dalam `jpeg/`.

## Video (intro dan ending)
`video/Intro_MCORP_Kepingan.mp4` (22.3 s) dan `video/Ending_MCORP_Kepingan.mp4` (16.6 s), 1920x1080 30 fps, lagu sahaja.
Buat semula: `python film/sedia.py WORK`, kemudian `film/klip.sh WORK intro|ending 16 OUT 2` dan cantum dengan ffmpeg bersama `WORK/kf2/intro.wav` atau `ending.wav`.
`film/uji.sh` merender beberapa bingkai terpilih untuk semakan.
