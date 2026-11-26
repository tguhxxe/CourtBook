# Draf GitHub Issue Modul 4

Tujuan publikasi: https://github.com/tguhxxe/CourtBook

Status: belum dipublikasikan. Pemeriksaan persetujuan otomatis menolak pembuatan Issue karena isi proyek akan dikirim ke repository eksternal. Draf ini disiapkan untuk ditinjau sebelum publikasi; tidak ada Issue URL yang diklaim sudah tersedia.

## Judul Issue

Modul 4 Lab Session — White-box testing pembatalan booking Pelanggan

## Isi Issue yang akan diterbitkan

Implementasi Lab Session Modul 4 SQA untuk fitur FS-008 Pembatalan booking pada CourtBook.

Dasar pengujian: Test Plan dan TDS/TTM CourtBook RQ-017–RQ-019, TCond-050–TCond-056, CI-031–CI-035; BR-10 dan BR-12.

- [x] Unit test canCancel mencakup unpaid, partial/full, status terminal, batas 24 jam ±1 detik, dan konfigurasi cancel_hours.
- [x] Unit test policy mencakup pemilik, pelanggan lain, dan admin.
- [x] Stub untuk kegagalan terkontrol dan Mock untuk delegasi tepat sekali serta larangan pemanggilan oleh non-pemilik.
- [x] Integration test SQLite :memory: untuk pelepasan slot, nominal refund, penolakan atomik, pembatalan berulang, dan endpoint HTTP.
- [x] Pola Arrange–Act–Assert dengan assertion data, status, dan interaksi.
- [x] 28 tes Lab Session / 89 assertion lulus; regresi 119 tes / 426 assertion lulus pada 26 November 2026 WIB.
- [x] PHPUnit/Xdebug: canCancel line 1/1 (100%), branch 7/8 (87,5%). Metrik khusus method, bukan seluruh aplikasi.
- [ ] Tautkan commit khusus implementasi testing setelah branch dipublikasikan.
- [ ] Tautkan laporan Word dan bukti pengujian.

Kode produksi tidak diubah. Integration testing digunakan untuk BookingService yang bergantung pada transaksi dan static Eloquent; logika keputusan dan controller tetap diuji secara terisolasi.

## Berkas yang akan dipublikasikan

Tiga berkas tests/LabSession, phpunit.lab.xml, penambahan suite pada phpunit.xml, scripts/test-lab-session.ps1, scripts/lab-coverage-filter.php, scripts/lab-coverage-summary.php, docs/lab-session.md, draf ini, dan bukti docs/evidence/lab-session. Laporan akhir berada di output/documents/White Box Testing CourtBook.docx.

Branch tujuan: codex/testing-modul4. Tidak menyertakan .env, database aplikasi, vendor, node_modules, atau DLL Xdebug.
