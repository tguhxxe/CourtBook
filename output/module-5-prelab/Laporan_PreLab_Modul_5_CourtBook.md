# Laporan Pre-Lab Modul 5 — Automated Testing (CourtBook)

**Mata Kuliah:** Software Quality Assurance (SQA) — Modul 5 (Automated Testing)  
**Praktikan:** Teguh Setia (`202310370311061`) — Kelas B  
**Tanggal Eksekusi:** 10 Desember 2026  

---

## 1. Identitas Platform & System Under Test (SUT)

| Aspek | Keterangan |
|---|---|
| **Nama SUT** | CourtBook (Aplikasi Booking Lapangan Tenis & Mini Soccer) |
| **Platform** | **Web** (Laravel 12, Blade, Tailwind CSS v4, Vite, SQLite) |
| **Target URL** | `http://127.0.0.1:8000` |
| **Tool Otomasi Standar** | **Cypress** (sesuai ketentuan modul untuk proyek web) |

---

## 2. Verifikasi Lingkungan & Instalasi Tool (Pre-Lab Langkah 2)

Seluruh tool diinstal dan diverifikasi sebelum penulisan/eksekusi skrip:

| Tool / Komponen | Perintah Verifikasi | Hasil Aktual |
|---|---|---|
| Node.js | `node --version` | `v26.13.1` |
| npm | `npm --version` | `12.2.3` |
| Cypress | `npx cypress --version` | `16.5.1` (Electron `43.8.4`, Bundled Node `24.22.1`) |
| Verifikasi Binary Cypress | `npx cypress verify` | `Verified Cypress!` |
| Browser Target | `npx cypress run --browser edge` | `Edge 158 (headless)` |

---

## 3. Pemilihan & Derivasi Test Scenario (Pre-Lab Langkah 3)

Mengikuti metode 4 langkah pada Modul 5 Bagian 1.2 (*rough idea → narrow → one sentence → map to test case ID & script*), dipilih **3 alur utama Pelanggan** yang disetujui pada *Test Design Specification* CourtBook:

### Alur 1: `TC-AUTH-01` — Autentikasi Pelanggan (`FR-AUTH-01` / `RQ-001`, `RQ-002`)
* **Rough idea:** Memastikan pelanggan bisa masuk ke sistem dan ditolak jika sandi salah.
* **Narrowed & One-sentence Scenarios:**
  1. `1. Pelanggan membuka halaman login dan melihat form email serta kata sandi.`
  2. `2. Pelanggan gagal masuk dengan kata sandi salah dan melihat pesan error autentikasi.`
  3. `3. Pelanggan masuk dengan akun demo pelanggan yang valid dan diarahkan ke daftar booking miliknya.`
* **Mapping Script:** `cypress/e2e/tc-auth-01.cy.js`

### Alur 2: `TC-COURT-01` — Pencarian & Filter Katalog Lapangan (`FR-COURT-01`, `FR-COURT-02` / `RQ-007`..`RQ-009`)
* **Rough idea:** Memastikan pengunjung dapat mencari dan memfilter lapangan.
* **Narrowed & One-sentence Scenarios:**
  1. `1. Pengunjung membuka katalog lapangan dan melihat daftar lapangan aktif beserta kontrol pencarian.`
  2. `2. Pengunjung memfilter lapangan berdasarkan olahraga Tenis dan melihat hasil lapangan tenis.`
  3. `3. Pengunjung mencari nama lapangan yang tidak ada, melihat status kosong, lalu mereset filter.`
* **Mapping Script:** `cypress/e2e/tc-court-01.cy.js`

### Alur 3: `TC-BOOK-01` — Pembuatan & Pembatalan Booking (`FR-BOOK-01`, `FR-BOOK-02`, `FR-BOOK-03` / `RQ-010`..`RQ-019`)
* **Rough idea:** Memastikan pelanggan dapat memesan jadwal lapangan dan membatalkannya agar slot dilepas kembali.
* **Narrowed & One-sentence Scenario:**
  1. `1. Pelanggan memilih jadwal tersedia untuk besok, melihat ringkasan harga, membuat booking, lalu membatalkannya.`
* **Mapping Script:** `cypress/e2e/tc-book-01.cy.js`

---

## 4. Ringkasan Eksekusi Automated Suite (Pre-Lab Langkah 4 & 5)

Konfigurasi Cypress berada di `cypress.config.js` dengan `baseUrl: 'http://127.0.0.1:8000'`, viewport `1440x900`, serta perekaman screenshot dan video aktif.

| Spec File | Jumlah Test | Passing | Failing | Durasi | Status |
|---|---:|---:|---:|---:|---|
| `cypress/e2e/tc-auth-01.cy.js` | 3 | 3 | 0 | 11s | PASS |
| `cypress/e2e/tc-book-01.cy.js` | 1 | 1 | 0 | 11s | PASS |
| `cypress/e2e/tc-court-01.cy.js` | 3 | 3 | 0 | 5s | PASS |
| **Total** | **7** | **7** | **0** | **28s** | **ALL PASSED** |

Log lengkap eksekusi tersimpan di `output/module-5-prelab/evidence/cypress-run-output.txt`.

---

## 5. Bukti Eksekusi (Evidence)

* **Screenshot Verifikasi Tool (`output/module-5-prelab/evidence/`):**
  * `01-tool-verification.jpg` (`node --version`, `npm --version`, `npx cypress --version`)
* **Video End-to-End (YouTube Unlisted):**
  * https://youtu.be/rYlmbc3HlCA?si=3fRQy3FHLbz8YxLf
* **Screenshot per Langkah (`cypress/screenshots/`):**
  * `tc-auth-01.cy.js`: `TC-AUTH-01-01-login-page.png`, `TC-AUTH-01-02-login-invalid.png`, `TC-AUTH-01-03-login-success.png`
  * `tc-court-01.cy.js`: `TC-COURT-01-01-catalog.png`, `TC-COURT-01-02-filter-tennis.png`, `TC-COURT-01-03-empty-search.png`
  * `tc-book-01.cy.js`: `TC-BOOK-01-01-schedule-selected.png`, `TC-BOOK-01-02-booking-held.png`, `TC-BOOK-01-03-booking-cancelled.png`
* **Video Rekaman Cypress (`cypress/videos/`):**
  * `tc-auth-01.cy.js.mp4`
  * `tc-court-01.cy.js.mp4`
  * `tc-book-01.cy.js.mp4`

---

## 6. Analisis, Isolasi Data, Keterbatasan & Pemeliharaan

* **Isolasi & Clean State:** `tc-book-01.cy.js` selalu membatalkan booking berstatus `held` yang dibuat pada langkah akhir melalui dialog konfirmasi `#confirm-dialog` (`[data-dialog-accept]`), sehingga slot jam yang dipakai kembali dilepas dan pengujian dapat diulang (*reproducible*) tanpa mengotori jadwal.
* **Keterbatasan:**
  1. Integrasi pembayaran Midtrans Sandbox tidak dikonfigurasi dengan kredensial live pada environment lokal ini, sehingga alur checkout berhenti pada verifikasi status `held` dan batas waktu pembayaran.
  2. Pengujian Maestro (mobile) tidak dilakukan karena CourtBook merupakan aplikasi web.
* **Kebutuhan Pemeliharaan:** Skrip perlu diperbarui apabila terjadi perubahan atribut locator (`name`, `data-booking-continue`, `data-dialog-accept`), perubahan aturan bisnis (misalnya `lead_hours` atau `hold_minutes` di `config/courtbook.php`), atau perubahan kredensial akun demo.

---

## 7. Checklist Langkah Terakhir Praktikan (Upload ke ILAB H-1)

1. Rekam layar saat menjalankan `npx cypress run --browser edge` end-to-end (atau gunakan rekaman video dari `cypress/videos/`).
2. Unggah video rekaman ke YouTube sebagai **Unlisted**.
3. Masukkan tautan video YouTube dan isi laporan ini ke workbook/dokumen pengumpulan, lalu unggah ke **ILAB maksimal H-1 sebelum Lab Session**.
