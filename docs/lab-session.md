# Lab Session Modul 4 CourtBook

Praktikan: Teguh Setia, NIM 202310370311061, Kelas B. Tanggal eksekusi: 26 November 2026 WIB. Fitur: FS-008 Pembatalan booking Pelanggan. Dasar: Test Plan, TDS/TTM RQ-017–RQ-019, TCond-050–056 dan CI-031–035; BR-10 dan BR-12. Tidak mengubah kode produksi.

## Hasil eksekusi

| Kelompok | Tes | Assertion | Status |
|---|---:|---:|---|
| Unit keputusan dan policy | 15 | 35 | Lulus |
| Controller dengan Stub dan Mock | 3 | 7 | Lulus |
| Integration service dan HTTP | 10 | 47 | Lulus |
| Total Lab Session | 28 | 89 | Lulus |
| Regresi seluruh proyek termasuk Lab Session | 119 | 426 | Lulus |

Bukti sumber: [JUnit Lab](evidence/lab-session/phpunit.xml), [hasil per test](evidence/lab-session/test-output.txt), [JUnit regresi](evidence/lab-session/regression.xml), [hasil regresi](evidence/lab-session/regression-output.txt). Runtime aktual PHP 8.4.26, PHPUnit 11.5.57, Xdebug 3.5.3, Windows dan SQLite :memory:. Waktu domain dibekukan pada 26 November 2026 pukul 10.00 WIB melalui fasilitas time travel Laravel.

## Ruang lingkup dan alasan integration testing

`Booking::canCancel()` dan `BookingPolicy::cancel()` diuji menggunakan model yang tidak disimpan. Controller dipanggil langsung dengan service pengganti sehingga tidak menjalankan SQL. Tes tetap menggunakan bootstrap Laravel untuk config, Gate, session, dan autentikasi.

`BookingService::cancel()` memakai transaksi DB, `fresh()`, query Reservation, RefundRequest dan expireLocked. Integration testing dengan RefreshDatabase dan SQLite in-memory dipilih untuk membuktikan perubahan lintas tabel dan rollback, tanpa merekayasa ulang seluruh Eloquent sebagai mock. Ini sesuai pengecualian modul untuk dependensi yang saling terikat. Tidak memakai database operasional atau payment gateway.

## Kasus uji

| ID | Masukan / kondisi | Hasil yang diverifikasi |
|---|---|---|
| U01–U02 | Held/confirmed unpaid, mulai +1 jam | canCancel true; method keputusan tidak melakukan expire |
| U03–U05 | Partial, mulai +24 jam +1 detik / tepat / -1 detik | true / true / false |
| U06–U07 | Paid penuh tepat 24 jam / kurang 1 detik | true / false |
| U08–U09 | Expired unpaid / cancelled paid | false |
| U10 | Held paid, kurang 24 jam | false |
| U11 | cancel_hours 12, tepat 12 jam | true, memakai konfigurasi |
| P01–P04 | Customer owner / customer lain / admin owner / admin lain | true / false / false / false |
| D01 | Authorized controller + Mock | cancel tepat sekali dengan objek booking yang sama; redirect dan flash sukses |
| D02 | Controller + RejectingCancellationStub | ValidationException predetermined diteruskan; tidak ada flash sukses |
| D03 | Customer bukan pemilik + Mock | AuthorizationException; cancel tidak dipanggil |
| I01 | Unpaid cancellation | cancelled, seluruh 2 slot lepas, tanpa refund |
| I02 | Partial Rp100.000, alasan null | Refund requested Rp100.000, alasan default |
| I03 | Paid penuh Rp200.000, alasan custom | Refund requested Rp200.000, alasan dipertahankan |
| I04 | Unpaid dengan permintaan refund | Ditolak; booking/slot tidak berubah, tanpa refund |
| I05 | Partial satu detik setelah deadline cancel | Ditolak; seluruh state tidak berubah |
| I06–I07 | Status cancelled / expired | Ditolak; tanpa refund tambahan |
| I08 | Paid tepat 24 jam kemudian cancel berulang | Pertama diterima, kedua ditolak, hanya satu refund |
| I09 | HTTP pemilik | Redirect, flash sukses, cancelled, slot terlepas |
| I10 | HTTP pelanggan lain | 403, status held dan 2 slot tetap, tanpa refund |

Semua tes menggunakan Arrange–Act–Assert. Pada test exception, assertion ekspektasi disiapkan sebelum Act; Mockery memverifikasi expectation ketika teardown.

## Test Double

1. **Stub** `RejectingCancellationStub`: implementasi cancel mengeluarkan ValidationException tetap. Dipilih untuk memeriksa jalur gagal controller tanpa SQL/transaksi. Assertion memeriksa pesan kesalahan dan ketiadaan flash sukses, bukan jumlah panggilan.
2. **Mock** `Mockery::mock(BookingService::class)`: expectation once/with dan shouldNotReceive memverifikasi kontrak delegasi dan pembatasan akses sebelum mutasi. Menggantikan service nyata sehingga tidak mengubah booking atau refund.

Keduanya berada dalam tests/LabSession/BookingCancellationDoubleTest.php. Model fixture adalah objek data; tidak diklaim sebagai Fake repository atau jenis Test Double tambahan.

## Coverage

| Method / cakupan | Statement/line | Branch Xdebug | Path Xdebug |
|---|---:|---:|---:|
| Booking::canCancel | 1/1 = 100% | 7/8 = 87,50% | 3/6 = 50% |
| BookingPolicy::pay | 1/1 = 100% | 3/3 = 100% | 2/2 = 100% |
| BookingPolicy::cancel | 1/1 = 100% | 1/1 = 100% | 1/1 = 100% |
| BookingController::cancel | 3/3 = 100% | 1/1 = 100% | 1/1 = 100% |
| BookingService::cancel | 12/12 = 100% | Lihat catatan closure | Lihat catatan closure |
| Empat berkas sumber lengkap | 46/84 = 54,76% | 19/47 = 40,43% | 13/35 = 37,14% |

Sumber angka: [coverage-summary.json](evidence/lab-session/coverage-summary.json), [laporan PHPUnit](evidence/lab-session/coverage.txt), [Clover](evidence/lab-session/clover.xml), dan [HTML bawaan](evidence/lab-session/coverage/index.html).

Statement pada laporan Clover dihitung per executable line. `canCancel` merupakan satu return expression; 100% statement saja tidak membuktikan seluruh operand boolean teruji. Angka branch Xdebug merupakan blok/opcode runtime, berbeda dari menghitung True/False kondisi source. Branch 7/8 dan path 3/6 dilaporkan apa adanya; tidak mengklaim seluruh branch/path telah tercakup. Branch method service yang ditampilkan 1/1 hanya wrapper; keputusan di dalam closure transaksi tidak boleh disimpulkan 100% dari angka itu.

Sebagai pemetaan source, tiga keputusan `if` pada closure cancel memiliki outcome berikut: refund nonnull dan unpaid (True I04; False I01/I02/I03), `!canCancel()` (True I05/I06/I07 dan pengulangan I08; False I01/I02/I03/I08), serta `paid_amount` (True I02/I03/I08; False I01). Keenam outcome if terwakili. Alasan default/custom pada `??` diperiksa oleh I02/I03. Ini analisis source untuk mendukung Lab Session, bukan pengganti laporan branch runtime.

Coverage rendah pada empat berkas lengkap mencakup method di luar fitur ini, seperti index/show/store, relasi Booking, dan maintenance. Tidak mengklaim angka tersebut sebagai coverage seluruh CourtBook. Tidak ada target minimum persentase yang ditetapkan soal Lab Session.

## Menjalankan ulang

```powershell
./scripts/test-lab-session.ps1
./scripts/test-lab-session.ps1 -XdebugPath 'C:/path/php_xdebug-3.5.3-8.4-ts-vs17-x86_64.dll'
./scripts/php.ps1 vendor/bin/phpunit
./scripts/php.ps1 vendor/bin/pint --test tests/LabSession scripts/lab-coverage-filter.php scripts/lab-coverage-summary.php
```

DLL Xdebug yang digunakan diunduh dari [situs resmi Xdebug](https://xdebug.org/download). SHA256 B9C79CAEC87F2B289DF4B7BFA64B64F01C97956C9AC7DDB936302B79AEC65CDA. DLL disimpan di folder sementara sesi, tidak di-commit, tidak mengubah php.ini. Path pengukuran dibatasi sebelum autoload melalui scripts/lab-coverage-filter.php menggunakan realpath untuk Windows. phpunit.lab.xml membatasi laporan pada empat berkas sumber; phpunit.xml juga memasukkan suite ini dalam regresi biasa.

## Git dan GitHub

Branch kerja: codex/testing-modul4. Implementasi tes tersedia pada [commit khusus pengujian 44ccb87](https://github.com/tguhxxe/CourtBook/commit/44ccb871ba40ba7d09f9a967c764b35c4622eb85). [GitHub Issue #1](https://github.com/tguhxxe/CourtBook/issues/1) sudah dibuat oleh praktikan untuk mendokumentasikan cakupan, hasil, dan bukti pengujian. Kedua tautan diverifikasi pada 26 November 2026 WIB dan dimasukkan sebagai hyperlink ke laporan Word output/documents/White Box Testing CourtBook.docx. Laporan tetap delapan halaman dan sudah diperiksa tampilannya. Draf lab-session-github-issue.md disimpan sebagai riwayat persiapan; status publikasi pada draf tersebut telah digantikan oleh catatan ini.