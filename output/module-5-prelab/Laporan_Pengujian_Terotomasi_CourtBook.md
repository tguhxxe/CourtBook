# Dokumen Laporan Pengujian Terotomasi (Automated Testing Report)

**CourtBook**  
**Praktikan:** Teguh Setia (202310370311061) — Kelas B

---

## Daftar Istilah

| Istilah | Kepanjangan dan Arti |
|---|---|
| **SUT** | System Under Test, yaitu aplikasi atau sistem yang sedang diuji. |
| **APK** | Android Package, format berkas aplikasi Android yang dapat dipasang dan dijalankan pada perangkat atau emulator. |
| **API** | Application Programming Interface, antarmuka yang memungkinkan dua sistem perangkat lunak saling berkomunikasi. |
| **SDK** | Software Development Kit, kumpulan alat dan pustaka yang dipakai untuk mengembangkan atau menguji aplikasi pada suatu platform. |
| **UI** | User Interface, tampilan dan elemen yang berinteraksi langsung dengan pengguna. |
| **BVA** | Boundary Value Analysis, teknik pengujian yang berfokus pada nilai di tepi rentang yang valid, dibahas rinci pada Modul 3. |
| **EP** | Equivalence Partitioning, teknik pengujian yang mengelompokkan nilai input ke dalam partisi yang diperlakukan sama, dibahas rinci pada Modul 3. |

---

# BAGIAN A: PENGUJIAN WEB DENGAN CYPRESS (COURTBOOK)

## 1. Identitas Pengujian

| Bidang | Detail |
|---|---|
| **Report ID** | AUTO-COURTBOOK-WEB-MOD5-01 |
| **Nama Aplikasi** | CourtBook (Aplikasi Booking Lapangan Tenis & Mini Soccer) |
| **Platform** | Web |
| **Tool Wajib** | Cypress |
| **Nama Praktikan** | Teguh Setia (202310370311061) |
| **Tanggal Eksekusi** | 2026-12-10 |
| **Versi SUT** | Aplikasi web lokal Laravel 12 di `http://127.0.0.1:8000` |
| **Tautan Google Drive (dokumen dan bukti)** | https://drive.google.com/drive/folders/11ls-fn9SioHEG28wk0k7sgcAeYI2kizX?usp=sharing |
| **Tautan Rekaman YouTube (unlisted)** | https://youtu.be/rYlmbc3HlCA?si=3fRQy3FHLbz8YxLf |
| **Tautan Repository (kode sumber)** | https://github.com/tguhxxe/CourtBook.git |

CourtBook adalah aplikasi web booking lapangan olahraga (tenis dan mini soccer) berbasis Laravel 12 dan SQLite yang berjalan secara lokal. Karena test suite ini mengakses server lokal `http://127.0.0.1:8000`, seluruh pengujian bergantung pada ketersediaan server lokal yang sedang aktif sebelum `npx cypress run` dijalankan.

---

## 2. Environment dan Kesiapan

| Komponen | Versi atau Nilai | Status | Bukti atau Catatan |
|---|---|---|---|
| **Sistem Operasi** | Windows 11 64-bit | Siap | Sesuai perangkat praktikan |
| **Node.js dan npm** | Node.js `v26.13.1`, npm `12.2.3` | Siap | Diverifikasi dengan `node --version` dan `npm --version` (`01-tool-verification.jpg`) |
| **Cypress** | `16.5.1` (terinstal lewat `npm install -D cypress`) | Siap | `npx cypress --version` & `npx cypress verify` berhasil tanpa error (`01-tool-verification.jpg`) |
| **Browser** | Edge `158` (headless) | Siap | Terpasang dan terdeteksi oleh Cypress (`npx cypress run --browser edge`) |
| **SUT** | `http://127.0.0.1:8000` | Live (Lokal) | Endpoint `/up` mengembalikan HTTP 200 sebelum eksekusi |
| **Dependency lain** | Laravel 12, SQLite lokal, akun demo `pelanggan@courtbook.test` | Siap | Data lapangan dan akun demo tersedia di database lokal |

---

## 3. Daftar Skenario yang Diotomasi

Setiap baris berikut adalah satu *test scenario* yang menghadap pengguna pada aplikasi **CourtBook**, ditulis sebagai *precondition* dan satu *expected result*, sebelum diterjemahkan menjadi *test case* pada skrip Cypress.

| No | Fitur dan Skenario | Precondition | Expected Result | File Script |
|---|---|---|---|---|
| 1 | `TC-AUTH-01`: Pelanggan membuka halaman login dan melihat form email serta kata sandi | Halaman `/login` dibuka lewat `cy.visit('/login')` | Judul memuat `"Masuk untuk main."`, input `email`, `password`, dan tombol submit terlihat | `cypress/e2e/tc-auth-01.cy.js` |
| 2 | `TC-AUTH-01`: Pelanggan gagal masuk dengan kata sandi salah dan melihat pesan error autentikasi | Halaman `/login` terbuka dengan akun demo dan kata sandi salah | URL tetap di `/login` dan pesan error `.field-error` / `.notice` terlihat | `cypress/e2e/tc-auth-01.cy.js` |
| 3 | `TC-AUTH-01`: Pelanggan masuk dengan akun demo pelanggan yang valid dan diarahkan ke daftar booking miliknya | Halaman `/login` terbuka dengan kredensial valid `pelanggan@courtbook.test` | Pengguna diarahkan ke `/bookings` dan heading halaman terlihat | `cypress/e2e/tc-auth-01.cy.js` |
| 4 | `TC-COURT-01`: Pengunjung membuka katalog lapangan dan melihat daftar lapangan aktif beserta kontrol pencarian | Halaman `/courts` dibuka lewat `cy.visit('/courts')` | Judul `"Pilih lapanganmu."`, input pencarian `q`, filter `sport`, dan grid lapangan terlihat | `cypress/e2e/tc-court-01.cy.js` |
| 5 | `TC-COURT-01`: Pengunjung memfilter lapangan berdasarkan olahraga Tenis dan melihat hasil lapangan tenis | Katalog `/courts` terbuka dan `sport=tennis` dipilih | URL memuat `sport=tennis` dan daftar menampilkan lapangan Tennis | `cypress/e2e/tc-court-01.cy.js` |
| 6 | `TC-COURT-01`: Pengunjung mencari nama lapangan yang tidak ada, melihat status kosong, lalu mereset filter | Katalog `/courts` terbuka dan kata kunci acak dimasukkan | Muncul pesan `"Lapangan tidak ditemukan"`, lalu tombol reset mengembalikan ke `/courts` | `cypress/e2e/tc-court-01.cy.js` |
| 7 | `TC-BOOK-01`: Pelanggan memilih jadwal tersedia untuk besok, melihat ringkasan harga, membuat booking, lalu membatalkannya | Pelanggan sudah login (`cy.loginCustomer`) dan memilih lapangan pertama untuk tanggal besok | Ringkasan harga muncul, booking terbuat (`Pesanan CB-...` status ditahan), lalu dibatalkan via `#confirm-dialog` hingga tampil `"Pesanan tidak aktif"` | `cypress/e2e/tc-book-01.cy.js` |

---

## 4. Detail Script dan Bukti

Seluruh tujuh skenario terbagi dalam 3 file spec di folder `cypress/e2e/` (`tc-auth-01.cy.js`, `tc-court-01.cy.js`, dan `tc-book-01.cy.js`), didukung oleh `cypress.config.js` dan custom command `cy.loginCustomer()` di `cypress/support/commands.js`. Setiap blok `it(...)` diberi nomor urut agar output runner terbaca berurutan, memakai locator stabil (`name`, `id`, `data-*`), assertion eksplisit, serta `cy.screenshot(...)` untuk dokumentasi state aplikasi. Pada `tc-book-01.cy.js`, booking yang dibuat langsung dibatalkan kembali di akhir tes agar slot tetap bersih (*clean state*) dan skrip bersifat *reproducible*.

* **Gambar 4.1 Verifikasi Environment dan Tool:** `output/module-5-prelab/evidence/01-tool-verification.jpg`
* **Gambar 4.2 Script Lengkap:** `cypress/e2e/tc-auth-01.cy.js`, `cypress/e2e/tc-court-01.cy.js`, dan `cypress/e2e/tc-book-01.cy.js`
* **Gambar 4.3 Bukti Halaman Aplikasi (Screenshots Cypress):** `cypress/screenshots/tc-auth-01.cy.js/*.png`, `cypress/screenshots/tc-court-01.cy.js/*.png`, `cypress/screenshots/tc-book-01.cy.js/*.png`
* **Gambar 4.4 Keluaran `npx cypress run --browser edge`:** `output/module-5-prelab/evidence/cypress-run-output.txt` dan rekaman YouTube `https://youtu.be/rYlmbc3HlCA?si=3fRQy3FHLbz8YxLf`

---

## 5. Ringkasan Hasil Eksekusi

| No | Actual Result | Status | Durasi |
|---|---|---|---|
| 1 | Halaman login terbuka; judul, input email, password, dan tombol Masuk terlihat | Pass | 1570ms |
| 2 | Login dengan sandi salah ditolak, tetap di `/login`, dan pesan error tampil | Pass | 2340ms |
| 3 | Login dengan akun demo valid berhasil dan diarahkan ke `/bookings` | Pass | 2224ms |
| 4 | Katalog `/courts` terbuka bersama input pencarian `q`, filter `sport`, dan grid lapangan | Pass | 1175ms |
| 5 | Filter `sport=tennis` diterapkan dan menampilkan lapangan Tennis | Pass | 1546ms |
| 6 | Pencarian nama tidak ada menampilkan `"Lapangan tidak ditemukan"` dan reset kembali ke `/courts` | Pass | 1849ms |
| 7 | Jadwal besok dipilih, booking terbuat (`Pesanan CB-...`), lalu dibatalkan via dialog konfirmasi hingga `"Pesanan tidak aktif"` | Pass | 7423ms |

Total durasi run: **18 detik** (`tc-auth-01.cy.js` 6s, `tc-book-01.cy.js` 7s, `tc-court-01.cy.js` 4s). **7 dari 7 test lulus** (`0` failing, `0` pending, `0` skipped).

---

## 6. Analisis Kegagalan dan Perbaikan

Tidak ada kegagalan pada run final; ketujuh skenario lulus seluruhnya terhadap server lokal CourtBook di `http://127.0.0.1:8000`.

Catatan perbaikan selama penyiapan skrip:
1. Pada run awal dengan Cypress `16.5.1`, muncul peringatan konfigurasi `allowCypressEnv` di `cypress.config.js` karena opsi tersebut sudah dihapus di Cypress v16. Opsi tersebut telah dihapus dari `cypress.config.js` sehingga eksekusi ulang berjalan bersih tanpa warning.
2. Risiko yang perlu diperhatikan untuk eksekusi berikutnya: apabila server lokal `http://127.0.0.1:8000` belum dijalankan, seluruh test akan gagal serentak saat `cy.visit()`. Selain itu, fitur pembayaran Midtrans Sandbox belum dikonfigurasi dengan kredensial live pada environment lokal, sehingga alur booking berhenti pada status `held` dan pembatalan mandiri.

---

## 7. Perbandingan Manual dan Otomatis

| Aspek | Manual | Terotomasi |
|---|---|---|
| **Waktu run pertama** | Sekitar 5–7 menit untuk login, cek katalog/filter, buat booking, dan batalkan manual | Sekitar 25 menit untuk instalasi Cypress, konfigurasi, dan penulisan 3 file spec |
| **Waktu rerun** | Sekitar 5–7 menit lagi setiap kali regresi diulang | Sekitar **18 detik** dengan `npx cypress run --browser edge` |
| **Konsistensi** | Bergantung pada ketelitian tester mengisi form dan memilih slot tiap kali uji | Konsisten, deterministik, dan menjaga *clean state* (slot otomatis dilepas kembali) |
| **Kebutuhan pemeliharaan** | Memperbarui langkah uji pada dokumen manual | Perlu memperbarui locator/skrip jika markup Blade atau aturan bisnis (`lead_hours`, `hold_minutes`) berubah |

---

## 8. Kesimpulan dan Rekomendasi

Suite Cypress ini membuktikan bahwa tiga alur utama Pelanggan pada **CourtBook** (`TC-AUTH-01`, `TC-COURT-01`, dan `TC-BOOK-01`) berjalan sesuai ketentuan dengan hasil **7/7 passing** dalam 18 detik secara *reproducible*.

**Rekomendasi untuk pengembangan berikutnya:**
1. Tambahkan skenario pengujian untuk registrasi akun baru, profil pengguna, dan alur pembayaran/refund apabila kredensial Midtrans Sandbox sudah diaktifkan.
2. Pertahankan pola *cleanup* (pembatalan booking di akhir tes) atau reset database uji agar suite tetap aman dijalankan berulang kali.

Dokumen ini beserta tautan Google Drive dan tautan rekaman YouTube wajib diunggah ke **ILAB paling lambat H-1** sebelum jadwal Lab Session.
