# Brainmaxxing pilot software

Pilot lokal macOS untuk mengendalikan tim agent melalui dua pilihan dan netral. Mode yang tersedia mencakup intent, jendela sintetis CCA, dan streaming sintetis. Hasil ini belum mengukur EEG manusia.

Prasyarat pilot adalah Python 3.12, Git, AO v0.15.9 di `.brainhub/bin/ao`, serta Node dan Google Chrome untuk pengujian browser. Python menggunakan pustaka standar. Dependensi browser dipatok pada package-lock.json dan dipasang dengan `npm ci`.

Jalankan `make run`, lalu buka http://127.0.0.1:8765. Gunakan A untuk Berikutnya, D untuk Pilih, dan S untuk Netral. Pada streaming, tahan A/D sampai pilihan diterima lalu lepaskan sampai netral. Ctrl+C menutup lab sementara.

| Perintah | Tujuan |
|---|---|
| `make test` | Tes lokal, melewati integrasi AO. Tes HTTP memakai port loopback sementara. |
| `make test-ao` | Seluruh tes Python dengan daemon dan agent tiruan. |
| `make browser` | Matriks browser, stimulus, dua tab dan waktu respons lokal. |
| `make workflow` | Tiga siklus coding UI melalui AO dan jendela CCA sintetis. |
| `make stream` | Siklus coding UI melalui streaming waktu nyata. |
| `make load` | Waktu respons browser dengan 1/2/4 worker AO aktif. |
| `make idle` | Dua blok idle 30 menit. |
| `make codex-pilot` | Dua tugas akun Codex aktif, memakai kuota. Satu selesai dan satu dihentikan. |

Jalankan pengujian browser secara berurutan karena runner memakai port tetap 18767/18768. Runner menggunakan Chrome headless dengan profil terpisah. Penutupan normal menghentikan server dan lab milik runner. Hasil dan log tersimpan di output/testing. Menjalankan ulang mengganti artefak dengan nama yang sama.

Untuk menjalankan UI dengan Codex, gunakan `python3 -m brainhub --ao-lab .brainhub/bin/ao --codex`. Opsi ini memeriksa login lokal. Peluncuran tugas baru terjadi ketika delegasi Codex dikonfirmasi.

Lihat [DoD software](DOD_SOFTWARE.md), [hasil pengujian](TEST_RESULTS.md), dan [matriks rencana](TEST_PLAN.md). Tes fixture dan tes provider asli memiliki cakupan berbeda. Hasil penerimaan harus dibaca bersama batas yang dicatat pada laporan.
