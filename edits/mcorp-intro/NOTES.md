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

## Arah semasa (Dis 2026)
Pengguna TOLAK enam babak model putih dalam `idea-baru/` ("buruk") dan mahu kembali kepada versi studio putih yang disukainya: `blender/sinema.py` (jalan, gerbang, himpun, tamat). `papan-cerita/` juga ditangguh. Jangan guna kedua-duanya tanpa arahan baru.

Bingkai Industri: ikut versi asal atas permintaan pengguna: Halal Hub `mhh_pecah2`, GTP `gtp_ribbon` (potong reben).

## Hujung intro (Dis 2026)
Dron -> segi tiga logo terbuka (bingkai 765) -> kad "Pencapaian Utama" Draf 6. `public/pencapaian.mp4` = Draf 6 bingkai 185-295. Intro kini 886 bingkai; sambung Draf 6 dari bingkai 296 (9.867 s). Lagu Draf 6 = lagu yang sama bermula pada 127.245 s, rentak dipadankan. Bunyi: `DRAF6=d6.wav python3 tools/bunyi.py LAGU.wav song_beats.npy public/bunyi.wav`.

## Arah terkini: buku pop-up (Dis 2026)
Intro: buku di atas meja -> dibuka, Melaka 3D timbul -> "MELEBIHI RM1 BILION" -> FPV menyelam -> awan -> menara putih bercantum -> logo -> projek + nombor (studio putih asal) -> dron -> Pencapaian Utama.
Ending: menara senja -> atas awan, Melaka -> undur, semuanya dalam buku atas meja -> buku ditutup (kulit = logo rasmi).
Pengguna tolak: pokok bulat/tanah hijau, angka 1,081.5. Gerakan mesti lembut, tiada gegaran.
Fail: `blender/peta.py` (alat), `blender/peta_adegan.py` (adegan), `tools/peta.sh KELUAR PCT SPP ADEGAN...`, `tools/peta_data.py` -> `data/melaka.json` (sempadan daerah DOSM; ketinggian AWS terrarium; lokasi menara OpenStreetMap). Tekstur oak: Poly Haven (CC0).

## Video buku pop-up (gerak.py)
Syot: A buku/hook/menyelam 0-262, B awan 0-66, C menara 0-150, D projek 0-354, E1 senja, E2 peta, E3 buku ditutup 0-210. `tools/gerak.sh KELUAR` render semua (boleh sambung), `tools/gabung.sh KELUAR` -> public/*.mp4, kemudian Remotion `Intro` (995 bingkai) dan `Penutup` (497). Awan = kad EXR daripada `blender/awan_kad.py 0..4`.
Intro sambung Draf 6 dari bingkai 296 (9.867 s). Semua angka pada bingkai diambil daripada Draf 6.
