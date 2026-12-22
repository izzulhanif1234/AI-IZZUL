# MCORP: Ucapan Tahun Baru 2027 (16:9, 62 s)

Speaker: YBhg. Datuk Saiful Hazwa bin Kipli, Ketua Pegawai Eksekutif MCORP (wording given by the user).
Uses the corporate MCORP / Perbadanan Melaka logo only. Not related to MCORP Estimate.

Source: Drive folder "UCAPAN TAHUN BARU DATUK KPE", one DJI 4K take (53.5 s). Film time = source time + 4.25.

| Film time | Section | On screen |
|---|---|---|
| 0-5.6 | Intro | 2026 rolls to 2027 over a Melaka skyline, fireworks, "Selamat Tahun Baru" |
| 5.6-10 | Salam | name card 7.0-13.4 |
| 10-19 | Ucapan | "2027" + "Selamat / Tahun Baru" behind him (matte) |
| 19-31 | Penghargaan | Warga kerja MCORP, Kumpulan syarikat, Rakan strategik |
| 31-43.5 | Hala tuju | rising bars: pelaburan, peluang pekerjaan, pembangunan ekonomi -> Manfaat untuk rakyat Melaka |
| 43.5-51 | Doa | greeting-card layout: Kesihatan, Rezeki, Kebahagiaan |
| 51-55.9 | Penutup | "Selamat Tahun Baru 2027", confetti |
| 55.9-62 | Ending | MCORP logo assembles: stripes, arrow, wordmark |

## Rebuild
- `hf/assets/video/` is git-ignored. `speech.mp4`: source from 1.35 s, 51.2 s, 2880x1620, 30 fps, H.264
  (`eq=contrast=1.05:saturation=1.05:gamma=0.98`). `matte.webm`: RobustVideoMatting (mobilenetv3 onnx,
  downsample 0.3) of speech.mp4 4.0-13.7 s, VP9 with alpha.
- Audio: `python3 build_audio.py SOURCE.mp4 WORKDIR` writes `hf/assets/audio/mix.wav` (speech cleanup, original score
  through FluidSynth + FluidR3_GM, SFX from `../mcorp-ulasan/hf/assets/sfx`, ducking, -14 LUFS).
- Render: `npm run render` in `hf/`.
- Logo: cropped from "TVET MCORP.png" on Drive (5376 px), split by colour into stripes/arrow/word layers.

## v2 (final look)
- Drone footage of the MCORP HQ (D51, D52, D56), graded with `look.cube`; owner's OK needed before broadcast.
- `plate.py START END K` (run from a scratch dir with `rvm.onnx`, `v2/look.cube`, `proj/assets/video/speech.mp4`) makes the graded, background-softened plate and alpha; joined into `plate.mp4`, `matte2.webm` (2027 shot) and `matte3.webm` (wishes shot). These videos are git-ignored.
- Audio is speech + original score only; no sound effects.
- Render: `hyperframes render -w 4 -f 30 --crf 17 --max-bitrate 14M`
- `icons3d/`: glass icons (Phosphor Icons, MIT) for the appreciation list. `node icons3d/render.js OUT THREE_DIR 612:258` writes film frames 612-869, encoded to `hf/assets/video/icons.webm` (900x640 box, alpha).
- All shots of the Datuk are locked off (client request: no zoom). Bars grow with transforms only, so they do not jitter.

## v5
- `platew.mp4` = `plate.mp4` at 1080p with the room mirrored and softened 330 px past each side and 60 px below, so side shades can stay light.
- Diamond-glass cuts: render `hf/` twice (`const CUT = +1` -> A.mp4, `-1` -> B.mp4, `--crf 10`), then `python3 glass.py film A.mp4 B.mp4 OUT.mp4`. Windows are set in `WIN` (glass.py) and `K1..K4` (index.html) and must match.

## v6
- Roof drone shots replaced: `dC2.mp4` = D52 from 10.5 s (2.8 s, slowed 1.4x), `dD2.mp4` = D52 from 0.1 s (4.5 s, slowed 1.3x), both through `look.cube` at 1080p.
- `segment.py` re-renders only a changed stretch of the film; splice into the A/B layers, then run `glass.py`.

## v7
- 2027 behind him runs 11.15-16.9 s. Logo ending is built from pieces cut out of the logo PNGs (stripes, letters) so each can move; it settles upright on the last frame.

## v8
- Blurred scenes inside the bars, all MCORP's own material, cross-fading (`b1/b2/b3.mp4`, 506 px wide, blur 2.4):
  - b1 investment: three photos of the German investors' meeting at Invest Melaka
  - b2 jobs: German Technology Park drone stills and its groundbreaking photo
  - b3 economy: Melaka Halal Hub drone (mcorp.gov.my video, 3.3-5.2 s, cropped clear of logo and captions), then the Melaka Inland Port signing photo
  - photos move with a slow zoom; the GTP drone shots are preview stills because Drive's download quota was used up. Swap in the real clips when it resets.
- Still awaiting approval; not rendered. `bars3d/` (3D miniatures) was an earlier try and is unused.
- Bars sink one after another at 42.4-43.6 s instead of cutting out.
