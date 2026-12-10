# Lab Session Modul 3 — CourtBook

Praktikan: Teguh Setia, 202310370311061, kelas B.

Eksekusi: 12/11/2026 19:38:44 WIB sampai 12/11/2026 19:39:42 WIB.

**Hasil: 9 Lulus, 0 Gagal, 0 Terblokir.** Tidak ditemukan defect dalam sembilan kasus yang dijalankan.

Metode: otomatisasi browser Edge oleh Codex pada aplikasi lokal. Ini adalah bukti eksekusi berbantuan otomatisasi; modul meminta kemampuan pengujian manual, sehingga praktikan tetap perlu mendemonstrasikan sampel kepada asisten. Belum ada persetujuan asisten.

## Cakupan dan lingkungan

Validasi panjang alasan pembatalan berbayar: RQ-018 → FS-008 → TCond-061 → CI-039. Satu variabel panjang teks; bukan seluruh fitur pembatalan atau seluruh aplikasi.

- 8.4.27
- 12.69.3; Node v22.12.0
- Edge 157.0.4341.46; Windows; viewport 1440×1080; locale id-ID dan Asia/Jakarta.
- URL http://127.0.0.1:8000; database `/data/database.sqlite`.
- Booking fixture terpisah per kasus, lunas Rp200.000, dua slot, D+3 pukul 10.00–12.00 WIB. Pembayaran adalah fixture lokal, bukan transaksi Midtrans; koneksi browser di luar localhost diblokir.
- Container Docker dan scheduler tetap berjalan; data dan bukti dipertahankan.

## Hasil per kasus

| Kasus | Panjang | Status | Booking | Bukti |
|---|---:|---|---|---|
| TC-BVA-RF-01 | 5 | Lulus | CB-J9W0CQQJ4V | [Buka](evidence/TC-BVA-RF-01/README.md) |
| TC-BVA-RF-02 | 6 | Lulus | CB-TV0XJZZK0U | [Buka](evidence/TC-BVA-RF-02/README.md) |
| TC-BVA-RF-03 | 100 | Lulus | CB-3GK3SYZBXH | [Buka](evidence/TC-BVA-RF-03/README.md) |
| TC-BVA-RF-04 | 199 | Lulus | CB-J253ULNGT2 | [Buka](evidence/TC-BVA-RF-04/README.md) |
| TC-BVA-RF-05 | 200 | Lulus | CB-23L7ZUOWZF | [Buka](evidence/TC-BVA-RF-05/README.md) |
| TC-EP-RF-01 | 0 | Lulus | CB-Q2DJ9XLVOK | [Buka](evidence/TC-EP-RF-01/README.md) |
| TC-EP-RF-02 | 4 | Lulus | CB-KRGMEGWWWO | [Buka](evidence/TC-EP-RF-02/README.md) |
| TC-EP-RF-03 | 100 | Lulus | CB-CFP7X9OKEA | [Buka](evidence/TC-EP-RF-03/README.md) |
| TC-EP-RF-04 | 201 | Lulus | CB-PLZJKGGS3V | [Buka](evidence/TC-EP-RF-04/README.md) |

Input valid membatalkan booking, melepas dua slot, dan membuat tepat satu refund requested Rp200.000. Input invalid menampilkan validasi alasan serta mempertahankan booking confirmed/paid, dua slot, dan nol refund. Tiap kasus menyimpan screenshot input/hasil dan snapshot database baca-saja sebelum/sesudah.

## Penjelasan untuk sampling

1. **Mengapa n=1?** Yang dianalisis hanya panjang field reason. Sesi, kepemilikan, pembayaran, dan waktu merupakan prasyarat valid, bukan variabel batas tambahan.
2. **Mengapa 5 kasus BVA?** Min 5, Min+ 6, Nominal 100, Max− 199, Max 200. 5n=5 kandidat; n−1=0 duplikat nominal; final 5=4n+1. n=1 diperbolehkan oleh template.
3. **Mengapa 4 partisi EP?** Panjang 0 (wajib), 1–4 (terlalu pendek), 5–200 (valid), ≥201 (terlalu panjang). Partisi saling lepas; satu perwakilan per partisi cukup untuk cakupan panjang ini.
4. **Mengapa Weak Robust?** Pada kasus invalid hanya reason yang tidak valid. Input dan prasyarat lain tetap sah.
5. **Mengapa 201 karakter bisa dikirim?** Untuk menguji server, maxlength pada DOM diubah 200 menjadi 201; request POST terbukti membawa 201 karakter dengan CSRF sah. Kode server tidak diubah.
6. **Mengapa tidak ada Incident Report?** Tidak ditemukan selisih terhadap expected result pada kasus yang dijalankan. Jika demo manual menghasilkan selisih, dokumentasikan defect nyata dan perbarui sheet 04–06.
7. **Mengapa nominal BVA dan EP valid sama?** Nilainya sama-sama 100, tetapi ID dipisah untuk menunjukkan cakupan tiap teknik. Totalnya 9 ID kasus dengan 8 nilai panjang yang berbeda.

## Persiapan demonstrasi manual

Lingkungan praktikum adalah Docker Compose: app healthy dan scheduler running, pada http://127.0.0.1:8000. Tidak perlu menjalankan PHP portabel atau artisan serve di host.

Akun uji khusus: `modul3.docker.20261112-193841@courtbook.test`; kata sandi demo: `CourtBook123!`. Akun dibuat melalui form registrasi, bukan mengubah akun pengguna sebelumnya.

- DEMO-BVA-01: CB-WCRZECAGIW, http://127.0.0.1:8000/bookings/11. Status: disiapkan, belum didemonstrasikan manual.
- DEMO-EP-04: CB-E0SYYPFZYQ, http://127.0.0.1:8000/bookings/12. Status: disiapkan, belum didemonstrasikan manual.

Pada DEMO-BVA-01 masukkan alasan `Batal` (5 karakter); pada DEMO-EP-04 gunakan teks 201 karakter dari TC-EP-RF-04 (ubah maxlength DOM terlebih dahulu). Selalu konfirmasi pembatalan dan periksa hasil. Jangan memakai booking hasil pengujian valid yang sudah cancelled.

Untuk menyiapkan booking demo baru jika sudah terpakai atau melewati batas 24 jam, jalankan dari root proyek:

```powershell
& 'C:\Users\Akbar\AppData\Local\Python\pythoncore-3.15-64\python.exe' scripts\prepare-docker-demo.py
```

Catat hasil manual dengan nama praktikan dan waktu sebenarnya pada salinan workbook. Persetujuan asisten belum dicatat.

## Berkas penyerahan

- Workbook hasil: `../documents/Module_3_Lab_Session_CourtBook_Docker.xlsx`.
- Data mentah: `execution.json`, `environment.json`, dan folder `evidence`.
- Paket ZIP berisi workbook, laporan, dan bukti dengan struktur folder yang menjaga tautan relatif. Ekstrak seluruh paket sebelum membuka workbook; jangan hanya memindahkan file XLSX.
- Jika bukti diserahkan lewat Drive/LMS, unggah paket atau folder lengkap dan pastikan asisten bisa membukanya.


## Eksplorasi tambahan pada Docker

Pengamatan berikut membantu memahami alur aplikasi. Pengamatan ini tidak menambah jumlah partisi EP atau kasus BVA dan tidak mengklaim seluruh kondisi Modul 2 sudah diuji.

| ID | Alur yang diamati | Hasil | Bukti |
|---|---|---|---|
| EXP-01 | Beranda publik dan proteksi riwayat tanpa login | Lulus | [Screenshot](exploration/EXP-01.png) |
| EXP-02 | Pencarian, filter tenis, dan hasil kosong | Lulus | [Screenshot](exploration/EXP-02.png) |
| EXP-03 | Validasi form pemulihan password tanpa email | Lulus | [Screenshot](exploration/EXP-03.png) |
| EXP-04 | Registrasi akun Pelanggan khusus pengujian | Lulus | [Screenshot](exploration/EXP-04.png) |
| EXP-05 | Jadwal, harga dua jam, dan pembuatan booking belum dibayar | Lulus | [Screenshot](exploration/EXP-05.png) |
| EXP-06 | Pembatalan booking belum dibayar dan riwayat | Lulus | [Screenshot](exploration/EXP-06.png) |
| EXP-07 | Logout dan login ulang dengan akun uji | Lulus | [Screenshot](exploration/EXP-07.png) |

Pemulihan password hanya diuji pada validasi email kosong; alur token reset lengkap, otorisasi lintas akun, contention booking, dan pembayaran provider tidak diuji pada sesi eksplorasi ini.

Skrip eksplorasi sempat tidak menemukan tombol Lanjut karena exact-match tidak memasukkan simbol panah. Pencocokan skrip diperbaiki tanpa mengubah aplikasi, kemudian booking dan pembatalan unpaid berhasil. Pengamatan awal disimpan dalam exploration/observations-initial.json. Kendala skrip ini bukan defect aplikasi.

## Integritas lingkungan dan data

Sebelum pengujian terdapat 2 akun, 3 lapangan, 0 booking, dan 0 refund. Database dicadangkan secara konsisten melalui SQLite VACUUM INTO sebelum mutasi. Pengujian menambah akun/lapangan berlabel khusus; tidak mereset database atau mengubah akun yang sudah ada. Backup privat tidak dimasukkan ke paket bukti.

Hash SHA-256 empat file penting (validasi alasan, controller refund, layanan booking, dan formulir) di container sama dengan file sumber yang direview. Metadata container dan versi ada di environment.json. Bukti pengujian PHP portabel sebelumnya tetap disimpan terpisah; berkas berakhiran _Docker adalah hasil lingkungan praktikum terbaru.
