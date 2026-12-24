# Intro dan penutup MCORP (studio putih 3D)
Kehendak pengguna: gempak tetapi tiada letupan dan TIDAK serabut; human touch; intro berakhir dengan dron depan bangunan MCORP lalu Draf 6 (tidak diubah).
Versi 1 (kaca + grafik kinetik, `blender/babak.py`) ditolak: "serabut". Versi semasa: `blender/sinema.py`.
- Intro (777 bingkai, 25.9 s), satu gerakan kamera: garisan merah/biru -> segi tiga -> celah segi tiga -> 4 kategori, 2 projek setiap satu -> logo -> pintu segi tiga -> dron (drop lagu, bingkai 682).
- Penutup (497 bingkai, 16.6 s): 7 bingkai berkumpul -> segi tiga -> pintu -> bangunan -> logo rasmi + "PENCAPAIAN UTAMA 2026" (tagline rasmi belum diberi).
- Angka pada projek diambil daripada Draf 6 sahaja. Tiada bahan CSR, jadi kategori ke-4 dinamakan "Komuniti & Bakat".
- Masa: `src/masa.json` (`potongan` = rentak lagu, `garis2` = babak, `sinema` = nombor bingkai Blender).
Langkah: 1) render komposisi `Latar` ke `<BAHAN>/latar`; 2) `BAHAN=<folder> python3 blender/sinema.py jalan|gerbang|himpun|tamat OUT a-b 100 12` (gerbang MESTI folder OUT sendiri: nombor bertindih dengan jalan); 3) `tools/gabung.sh`; 4) `tools/bunyi.py LAGU.wav song_beats.npy public/bunyi.wav` dan `public/bunyi_penutup.wav penutup`; 5) render `Intro` dan `Penutup`.
`public/drone.mp4`: 1080p60 klip dron 0246/0247 diterbalikkan (kamera menuju logo), bingkai 85-469.
Maket putih bangunan (permintaan pengguna: "3d model bangunan mcorp, putih kosong je"): `blender/maket.py`, dimodelkan daripada 9 foto dron 14/9/2026, diletakkan di belakang logo oleh `maket()` dalam `sinema.py`. Tanpa tulisan/papan tanda.

## Idea baru pengguna (Dis 2026)
Papan cerita lama (`papan-cerita/`: bumbung, siluet, pelan, peta cahaya) ditangguh atas arahan pengguna. Arah semasa ialah enam babak dalam `idea-baru/`: GTP (rakaman dron `0345`, bangunan kuning), Halal Hub (rakaman udara dari `MELAKA HALAL HUB.MOV` pada 81 s, tanpa model 3D), MIP (kereta api putih melintas), Maya Resort (model putih, kamera dipadankan dengan `v_maya_aerial2.jpg`), Pulau Besar (bot ikut klip `geo_boat`), TVET (gear). Bina: `tools/papan.sh BAHAN gtp|hub|kereta|maya|bot|tvet OUT 150 10`, kemudian `tools/helaian.py`. Frame `jalan` lama perlu dirender semula kerana stesen projek berubah.
