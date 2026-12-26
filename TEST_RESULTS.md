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

## Antrean dan beban (P02), 26 Desember 2026

Pengukuran memakai daemon AO tiruan melalui HTTP dan SSE lokal, dengan jeda 20 ms per pembacaan. Biner AO asli belum tersedia saat pengukuran ini. Tes integrasi AO dijalankan sesudahnya, lihat bagian terakhir.

| Pemeriksaan | Sebelum | Sesudah |
|---|---|---|
| Membaca status saat perintah AO berjalan | 2.802 ms (perintah 3 detik) | 0,2 ms (perintah 2 detik) |
| 200 event, 4 sesi aktif dan 12 selesai: waktu mengejar | 79,4 detik | 1,5 detik |
| Skenario yang sama: jumlah pembacaan AO | 3.200 | 56 |
| Skenario yang sama: jendela stream terbuang | 67 dari 68 | 0 dari 15 |
| Ukuran respons, 12 sesi dengan diff 200 KiB | 2.405 KiB | 5 KiB |

Penyebabnya adalah kunci Hub yang ditahan selama I/O AO, satu sinkronisasi penuh per event, dan diff semua sesi pada setiap respons. Tes regresi ada di [test_contention.py](tests/test_contention.py). Hub tetap menjalankan satu perintah AO pada satu waktu. Selama perintah berjalan, input lain ditahan, termasuk Stop untuk sesi lain.

## Cacat yang ditemukan dan diperbaiki, 26 Desember 2026

Setiap cacat dibuktikan dengan tes yang gagal sebelum perbaikan. Tes ada di [test_flaws.py](tests/test_flaws.py). Suite lokal menjalankan 95 tes, 86 lulus dan 9 dilewati (8 tes AO dan 1 tes runner browser). Kesembilan tes itu kemudian dijalankan terpisah dan lulus, lihat bagian berikut.

- **Hub terkunci permanen setelah respons hilang.** Bila turn sudah selesai, gagal atau dihentikan sebelum hub memeriksa ulang, pemulihan izin, tolak, Stop dan terima hasil tidak pernah cocok. Status akhir turn sekarang diterima tanpa pengiriman ulang.
- **Stop dapat tertelan di adaptor ACP.** Baris yang tiba bersamaan tertahan di buffer Python dan tidak terlihat oleh select. Adaptor sekarang membaca stdin tanpa buffer.
- **Daemon AO tertinggal setelah kill atau terminal ditutup.** SIGTERM dan SIGHUP sekarang menjalankan pembersihan yang sama dengan Ctrl+C.
- **Token dengan karakter non-ASCII memutus koneksi.** Permintaan sekarang ditolak dengan 403.

## Integrasi dengan AO asli, 26 Desember 2026

Biner `ao`, `ao-chat-host` dan `ao-mcp` v0.15.9 dibangun dari source commit b9504148a7f8 dengan Go 1.27.4, lalu dipasang di `.brainhub/bin`. Delapan tes integrasi AO lulus, dijalankan paralel dalam lima proses. Pengujian memakai agent ACP tiruan tanpa Codex berkuota. SIGTERM pada hub dengan AO asli menghentikan daemon dan menghapus direktori lab. Setelah tes paralel tersisa satu direktori lab kosong berisi `.gemini`, yang dibuat AO saat penutupan. Pengukuran beban pada tabel P02 belum diulang dengan AO asli.

## Decoder Universal Brain dengan model asli, 26 Desember 2026

Model `xtiny` dan `tiny` dijalankan melalui `make ubm-venv` dan `make test-ubm`. Seluruh sinyal sintetis, sehingga hasil ini tidak mengukur akurasi EEG manusia.

- **Kalibrasi hanya mengenal satu fase.** Laporan 24/24 menutupi akurasi 73/120 (`xtiny`) dan 80/120 (`tiny`) pada jendela dengan fase acak, termasuk tertukarnya dua target. Kalibrasi sekarang memakai 40 jendela per kelas dengan fase acak. Hasil sesudahnya 119/120 dan 120/120.
- **Gangguan 50/60 Hz dan pergeseran lambat** dihapus per jendela sebelum masuk ke model.
- **Profil terikat pada model dan kanal.** Sebelumnya profil `tiny` diterima oleh `xtiny` dan menghasilkan prediksi salah.
- **Kalibrasi tidak lagi menahan kunci Hub**, dan model dimuat sebelum server menerima permintaan.
- P95 satu jendela 4,3 ms (`xtiny`, CPU), 8,8 ms (`tiny`, CPU) dan 11,2 ms (`tiny`, MPS), diukur sebelum penghapusan gangguan ditambahkan.
- **Batas yang masih terbuka.** Pada gangguan berat (pergeseran 0,3 Hz beramplitudo 3 ditambah 50 Hz), jendela netral menghasilkan pilihan palsu pada `xtiny` (37 dari 40) dan `tiny` (8 dari 40). CCA hanya menjawab ragu, tanpa salah pilih. CCA tetap menjadi decoder default, dan Universal Brain belum layak untuk EEG nyata sebelum dikalibrasi dengan rekaman netral asli.

## Hasil yang tidak terbaca hanya menandai satu sesi, 26 Desember 2026

Sebelumnya diff yang gagal dibaca setelah builder selesai membuat seluruh Hub terputus. Sekarang hanya sesi itu yang berstatus "hasil belum terbaca", dan Sambung ulang mencoba membacanya lagi. Laporan Codex tetap tampil tanpa diff. Koneksi AO yang benar-benar putus tetap menandai Hub offline. Empat tes ada di [test_unreadable_result.py](tests/test_unreadable_result.py). Suite lokal 110 tes lulus dengan 10 dilewati, dan delapan tes AO asli lulus setelah seluruh perubahan ini.

## EEG manusia pertama, satu orang, 26 Desember 2026

Data: `S1.mat` dari [Wang2016](https://zenodo.org/records/14865172) (CC BY 4.0), checksum MD5 cocok. Subjek menatap target berkedip selama 5 detik. Yang diuji adalah 12 percobaan pada 10 dan 12 Hz, serta 180 percobaan saat subjek menatap frekuensi lain. **Satu orang dan 12 percobaan tidak mewakili pengguna lain.**

| Konfigurasi | O1+O2 benar | O1+Oz benar | Salah pilih saat menatap target lain |
|---|---|---|---|
| CCA saat ini, tanpa kalibrasi | 0/12 | 3/12 | 1–2% |
| CCA, ambang personal | 0/12 | 6/12 | 4% |
| CCA, filter 7–45 Hz dan ambang personal | 3/12 | 11/12 | 4% |
| Universal Brain `tiny`, kalibrasi sintetis | 6/12, 6 salah | 6/12, 6 salah | 100% |
| Universal Brain `tiny`, kalibrasi personal | 7/12 | 6/12 | 3% |

- Respons 10 dan 12 Hz terlihat jelas pada spektrum. Kalibrasi sintetis tidak berlaku untuk EEG nyata.
- Filter 7–45 Hz menaikkan hasil pada keempat pasangan elektroda yang diuji. Dengan sembilan kanal, varian CCA berfilter dengan pembanding frekuensi lain mencapai 12/12.
- Beberapa konfigurasi dibandingkan pada orang yang sama, sehingga angka terbaik cenderung optimistis.
- Kondisi diam tanpa kedipan belum teruji. Data hanya memuat jeda 0,5 detik.
- `Window` menolak nilai ≥8, sedangkan 35% sampel mentah dalam mikrovolt melampauinya. Sinyal perangkat asli perlu diskalakan.
- Skrip CCA: [human-eeg.py](output/testing/human-eeg.py). Tabel ini diukur sebelum filter dipasang di decoder produk.

## Filter 7–45 Hz di decoder CCA produk, 26 Desember 2026

Setiap jendela dua detik disaring di `decode()` ([signal.py](brainhub/signal.py)), sehingga sampel, kalibrasi dan streaming memakai jalur yang sama. Universal Brain tidak memakai filter ini. Ambang pilihan tetap 0,65 dan selisih minimum tetap 0,18. Batas netral bawaan naik dari 0,30 ke 0,45, karena filter menaikkan skor netral sintetis tertinggi dari 0,22 ke 0,37. Kalibrasi personal belum dipasang.

Data S1 yang sama, ambang bawaan:

| Elektroda | Benar sebelum | Benar sesudah | Salah pilih saat menatap target lain, sebelum | Sesudah |
|---|---|---|---|---|
| O1+O2 | 0/12 | 4/12 | 2/180 | 10/180 |
| O1+Oz | 3/12 | 11/12 | 3/180 | 8/180 |
| Oz+O2 | 0/12 | 5/12 | 4/180 | 8/180 |
| Oz+POz | 0/12 | 7/12 | 5/180 | 9/180 |

- Tidak ada target yang tertukar. **Salah pilih saat menatap target lain ikut naik**, menjadi 4–6% per percobaan lima detik.
- Tetap satu orang dan 12 percobaan. Filter dan pasangan elektroda dipilih pada data yang sama, sehingga angkanya cenderung optimistis.
- Profil kalibrasi CCA yang dibuat sebelum filter diabaikan. Jalankan Kalibrasi sintetis sekali lagi.
- Waktu decode sekitar 1,6 ms per jendela.
- Suite lokal 113 tes lulus pada Python 3.9 dan 3.12 dengan 10 dilewati. Delapan tes AO asli, 11 tes Universal Brain dan 19 pemeriksaan browser lulus.
- Alur streaming browser lulus pada 1350 px. Pada 390 px alur ini gagal sekali, saat dijalankan bersamaan dengan alur lain: sesi yang seharusnya dihentikan masih berjalan. Pengulangan tersendiri lulus. Penyebabnya belum terbukti. Pada beban yang sama, Stop berhasil 5 dari 5 dengan dan tanpa filter, dan 1.200 stream sintetis terbaca identik pada kedua versi.

## Kalibrasi per orang di decoder CCA, 26 Desember 2026

Tombol **Kalibrasi per orang** memandu 20 percobaan (5 kali Berikutnya, 5 kali Pilih, 10 kali Netral) selama sekitar dua menit. Dari situ dihitung bobot kedua elektroda, ambang, dan batas netral milik orang itu. Rekaman hanya ada di memori; yang disimpan hanya bobot, ambang, dan ringkasan uji. Esc, pindah jendela, atau Sambung ulang membatalkannya. Percobaan yang terganggu diulang. Bila sinyal target tidak terpisah dari netral, kalibrasi ditolak dan profil lama dipertahankan. Universal Brain belum mendukungnya.

**Koreksi atas dua bagian sebelumnya.** Angka 11/12 dihitung dari decoder saja. Hub mencabut kesiapan begitu ada jendela "ragu", dan jendela itu biasanya muncul saat respons baru naik. Dengan aturan Hub, ambang bawaan hanya menghasilkan 1/12 pada setiap pasangan elektroda.

Data S1 dengan aturan Hub. Kalibrasi memakai lima blok, lalu diuji pada blok keenam yang tidak ikut dilatih. Rata-rata dari kalibrasi yang diterima, dengan empat undian percobaan netral per blok:

| Elektroda | Benar, bawaan | Benar, per orang | Salah pilih saat menatap target lain, bawaan | Per orang | Kalibrasi ditolak |
|---|---|---|---|---|---|
| O1+O2 | 1/12 | 5,6/12 | 0% | 5,7% | 9 dari 24 |
| O1+Oz | 1/12 | 5,5/12 | 0% | 0,2% | 0 dari 24 |
| Oz+O2 | 1/12 | 4,1/12 | 0% | 4,4% | 8 dari 24 |
| Oz+POz | 1/12 | 3,5/12 | 0% | 0,9% | 7 dari 24 |

- Tidak ada target yang tertukar. Pada Oz+O2, satu tatapan terbaca sebagai dua pilihan pada 1,5 dari 12 percobaan.
- Menyesuaikan ambang tanpa bobot elektroda tidak membantu: jumlah benar dan salah pilih naik bersama.
- Batas netral tepat di ambang menaikkan O1+Oz menjadi 11,2/12 dengan salah pilih 0,4%, tetapi pilihan ganda muncul pada keempat pasangan (0,2 sampai 1,9 dari 12). Karena pilihan kedua dapat mengonfirmasi perintah, batas yang dipasang berada di tengah.
- Tetap satu orang, 12 percobaan, satu hari. "Netral" di sini berarti menatap frekuensi lain; diam tanpa kedipan belum teruji. Rancangan dipilih pada data yang sama, sehingga angkanya cenderung optimistis.
- Belum ada headset. Di aplikasi, simulator mengikuti petunjuk secara otomatis, sehingga 20/20 di layar hanya membuktikan alurnya. Kedipan tidak dinyalakan otomatis selama kalibrasi.
- Suite lokal 123 tes lulus dengan 10 dilewati, termasuk sepuluh tes baru di [test_personal.py](tests/test_personal.py). Tes AO asli, 11 tes Universal Brain, pemeriksaan browser, alur streaming pada 1350 dan 390 px, dan kalibrasi terpandu di Chrome pada 390 px lulus.
- Skrip: [human-eeg.py](output/testing/human-eeg.py). Skrip ini memakai satu undian per blok, sehingga angkanya berbeda dari tabel.
