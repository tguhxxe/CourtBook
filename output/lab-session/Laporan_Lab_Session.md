# Lab Session Modul 3 — CourtBook

Praktikan: Teguh Setia, 202310370311061, kelas B.

Eksekusi: 12/11/2026 19:02:34 WIB sampai 12/11/2026 19:03:04 WIB.

**Hasil: 9 Lulus, 0 Gagal, 0 Terblokir.** Tidak ditemukan defect dalam sembilan kasus yang dijalankan.

Metode: otomatisasi browser Edge oleh Codex pada aplikasi lokal. Ini adalah bukti eksekusi berbantuan otomatisasi; modul meminta kemampuan pengujian manual, sehingga praktikan tetap perlu mendemonstrasikan sampel kepada asisten. Belum ada persetujuan asisten.

## Cakupan dan lingkungan

Validasi panjang alasan pembatalan berbayar: RQ-018 → FS-008 → TCond-061 → CI-039. Satu variabel panjang teks; bukan seluruh fitur pembatalan atau seluruh aplikasi.

- PHP 8.4.27 (cli) (built: Oct 26 2026 09:50:21) (NTS Visual C++ 2022 x64)
- Laravel Framework 12.69.3; Node v22.12.0
- Edge 157.0.4341.46; Windows; viewport 1440×1080; locale id-ID dan Asia/Jakarta.
- URL http://127.0.0.1:8013; database `output\lab-session\lab-session-2.sqlite`.
- Booking fixture terpisah per kasus, lunas Rp200.000, dua slot, D+3 pukul 10.00–12.00 WIB. Pembayaran adalah fixture lokal, bukan transaksi Midtrans; koneksi browser di luar localhost diblokir.
- Server dihentikan sesudah eksekusi; data dan bukti dipertahankan.

## Hasil per kasus

| Kasus | Panjang | Status | Booking | Bukti |
|---|---:|---|---|---|
| TC-BVA-RF-01 | 5 | Lulus | CB-SYTJUTWV16 | [Buka](evidence/TC-BVA-RF-01/README.md) |
| TC-BVA-RF-02 | 6 | Lulus | CB-MYSAQ3YTJJ | [Buka](evidence/TC-BVA-RF-02/README.md) |
| TC-BVA-RF-03 | 100 | Lulus | CB-ZRJHWWLR3Z | [Buka](evidence/TC-BVA-RF-03/README.md) |
| TC-BVA-RF-04 | 199 | Lulus | CB-TQKLAAAMEI | [Buka](evidence/TC-BVA-RF-04/README.md) |
| TC-BVA-RF-05 | 200 | Lulus | CB-BWDDMAZHL6 | [Buka](evidence/TC-BVA-RF-05/README.md) |
| TC-EP-RF-01 | 0 | Lulus | CB-6CHSLYNDWG | [Buka](evidence/TC-EP-RF-01/README.md) |
| TC-EP-RF-02 | 4 | Lulus | CB-DROWMKUJZ8 | [Buka](evidence/TC-EP-RF-02/README.md) |
| TC-EP-RF-03 | 100 | Lulus | CB-DUL0DG85C2 | [Buka](evidence/TC-EP-RF-03/README.md) |
| TC-EP-RF-04 | 201 | Lulus | CB-WZMA72FKPO | [Buka](evidence/TC-EP-RF-04/README.md) |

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

Jalankan perintah berikut dari root proyek untuk menyalakan kembali lingkungan yang sama dan membuat dua booking demo baru; hasil pengujian yang sudah dicatat tidak ditimpa.

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\scripts\start-lab-demo.ps1
```

Buka URL yang dicetak, login dengan akun demo Pelanggan dari README proyek. Demonstrasikan alasan `Batal` (5 karakter) pada booking DEMO-BVA dan alasan 201 karakter pada booking DEMO-EP (ubah maxlength dahulu). Jangan memakai booking valid lama yang sudah cancelled. Siapkan penjelasan alur requirement → input → batas/partisi → test case → hasil → bukti.

Untuk 201 karakter, gunakan teks di Data Uji TC-EP-RF-04, tanpa awalan `reason =` dan tanpa baris baru. Simpan hasil demo manual sebagai catatan baru dengan tanggal serta nama penguji yang benar.

## Berkas penyerahan

- Workbook hasil: `../documents/Module_3_Lab_Session_CourtBook.xlsx`.
- Data mentah: `execution.json`, `environment.json`, dan folder `evidence`.
- Paket ZIP berisi workbook, laporan, dan bukti dengan struktur folder yang menjaga tautan relatif. Ekstrak seluruh paket sebelum membuka workbook; jangan hanya memindahkan file XLSX.
- Jika bukti diserahkan lewat Drive/LMS, unggah paket atau folder lengkap dan pastikan asisten bisa membukanya.
- Percobaan awal gagal pada konfigurasi router sebelum satu pun kasus berjalan; dicatat pada `previous-attempt-1.json`. Router peluncur diperbaiki, lalu seluruh kasus dijalankan pada database baru. Ini kendala persiapan, bukan defect aplikasi dalam cakupan pengujian.
