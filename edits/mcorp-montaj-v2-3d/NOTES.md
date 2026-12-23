# Montaj MCORP 2026: intro dan ending 3D (three.js)

Maklumat, footage dan VO montaj (`../mcorp-montaj-v2`) tak diubah. Folder ini hanya tambah intro di depan dan ganti kad akhir.

**Cerita:** satu cahaya emas. Intro (21.4 s): kapal → Sungai Melaka → bangunan MCORP → logo menyala pada drop (14.0 s) → enam projek → Hook asal. Ending (16.6 s): tujuh pencapaian kembali ke logo → fajar emas ke seluruh Melaka → kapal → logo + "Pencapaian Utama 2026".

## Bina semula
```bash
cd three && npm install
python sample.py city; python sample.py hq; python sample.py ship   # perlukan bpy, numpy; hasil di data/
# footage/: 30 fps, 960x540 JPEG daripada ../mcorp-montaj-v2/public/clips
#   faix_arch:0 mip_train:0.3 maya_aerial:0 geo_boat:0 karn_crowd:0
#   ffmpeg -ss MULA -i KLIP.mp4 -vf "fps=30,scale=960:540:force_original_aspect_ratio=increase,crop=960:540" -frames:v 110 -q:v 3 footage/KLIP/%03d.jpg
node film-render.js intro  WORK/fi 0/1
node film-render.js ending WORK/fe 0/1      # 0/2 + 1/2 untuk pecah kerja
python ../audio/make.py WORK && ../build.sh WORK
```
- `three/film.js`: semua babak, laluan kamera, teks (`story(...)`) dan masa.
- `three/scene.js`, `render.js`, `jpeg/`: still konsep.
- Model landmark dan bangunan MCORP ialah anggaran, bukan ukuran sebenar.
- `out/Draf6_..._MASTER.mp4` (169 MB) tak masuk git sebab had 100 MB GitHub; versi dalam git ialah salinan 60 MB.
