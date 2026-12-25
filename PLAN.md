# Brainmaxxing · Rencana eksekusi

**14 Desember 2026 · Pilot satu pengguna di macOS**  
Acuan produk dan biaya ada di [PRD](PRD.md). Sasaran pertama adalah mengarahkan tim agent dari brief yang sudah disiapkan. Bukti awal yang dicari adalah dua sesi berjalan, satu bisa dihentikan secara selektif, dan satu patch bisa melalui review serta revisi dengan dua pilihan saja.

## Mulai sekarang

Jalankan dari folder proyek dengan Python 3.12. Mode AO membutuhkan Git dan biner AO v0.15.9. Browser berfungsi sebagai HUD selama iterasi awal. Aplikasi memakai pustaka standar Python, HTML, CSS dan JavaScript lokal.

```sh
python3 -m brainhub --ao-lab .brainhub/bin/ao --codex
```

Flag `--codex` memeriksa login CLI dan menambahkan pilihan **Delegasikan ke Codex · akun aktif**. Hapus flag untuk menjalankan lab dengan agent tiruan saja. Hanya konfirmasi pilihan Codex yang menjalankan tugas berkuota. Adaptor ACP menjalankan satu `codex exec` dengan sandbox workspace-write dalam worktree pilot. Prompt dibatasi ke kasus ledger, tes, dan ringkasan. Laporan dan diff tampil di sesi Codex. Builder dan Reviewer reguler tetap mengikuti skenario lokal. [Panduan Codex non-interaktif](https://developers.openai.com/codex/noninteractive/)

Buka [hub lokal](http://127.0.0.1:8765/). Pilih **Sampel sintetis · CCA** untuk melewatkan setiap masukan melalui decoder, atau **Intent simulasi** untuk langsung menguji keputusan. Mulai dengan **S → D → S → D** untuk mengirim brief pertama. Untuk melihat hasil Builder, tekan **S → A → S → D**, lalu **S → D** untuk membaca diff. Saat pratinjau terbuka, **S → A → S → D** membatalkan perintah. Waktu konfirmasi 30 detik.

| Kontrol | Arti |
|---|---|
| A · Berikutnya | Geser sorotan satu pilihan dan kembali ke awal sesudah pilihan terakhir. |
| D · Pilih | Aktifkan pilihan yang disorot. Stop berlaku segera pada turn yang dipilih. Delegasi, revisi, review, izin dan penerimaan hasil melewati pratinjau. |
| S · Netral | Simulasikan pelepasan fokus di antara dua pilihan. Pada perangkat kelak, decoder mendeteksi kondisi ini. |
| Terima hasil simulasi | Minta penyedia ACP tiruan menyelesaikan pekerjaan terprogram. Builder menulis kode dan menjalankan tes di worktree AO. Reviewer menghasilkan temuan sesuai skenario r1 atau r2. |
| Uji gangguan input | Sisipkan sinyal buruk atau sambung ulang. Pratinjau yang sedang aktif gugur. |

Lab AO memakai repo, sesi, worktree, dan jurnal sekali pakai. Tekan **Ctrl+C** pada proses yang menjalankan lab dan tunggu proses keluar untuk mengakhiri sesi. Versi aplikasi pada mesin ini memakai biner macOS arm64 yang diekstrak ke `.brainhub/bin/ao` dari arsip rilis terverifikasi. Salinan tersebut dikecualikan dari Git. Pada mesin lain, berikan path biner rilis yang sesuai melalui `--ao-lab`. [Rilis resmi AO](https://github.com/OrchestratorInc/agent-orchestrator/releases/tag/v0.15.9)

Untuk simulasi murni tanpa AO, jalankan `python3 -m brainhub --port 8767` dan buka [simulator mandiri](http://127.0.0.1:8767/). Sesi dan jurnal simulasi tersimpan di `.brainhub/lab.sqlite3`. Gunakan `--db` dengan nama file baru untuk memulai latihan terpisah. Mode ini menampilkan contoh patch terprogram.

### Streaming dan stimulus

1. Pilih **Streaming sintetis · 250 Hz**. Klik **Kalibrasi sintetis**. Profil tersimpan bersama jurnal SQLite. Latihan memakai 10 jendela per kelas untuk menentukan ambang netral, skor dan selisih minimum. Evaluasi memakai delapan jendela baru per kelas. Dua kanal di grafik berasal dari generator lokal.
2. Tunggu netral. Tahan A atau D atau tombol layar sekitar 2,2 detik. Lepaskan sampai netral terdeteksi. Pergantian fokus simulator mengosongkan jendela. CCA menggunakan 500 sampel per kanal dan membutuhkan dua hasil konsisten berjarak 50 sampel. Penahanan panjang hanya menghasilkan satu pilihan.
3. Pada Planner, pilih **Delegasikan brief** untuk latihan. Untuk memakai akun aktif, pindah ke pilihan Codex dengan A, lepaskan, pilih dengan D, baca pratinjau, lepaskan dan konfirmasikan lagi. Status turn dan diff berasal dari daemon. Stop tersedia saat turn berjalan.
4. Stimulus visual bersifat opsional. Panel eksperimen menampilkan dua titik dengan modulasi sinus 10 dan 12 Hz selama maksimum 15 detik. Esc, kehilangan fokus, perpindahan tab, dan jeda baca menghentikan tampilan. Frame di atas 35 ms membatalkan jendela. Jeda di atas 120 ms menghentikan stimulus. Nilai fps berasal dari callback layar di browser. Tombol tetap mengatur sumber sinyal sintetis.

### Pemulihan

Hub mendengarkan SSE pada `/api/v1/events`. Cursor tersimpan bersama snapshot setelah rekonsiliasi. Penyambungan ulang membawa `Last-Event-ID`. Reset cursor memicu pemeriksaan ulang sesi. Server menghidupkan kembali daemon lab yang berhenti selama hub aktif. Saat response delegasi hilang, jurnal menyimpan aksi dan target. Worker dipulihkan hanya bila satu pesan pengguna pada proyek yang sama cocok dengan penanda unik perintah. Jika belum ada kecocokan tunggal, kontrol tetap terkunci dan **Sambung ulang** memeriksa ulang tanpa mengirim pekerjaan kedua. Menutup lab secara penuh mengakhiri repo dan jurnal sementara.

## Status implementasi per 14 Desember

| Area | Sudah dibuktikan | Pekerjaan berikutnya |
|---|---|---|
| M0a · Pengendali | Dua target, netral, pratinjau, izin, pembatalan dan timeout, idempotensi input, restart simulator, Stop, revisi serta penandaan review lama. | Ukur p95 waktu respons lokal saat daemon sibuk. |
| M0b · AO | Pada daemon v0.15.9, dua worker Chat berjalan bersamaan. Satu dihentikan sementara yang lain berjalan. Builder menghasilkan diff, menjalankan tes transaksi ganda, menambahkan tes kedua dan menerima review ulang. | Jalankan matriks yang sama per provider yang benar-benar akan dipakai. |
| M0c · Pemulihan | Tiga putaran penuh dengan worker tiruan, cursor SSE, Stop eksternal, pemulihan daemon, pemeriksaan jurnal setelah respons hilang, pergantian menu dan verifikasi revisi. | Uji replay setelah retensi server habis serta koneksi ke daemon proyek permanen. |
| M0d · Codex | Satu tugas dari hub ke AO dan CLI memakai akun ChatGPT aktif. Diff berisi ledger.py serta test_ledger.py. Agent melaporkan 2/2 tes lulus. | Validasi Stop dan izin provider asli secara terpisah. Panel izin saat ini tersedia untuk skenario ACP tiruan. |
| M1a · Decoder | Aliran sintetis dua kanal, uji paket putus dan saturasi, profil kalibrasi serta 24/24 prediksi benar pada data sintetis terpisah. | Uji artefak dan rekaman EEG lintas hari. |
| M1b · HUD | Versi browser menyediakan dua target, pencacah frame terlambat, jeda baca, Esc dan penghentian otomatis. | Pengukuran stimulus fisik, sensor EEG dan validasi pengguna menunggu alat. Port React/Tauri tetap tahap berikutnya. |

### Verifikasi ulang

```sh
python3 -m unittest discover -s tests -v
BRAINHUB_AO=.brainhub/bin/ao python3 -m unittest discover -s tests -v
```

Perintah pertama menjalankan 22 tes lokal dan melewati tiga tes AO. Perintah kedua menjalankan seluruh 25 tes dengan daemon sementara di port terpisah. Keduanya memakai input buatan dan tidak memanggil Codex. Uji akun aktif dilakukan terpisah. Uji Chrome mencakup tombol, keyboard, penolakan request tanpa token, gangguan saat pratinjau, delegasi, izin, diff, review, revisi, penerimaan r2 dan muat ulang.

## Jalur pengerjaan

| Urutan | Paket kerja dan dependensi | Kriteria selesai |
|---|---|---|
| 1 · M0a | **Simulator lokal.** Kontrol dua target, netral, menu berversi, sesi, izin, diff dan jurnal SQLite. Bisa dimulai tanpa akun dan perangkat. | Jalankan alur dari brief ke review ulang. Input ditahan, duplikasi, salah sesi, menu usang, sinyal buruk, kedaluwarsa dan restart tidak boleh membuat worker baru. |
| 2 · M0b | **AO di repo sementara.** Pakai v0.15.9 dan penyedia ACP tiruan. Uji adaptor melalui API yang sama dengan daemon di desktop. | Tunjukkan dua worker aktif, Stop per turn, pesan revisi idempoten, diff berisi patch dari worktree dan keputusan izin yang dikonfirmasi dari status turn. |
| 3 · M0c | **Integrasi kontrol dan pemulihan.** Hubungkan pilihan sintetis dari HUD dengan AO. Simpan identitas perintah sebelum pengiriman. Coba koneksi terputus tepat sesudah pengiriman. | Browser dapat mengendalikan repo uji. Tidak ada retry otomatis saat hasil ambigu. Uji pembacaan ulang snapshot, cursor SSE lewat Last-Event-ID, restart daemon, perubahan patch di tengah review, serta tiga siklus end-to-end. |
| 4 · M0d | **Satu provider sungguhan.** Sesudah M0c, pilih satu akun CLI yang memegang kuota dan satu repo uji. Pakai izin default dan batasi tugas pada kasus transaksi ganda. | Catat akun/model, mode Chat, waktu, biaya, dukungan Stop, izin dan pemulihan. Tes regresi benar-benar dijalankan di worktree. Setiap fitur yang gagal diberi status terbatas. |
| 5 · M1a | **Sinyal tanpa alat**, paralel dengan M0. Buat fixture bernomor dan CCA dua kanal, lanjutkan dengan replay per paket, waktu monotonik, jitter, drop, saturasi, kanal tertukar, dan pemutaran ulang data rekaman berizin. | Jalur sampel dan jalur intent memakai pengendali yang sama. Gangguan membatalkan pilihan. Ekspor matriks kebingungan, durasi pilihan, abstain dan dispatch palsu per jam beserta durasi observasi. |
| 6 · M1b | **HUD eksperimen.** Setelah menu stabil, pindahkan renderer ke React/Tauri, tambah penanda frame, mode baca, jeda dan penjadwal stimulus yang aktif hanya dalam mode eksperimen. | Uji waktu tampilan di layar sasaran, frekuensi efektif, frame terlewat, jeda serta pemulihan tanpa tangan. Jendela dengan waktu tidak valid dibuang. |
| 7 · M1c | **Meja uji setelah alat tersedia.** Verifikasi daftar komponen dan jalur daya di PRD §4. Uji papan, firmware dan transport BLE dengan sumber sinyal uji. Setelah lolos, lanjutkan kalibrasi personal. | Dua kanal masing-masing 250 sampel/detik ±2%, kehilangan paket <1% dalam 10 menit. Uji putus sambung, pergeseran waktu antarkanal, serta penolakan jendela rusak. |
| 8 · M2 | **Kalibrasi dan validasi pengguna.** Setelah M1, ukur dua target pada hari terpisah. Bandingkan CCA dan FBCCA dengan set uji yang dikunci. | Per hari minimal 40 percobaan seimbang, ≥85% benar termasuk abstain dalam penyebut. Nol dispatch palsu pada 30 menit idle per hari selama dua hari. Laporkan laju pilihan bersih, salah pilih dan koreksi. |
| 9 · M3 | **Uji coding dengan EEG.** Gabungkan M0d dan M2. Ulangi kasus transaksi ganda beserta penolakan pertama, revisi, persetujuan, pindah sesi serta satu gangguan koneksi. | Tiga siklus selesai tanpa keyboard setelah penyiapan. Tidak ada worker ganda atau persetujuan atas patch lama. P95 intent diterima sampai umpan balik lokal <250 ms. Ukur respons agent terpisah. |
| 10 · M4 | **Ekspansi.** Setelah M3, bandingkan empat target, akun kedua, dan gateway opsional 9Router pada adaptor yang cocok. | Masing-masing rute diuji untuk login, kuota, switch eksplisit, Stop, izin dan reconnect. Empat target dipakai jika pilihan benar per menit naik dengan tingkat salah aktivasi terkendali. |

## Urutan satu demo tanpa headset

1. Buka Planner, pilih delegasi, baca brief, lalu konfirmasi. Ulangi dari Planner untuk membuat Builder 2.
2. Stop Builder 2 dan pastikan Builder 1 tetap aktif. Kembali ke Builder 1 melalui daftar sesi.
3. Simulasikan permintaan izin baca. Coba batal, lalu izinkan satu kali. Ambil hasil simulasi dan baca diff r1.
4. Serahkan ke reviewer, baca temuan tentang dua ID berbeda dengan jumlah sama. Kembali ke Builder 1 dan minta revisi.
5. Ambil r2, pastikan review r1 ditandai lama, lakukan review ulang lalu catat persetujuan atas r2. Hasil persetujuan tercatat lokal.
6. Ulangi dengan sampel sintetis. Sisipkan gangguan di antara pratinjau dan konfirmasi. Setelah sambung ulang, verifikasi bahwa worker lama tetap terlihat dan konfirmasi lama gugur.

## Batas penerimaan dan keputusan

- **Sebelum membeli EEG**, tuntaskan jalur M0 yang tidak bergantung alat dan verifikasi antarmuka sampel di M1a. Pembelian hanya diperlukan untuk data personal, kualitas kontak, variasi antarhari dan pengukuran BLE fisik. Harga acuan perlu dicek kembali sebelum belanja.
- **Jika AO tidak mendukung satu operasi**, simpan bukti per versi dan per harness. Utamakan adaptor resmi lain yang mendukung Chat. Pertimbangkan perubahan upstream bila kegagalan konsisten pada alur inti. Gunakan satu pemilik dispatch per tugas.
- **Jika hasil dispatch tidak jelas**, simpan status belum diketahui, cocokkan ID perintah, proyek, sesi, turn dan versi patch dengan daemon. Blokir pengiriman ulang yang ambigu. HTTP 202 menandakan penerimaan permintaan. Konfirmasi selesai berasal dari snapshot turn dan hasil kerja.
- **Jika M2 gagal**, pakai replay untuk memeriksa kualitas sinyal, ambang, waktu layar dan artefak. Perubahan jumlah kanal atau metode input perlu diuji lagi pada hari berbeda.

## Jalur ide kosong setelah kontrol tim stabil

Gunakan dua target yang sama untuk membangun brief. Mulai dari pengguna, masalah dan hasil yang diinginkan. Simpan jawaban dalam graf yang bisa dikoreksi per simpul. Bandingkan pohon keputusan tetap dengan wawancara adaptif yang memilih pertanyaan paling informatif. Tambahkan saran dari issue atau commit satu repo setelah pengguna memilihnya, pilihan di luar riwayat, dan mode eja. Semua alur berakhir pada pratinjau brief. Ukur jumlah pilihan, lama sampai brief disetujui dan detail yang dikoreksi pengguna.

Riset kata yang dibayangkan memakai label personal dan pemisahan hari latih/uji. Bandingkan dengan baseline peluang, prediksi bahasa saja dan kontrol artefak otot. Setiap prediksi tetap berupa kandidat yang harus dipilih. Kriteria M0–M3 mengukur kontrol diskret.

## Referensi integrasi

Versi pilot dipatok ke commit b9504148a7f8. Biner rilis macOS arm64 menolak permintaan Chat dengan agent fake dan kode UNKNOWN_HARNESS. Lab memakai pola uji ACP upstream dengan executable opencode sementara. Fixture lokal memberikan jawaban terprogram untuk simulasi dan meneruskan tugas bertiket satu kali ke Codex jika dipilih. Daemon AO membuat sesi dan worktree sebenarnya di direktori sementara. [Rilis AO](https://github.com/OrchestratorInc/agent-orchestrator/releases/tag/v0.15.9) · [Uji ACP upstream](https://github.com/OrchestratorInc/agent-orchestrator/blob/v0.15.9/backend/e2e/chat_approval_restart_stub_test.go) · [OpenAPI](https://github.com/OrchestratorInc/agent-orchestrator/blob/v0.15.9/backend/internal/httpd/apispec/openapi.yaml)
