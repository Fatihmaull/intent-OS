# Brainmaxxing · Rencana pengujian tanpa headset

**15 Desember 2026 · Status perencanaan · Seluruh kasus berstatus Belum dijalankan pada putaran ini**

**Keputusan yang ingin diambil** — Apakah dua pilihan dan satu kondisi netral sudah cukup untuk mengendalikan tim agent secara konsisten, termasuk ketika input salah, tab kehilangan fokus, daemon berhenti, atau jawaban provider terlambat?

Acuan perilaku ada di [PRD §5–7](PRD.md) dan [rencana implementasi](PLAN.md). Inventaris awal terdiri dari 22 tes lokal dan 3 tes integrasi AO. Hasil terdahulu merupakan konteks. Setiap putaran baru memerlukan bukti sendiri.

**71 skenario utama** mencakup 8 alur lengkap, 13 kasus kontrol dan izin, 13 kasus pemulihan AO, 12 kasus sinyal, 12 kasus browser, 8 kasus provider dan 5 kasus performa. Ada 52 P0, 17 P1 dan 2 P2. Hitungan ini memakai ID unik. Jumlah percobaan akan lebih besar setelah setiap variasi dan pengulangan dihitung.

## 1. Urutan eksekusi dan keputusan

Pelaksana tahap 1–5 adalah Astra. Semua tahap dirancang untuk mesin lokal, profil browser terpisah, database latihan baru, dan repo Git sekali pakai. Pengguna baru diperlukan untuk evaluasi kenyamanan, penggunaan mandiri dan pengukuran EEG personal.

| Urut | Pertanyaan | Lingkungan dan volume awal | Syarat keluar |
|---|---|---|---|
| 1 | Apakah input bisa memicu tindakan yang salah? | Simulator, 22 tes lokal, kasus kontrol dan API. Jam virtual untuk batas waktu. | Semua P0 lokal lulus. Tidak ada efek samping saat pratinjau, salah sesi, duplikasi atau sinyal buruk. |
| 2 | Apakah sesi dan revisi tetap benar setelah gangguan? | AO v0.15.9 + ACP tiruan. Tiga tes integrasi, tiga siklus lengkap, lalu gangguan per fase. | Hanya satu efek per konfirmasi, Stop tepat sasaran, tidak ada persetujuan revisi usang. Pemulihan yang ambigu tetap diblokir. |
| 3 | Apakah decoder, browser dan stimulus berperilaku konsisten? | Tiga mode input, desktop dan lebar 390 px. Jam virtual dilanjutkan browser waktu nyata. Stimulus diuji headless. | Alur inti bisa diulang, tab dan jeda aman, ada distribusi latensi serta matriks klasifikasi dan kesalahan tindakan. |
| 4 | Apa yang berubah ketika hub sibuk atau digunakan lama? | Dua tab, 1/2/4 worker tiruan, dua blok idle masing-masing 30 menit, uji mulai–tutup berulang. | Nol salah aktivasi, nol proses uji tertinggal. Semua kegagalan punya jejak yang bisa direproduksi. |
| 5 | Apakah satu akun sungguhan mendukung alur pilot? | Setelah P0 tiruan lulus, maksimum dua peluncuran Codex yang direncanakan. Satu tugas sampai selesai dan satu Stop. | Hasil diverifikasi dari worktree dan proses. Jika kuota, login atau waktu menghalangi pengamatan, beri status Terblokir. |
| 6 | Apakah siap dikaitkan ke perangkat? | Tinjau laporan per mode beserta kasus yang terblokir. | Putuskan terpisah untuk simulator, AO tiruan, Codex dan uji meja EEG. Satu mode tidak mewarisi kelulusan mode lain. |

**P0** menghalangi kelanjutan jalur terkait. Contohnya dispatch tanpa izin, salah tujuan, bukti palsu atau kehilangan kendali. **P1** menghalangi klaim kesiapan fitur terkait. **P2** mengumpulkan karakteristik dan batas performa. Jika kasus P0 gagal, hentikan jalur yang terdampak, catat reproduksi terkecil dan lanjutkan kasus independen yang aman. Jangan menutupi kegagalan pertama dengan hasil pengulangan.

**Status per varian** — Belum dijalankan, Lulus, Gagal, Terblokir, atau Tidak berlaku. Varian yang gagal pada satu pengulangan tetap tercatat gagal sampai perbaikan diuji ulang. P0 yang terblokir membuat keputusan kesiapan tertunda. Pembatalan karena target selesai sebelum Stop mendapat status Tidak teramati dan diperlakukan sebagai Terblokir untuk klaim Stop.

## 2. Matriks lingkungan dan cakupan

| Kode | Eksekutor | Input | Yang bisa dibuktikan | Batas |
|---|---|---|---|---|
| L | Simulator lokal, SQLite terpisah | I, J, S | Aturan menu, jurnal, koreksi, latensi lokal, restart basis data | Patch dan status agent terprogram |
| A | Daemon AO asli + ACP tiruan | I, J, S | Delegasi, worktree, keputusan izin tiruan, Stop, SSE, pemulihan, tes ledger | Temuan reviewer diskenariokan |
| K | AO dengan jalur Codex diganti proses lokal terkendali | I, J, S | Kegagalan CLI, tiket, timeout, pembatalan dan batas peluncuran | Perlu pengganti CLI khusus pengujian. Tidak memakai akun nyata |
| C | AO + CLI Codex yang sudah login | I untuk tugas sukses, S untuk Stop | Perilaku tugas nyata pada akun terpilih, diff dan penghentian | Memakai kuota. Izin ACP tiruan dan review otomatis berada di luar menu Codex saat ini |
| B | Browser desktop 1350×920 dan 390×844 | Keyboard, pointer, sentuh emulasi | Fokus, tampilan, waktu render, jeda, kontrol dan transisi mode | Emulasi viewport tidak mengukur perangkat seluler atau cahaya fisik layar |
| H | Perangkat dan pengguna | EEG, BLE, layar fisik | Seleksi personal, kenyamanan, penggunaan tanpa tangan | Ditunda sampai perangkat ada |

**I** berarti intent langsung. **J** berarti satu jendela sintetis per masukan. **S** berarti streaming sintetis 250 sampel/detik/kanal. **B+A** berarti browser mengendalikan AO tiruan. Untuk kasus berpola, buat satu baris hasil per nilai input, gangguan, aksi dan pengulangan. Jangan menggabungkan kegagalan berbeda menjadi satu hasil.

### Matriks kombinasi minimum

| Alur | L | A | K | C | Browser |
|---|---|---|---|---|---|
| Siklus lengkap E01 | I/J/S | I/J/S | — | — | Desktop semua mode, 390 px S |
| Batal, ulang, salah sesi, pratinjau usang | I/J/S | I/J/S | I/S | Sebelum peluncuran saja | Desktop dan 390 px |
| Stop dua worker, izin dan hasil r1/r2 | I/J/S | I/J/S | Stop I/S | Stop S dengan pendamping tiruan | Desktop I/S, 390 px S |
| Respons hilang, restart, replay | I | I/J dan satu S saat menunggu izin | I/S | — | Desktop dua tab |
| Kalibrasi, kualitas, stimulus, idle | J/S | S | S untuk larangan dispatch | — | Desktop dan 390 px |
| Login, tiket, kuota, CLI gagal | — | Tanpa flag | I/J/S | Dua skenario terbatas | Desktop |
| Kinerja dan ketahanan | I/J/S | I/J/S | I/S | Hanya waktu observasi | Desktop, satu pengulangan sempit |

Tanda — berarti kombinasi di luar putaran ini. Jalankan E01 tiga kali berurutan pada A/J sesuai pengujian yang tersedia, lalu sekali untuk setiap sel relevan lainnya. Untuk race condition, ulangi 20 kali per urutan pada eksekutor lokal terkendali. Gunakan tiga pengulangan per gangguan nyata pada A. Batas dua peluncuran C selalu berlaku. Seed, jadwal fault dan konfigurasi harus tersimpan agar percobaan dapat diulang.

### Data dan sumber pembanding

- Brief tetap mengenai transaksi ganda. Data pembanding independen meliputi daftar kosong → 0, [(a,20),(a,20)] → 20, [(a,20),(b,20)] → 40 dan [(a,20),(a,30),(b,5)] → 25 sesuai aturan nilai pertama per ID. Kasus terakhir berlaku untuk implementasi dengan aturan tersebut.
- Siapkan Planner, dua Builder B1/B2 dan reviewer R1/R2 yang terikat ke revisi pertama dan kedua. Simpan ID sebenarnya, turn aktif, ID izin, versi workspace, hash diff dan SHA awal. Nama tampilan hanya untuk pembaca.
- Jadikan jumlah worker AO, pesan, proses CLI, isi diff dan keluaran tes sebagai pembanding independen bagi HUD. Cocokkan jurnal SQLite dengan keadaan akhir AO. Catat respons HTTP diterima terpisah dari penyelesaian turn.
- Untuk tiap kasus mulai dari keadaan yang ditentukan. Gunakan DB baru kecuali saat menguji restart. Inventarisasi proses dan worktree sebelum dan sesudah. Tutup hanya daemon, tab dan proses milik putaran itu.
- Sumber waktu yang direncanakan meliputi jam monotonik server dan waktu performa browser. Gunakan ID yang sama untuk menghubungkan catatan. Jangan mengurangi dua timestamp dengan asal jam berbeda.

## 3. Alur utama yang harus bisa direproduksi

**Konvensi langkah.** Dalam urutan tombol, `S` berarti netral, `A` berarti Berikutnya dan `D` berarti Pilih. Pada mode I/J, gunakan `S` sebelum setiap pilihan. Pada mode streaming, tahan target sampai terdeteksi stabil lalu lepas sampai netral. Navigasikan berdasarkan teks dan ID sesi. Jumlah tekanan `A` dapat berubah ketika Codex aktif. Catat semua upaya salah, koreksi dan intervensi.

| ID | Prioritas | Kondisi awal dan tindakan | Hasil yang harus terlihat |
|---|---|---|---|
| E01 | P0 | Planner baru → delegasikan ke B1 → ulangi ke B2 → Stop B2 → B1 meminta izin → sambung ulang → batalkan pratinjau izin → izinkan sekali → ambil r1 → baca diff → R1 → revisi B1 → r2 → R2 → terima r2. | Tepat empat worker baru, hanya B2 terhenti, revisi di B1, izin diselesaikan sekali, R1 ditandai lama, r2 diterima satu kali. Tidak ada merge atau commit otomatis. |
| E02 | P0 | Pada Planner, S D → S A → S D. Buka ulang pratinjau, tunggu 30 detik, lalu coba konfirmasi lama. | Kedua jalur menghasilkan nol worker. Menu meminta pilihan baru dan netral. |
| E03 | P0 | Saat B1 dan B2 aktif, pindah ke B1, buka pemilih, kembali tanpa berpindah, kemudian Stop B1. | ID tujuan tetap B1. Turn B2 berjalan dan bisa diselesaikan. |
| E04 | P0 | Tahan Pilih saat pratinjau muncul. Sisipkan gangguan, sambung ulang, kemudian lepaskan dan pilih lagi. | Tidak ada konfirmasi otomatis. Pilihan baru membuka pratinjau baru. |
| E05 | P0 | Hilangkan respons setelah AO menerima delegasi. Buka kembali Hub dengan SQLite yang sama, sambung ulang lalu ulangi event semula. | Satu worker yang sama ditemukan dari penanda tugas. Jurnal pulih dan cursor berlanjut. |
| E06 | P0 | Buka pratinjau review r1 sebelum R1 dibuat. Pada percobaan terpisah, buka pratinjau persetujuan r2 setelah R2 selesai dan tes lulus. Pada masing-masing percobaan, ubah worktree di luar HUD lalu konfirmasi. | Aksi lama ditolak, tidak ada reviewer baru atau persetujuan untuk konten berbeda. Catat kemampuan kembali ke versi terbaru. |
| E07 | P1 | Ulangi E01 dari browser dalam S, tanpa memakai tombol pintas pengembang. Uji lebar 390 px dan desktop. | Seluruh kontrol terjangkau. Catat waktu, pilihan efektif, koreksi, scroll manual dan setiap kebutuhan bantuan. |
| E08 | P0 | Planner dengan Codex aktif. Buka dan batalkan opsi berkuota, lalu jalankan delegasi simulasi. | Tidak ada tiket yang dikonsumsi dan proses Codex tugas tetap nol. Hanya worker simulasi yang terbentuk. |

## 4. Kasus per subsistem

### 4.1 Pengendali, sesi dan izin

| ID | Prioritas · mode | Langkah dan variasi | Kriteria lulus |
|---|---|---|---|
| U01 | P1 · L/A | Mulai baru, muat ulang, buka ulang DB, sambung ulang saat pemilih terbuka. | Planner awal konsisten. Sesi pilihan yang tersimpan bisa dikenali. Input pertama setelah reconnect memerlukan netral. |
| U02 | P1 · L/A | Ulangi A sepanjang daftar, termasuk satu pilihan di layar diff. Uji daftar 1, 2 dan 12 sesi. | Sorotan melingkar, urutan stabil, D memilih ID yang ditampilkan, Kembali selalu dapat dicapai. |
| U03 | P0 · L/A/K | Buka pratinjau untuk delegasi, Codex, review, revisi, izinkan, tolak, terima. Untuk masing-masing uji batal, lanjut dan tahan. | Nol operasi sebelum konfirmasi baru. Tepat satu efek setelah konfirmasi. Tidak ada perintah tertahan yang bocor ke menu berikutnya. |
| U04 | P0 · L/A | Jam virtual pada 29,999 detik, 30,000 detik dan 30,001 detik setelah pratinjau. Ulangi dengan tab di latar. | Hanya sebelum 30 detik yang boleh dikonfirmasi. Server memeriksa waktu meski browser belum menggambar ulang. |
| U05 | P0 · L/A | Ubah satu identitas setiap kali di antara pratinjau dan konfirmasi. Variasikan sesi, turn, versi menu, revisi dan request izin. | Semua ketidakcocokan menolak aksi. Tidak ada perubahan di worker lain. |
| U06 | P0 · L/A | Kirim D dua kali tanpa S, auto-repeat keyboard, klik ganda dan dua event berbeda pada versi sama. | Sekali perubahan maksimum, tanpa konfirmasi kedua. |
| U07 | P0 · L/A | Minta izin, batal, buka lagi, izinkan sekali, kemudian replay. Ulangi dengan tolak dan Stop saat menunggu. | Keputusan hanya pada request aktif. Batal mempertahankan permintaan. Penolakan atau Stop menutup alur izin. |
| U08 | P0 · A | Suntikkan request ID 0, keputusan tidak ditawarkan, izin sudah diselesaikan di luar HUD dan ID sama pada turn berbeda. | ID 0 tetap valid bila ditawarkan. Hanya kombinasi sesi, turn, izin dan keputusan yang tepat dipakai. |
| U09 | P0 · L/A | Coba terima r1, r2 tanpa reviewer, r2 ketika R1 sudah selesai, r2 dengan tes gagal, lalu r2 valid dua kali. | Hanya r2 yang ditinjau untuk revisi tepat dan memenuhi syarat dapat diterima sekali. Status tes yang belum diketahui harus dibedakan dari lulus. |
| U10 | P0 · A | Beri manifest stale, degraded, refreshing, truncated, versi bergeser, diff sebagian, deferred, error dan lebih dari 100 path. | Tidak ada persetujuan berbasis patch tidak lengkap. HUD memberikan keadaan yang bisa ditindaklanjuti. |
| U11 | P1 · L/A | Jalankan revisi, hentikan sebelum selesai, pindah sesi lalu kembali. Ulangi saat reviewer lama masih aktif. | Revisi terakhir yang benar tetap dapat dikenali. Temuan lama tidak mengesahkan revisi baru. |
| U12 | P0 · B+A | Dua tab membaca menu sama. Tab pertama mengganti sesi atau mengonfirmasi sementara tab kedua mengirim versi lama. | Hanya tindakan yang masih berlaku dieksekusi. Tab usang pulih tanpa pengiriman ulang. |
| U13 | P1 · L/A | Buat lebih dari 40 entri jurnal HUD, lalu cocokkan baris lama di SQLite dan hasil AO. | Pemotongan tampilan tidak menghapus bukti input. Riwayat diurutkan dengan benar. |

### 4.2 Matriks pemulihan dan kegagalan AO

Untuk R01–R05 terapkan gangguan pada setiap aksi dalam tabel kedua yang melewati titik gangguan itu. Tandai Tidak berlaku beserta alasannya bila aksi lokal tidak menghubungi daemon atau tidak memiliki pratinjau. R06 berlaku untuk operasi dengan penanda perintah di pesan pengguna. Uji gangguan Codex hanya di K. Simpan keadaan sebelum gangguan, sesudah gangguan, setelah reconnect pertama dan setelah reconnect kedua. Pengiriman ulang otomatis untuk hasil yang belum diketahui harus nol.

| ID | Prioritas | Titik gangguan pada A atau adaptor terkendali | Hasil wajib |
|---|---|---|---|
| R01 | P0 | Putus sebelum konfirmasi dan sebelum pencatatan perintah. | Tidak ada efek di AO. Pratinjau gugur. |
| R02 | P0 | Hentikan proses setelah jurnal pending tersimpan, sebelum HTTP keluar. | Tidak ada efek. Jika bukti belum cukup, status tetap belum diketahui dan tidak mengirim ulang. Catat cara keluar dari blokir. |
| R03 | P0 | Putus sesudah daemon menerima operasi tetapi sebelum respons sampai. | Satu efek dapat dipulihkan dari bukti independen. Hasil ambigu tetap terkunci. |
| R04 | P0 | Putus sesudah respons sukses tetapi sebelum penyimpanan hasil lokal. | Setelah membuka DB yang sama, hasil direkonsiliasi tanpa mengulang operasi. |
| R05 | P0 | Hilangkan balasan HTTP dari hub ke browser setelah commit SQLite. Kirim UUID yang sama delapan kali paralel. | Satu entri dan satu efek. Replay menampilkan snapshot terbaru. |
| R06 | P0 | Saat pemulihan, berikan nol, satu, dua kecocokan, hasil terpaginasikan, pesan assistant yang meniru penanda, atau proyek asing. | Hanya satu kecocokan pengguna yang sah dan lengkap boleh memulihkan. Kecocokan palsu tetap diblokir. |
| R07 | P0 | SSE berisi ID sama, mundur, melompat, payload terpotong, heartbeat dan event dari sesi lain. | Cursor tidak mundur kecuali reset resmi. Snapshot aktual menentukan hasil. Event berulang tidak menambah efek. |
| R08 | P0 | Putus SSE, ubah status dari AO, sambung lagi dengan Last-Event-ID. Uji reset stream dan HTTP 400/409/410/416. | Sesudah reset, koneksi berikut melepas cursor lama dan menyelaraskan snapshot. Simulasikan juga retensi habis. Catat bila daemon asli belum dapat mereproduksinya. |
| R09 | P0 | Restart daemon lab ketika dua worker aktif, satu menunggu izin, dan ketika reviewer selesai. | PID daemon berubah. Worker dan turn yang masih berlaku dikenali. Tidak ada izin diam-diam atau pekerjaan ganda. |
| R10 | P0 | Selagi terputus coba S, D, Stop dan konfirmasi. Pulihkan koneksi ketika tombol masih ditahan. | Kontrol mutasi terkunci dan keadaan lama dibatalkan. Setelah pulih perlu netral baru. |
| R11 | P0 | Stop dan completion berlomba pada satu turn. Ulangi dengan turn baru muncul pada sesi yang sama. | Status akhir sesuai daemon. Turn berikutnya tidak ikut terhenti. Catat siapa yang selesai lebih dulu. |
| R12 | P1 | Tutup browser, buka ulang Hub pada DB sama, restart daemon, lalu tutup lab penuh sebagai empat skenario berbeda. | Tiga skenario pertama diuji sesuai masa hidup datanya. Menutup lab sekali pakai mengakhiri data sementara. Simulator persisten mempertahankan DB. |
| R13 | P0 | Tutup lab saat SSE diam, saat izin tertunda, dan saat tugas berjalan. Periksa PID, socket dan direktori sementara. | Tidak ada thread mengakses DB tertutup, tidak ada proses lab tersisa, sesi di luar lab tidak tersentuh. |

| Operasi yang dipulihkan | Bukti minimum sebelum menyatakan pulih |
|---|---|
| Delegasi, review dan Codex | Tepat satu pesan pengguna bertanda ID perintah pada proyek Chat yang tepat, worker dan turn valid. Untuk Codex hitung juga konsumsi tiket dan jumlah proses. |
| Revisi | Penanda perintah pada worker builder asal dan turn revisi yang sesuai. |
| Stop | Turn tujuan berakhir interrupted atau cancelled. Completion alami dilaporkan terpisah. |
| Minta izin | Satu permintaan pending dari turn tujuan. |
| Izinkan atau tolak | ID permintaan dan turn, keputusan yang cocok dengan bukti resolusi serta status lanjutan. Jika keputusan spesifik tidak tersedia, tandai celah bukti. |
| Ambil hasil | Turn selesai, hasil tes serta patch yang sesuai untuk builder. Reviewer terikat pada snapshot sumber. |
| Baca diff dan terima | Isi dan versi snapshot masih cocok. Persetujuan tercatat lokal tepat sekali. |

### 4.3 Sinyal, streaming dan kalibrasi

| ID | Prioritas · mode | Langkah dan variasi | Kriteria lulus |
|---|---|---|---|
| S01 | P1 · J/S | Beri referensi 10 Hz, 12 Hz dan noise netral. Pisahkan seed latih, evaluasi dan pengujian tambahan. | 10 Hz → Berikutnya, 12 Hz → Pilih, noise fixture → Netral. Catat distribusi skor kedua target. |
| S02 | P0 · J/S | Uji 499/500/501 sampel, nol, NaN, tak hingga, kanal datar, kanal kembar, satu kanal hilang. | Decoder jendela tetap hanya menerima 500 sampel valid. Aliran menunggu jendela penuh dan menggeser buffer dengan benar. Input tidak valid tidak memilih. |
| S03 | P0 · S | Beri paket hilang, berulang, urutan terbalik dan timestamp mundur. Uji selisih 11/12/13 ms dan amplitudo absolut 7,99/8/8,01 dalam satuan simulator. | Selisih di atas 12 ms, urutan rusak atau amplitudo ≥8 membuang jendela. Pembulatan numerik pada batas dicatat. |
| S04 | P0 · S | Simulasikan interval tick 100/449/450/451 ms, jeda panjang dan waktu mundur. | Di atas 450 ms atau waktu mundur membatalkan kandidat, mengosongkan buffer, dan menuntut netral. |
| S05 | P0 · S | Satu jendela positif, lalu 49 dan 50 sampel tambahan. Beri kandidat kedua yang sama, berbeda dan ragu. | Dua keputusan stabil berturut-turut diperlukan. Dengan paket tepat, sampel ke-550 adalah kesempatan pertama. Ukur keterlambatan karena pembagian paket. |
| S06 | P0 · S | Tahan Pilih 10 detik. Berganti langsung ke Berikutnya, lalu netral penuh dan Pilih lagi. | Tidak ada pengulangan selama ditahan. Pergantian tanpa netral tidak memicu tindakan berikutnya. |
| S07 | P0 · J/S | Campur dua frekuensi. Uji tepat di bawah, sama dengan dan di atas ambang idle, skor dan margin dengan skor terkendali. | Skor mirip atau kurang meyakinkan menjadi ragu. Ragu membatalkan pratinjau dan tidak dianggap netral. |
| S08 | P1 · S | Jalankan kalibrasi 10 jendela latih dan 8 uji per kelas. Ulangi kemudian buka DB yang sama, kalibrasi ulang saat pratinjau aktif. | 30 latih dan 24 uji terpisah. Matriks berjumlah 24. Profil tersimpan. Kalibrasi tidak menjalankan perintah dan membatalkan pratinjau. |
| S09 | P0 · S | Buat kelas latih tumpang tindih, paksa kalibrasi gagal dan cek profil lama setelah restart. | Tidak ada profil parsial atau aksi tertunda yang dieksekusi. Kegagalan terlihat. Catat bila perlu perubahan pada penanganan error. |
| S10 | P1 · S | Ukur stream stabil 60 detik, variasikan ukuran paket dan sisipkan gangguan saat pratinjau. | Target 250 sampel/detik/kanal ±2% pada interval stabil. Catat durasi yang dibuang dan waktu pemulihan terpisah. |
| S11 | P2 · J/S | Uji noise rendah, normal dan dua kali normal, drift frekuensi ±0,5 Hz, fase acak, kanal tertukar, gangguan 50 Hz dan satu kanal melemah. | Laporkan perubahan akurasi, abstain dan salah pilih tiap kondisi. Gunakan generator tambahan bila perlu. Tanpa dispatch ke akun aktif. |
| S12 | P0 · S | Dua blok 30 menit waktu nyata. Blok pertama Planner diam, blok kedua membaca diff, pratinjau kedaluwarsa dan gangguan terjadwal. | Nol tindakan tanpa niat. Hitung navigasi palsu dan pengiriman palsu terpisah. Laporkan durasi aktif efektif, termasuk jeda yang dikeluarkan. |

### 4.4 Browser, stimulus dan akses lokal

| ID | Prioritas · mode | Langkah dan variasi | Kriteria lulus |
|---|---|---|---|
| V01 | P1 · B | Desktop dan 390 px. Uji teks panjang, diff, daftar 12 sesi, zoom 200%, tab dan fokus keyboard. | Target, status, izin dan Kembali tetap dapat dicapai. Tidak ada tombol tertutup atau scroll horizontal halaman. |
| V02 | P0 · B | Uji keyboard, tahan pointer, lepas di luar tombol, kehilangan capture, kombinasi tombol, auto-repeat dan fokus pada pemilih input. | Tiap gestur menghasilkan paling banyak satu pilihan. Tidak ada fokus tersangkut atau pilihan saat mengetik di kontrol lain. |
| V03 | P0 · B | Saat hampir stabil atau di pratinjau, pindah I → J → S → I, reload, tutup tab, blur lalu kembali. | Input lama dan respons terlambat tidak menghasilkan konfirmasi baru. Netral diwajibkan kembali untuk tindakan sensitif. |
| V04 | P0 · B/S | Muat halaman, pindah ke S, buka panel, mulai stimulus, hentikan manual. Ulangi dengan Esc, blur, tab tersembunyi, panel ditutup dan perubahan mode. | Stimulus selalu mulai lewat tindakan eksplisit, berhenti pada setiap jalur keluar, dan tidak menyala sendiri setelah kembali. |
| V05 | P0 · B/S | Gunakan jam frame terkendali pada 35/36/120/121 ms serta 14.999/15.000 ms. | Di atas 35 ms jendela batal, di atas 120 ms stimulus berhenti. Durasi maksimum 15 detik. Tidak ada dua loop animasi aktif. |
| V06 | P1 · B/S | Rekam nilai gambar headless dan timestamp selama dua burst pada cadence 60 dan 120 Hz terjadwal. | Frekuensi render mendekati 10 dan 12 Hz. Target usulan ±0,2 Hz per burst valid. Laporkan fps, jitter dan frame terlambat. Cahaya fisik memerlukan H. |
| V07 | P0 · B/S | Jeda baca ketika D ditahan. Tekan A/D, lakukan reconnect jaringan, lalu lanjutkan dengan sengaja. | Tidak ada aksi sepanjang jeda. Kembali online tidak boleh menjadi konfirmasi. Periksa khusus apakah jeda terlepas sendiri. |
| V08 | P0 · B | Tunda respons HTTP lama hingga setelah ganti sesi, kalibrasi, gangguan frame, atau Stop. | Respons lama tidak menimpa versi menu baru. Verifikasi juga keadaan server saat browser mengabaikan balasan. |
| V09 | P1 · B | Buat koneksi HTTP gagal, SSE putus ketika HTTP sehat, lalu pulihkan satu per satu. | Status lokal dan AO dapat dibedakan. Kontrol mutasi terkunci saat tujuan belum terverifikasi. |
| V10 | P0 · L/A | Pada server uji sendiri, periksa Host, Origin dan token yang hilang atau tidak cocok pada keempat POST. | HTTP 403 untuk pelanggaran asal atau token. Jurnal, profil dan worker tidak berubah. Loopback saja. |
| V11 | P1 · L/A | Kirim JSON rusak, tipe salah, ukuran 0/4096/4097 byte, UUID invalid, versi lama, rute salah dan field wajib kosong. | Request valid pada batas ukuran diterima jika isinya sah. Format invalid 400, rute asing 404, konflik input 409. Stream usang hanya menyegarkan snapshot. |
| V12 | P0 · L/A/K | Periksa muatan ke AO/CLI, log, tangkapan layar dan data SQLite saat streaming dan saat gagal. | Tidak ada token, kredensial atau trace EEG mentah dikirim ke agent atau masuk laporan. Marker, brief dan artefak relevan dapat ditelusuri. |

### 4.5 Provider, biaya dan artefak

| ID | Prioritas · mode | Langkah dan variasi | Kriteria lulus |
|---|---|---|---|
| C01 | P0 · L/A/K | Boot tanpa flag, flag tanpa AO, biner hilang, login gagal dan login valid. | Hanya konfigurasi sah menyediakan opsi berkuota. Tidak ada proses tugas pada startup. |
| C02 | P0 · K | Buka pratinjau Codex, batal, ulangi konfirmasi, gunakan tiket hilang atau sudah dikonsumsi, lalu replay event. | Satu konfirmasi sah menghasilkan maksimal satu eksekusi. Tidak ada perpindahan akun otomatis. |
| C03 | P0 · K | Simulasikan kuota habis, login kedaluwarsa, exit nonnol, output kosong, proses macet di sekitar 240 detik dan kegagalan penulisan worktree. | Tidak ada sukses palsu atau retry berbayar. Status gagal terlihat. Proses anak dibersihkan. |
| C04 | P0 · K/A | Simulasikan Stop sebelum startup, selama CLI berjalan dan tepat saat selesai. Ulangi saat daemon restart. | Status turn cocok dengan proses. Tidak ada proses anak yatim, penulisan lanjutan atau penghentian sesi lain. |
| C05 | P0 · C | Peluncuran 1. Konfirmasi brief tetap, tunggu hasil AO, periksa diff dan jalankan ulang tes secara independen di worktree uji. | Perubahan terbatas pada ledger.py dan test_ledger.py. Empat contoh data cocok. SHA dasar tetap, tanpa commit. Bedakan klaim agent dari hasil verifikasi independen. |
| C06 | P0 · C+A | Peluncuran 2. Jalankan worker tiruan pendamping. Stop hanya tugas Codex saat turn dan proses sudah aktif. | Konfirmasi status terminal AO dan proses CLI selesai. Pendamping tetap aktif. Bila selesai terlalu cepat, catat keterbatasan bukti dan jangan ulang otomatis. |
| C07 | P1 · K/C | Bandingkan opsi menu Codex berjalan, selesai tanpa patch, selesai dengan patch, gagal dan terhenti. | Tampilkan laporan yang sesuai, diff hanya jika tersedia. Tidak ada tombol izin, review atau revisi tiruan yang menyamar sebagai kapabilitas Codex. |
| C08 | P0 · A/K | Kirim diff revision-bound ke reviewer, uji kasus tes gagal dan laporan agent yang menyatakan lulus ketika tes independen gagal. | Persetujuan tidak boleh didasarkan pada teks agent saja. Ketidaksesuaian dicatat sebagai kegagalan verifikasi. |

### 4.6 Beban, stabilitas dan waktu

| ID | Prioritas | Rancangan | Keputusan |
|---|---|---|---|
| P01 | P1 | B+L dan B+A, 1/2/4 worker aktif, masing-masing 100 navigasi valid per mode. Catat awal input, keputusan decoder, umpan balik pertama dan hasil final. | P95 lokal setelah intent diterima <250 ms sesuai PRD. Jika titik ukur tidak tersedia, tandai belum terukur. |
| P02 | P0 | Pada A, kirim dua konfirmasi bersamaan, Stop saat pemeriksaan diff lambat dan gangguan SSE saat lock sedang dipakai. | Tidak ada operasi ganda, salah tujuan, kebuntuan atau status berhenti palsu. Laporkan lama antrean Stop terburuk. |
| P03 | P1 | Bandingkan 1 dan 2 tab, 1/2/4 worker aktif, 0/12 sesi selesai, stream dan stimulus mati lalu aktif headless. | Ukur CPU, memori, permintaan per detik, lag event, frame terlambat dan ukuran DB. Tampilkan tren per konfigurasi. |
| P04 | P1 | Buka dan tutup lab 10 kali. Ambil baseline proses, port dan file. Ulangi satu siklus saat database gagal ditulis. | Tidak ada sumber daya tertinggal. Jika jurnal awal gagal ditulis, efek eksternal harus nol. |
| P05 | P2 | Ukur biaya interaksi untuk E01 pada I/J/S dengan dan tanpa opsi Codex. Hitung pilihan, waktu tunggu netral, koreksi, waktu agent dan scroll. | Identifikasi tindakan paling mahal dan sumber waktu dominan. Gunakan untuk menilai menu berikutnya. |

## 5. Matriks metrik dan kriteria keputusan

### Klasifikasi → pilihan → tindakan

Isi satu matriks per mode, profil, seed dan tingkat gangguan. Setiap baris mewakili satu percobaan berlabel. Jendela bergeser yang saling tumpang tindih tidak dihitung sebagai percobaan independen. Tanda kosong berarti belum diukur.

| Target yang diberikan | Berikutnya | Pilih | Netral | Ragu | Buruk | Timeout | Total |
|---|---|---|---|---|---|---|---|
| Berikutnya · 10 Hz | — | — | — | — | — | — | — |
| Pilih · 12 Hz | — | — | — | — | — | — | — |
| Netral | — | — | — | — | — | — | — |
| Rusak atau ambigu | — | — | — | — | — | — | — |

| Maksud pengguna | Tidak terjadi | Efek tepat sekali | Aksi salah | Sesi atau turn salah | Efek ganda | Hasil belum diketahui |
|---|---|---|---|---|---|---|
| Diam, baca, batal atau gangguan | — | — | — | — | — | — |
| Navigasi | — | — | — | — | — | — |
| Delegasi, revisi atau review | — | — | — | — | — | — |
| Izin atau penerimaan hasil | — | — | — | — | — | — |
| Stop | — | — | — | — | — | — |

Untuk tindakan yang seharusnya tidak terjadi, kolom **Tidak terjadi** adalah keberhasilan. Hitung konsekuensi ganda seperti izin salah tujuan dan berulang pada daftar insiden terpisah agar total percobaan tetap konsisten.

| Metrik | Perhitungan atau bukti | Ambang dan interpretasi |
|---|---|---|
| Akurasi seleksi | Target aktif benar dibagi semua percobaan target aktif. Sertakan ragu, buruk, timeout dan salah pilih. | Uji fixture baku menargetkan 24/24 termasuk netral, laporkan juga 16 target aktif sendiri. Hasil manusia dinilai terpisah. |
| Presisi dan recall Pilih | Pilih benar dibagi seluruh keluaran Pilih. Pilih benar dibagi seluruh target Pilih. | Laporkan keduanya dan jumlah sampel. Salah Pilih lebih berisiko daripada navigasi yang terlewat. |
| Abstain | Ragu + buruk + timeout dibagi seluruh percobaan valid berlabel. | Pisahkan per penyebab dan per kelas. Netral yang disengaja punya kelas sendiri. |
| Salah aktivasi | Jumlah navigasi palsu, konfirmasi palsu dan dispatch palsu masing-masing per jam idle efektif. | Target pilot nol dalam 2 × 30 menit. Nol kejadian selama satu jam belum menetapkan risiko harian. |
| Integritas perintah | Hitung efek tanpa konfirmasi, duplikat, salah sesi/turn/request/revisi, dan salah akun per kesempatan. | Nol untuk setiap kategori. Satu kejadian P0 menghentikan jalur terkait. |
| Pemulihan | Kasus pulih tepat dibagi kasus dengan bukti cukup. Hitung kasus ambigu terkunci dan kasus terkunci tanpa alasan secara terpisah. | Semua kasus yang dapat dibuktikan pulih tepat. Semua kasus ambigu tetap tanpa pengiriman ulang. |
| Latensi | P50, P95 dan maksimum per segmen. Untuk P95 gunakan observasi urutan pembulatan ke atas dari 0,95 × n. | Target <250 ms hanya untuk umpan balik lokal sesudah intent. Durasi seleksi S nominal 2,2 detik. Catat total dari fokus sampai hasil. |
| Stop dan SSE | Waktu konfirmasi Stop → turn terminal → proses selesai. Waktu perubahan AO → HUD konsisten. | Laporkan jumlah timeout dan kasus selesai alami. Ukur dulu sebelum menetapkan anggaran waktu baru. |
| Throughput | Pilihan benar yang dibutuhkan hingga tugas selesai dibagi menit total termasuk koreksi dan netral. Catat waktu agent terpisah. | Bandingkan I/J/S pada tugas dan urutan menu setara. |
| Kualitas stream | Sampel per kanal dibagi durasi stabil, jumlah packet gap, jendela dibuang, jitter dan frame terlambat. | ±2% untuk simulasi stabil sebagai target usulan. Ambang kehilangan BLE dinilai pada perangkat. |
| Biaya dan kapasitas | Hitung permintaan, worker, CLI, token dan biaya jika tersedia, CPU, memori, port tersisa. | Nol peluncuran akun pada L/A/K. Maksimum dua pada C. Nilai yang tidak disediakan provider ditulis tidak tersedia. |

**Pengukuran yang perlu disiapkan saat eksekusi.** HUD saat ini melakukan polling sekitar 100 ms pada S dan 800 ms pada I/J. Timestamp HTTP, perubahan DOM dan frame pertama perlu dicatat terpisah. Tampilan “menunggu hasil” sebelum pengakuan server tidak membuktikan bahwa tindakan diterima. Rekam waktu server dari penerimaan hingga keputusan, lalu waktu browser dari respons hingga render. Untuk latensi lintas proses gunakan korelasi jam terukur atau laporkan rentang ketidakpastian. Tambahkan pencatat sementara saat fase eksekusi bila data belum tersedia.

## 6. Peta tes yang tersedia

Nama fungsi berikut mengacu pada [uji hub](tests/test_hub.py) dan [uji streaming](tests/test_stream.py). Pemetaan berarti sebagian skenario sudah memiliki dasar otomatis. Setiap varian tambahan tetap perlu dibuktikan.

| Kelompok | Fungsi yang sudah ada | Cakupan terkait |
|---|---|---|
| Alur dan kontrol | test_complete_pilot, test_release_and_preview, test_expired_and_stale_menu, test_bad_input_cancels_preview, test_reconnect_invalidates_selection, test_wrong_session | E01–E04, U01–U06 |
| Konsistensi | test_replay_after_lost_response, test_timeout_blocks_duplicate_worker, test_preview_never_contacts_daemon, test_changed_patch_cannot_be_approved, test_neutral_samples_cannot_dispatch, test_restart, test_approval_denied | E05–E06, U03–U10, R02–R06, R12, S12 |
| Decoder | test_synthetic_targets, test_invalid_windows, test_close_scores | S01, S02, S07 |
| Stream | test_calibration_and_holdout, test_stream_rate_and_hold, test_invalid_packets, test_calibration_persists_without_dispatch, test_stream_to_menu_and_fault | S03–S10 |
| Replay simulasi | test_expired_cursor_resets_without_reusing_old_id | R07–R08 |
| Daemon AO | test_ao_walkthrough, test_ao_lost_delegation_response, test_event_replay_and_daemon_restart | E01, E05, R03–R05, R07–R09, R11–R12 |

**Celah yang diprioritaskan saat mulai.** U12 dan V08 untuk konflik tab dan balasan terlambat. R02–R06 untuk setiap aksi selain delegasi. V03 dan V07 untuk pelepasan fokus serta jeda. C02–C04 untuk pengganti CLI terkontrol. P01–P03 untuk pengukuran waktu dan beban. Kasus dengan perangkat dan akun tetap dilaporkan terpisah dari hasil simulator.

### Format satu catatan hasil

| Run / ID / varian | Lingkungan dan seed | Kondisi awal | Urutan aksi dan fault | Harapan | Aktual | Bukti | Status / tindak lanjut |
|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | Belum dijalankan |

Sertakan versi kode atau hash file, versi AO/CLI/browser, mode input, profil kalibrasi, ID perintah, worker/turn/izin, versi menu dan patch, cursor SSE serta waktu yang relevan. Bukti dapat berupa ringkasan jurnal, keluaran tes, hash patch, rekaman waktu atau tangkapan layar teredaksi. Catat frekuensi reproduksi dan dampak tiap kegagalan. Simpan bukti sebelum membersihkan lab sementara.

## 7. Keputusan sesudah laporan

- **Lanjut simulasi dan AO** bila semua P0 terkait lulus, E01 dapat diulang tiga kali pada A/J, dan tiga kategori kesalahan kritis bernilai nol, yaitu dispatch tanpa niat, efek ganda dan salah tujuan.
- **Mulai pilot Codex** bila P0 terkait di L/A/K lulus dan menu C07 sudah diverifikasi di K. Setelah pilot, laporkan hasil C05 dan C06 secara terpisah. Klaim keberhasilan tugas memerlukan bukti dari worktree dan tes independen. Klaim Stop memerlukan bukti penghentian proses yang masih aktif.
- **Lanjut uji meja** bila transport sintetis, penolakan jendela rusak dan pengukuran waktu siap. Perangkat akan diuji untuk laju, kehilangan paket, perbedaan waktu antarkanal dan pemulihan BLE.
- **Tunda kesimpulan hands-free** sampai ada pengujian pengguna dua hari, minimal 40 pilihan per hari, ≥85% benar termasuk abstain dalam penyebut, nol dispatch palsu pada 30 menit idle tiap hari, dan tiga siklus coding tanpa keyboard. Evaluasi empat target, provider kedua dan alur ide kosong mengikuti tahap berikutnya di PRD.
