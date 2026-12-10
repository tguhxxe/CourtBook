# TC-EP-RF-01

Status: **Lulus**. Waktu: 12/11/2026 19:02:57 WIB.

Eksekutor: Codex melalui otomatisasi browser Edge. Bukan eksekusi manual praktikan.

Booking fixture lokal: `CB-6CHSLYNDWG` (ID 6); jadwal 2026-11-15T10:00:00+07:00.

Input 0 karakter ditolak: alasan refund wajib diisi. Booking CB-6CHSLYNDWG tetap confirmed/paid; reservasi tetap 2; refund tetap 0. Tetap pada detail booking. HTTP POST 302 diikuti halaman hasil; penilaian berdasarkan UI dan data, bukan kode HTTP saja.

| Pemeriksaan | Sebelum | Sesudah |
|---|---|---|
| Status booking | confirmed | confirmed |
| Status pembayaran | paid | paid |
| Reservasi booking | 2 | 2 |
| Refund booking | 0 | 0 |

Panjang input di browser: 0; panjang yang benar-benar dikirim: 0; CSRF sah hadir.

[Data pengamatan lengkap](result.json)

## Input sebelum submit

![Input](01-input.png)

## Hasil sesudah submit

![Hasil](02-result.png)
