# Intro MCORP: "Ikut peta Melaka" (warna natural)

Dunia 3D (three.js) pada koordinat sebenar: x timur, z selatan, meter, asal 2.1955 U 102.2485 T.
Laluan: Selat Melaka (kapal) -> Masjid Selat -> Bandar Melaka -> Menara Taming Sari -> Istana Kesultanan -> Ayer Keroh -> Menara MCORP -> logo -> projek -> 2026.

Babak projek dan 2026 berdiri di atas Tasik Ayer Keroh (kontur OSM sebenar). Itu pentas sahaja, bukan lokasi sebenar projek. Satu bangunan kecil tanpa nama di tebing tasik dibuang supaya tidak menghalang panel.

| fail | guna |
|---|---|
| `tanah.py PETA OUT` | satelit + OSM + DEM -> tekstur tanah, tinggi, bangunan 3D, pokok |
| `bahan.py WORK` | foto sebenar -> potongan + peta dalam |
| `dunia.js` | langit siang HDR, laut, potongan 2.5D, cahaya, lensa, siar akhir |
| `peta.js` | tanah, bangunan, pokok, model Menara Taming Sari |
| `adegan.js` | 10 babak JPEG |
| `render.mjs WORK x OUT i/n N nombor,...` / `uji.sh` | render penuh / semakan cepat |

Status: JPEG untuk kelulusan. Video belum dirender. Plot tepat Menara MITC dalam kompleks MITC belum disahkan (OSM tak namakan tapaknya).

## Kredit wajib
- Peta: © OpenStreetMap contributors (ODbL)
- Satelit: mengandungi data Copernicus Sentinel yang diubah suai (2021–2026)
- Ketinggian: Terrain Tiles (AWS Open Data; SRTM/USGS dan lain-lain)
- Langit & kapal: Poly Haven (CC0)
- Istana Kesultanan Melaka: Ashwin Chandrasekaran, flickr.com/photos/ashchand/24212207641 (CC BY 2.0), langit dibuang & warna dilaras
- Masjid Selat Melaka: Michael Coghlan, flickr.com/photos/mikecogh/35846466695 (CC BY-SA 2.0), latar dibuang & warna dilaras
- Rujukan bentuk Menara Taming Sari: Sham Hardy, flickr.com/photos/xshamx (CC BY-SA 2.0)
- Menara MCORP, logo dan klip projek: rakaman pengguna
