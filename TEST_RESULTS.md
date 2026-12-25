# Hasil pengujian Brainmaxxing

15 Desember 2026. Putaran berjalan berdasarkan TEST_PLAN.md. Pengujian menggunakan simulator dan agent ACP tiruan. Tidak ada peluncuran Codex berkuota.

## Bukti yang sudah diperoleh

| Pemeriksaan | Hasil |
|---|---|
| Suite lokal awal | 22 lulus, 3 integrasi dilewati |
| Integrasi AO pertama dengan izin localhost | 24 lulus, 1 gagal dari 25 tes |
| Pemulihan respons delegasi hilang | Lulus di daemon AO |
| SSE dan restart daemon | Lulus di daemon AO |
| Reproduksi walkthrough AO pertama | Lulus, tiga siklus lengkap, 65,054 detik |
| Reproduksi walkthrough AO kedua | Lulus, tiga siklus lengkap, 65,857 detik |
| Regresi setelah perbaikan kalibrasi | 30 lulus, 3 integrasi dilewati, 1,753 detik |
| Browser Chrome headless setelah perbaikan fokus | 8 pemeriksaan lulus pada lebar 1350 dan 390 px |

Log regresi tersedia di [local-regression.log](output/testing/local-regression.log). Tes baru ada di [test_matrix.py](tests/test_matrix.py) dan [test_http.py](tests/test_http.py).

## Temuan

**F01 — Kalibrasi gagal mempertahankan pratinjau lama.** Suntikan ValueError membuktikan pending command tidak dibatalkan dan profil stream di memori terhapus. Perbaikan pada Hub.calibrate menyimpan keadaan tanpa pratinjau sebelum meneruskan error, serta mempertahankan profil lama. Tes regresi memeriksa pending, armed, profil tersimpan, profil memori dan jumlah sesi. Lulus setelah perbaikan.

**F02 — Persetujuan r2 gagal intermiten di AO.** Suite awal gagal dengan `accept · hasil belum diketahui (ValueError)` pada walkthrough. Detail ValueError disembunyikan oleh penanganan dispatch sehingga penyebab spesifik pada putaran itu belum diketahui. Reproduksi pertama dengan diagnostik verify_patch lulus tiga siklus. Kegagalan awal tetap tercatat. Kelulusan pengulangan tidak menghapus temuan. Script reproduksi tersedia di [diagnose_ao.py](output/testing/diagnose_ao.py).

Sandbox awal menolak bind localhost. Pengujian integrasi dan HTTP kemudian dijalankan melalui izin eskalasi. Ini merupakan hambatan lingkungan yang telah diatasi.

**F03 — Kehilangan fokus menyisakan pratinjau di server.** Pengujian event blur pada browser membuktikan pending delegasi tetap aktif pada kedua viewport. Perbaikan mengirim reconnect saat blur dan perubahan visibilitas untuk membatalkan pilihan di server. Delapan pemeriksaan browser lulus setelah perbaikan, mencakup gangguan input, blur, kalibrasi 24/24, Esc menghentikan stimulus, ukuran viewport dan error JavaScript. Event blur disuntikkan melalui browser. Perpindahan fokus OS nyata serta balapan respons saat blur masih perlu diuji. Bukti tersedia di [browser-results.json](output/testing/browser-results.json), [desktop](output/testing/browser-1350.png) dan [viewport sempit](output/testing/browser-390.png). Playwright dipasang dalam direktori sementara.

## Cakupan tambahan

- U04 diuji pada 29,999, 30,000 dan 30,001 detik.
- U12/P02 diuji pada pengendali lokal dengan dua konfirmasi berbeda pada versi menu sama sebanyak 20 pengulangan. Satu diterima dan satu ditolak, tanpa worker ganda. Pengujian ini belum membuktikan dua tab browser nyata.
- U12 juga memeriksa pilihan tab usang sesudah navigasi.
- S03 menguji gap 11/13 ms dan amplitudo 7,99/8/8,01. Batas tepat 12 ms belum diuji.
- S04 menguji interval 100/449/450/451 ms dan waktu mundur.
- S09 menguji kegagalan kalibrasi dengan profil lama dan pratinjau aktif.
- V09/V10 diuji melalui HTTP nyata untuk origin, token dan host salah, JSON rusak, tipe JSON salah, ukuran berlebih, Content-Type salah dan endpoint tidak dikenal.

## Status kelanjutan

Belum seluruh 71 skenario dieksekusi. Matriks browser lengkap, pengganti CLI Codex, fault injection setiap operasi AO, pengukuran performa, dua blok idle 30 menit dan pilot Codex masih belum selesai. Pilot Codex menunggu penyelesaian P0 yang relevan, termasuk F02 yang belum terjelaskan. Hasil simulator dan tes API tidak membuktikan kemampuan EEG atau penggunaan tanpa tangan.

## Putaran perbaikan lanjutan

- Batas selisih timestamp tepat ±12 ms diperbaiki. Sebelumnya sisi negatif dapat ditolak akibat pembulatan floating point. Toleransi numerik 1e-12 detik digunakan pada batas, sementara ±13 ms tetap ditolak.
- Pembacaan workspace menunggu maksimal sekitar dua detik bila manifest stale atau refreshing. Operasi yang diulang hanya pembacaan snapshot. Degraded, truncated, diff sebagian, perubahan versi dan perubahan isi tetap ditolak. Enam tes workspace lulus.
- Pemulihan tidak menerima kecocokan dari percakapan dengan nextCursor. Tes tujuh variasi identitas dan pagination lulus tanpa pengiriman ulang.
- Jurnal sekarang mencatat pesan ValueError agar penolakan patch dapat didiagnosis.
- Regresi lokal terbaru berisi 40 tes, dengan 37 lulus dan 3 integrasi dilewati. Log berada di output/testing/local-regression.log.
- Regresi browser terbaru tetap 8/8 lulus. Runner sekarang mengembalikan exit code gagal jika ada pemeriksaan yang gagal.
- Regresi AO lengkap pada putaran ini berisi 37 tes, 36 lulus dan satu kegagalan penerimaan r2. Log berada di output/testing/full-regression.log. Penantian manifest belum terbukti menyelesaikan F02. Dua tes diff dan satu tes pemulihan ditambahkan sesudah suite tersebut mulai, lalu lulus pada regresi lokal terbaru.

Tambahan provider diuji dengan mock proses, tanpa akun asli. Tiket hilang tidak meluncurkan proses, tiket terpakai tidak dapat digunakan ulang, output kosong dan exit nonnol dilaporkan gagal, timeout memanggil penghentian grup proses serta wait. Tiga tes lulus. Ini belum membuktikan penghentian proses CLI sungguhan.

Pengukuran awal pengendali lokal tersedia di output/testing/latency.json. Untuk 100 navigasi per mode, P95 intent 0,128 ms dan P95 sampel sintetis 1,898 ms. Angka tersebut belum mencakup render browser, AO, antrean Stop atau durasi fokus BCI.

Diagnostik suite penuh terakhir lulus 40/40 dalam 81,122 detik, termasuk tiga tes AO. Tiga tes provider ditambahkan setelah discovery suite tersebut dan lulus terpisah. Log berada di output/testing/ao-diagnostic-full.log. Baris VERIFY FAILURE untuk worker builder di tes test_changed_patch_cannot_be_approved merupakan penolakan yang sengaja diuji. Tidak ada penolakan tak terduga pada walkthrough putaran terakhir. F02 tetap belum ditutup karena penyebab kegagalan sebelumnya belum tertangkap secara spesifik. Seluruh hasil ini tidak menggantikan skenario yang masih belum dijalankan pada bagian Status kelanjutan.

## Penerimaan software terbaru

Lihat [DOD_SOFTWARE.md](DOD_SOFTWARE.md) untuk hasil terkini. Bagian terdahulu pada dokumen ini merupakan catatan kronologis dan tidak mencerminkan seluruh perbaikan terbaru.

- F02 direproduksi melalui browser. Dua workspaceVersion berbeda memiliki diff yang identik byte per byte. Verifikasi mempertahankan konsistensi manifest/diff dalam satu pembacaan dan membandingkan isi lengkap dengan snapshot yang ditinjau. Tiga siklus UI berurutan kemudian lulus. Perubahan isi atau diff tidak lengkap tetap ditolak.
- Hasil tes AO yang belum diketahui tidak lagi menyediakan opsi persetujuan. Pemulihan izin mencocokkan detail.decision dengan allow atau reject, termasuk requestId 0.
- Suite akhir lulus 49/49 dalam 100,576 detik. Fault injection kehilangan respons mencakup sembilan jenis operasi workflow, dengan replay tanpa pemanggilan operasi kedua kali.
- Browser lulus 14 pemeriksaan. Tiga siklus coding melalui UI AO selesai pada desktop dan viewport 390 px.
- Dua blok idle masing-masing ≥1800 detik selesai dengan nol dispatch palsu. Total 33.849 tick.
- Dua peluncuran Codex asli telah memakai kuota akun aktif. Tugas pertama hanya menghasilkan ledger.py dan test_ledger.py, tanpa commit, lolos dua tes dan empat contoh independen. Tugas kedua dihentikan ketika proses aktif. Proses selesai dan agent pendamping tetap berjalan. Pengamatan Stop 0,021 detik pada tugas ini.
- P95 browser dengan 1/2/4 worker aktif sebesar 16,8/16,5/16,9 ms. Sepuluh siklus penutupan lab lolos pemeriksaan daemon, port dan direktori sementara.
- Seluruh variasi 71 skenario belum dieksekusi. Hasil ini membuktikan jalur penerimaan pilot yang tercatat, bukan seluruh kombinasi gangguan, provider atau kondisi perangkat.

Regresi browser terakhir lulus 14 pemeriksaan. Perbaikan tambahan menjaga jeda baca ketika event jaringan online terjadi. Pengujian deterministik pada frame 35/36/120/121 ms dan durasi 14.999/15.000 ms lulus. Perubahan ini tidak menjalankan pilot Codex tambahan.
