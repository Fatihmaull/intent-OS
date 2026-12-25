# Brainmaxxing · Kendali tim agent coding melalui EEG

**PRD v0.1 · 5 Desember 2026 · Status: rancangan untuk prototipe pengguna tunggal di macOS.**

## 1. Produk yang akan kita buat

Kamu membuka proyek dengan brief yang sudah tersedia. Dari satu tampilan, kamu memilih pekerjaan lewat EEG, melihat agent mana yang mengerjakannya, membaca perubahan kode, meminta revisi, dan menghentikan pekerjaan tertentu. Papan sesi, riwayat agent, dan worktree berasal dari **Agent Orchestrator**. Produk kita menambahkan headset, penerjemah sinyal, dan antarmuka yang bisa dioperasikan tanpa mengetik.

**Keputusan fondasi.** Gunakan **OrchestratorInc/agent-orchestrator (AO) v0.15.9** sebagai aplikasi dan daemon lokal. Hubungkan klien BCI melalui HTTP dan *server-sent events* (SSE). Pertahankan dashboard AO untuk penyiapan dan inspeksi. Gunakan koneksi resmi agent yang memang dimiliki pengguna. **9Router bersifat opsional** untuk model atau agent yang menerima endpoint kompatibel. [Rilis AO](https://github.com/OrchestratorInc/agent-orchestrator/releases/tag/v0.15.9) · [Kontrak API versi yang diperiksa](https://github.com/OrchestratorInc/agent-orchestrator/blob/v0.15.9/backend/internal/httpd/apispec/openapi.yaml) · [Integrasi 9Router](https://github.com/decolua/9router/blob/master/gitbook/content/en/integration/other-tools.md)

**Skenario penerimaan utama.** Dengan brief “cegah transaksi ganda saat tombol Simpan ditekan dua kali”, pengguna mengirim tugas ke builder, beralih ke sesi lain, kembali membaca diff dan hasil tes, meminta reviewer mengecek revisi itu, lalu menerima atau mengembalikannya. Sepanjang skenario ini keyboard hanya boleh diperlukan saat penyiapan awal. Saat pengguna diam membaca, pekerjaan baru hanya boleh muncul dari tugas yang sebelumnya sudah ia delegasikan.

| Tahap | Kemampuan yang diserahkan |
|---|---|
| **MVP** | Satu profil lokal, satu repo aktif, beberapa sesi, dua peran agent, pemilihan dua target, kontrol jeda/lanjut, review, persetujuan satu kali, Stop terarah, dan pemulihan koneksi. Brief masuk dari penyiapan atau tugas yang sudah ada. |
| **Sesudah MVP** | Empat target langsung bila hasil uji memadai, pemilihan lebih banyak akun/model, gateway opsional, dan integrasi PR dengan konfirmasi pada revisi tertentu. |
| **Riset lanjutan** | Membuat brief dari nol dengan wawancara adaptif, graf konsep, saran dari repo yang dipilih, dan ejaan prediktif. Eksperimen kata yang dibayangkan memiliki dataset serta evaluasi tersendiri. |

## 2. Pemilihan fondasi open-source

Kriterianya adalah kemampuan menggerakkan sedikitnya dua agent, memelihara sesi/worktree, dan mengekspos operasi yang bisa dipanggil dari BCI. Operasi paling menentukan adalah membaca perubahan, menghentikan **satu turn**, dan mengetahui hasil perintah setelah koneksi terputus.

| Proyek | Yang bisa langsung dipakai | Keputusan untuk Brainmaxxing |
|---|---|---|
| **Agent Orchestrator** · Apache-2.0 | Daemon lokal, antarmuka desktop, orkestrator dan worker, worktree, percakapan, diff, persetujuan, interupsi Chat dan replay event. Rute penting tercantum dalam OpenAPI versi rilis. | **Fondasi MVP.** Bisa menambahkan klien BCI di luar proses AO. Dukungan Chat, reviewer, dan izin bervariasi antar-agent sehingga diuji per adaptor. [Repo pada tag](https://github.com/OrchestratorInc/agent-orchestrator/tree/v0.15.9) · [Lisensi](https://github.com/OrchestratorInc/agent-orchestrator/blob/v0.15.9/LICENSE) |
| **Vibe Kanban Local** · Apache-2.0 | Fork lokal dengan SQLite, workspace, sesi coding, UI kanban, dan server MCP. Pemelihara mendokumentasikan pemisahannya dari layanan hosted upstream. | **Cadangan** jika AO gagal memenuhi kontrol sesi lokal. Sebelum pindah, ulangi uji interupsi, identitas revisi, dan pemulihan event pada fork ini. [Repo](https://github.com/klaviyo/vibe-kanban-local) · [Lisensi](https://github.com/klaviyo/vibe-kanban-local/blob/main/LICENSE) |
| **Emdash Classic** · Apache-2.0 | Desktop multi-agent dengan CLI resmi, worktree paralel, diff, dan PR. Kapabilitas *resume* berbeda menurut provider. | Pilihan jika pengalaman IDE menjadi prioritas. Alur kerja desktop terdokumentasi. Kesetaraan kontrak kontrol eksternal untuk Stop dan approval masih perlu dibuktikan. [Repo](https://github.com/generalaction/emdash) · [Provider](https://emdash.com/docs/providers) |
| **9Router** · MIT | Endpoint model dan routing ke koneksi yang dikonfigurasi, termasuk grup model dengan fallback. | **Gateway pilihan.** Cocok untuk peringkas, pengusul tindakan, atau worker yang menerima base URL kustom. AO tetap memiliki tugas, lifecycle dan worktree. [Repo](https://github.com/decolua/9router) · [Lisensi](https://github.com/decolua/9router/blob/master/LICENSE) |

**Kapan fork masuk akal?** Awali dengan klien terpisah. Jika uji menemukan operasi penting yang hanya tersedia di UI internal, dokumentasikan reproduksi pada tag terpilih dan usulkan perubahan API kecil ke upstream. Fork terbatas layak ketika celah itu memblokir alur inti dan tidak dapat ditutup dengan ekstensi. Catat SHA dasar dan pertahankan tes kontrak saat memperbarui upstream. SHA dasar v0.15.9 adalah [b950414](https://github.com/OrchestratorInc/agent-orchestrator/commit/b9504148a7f87ec8e3f1ba7284870dfe63bfe406).

## 3. Arsitektur dan kepemilikan data

```mermaid
flowchart LR
  H["Headset EEG 2 kanal"] -->|"BLE · sampel bernomor"| D["Decoder Python"]
  S["Replay rekaman / simulator"] --> D
  U["HUD lokal · target dan kubus"] -->|"waktu stimulus + versi menu"| D
  D -->|"kandidat / diam / sinyal buruk"| G["Pengendali pilihan"]
  G -->|"progres dan konfirmasi"| U
  G -->|"aksi yang dikonfirmasi"| A["Adaptor AO"]
  A -->|"HTTP loopback"| O["Agent Orchestrator"]
  O -->|"event, status, diff"| A
  A -->|"hasil + menu berikutnya"| U
  O --> B["Builder di worktree"]
  O --> R["Reviewer untuk revisi tertentu"]
  B -.->|"Bila endpoint didukung"| M["9Router / model"]
```

| Pemilik | Tanggung jawab | Data yang disimpan |
|---|---|---|
| **Perangkat rakitan** | Akuisisi kanal dan pengiriman nirkabel. Target awal 250 sampel/detik **per kanal**, dengan selisih waktu pembacaan kanal diketahui. | Nomor urut, waktu sampel monotonik, identitas kanal dan versi firmware. Buffer pendek dalam memori. |
| **Layanan BCI lokal** · Python, BLE, NumPy/SciPy, SQLite | Membaca paket atau replay, menyelaraskan waktu stimulus, menilai kualitas, menjalankan decoder, dan mengirim aksi melalui satu adaptor AO. | Profil kalibrasi, aturan menu, dan jurnal kecil perintah. Rekaman EEG mentah hanya disimpan jika pengguna memilih merekam untuk kalibrasi/riset, dengan opsi hapus. |
| **HUD** · React dalam jendela Tauri | Menggambar stimulus menurut frame layar, memberi umpan balik, menampilkan ringkasan/diff dan sumbernya, serta menyediakan navigasi BCI. WebSocket lokal membawa penanda waktu dan hasil pilihan. | Sesi yang sedang dilihat, versi menu dan preferensi tampilan. Kubus memvisualisasikan target terpilih dan kestabilan sinyal. |
| **AO dan CLI provider** | Mengelola proyek, akun yang didukung, planner, worker, worktree, percakapan, proses, dan hasil kerja. | Sumber resmi untuk identitas dan status sesi. Data login tetap di mekanisme resmi masing-masing provider. Adaptor membaca API AO. |

Profil BCI menyimpan referensi ke proyek, sesi dan rute akun yang didukung. Pengguna dapat kembali ke percakapan AO yang sudah terhubung. Impor riwayat chat konsumen memerlukan dukungan eksplisit dari penyedia. Data yang dikirim ke agent berisi brief, aksi terkonfirmasi, dan konteks repo dalam lingkup tugas. Sampel EEG dan data kalibrasi tinggal di perangkat lokal. HUD dan daemon BCI memakai loopback, pemeriksaan asal, dan rahasia sesi lokal untuk operasi yang mengubah keadaan.

## 4. Perangkat, biaya dan perakitan

**Konfigurasi pertama** memakai dua penguat BioAmp EXG Pill, satu Pico W, kontak di belakang kepala yang dapat diposisikan ulang, serta daya baterai. SSVEP mendeteksi respons terhadap target visual yang diberi pola waktu berbeda. Dua kanal dapat dipakai untuk menguji dua pilihan, kemudian empat pilihan bila terukur andal. Jumlah target, jumlah kanal, dan jumlah kontak fisik adalah tiga hal berbeda. Koneksi referensi tiap penguat mengikuti konfigurasi resmi modul. [Desain dua kanal aktif untuk SSVEP](https://doi.org/10.1016/j.ohx.2024.e00567) · [Dokumentasi BioAmp](https://docs.upsidedownlabs.tech/hardware/bioamp/bioamp-exg-pill/index.html)

| Komponen untuk satu prototipe | Dasar anggaran | Estimasi |
|---|---|---:|
| Explorer Pack 2× BioAmp EXG Pill | Harga etalase produsen ₹5.199. Versi paket tersebut mencantumkan kabel, elektroda gel dan headband dua kanal. Cocokkan isi SKU ekspor. [Isi paket](https://store.upsidedownlabs.tech/product/bioamp-exg-pill/) | Rp1,03 juta |
| Raspberry Pi Pico W | Akuisisi dua keluaran analog dan pengiriman nirkabel. Harga referensi toko Indonesia Rp156.700. [Digiware](https://digiwarestore.com/id/raspberry-pi/raspberry-board/?p=2) | Rp157 ribu |
| Daya baterai, regulator sesuai modul, sakelar, konektor, kotak | Alokasi lokal. Periksa kebutuhan konfigurasi 3,3 V modul dan rentang masukan ADC sebelum membeli komponen daya. | Rp150–300 ribu |
| **Total komponen / anggaran sampai Indonesia** | Asumsi laptop, layar, dan alat kerja tersedia. Kurs perencanaan ₹1 ≈ Rp198. Ongkir Rp300–600 ribu, cadangan pungutan sekitar 20% atas barang impor plus ongkir, admin Rp50–150 ribu. Harga checkout dan pungutan aktual dapat berubah. [Pengiriman](https://store.upsidedownlabs.tech/shipping-policy/) · [Bea Cukai](https://www.beacukai.go.id/barangkiriman) | **Rp1,34–1,49 juta / Rp2–2,6 juta** |

**Urutan perakitan dan pembuktian**

1. **Cocokkan perangkat.** Verifikasi revisi penguat, konfigurasi suplai/keluaran untuk ADC Pico W, kompatibilitas konektor dan posisi kontak posterior pada kepala pengguna. Posisi awal yang dituju sekitar O1/O2. Uji apakah headband membuat kontak stabil di balik rambut. Tambahkan elektroda cup dan pasta ke anggaran bila diperlukan. [Panduan band](https://store.upsidedownlabs.tech/product/brain-bioamp-band-2/) · [Panduan elektroda cup](https://docs.openbci.com/GettingStarted/Biosensing-Setups/EEGSetup/)
2. **Rakit dan uji di meja.** Uji daya, kedua jalur analog, rentang ADC, clipping, noise dasar dan respons terhadap sinyal uji yang diketahui dengan elektroda terlepas dari tubuh. Tutup perangkat dan beri penahan tarikan kabel. Lulus bila dua kanal dapat dibedakan dan frekuensi sinyal uji dapat ditemukan kembali setelah transmisi. Gunakan penelaahan kelistrikan yang kompeten bila mengubah rangkaian yang terhubung ke tubuh.
3. **Verifikasi firmware.** Rekam dua kanal selama sepuluh menit. Ukur laju sampel aktual, selisih waktu antarkanal, dan paket hilang menggunakan nomor urut. Jam kedatangan paket Bluetooth dapat bergerombol. Gunakan waktu akuisisi ketika menyelaraskan sampel dengan frame HUD.
4. **Uji perekaman personal.** Saat elektroda dipakai, unit kepala sepenuhnya bertenaga baterai dan mengirim data lewat radio. Lepas elektroda sebelum USB, pengisian daya atau alat ukur berkabel disambungkan. Bandingkan kondisi diam, gerak rahang, kedipan, dan rekaman posterior mata buka/tutup. Perubahan ritme alfa memberi pemeriksaan awal. Keberhasilan memilih target diuji tersendiri. [Prinsip isolasi OpenEEG](https://openeeg.sourceforge.net/doc/WARNING.html)
5. **Uji stimulus pada layar sebenarnya.** Ukur refresh rate dan frame yang terlewat. Pilih pola stimulus yang dapat direproduksi layar tersebut. Demo NeuroGaze memakai O1/Oz/O2 dan layar ≥120 Hz. Penggunaan layar lain memerlukan validasi pola tersendiri. Stimulus hanya aktif pada interval pemilihan yang disetujui pengguna. Sediakan mode tanpa kedipan untuk pengguna yang sensitif terhadap kilatan. [NeuroGaze](https://docs.upsidedownlabs.tech/research/projects/SSVEP%20using%20NPG%20Lite/index.html) · [Konsensus fotosensitivitas](https://pubmed.ncbi.nlm.nih.gov/41283196/)

**Keputusan naik kelas.** Jika data dua kanal bersih tetapi pilihan masih sering tertukar lintas hari, bandingkan dengan board tiga kanal posterior sebelum mendesain PCB kustom. Untuk mode tanpa kilatan, uji *motor imagery* sebagai eksperimen baru dengan penempatan sensorimotor dan kalibrasinya sendiri. Pengujian software dapat berjalan sejak awal memakai replay dan simulator perintah berlabel.

## 5. Cara mengoperasikan hub tanpa keyboard

**Saat menyiapkan.** Pengguna mendaftarkan repo di AO, masuk ke CLI yang dimiliki, memilih profil builder/reviewer, mengisi brief, dan mengalibrasi dua target. Status koneksi akun, perangkat dan layar ditampilkan terpisah. Satu akun bisa menjalankan dua peran dalam dua sesi. Dukungan dua langganan berbeda baru dinyatakan lulus setelah dua koneksi nyata diuji.

**Saat bekerja.** HUD menampilkan proyek, sesi/agent, dan langkah yang sedang menunggu. Dua target dapat mewakili “berikutnya” dan “pilih” untuk menelusuri daftar pendek. Saat konfirmasi, keduanya berubah menjadi “kembali” dan aksi eksplisit, misalnya “kirim revisi ke builder”. Mode empat target dapat memetakan aksi langsung. Selalu tersedia jalan kembali, daftar sesi, dan Stop untuk pekerjaan aktif. Diff dapat dibaca dan digulir per bagian lewat menu yang sama.

**Bagaimana empat opsi disusun.** Untuk MVP, aturan lokal membaca keadaan yang dilaporkan AO. Jika agent menunggu izin, prioritaskan detail operasi dan pilihan izin. Jika tes gagal, tawarkan lihat keluaran, minta perbaikan, atau serahkan ke reviewer. Jika patch siap, tawarkan lihat diff, review, atau revisi. Tombol sesi dan kontrol tetap dapat dijangkau. Model ringan boleh mengusulkan redaksi atau urutan pada tahap lanjut. Adaptor hanya menerima aksi yang terdaftar dan tersedia untuk sesi tersebut.

**Saat membaca.** Pengguna dapat menjeda stimulus selama interval pilihannya. Pada akhir interval, HUD menawarkan jendela pilihan singkat untuk melanjutkan atau memperpanjang baca. Diam mempertahankan kondisi baca. Ini memungkinkan pengguna kembali ke kontrol EEG setelah jeda tanpa bantuan tangan. Pengguna juga bisa mematikan stimulus sepenuhnya melalui kontrol lokal.

**Saat hasilnya salah.** Decoder boleh mengeluarkan “ragu”, “diam”, atau “sinyal buruk”. Keluaran itu tidak menjalankan aksi. Setiap menu membekukan pemetaan target selama satu pemilihan. Pilihan baru memerlukan pelepasan ke keadaan netral sesudah pilihan sebelumnya. Menu, sesi, atau revisi yang berganti membatalkan pilihan tertunda. Durasi tahan dan ambang berasal dari kalibrasi personal. Navigasi dan Stop cukup dengan satu pilihan stabil. Delegasi, pengiriman revisi, dan pemberian izin memerlukan pratinjau serta konfirmasi baru. Kontraksi rahang dapat diuji kemudian sebagai pintasan Stop hibrida. Catat sumbernya sebagai EMG. Mode EEG murni tetap memiliki Stop di menu.

## 6. Kontrak software dan integrasi upstream

**Aliran BCI.** Firmware menerbitkan paket bernomor. Python menyelaraskan jendela EEG dan frame stimulus, menyaring gangguan yang terukur, lalu membandingkan sinyal dengan referensi tiap target menggunakan CCA. FBCCA menjadi pembanding bila lebih baik pada hari uji. Pengendali memeriksa kualitas, margin dua skor tertinggi, durasi stabil, identitas sesi dan versi menu. Satu pilihan stabil menghasilkan satu event. Simulator sampel menguji transport dan pemrosesan. Simulator intent berlabel menguji interaksi serta kegagalan secara deterministik.

| Objek internal | Isi minimum | Kegunaan |
|---|---|---|
| Paket sampel | ID perangkat, urutan, waktu monotonik, laju, ID kanal dan sampel | Mendeteksi paket hilang atau perangkat yang baru tersambung. |
| Menu dan kandidat | ID menu dan versi, sesi tujuan, daftar aksi, waktu frame, skor target, kualitas, waktu kedaluwarsa | Menghubungkan apa yang dilihat pengguna dengan apa yang dideteksi decoder. |
| Perintah terkonfirmasi | ID perintah unik, aksi bertipe, proyek, sesi/turn, versi menu, serta identitas revisi atau permintaan izin bila relevan | Menyalurkan hanya aksi yang ditawarkan HUD. Instruksi ke agent berasal dari templat dan konteks proyek yang dipilih. |
| Tanda terima | ID perintah, ID objek AO, status dikirim/diterima/selesai/gagal/belum diketahui, waktu kejadian | Menampilkan hasil nyata, mengaudit salah pilih, dan melanjutkan setelah restart. |

**Permukaan integrasi terverifikasi secara statis pada v0.15.9.** Semua rute berikut memakai awalan `/api/v1`. Respons sukses untuk pengiriman berarti permintaan diterima. Selesainya pekerjaan mengikuti status sesi/turn dan artefaknya. [OpenAPI AO](https://github.com/OrchestratorInc/agent-orchestrator/blob/v0.15.9/backend/internal/httpd/apispec/openapi.yaml) · [Referensi CLI pada tag yang sama](https://github.com/OrchestratorInc/agent-orchestrator/blob/v0.15.9/docs/cli/README.md)

| Tindakan pengguna | Operasi AO | Perilaku adaptor |
|---|---|---|
| Buka proyek/sesi | `GET /projects`, `GET /agents/readiness`, `GET /sessions`, `GET /sessions/{sessionId}/conversation` | Pilih proyek dan sesi yang sama setelah restart. Tampilkan asal akun bila tersedia. |
| Kirim brief ke planner / delegasikan | `POST /orchestrators`, `POST /sessions/{sessionId}/conversation/messages`, `POST /orchestrators/delegate` | Planner menggunakan jalur orkestrasi AO. Untuk delegasi eksplisit, ikat proyek, brief, peran dan mode Chat. Simpan `workerId` yang dikembalikan. Pilih satu pemilik dispatch untuk setiap tugas agar planner dan adaptor tidak mengirim worker ganda. |
| Lihat hasil / minta revisi | `GET /sessions/{sessionId}/workspace/manifest`, `POST /sessions/{sessionId}/workspace/diffs`, `POST /sessions/{sessionId}/conversation/messages` | Baca diff dan `workspaceVersion`. Tes yang belum dijalankan muncul sebagai “belum diuji”. Permintaan revisi kembali ke sesi builder asal. |
| Review oleh agent kedua | Sesi reviewer terpisah via delegasi, atau review native AO jika tersedia untuk alur tersebut | Serahkan brief, snapshot patch, SHA dasar/target bila ada, dan hasil tes. Reviewer mengembalikan temuan untuk snapshot itu. Jika worktree berubah, tandai temuan lama dan minta review ulang. Reviewer pada repo uji hanya membaca artefak dan menghasilkan temuan. |
| Putuskan izin / terima hasil | `POST /sessions/{sessionId}/conversation/approvals/{requestId}/resolve` untuk izin Chat | Tampilkan operasi, sesi dan pilihan dari provider. Kirim `decisionId` sekali untuk permintaan yang masih sama. “Terima hasil review” mencatat persetujuan revisi. Merge PR tahap berikutnya memakai `POST /prs/{id}/merge` dengan `expectedHeadSha` dan konfirmasi tersendiri. |
| Stop turn / sambung ulang | `POST /sessions/{sessionId}/conversation/interrupt`, `GET /events` | Ikat Stop ke sesi Chat dan `turnId`. Tampilkan “menunggu berhenti” sampai status turn terverifikasi. SSE mendukung `Last-Event-ID`. Ambil ulang snapshot sesi jika cursor tak berlaku. |

**Siapa mengerjakan apa.** Hub membuka satu brief di sesi planner AO. Untuk contoh transaksi ganda, planner menurunkan tugas reproduksi dan perbaikan, lalu mengarahkan review setelah patch tersedia. Pekerjaan independen dapat berjalan pada worktree berbeda. Setiap serah terima menyertakan definisi selesai, ID sesi pembuat artefak, dan versi yang diperiksa. Jika rute reviewer native membutuhkan PR, jalur lokal MVP dapat menggunakan worker Chat kedua yang menerima snapshot patch. Pekerjaan yang terblokir ditampilkan di sesi induk bersama penyebabnya.

**Perilaku ketika gagal.** Jika Bluetooth putus, frame stimulus terlambat, atau sinyal datar, batalkan pilihan yang belum dikirim. Pekerjaan AO yang sudah berlangsung tetap terlihat saat tersambung kembali. Simpan ID sebelum dispatch. Manfaatkan `clientRequestId` atau `clientMessageId` pada operasi yang mendukungnya. Jika timeout terjadi setelah pengiriman, cocokkan hasil dengan AO sebelum mencoba ulang. Bila identitas hasil ambigu, tampilkan “belum diketahui” dan jangan membuat worker kedua secara otomatis.

**Routing dan izin.** Tetapkan peran → CLI/agent → akun/model yang tersedia → kebijakan izin per proyek. Mode awal memakai Chat yang terbukti mendukung interupsi dan resolusi izin. Agent berbasis terminal dengan kapabilitas berbeda dapat ditampilkan dalam mode observasi. Jika login kedaluwarsa atau kuota habis, tampilkan tugas yang terpengaruh dan minta keputusan BCI sebelum mengalihkan ke akun berbayar lain. Provider baru menerima ringkasan serta referensi artefak yang disetujui. Ketentuan penggunaan dan kuota mengikuti koneksi provider. Hindari auto-merge dan otomatisasi upstream yang dapat melewati persetujuan revisi pada repo pilot.

## 7. Pengujian dan kriteria rilis

Target berikut merupakan **usulan penerimaan untuk satu pengguna**, bukan hasil pengukuran headset. Catat semua percobaan, termasuk salah pilih, abstain, percobaan yang diulang dan intervensi keyboard.

| Tahap dan risiko yang dijawab | Uji | Kriteria lulus yang diusulkan |
|---|---|---|
| **M0 · Apakah kita benar-benar bisa menumpang AO?** | Pada tag terpilih dan repo uji, pakai input sintetis untuk membuat sesi, mendelegasikan, membaca diff, meminta revisi, menjawab satu approval, menginterupsi turn, dan menyambung ulang. Jalankan dua sesi dan uji Stop saat keduanya aktif. | Semua operasi inti bisa melalui API. Stop hanya mengenai turn tujuan, sesi lain tetap berjalan. Event ganda, menu usang dan timeout pascakirim teruji. Catat kapabilitas aktual tiap adaptor. |
| **M1 · Apakah rakitannya merekam sinyal yang dapat dipakai?** | Sinyal uji terukur pada dua kanal, BLE sepuluh menit, hilang paket sengaja, lalu kalibrasi dua target personal. | Laju rata-rata dalam ±2% dari target 250 sampel/detik/kanal. Kehilangan paket <1% pada jarak meja kerja. Setiap jendela yang melampaui toleransi diskontinuitas dibuang. |
| **M2 · Apakah pengguna memegang kendali?** | Dua hari berbeda, minimal 40 pilihan teracak per hari, porsi target seimbang, ditambah 30 menit baca/idle per hari. Uji gerak rahang/kedipan dan salah konfirmasi. | Per hari ≥85% pilihan benar dari seluruh percobaan, termasuk abstain dalam penyebut. Laporkan proporsi abstain dan pilihan benar/menit setelah koreksi. Nol dispatch palsu selama dua blok idle sebagai syarat pilot, dengan durasi observasi selalu menyertai hasil. |
| **M3 · Apakah alur coding selesai?** | Jalankan skenario transaksi ganda dari brief sampai patch, tes, review, satu penolakan dan revisi, persetujuan akhir, serta pindah/kembali sesi. Ulangi dengan koneksi putus sekali. | Tiga putaran selesai tanpa keyboard setelah penyiapan, tanpa duplikasi worker, dan review terikat ke versi yang benar. Target p95 dari intent diterima sampai HUD memperlihatkan umpan balik lokal <250 ms. Ukur terpisah waktu pengguna memilih dan waktu respons agent. |
| **M4 · Kapan empat target atau provider baru layak?** | Bandingkan dua dan empat target pada tugas setara. Tambah satu provider/akun dan jalankan ulang uji launch, Stop, revisi dan pemulihan. | Empat target meningkatkan pilihan benar/menit tanpa menambah dispatch palsu pada uji idle. Perluasan provider dirilis sesuai kemampuan yang benar-benar lulus. |

**Keputusan go/no-go.** M0 bisa selesai sebelum uang dibelanjakan untuk perangkat. M1–M3 menentukan kapan hub layak dipakai oleh pemiliknya dalam repo kerja. Jika M2 gagal, pertahankan mode simulasi, periksa kontak, artefak, kualitas waktu layar dan kalibrasi. Angka pilot tidak membuktikan tingkat salah aktivasi untuk pemakaian harian jangka panjang.

## 8. Pengembangan setelah kontrol agent terbukti

Gunakan pemilih BCI yang sama untuk menyusun ide baru. Sistem menanyakan pengguna sasaran, masalah, serta hasil yang diinginkan. Simpan jawaban sebagai graf yang bisa diedit per simpul. Jika pengguna mengizinkan satu repo GitHub, tampilkan usulan yang terhubung ke issue atau commit asal dan sediakan jalur ide di luar riwayat. Mode eja memasukkan istilah baru. Tampilkan brief lengkap untuk dikoreksi sebelum mengirimkannya ke AO. Ukur waktu sampai brief disetujui dan jumlah detail keliru yang ditambahkan model. [Penelitian ejaan BCI dan prediksi bahasa](https://arxiv.org/html/2507.21435v1)

Eksperimen pengenalan kata yang dibayangkan memakai label personal, data uji dari hari terpisah, dan pembanding konteks-saja serta EEG-acak. Hasilnya dapat menambah kandidat pada HUD. Hak menjalankan tindakan tetap berada pada pemilihan dan konfirmasi pengguna. [Hasil eksperimen kosakata terbatas](https://github.com/Jiang-Muyun/FAST) · [Evaluasi EEG-ke-teks dengan noise](https://www.nature.com/articles/s41598-025-29587-x)

**Status bukti.** Pemilihan fondasi didukung oleh pemeriksaan rilis, lisensi, sumber dan skema API. Kompatibilitas login milik pengguna, kestabilan radio, mutu EEG, performa dua target, dan kemampuan menghentikan CLI tertentu masih menunggu uji M0–M3. PRD ini menyatukan desain dan menetapkan cara membuktikannya.
