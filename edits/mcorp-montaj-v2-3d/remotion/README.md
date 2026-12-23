# Intro & ending MCORP: Blender + three.js + Remotion

Kerja sedang berjalan (JPEG dahulu, video kemudian). Tiada kesan bunyi.

- `../kipas/kipas.py` (Blender): pembuka monolit, kipas, peta timbul Melaka, kotak projek 3D, logo akhir
- `../kipas/bandar.py` (Blender): bandar Melaka masa kini, A Famosa + Istana, titik LiDAR
- `../kipas/titik.py`: footage drone -> titik LiDAR; `negeri.py`, `peta.py`: peta; `porch.py`, `prep*.py`: tekstur
- `src/Lidar.tsx` (three.js), `src/Cahaya.tsx` (cahaya emas), `src/Film.tsx` (susunan cerita)

Render dan data (`*.pts`, `*.png`) dijana oleh skrip di atas ke satu folder, kemudian:
`npx remotion still src/index.ts Intro out.jpg --frame=520 --public-dir=FOLDER`

Kredit data: © OpenStreetMap contributors (ODbL), Natural Earth.
Susun atur bandar ikut peta; kedudukan beberapa menara moden dan Masjid Selat dianggarkan untuk komposisi gambar.
