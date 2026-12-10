# TC-EP-RF-02

Status: **Lulus**. Waktu: 12/11/2026 19:39:36 WIB.

Eksekutor: Codex melalui otomatisasi browser Edge. Bukan eksekusi manual praktikan.

Booking fixture lokal: `CB-KRGMEGWWWO` (ID 7); jadwal 2026-11-15T10:00:00+07:00.

Input 4 karakter ditolak: alasan refund minimal 5 karakter. Booking CB-KRGMEGWWWO tetap confirmed/paid; reservasi tetap 2; refund tetap 0. Tetap pada detail booking. HTTP POST 302 diikuti halaman hasil; penilaian berdasarkan UI dan data, bukan kode HTTP saja.

| Pemeriksaan | Sebelum | Sesudah |
|---|---|---|
| Status booking | confirmed | confirmed |
| Status pembayaran | paid | paid |
| Reservasi booking | 2 | 2 |
| Refund booking | 0 | 0 |

Panjang input di browser: 4; panjang yang benar-benar dikirim: 4; CSRF sah hadir.

[Data pengamatan lengkap](result.json)

## Input sebelum submit

![Input](01-input.png)

## Hasil sesudah submit

![Hasil](02-result.png)
