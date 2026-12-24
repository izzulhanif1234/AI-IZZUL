# Intro MCORP (kaca + grafik kinetik), sebelum Draf 6
Kehendak pengguna: gempak tetapi TIADA letupan; human touch; mesti berakhir dengan dron depan bangunan MCORP, lalu Draf 6 (tidak diubah).
Lagu: rentak 444-450, 430-444, 444-468 "SATU VISI SATU DESTINASI"; drop (213.3 s) jatuh pada bangunan (bingkai 490). Masa babak: `src/masa.json`.
1. `node tools/lakaran.mjs`: garisan lakaran.
2. `npx remotion render src/index.ts Latar <BAHAN>/latar --sequence --image-format=jpeg`: grafik rata.
3. `BAHAN=<folder> python3 blender/babak.py BABAK OUT 0-81 100 12`: kaca (bpy). BAHAN perlu tex/, clips/, latar/, logo.json, mont.ttf.
4. Gabung jujukan jadi `public/kaca.mp4`; `python3 tools/bunyi.py LAGU.wav song_beats.npy public/bunyi.wav`; render komposisi `Intro`.
`public/drone.mp4`: 1080p60 klip dron 0246/0247 diterbalikkan (kamera menuju logo), bingkai 100-469.
