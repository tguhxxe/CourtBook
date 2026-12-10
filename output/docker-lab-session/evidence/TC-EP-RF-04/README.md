# TC-EP-RF-04

Status: **Lulus**. Waktu: 12/11/2026 19:39:41 WIB.

Eksekutor: Codex melalui otomatisasi browser Edge. Bukan eksekusi manual praktikan.

Booking fixture lokal: `CB-PLZJKGGS3V` (ID 9); jadwal 2026-11-15T10:00:00+07:00.

Input 201 karakter ditolak: alasan refund maksimal 200 karakter. Booking CB-PLZJKGGS3V tetap confirmed/paid; reservasi tetap 2; refund tetap 0. Tetap pada detail booking. Maxlength DOM 200 -> 201; panjang pada POST terverifikasi 201. HTTP POST 302 diikuti halaman hasil; penilaian berdasarkan UI dan data, bukan kode HTTP saja.

| Pemeriksaan | Sebelum | Sesudah |
|---|---|---|
| Status booking | confirmed | confirmed |
| Status pembayaran | paid | paid |
| Reservasi booking | 2 | 2 |
| Refund booking | 0 | 0 |

Panjang input di browser: 201; panjang yang benar-benar dikirim: 201; CSRF sah hadir.

[Data pengamatan lengkap](result.json)

## Input sebelum submit

![Input](01-input.png)

## Hasil sesudah submit

![Hasil](02-result.png)
