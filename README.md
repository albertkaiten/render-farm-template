# Render Farm Template — GitHub Actions

Template render video vertikal 1080x1920 dengan cara memecah frame ke
beberapa job GitHub Actions yang jalan paralel, lalu menggabungkan
hasilnya jadi satu MP4. Pola ini terinspirasi dari repo publik
`Nbill27/3d-rendering` dan `Nbill27/blender-test` (dicek 28 Nov 2026),
ditulis ulang sebagai template bersih untuk proyek sendiri.

## Isi repo

- `blender/build_test.py` — membangun scene Blender dari kode
  (tanpa file `.blend` biner di git): kubus berputar, bola memantul,
  torus berputar, 90 frame, 30 fps, 1080x1920, EEVEE.
- `.github/workflows/render-blender-test-3s.yml` — tes 3 detik:
  5 job paralel x 18 frame, lalu job `assemble` menggabungkan
  90 PNG jadi `tes-3detik.mp4` dengan ffmpeg.
- `remotion/` + `.github/workflows/render-remotion-test-3s.yml` —
  jalur Remotion (manual saja, `workflow_dispatch`), belum ikut
  tes pertama. Pakai ini kalau scene-nya berbasis React/Three.js.
- `scripts/assemble.sh` — gabung PNG sequence jadi MP4 secara lokal,
  kalau artifact diunduh manual.

## Cara menjalankan tes 3 detik

1. Push ke branch `main` (workflow Blender jalan otomatis), atau
   buka tab **Actions → Render Blender Test 3s → Run workflow**.
2. Tunggu 5 job render + 1 job assemble selesai (biasanya beberapa
   menit; unduhan Blender pertama kali paling lama, berikutnya
   terbantu cache).
3. Di halaman run yang selesai, unduh artifact
   `tes-3detik-final` — isinya `tes-3detik.mp4`.
   Artifact chunk per job (`blender-test-chunk-0` s/d `-4`) juga
   tersedia kalau mau digabung sendiri dengan `scripts/assemble.sh`.
4. Artifact disimpan 7 hari. Unduh sebelum kedaluwarsa.

## Cara menaikkan jadi video penuh

- Tambah frame: ubah `frame_end` di `blender/build_test.py`
  (mis. 1800 frame = 60 detik @30fps) dan pecah matrix di workflow
  jadi lebih banyak job (maks. 256 job per matrix, maks. 20 job
  bersamaan di plan Free, maks. 6 jam per job).
- Ganti scene: edit `blender/build_test.py` saja. Scene dibangun
  ulang di tiap job dari kode yang sama, jadi hasil antar-job
  konsisten.
- Audio: mux belakangan secara lokal, mis.
  `ffmpeg -i tes-3detik.mp4 -i audio.wav -c:v copy -c:a aac hasil.mp4`.

## Batasan yang perlu diingat

- Runner standar GitHub **tidak punya GPU**. Blender EEVEE jalan
  dengan software rendering (`LIBGL_ALWAYS_SOFTWARE=1`), jadi
  per-frame lebih lambat — menangnya dari paralelisme.
- Repo **publik**: runner standar gratis unlimited, 4 vCPU / 16 GB.
  Repo **private**: 2 vCPU / 8 GB dan jatah gratis terbatas
  (2.000 menit/bulan di plan Free saat template ini dibuat).
- Ketentuan GitHub: Actions tidak boleh dipakai untuk aktivitas
  yang tidak terkait proyek software di repo tersebut, atau yang
  bebannya berlebihan. Template ini dimaksudkan untuk me-render
  output proyek video yang memang tinggal di repo ini — bukan
  jasa render umum/komersial.
- Jangan simpan file `.blend`, PNG hasil render, atau MP4 besar
  di git. Semua itu dihasilkan di CI dan diambil dari artifact.

## Verifikasi lokal (opsional)

```bash
python3 -m py_compile blender/build_test.py
# Render pratinjau kecil 1 frame (butuh Blender lokal):
RENDER_W=270 RENDER_H=480 blender -b --python blender/build_test.py
blender -b blender/scene_test.blend -o blender/renders/frame_ -f 1
```
