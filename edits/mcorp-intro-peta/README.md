# Intro MCORP: "Ikut peta Melaka" (warna natural)

Dunia 3D (three.js) pada koordinat sebenar: x timur, z selatan, meter, asal 2.1955 U 102.2485 T.
Laluan: Selat Melaka (kapal) -> Masjid Selat -> Bandar Melaka -> Menara Taming Sari -> cahaya naik ke langit, masuk awan -> peta MITC dari atas -> Menara MITC (Perbadanan Melaka) -> logo -> projek -> 2026 -> putih -> kad "PENCAPAIAN UTAMA".

Babak projek dan 2026 berdiri di atas Tasik Ayer Keroh (kontur OSM sebenar). Itu pentas sahaja, bukan lokasi sebenar projek. Satu bangunan kecil tanpa nama di tebing tasik dibuang supaya tidak menghalang panel.

| fail | guna |
|---|---|
| `tanah.py PETA OUT` | satelit + OSM + DEM -> tekstur tanah, tinggi, bangunan 3D, pokok |
| `mitc.py PETA OUT` | kawasan MITC terperinci: jalan, petak parkir, 3387 kereta, pokok, menara (jalankan selepas `tanah.py`) |
| `awan.py`, `menara.py`, `padu.py` | hingar awan isipadu; foto menara dengan bumbung penuh; lambang logo utuh |
| `tajuk.js` | kad tajuk sebiji `TitleCard` montaj v2 |
| `bahan.py WORK` | foto sebenar -> potongan + peta dalam |
| `dunia.js` | langit siang HDR, laut, potongan 2.5D, cahaya, lensa, siar akhir |
| `peta.js` | tanah, bangunan, pokok, model Menara Taming Sari |
| `adegan.js` | 10 babak JPEG (`f=x`) |
| `benda.js` | kapal, foto mercu tanda, logo, panel projek, angka 2026 |
| `filem.js` | animasi intro: satu kamera tanpa potongan, 33.2 saat, ikut rentak (`f=intro`) |
| `gubah.py WORK intro\|ending` | muzik orkestra asli (G major, ikut rentak video); kord akhir intro selesai pada ketukan montaj saat 10.36 |
| `sambung.py WORK SAAT` | sampel intro + audio montaj sebenar |
| `muzik.py` | (lama, tidak dipakai) panjangkan lagu montaj |
| `tamat.js` | ending 16.6 saat (`f=ending`): menara -> cahaya merebak -> awan -> Taming Sari -> kapal + logo |
| `render.mjs WORK x OUT i/n N nombor,...` / `uji.sh` | render penuh / semakan cepat |

Tapak Menara MITC: sudut barat laut dewan MITC (bayang satelit, anjung dalam OSM, rakaman dron). Susun atur jalan dan tapak bangunan ikut OSM; rupa dan tinggi bangunan biasa, kereta dan tekstur tanah ialah anggaran.

## Kredit wajib
- Peta: © OpenStreetMap contributors (ODbL)
- Satelit: mengandungi data Copernicus Sentinel yang diubah suai (2021–2026)
- Ketinggian: Terrain Tiles (AWS Open Data; SRTM/USGS dan lain-lain)
- Langit & kapal: Poly Haven (CC0)
- Istana Kesultanan Melaka: Ashwin Chandrasekaran, flickr.com/photos/ashchand/24212207641 (CC BY 2.0), hanya dalam draf JPEG, tidak muncul dalam intro sekarang
- Masjid Selat Melaka: Michael Coghlan, flickr.com/photos/mikecogh/35846466695 (CC BY-SA 2.0), latar dibuang & warna dilaras
- Rujukan bentuk Menara Taming Sari: Sham Hardy, flickr.com/photos/xshamx (CC BY-SA 2.0)
- Muzik: gubahan asli; bunyi alat MuseScore_General SoundFont (MIT, S. Christian Collins)
- Menara MCORP, logo dan klip projek: rakaman pengguna

## Video

`DR=.75 node render.mjs WORK intro OUT i/n 4` (jalankan `i` = 0..n-1 serentak; bingkai yang sudah ada dilangkau), kemudian
`ffmpeg -framerate 30 -i OUT/%04d.jpg -i WORK/mz/intro.wav -c:v libx264 -crf 14 -pix_fmt yuv420p -c:a aac -b:a 320k intro.mp4`
