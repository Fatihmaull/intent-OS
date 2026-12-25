# Penerimaan pilot software Brainmaxxing

Batas penerimaan ini menggunakan input sintetis dan akun Codex yang sudah login. Kemampuan EEG personal, BLE dan stimulus fisik layar tetap memerlukan pengujian perangkat.

Putaran penerimaan terakhir lulus 49 tes otomatis, 14 pemeriksaan browser, tiga siklus coding melalui UI, dua pilot Codex dan sepuluh siklus mulai–tutup lab. Bukti ini memenuhi alur penerimaan pilot yang dijalankan. Seluruh variasi dalam 71 skenario TEST_PLAN.md belum dieksekusi, sehingga klaim kelulusan menyeluruh untuk matriks tersebut belum dapat diberikan.

| Syarat | Bukti putaran ini |
|---|---|
| Tiga siklus coding melalui UI dua pilihan dan netral | Tiga siklus browser dengan CCA sintetis dan AO asli lulus. Dua pada desktop, satu pada 390 px. Termasuk dua builder, Stop selektif, izin, diff, dua review, revisi dan penerimaan r2. |
| Tidak ada pekerjaan ganda setelah respons hilang | Fault injection sesudah delegasi, Stop, ask, allow, advance, diff, review, revise dan accept lulus. Replay event tidak memanggil operasi kedua kali. |
| Identitas izin dan patch | Keputusan izin harus cocok dengan detail keputusan AO. Hasil tes AO harus eksplisit lulus. Diff lengkap diverifikasi ulang sebelum aksi. Isi berubah atau diff tidak lengkap ditolak. |
| Dua tab | Dua tab Chrome mengirim konfirmasi pada versi sama. Tepat satu diterima, satu mendapat 409, dan satu worker dibuat. |
| Input idle | Dua blok waktu nyata masing-masing ≥1800 detik, total 33.849 tick, nol dispatch palsu. Blok pertama Planner, blok kedua membaca diff. |
| Decoder | Kalibrasi 24/24 pada fixture terpisah, 60 jendela tambahan beserta pertukaran kanal, paket rusak, NaN, infinity, panjang salah dan batas timestamp diuji. |
| Provider nyata | Dua peluncuran Codex. Tugas pertama lolos dua tes buatan agent yang dijalankan ulang dan empat contoh independen. Hanya ledger.py dan test_ledger.py berubah, tidak ada commit. Tugas kedua dihentikan saat proses aktif, proses selesai, pendamping tetap berjalan. |
| Penutupan | Sepuluh lab AO mulai–tutup, semua proses daemon berhenti, port tertutup dan direktori sementara hilang. |
| Respons dengan beban | 100 navigasi per konfigurasi 1/2/4 worker AO aktif. P95 masing-masing 16,8/16,5/16,9 ms, di bawah 250 ms. Pengukuran dari input browser sampai callback frame setelah render. |
| Pemulihan dan sinkronisasi | Tes restart daemon dan replay SSE lulus. Waktu tunggu observasi pemulihan daemon 0,763 detik. Waktu polling sampai status Stop eksternal terlihat 0,150 detik, dihitung setelah request interrupt selesai. |
| Browser | 14 pemeriksaan lulus, termasuk dua viewport, blur, sinyal buruk, kalibrasi, Esc, penghentian otomatis stimulus, jeda baca, dua tab dan waktu respons. |

## Perubahan verifikasi snapshot

Reproduksi browser membuktikan AO dapat mengganti workspaceVersion tanpa mengubah isi diff. Pemeriksaan sekarang mempertahankan konsistensi versi antara manifest dan diff dalam satu pembacaan, lalu membandingkan isi diff lengkap dengan snapshot yang ditinjau. Pergantian versi cache dengan isi identik diperbolehkan. Perubahan isi dan hasil parsial tetap ditolak. Ini mengubah asumsi sebelumnya bahwa setiap perubahan workspaceVersion berarti perubahan patch.

## Bukti

- output/testing/idle-results.json
- output/testing/browser-flow-results.json
- output/testing/browser-results.json
- output/testing/fault-matrix.log
- output/testing/codex-results.json
- output/testing/lifecycle-results.json
- output/testing/dod-final-tests.log
- output/testing/browser-load-results.json
- output/testing/sync-timing.json

## Batas klaim

Hasil idle berasal dari generator netral sintetis. Viewport sempit merupakan emulasi desktop. Pengukuran Stop Codex berasal dari satu tugas. Hasil ini tidak mengukur akurasi EEG manusia atau menjamin tingkat kegagalan produksi. Matriks TEST_PLAN.md memuat variasi yang lebih luas daripada pengulangan pilot ini. Kelulusan sebuah tes atau alur tidak otomatis memberi status lulus kepada setiap variasi yang belum dijalankan.
