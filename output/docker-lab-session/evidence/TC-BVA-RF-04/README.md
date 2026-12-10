# TC-BVA-RF-04

Status: **Lulus**. Waktu: 12/11/2026 19:39:29 WIB.

Eksekutor: Codex melalui otomatisasi browser Edge. Bukan eksekusi manual praktikan.

Booking fixture lokal: `CB-J253ULNGT2` (ID 4); jadwal 2026-11-15T10:00:00+07:00.

Input 199 karakter diterima. Booking CB-J253ULNGT2: confirmed -> cancelled; reservasi 2 -> 0. Refund 0 -> 1, ID 4, requested, Rp200.000; alasan tersimpan sama dengan input. Dialihkan ke Refund saya; UI menyatakan penanganan manual. HTTP POST 302 diikuti halaman hasil; penilaian berdasarkan UI dan data, bukan kode HTTP saja.

| Pemeriksaan | Sebelum | Sesudah |
|---|---|---|
| Status booking | confirmed | cancelled |
| Status pembayaran | paid | paid |
| Reservasi booking | 2 | 0 |
| Refund booking | 0 | 1 |

Panjang input di browser: 199; panjang yang benar-benar dikirim: 199; CSRF sah hadir.

[Data pengamatan lengkap](result.json)

## Input sebelum submit

![Input](01-input.png)

## Hasil sesudah submit

![Hasil](02-result.png)
