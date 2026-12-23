# Laut Emas: intro & ending Montaj Pencapaian MCORP 2026

Satu dunia three.js, satu kamera tanpa potongan. Cahaya emas mendahului kamera; setiap kali ia menyentuh air, satu projek meletup keluar dari laut tepat pada rentak muzik.

- **Intro (22.3 s):** kapal layar → bangunan MCORP → gerbang FAIX → Maya, Melaka Inland Port, GTP → kapal dengan layar bergambar (kereta api, TVET, MHH, GTP) → 2026 berisi footage → masuk melalui "0".
- **Ending (16.6 s):** imbas semula pantas → bangunan MCORP → logo MCORP timbul dari laut.

| Fail | Isi |
|---|---|
| `laut.js` | enjin: laut, langit, percikan, cahaya, kabur gerakan, gred warna |
| `filem.js` | susunan babak, kamera, rentak |
| `bahan.py`, `sedia.py`, `hero.py` | sediakan potongan & peta kedalaman daripada footage montaj |
| `render.mjs`, `uji.sh`, `klip.sh` | render bingkai, helaian ujian, klip pendek |

`node render.mjs WORK intro|ending OUT i/n 6` lalu gabung dengan ffmpeg pada 60 fps. Footage mentah tidak disimpan di sini.

Kredit: model kapal dan langit HDR dari Poly Haven (CC0). Footage dan gambar projek dari montaj asal MCORP.
