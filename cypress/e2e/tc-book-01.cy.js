/// <reference types="cypress" />

// =========================================================================
// TC-BOOK-01 - Pembuatan dan Pembatalan Booking (FR-BOOK-01, FR-BOOK-02, FR-BOOK-03)
// Tujuan   : Memverifikasi alur end-to-end pelanggan memilih jadwal besok,
//            membuat booking (status Ditahan), lalu membatalkannya melalui
//            dialog konfirmasi agar slot kembali dilepas (clean state).
// Prasyarat: Server lokal CourtBook berjalan di http://127.0.0.1:8000,
//            akun demo pelanggan@courtbook.test aktif, dan ada slot kosong besok.
// Jalankan : npx cypress run --spec cypress/e2e/tc-book-01.cy.js
// =========================================================================

const CUSTOMER_EMAIL = 'pelanggan@courtbook.test';
const CUSTOMER_PASSWORD = 'CourtBook123!';

describe('TC-BOOK-01 - Pembuatan dan Pembatalan Booking Pelanggan', () => {
    beforeEach(() => {
        cy.viewport(1440, 900);
        cy.loginCustomer(CUSTOMER_EMAIL, CUSTOMER_PASSWORD);
    });

    it('1. Pelanggan memilih jadwal tersedia untuk besok, melihat ringkasan harga, membuat booking, lalu membatalkannya.', () => {
        // Langkah 1: Buka katalog dan pilih lapangan pertama
        cy.visit('/courts');
        cy.get('.home-court-grid a').first().click();
        cy.url().should('include', '/courts/');

        // Pilih shortcut tanggal "Besok" agar seluruh jam operasional tersedia
        cy.contains('.date-shortcuts a', 'Besok').click();
        cy.get('select[name="duration"]').select('1');

        // Pilih slot pertama yang tersedia (tidak disabled)
        cy.get('input[name="hour"][data-unavailable="false"]').first().check({ force: true });
        cy.get('[data-time-summary]').should('be.visible').and('not.contain.text', 'Pilih salah satu jam');
        cy.get('[data-price-total]').should('be.visible').and('contain.text', 'Rp');
        cy.screenshot('TC-BOOK-01-01-schedule-selected');

        // Langkah 2: Kirim form booking -> diarahkan ke halaman detail pesanan (held)
        cy.get('[data-booking-continue]').click();
        cy.url().should('match', /\/bookings\/\d+$/);
        cy.get('.order-code').should('be.visible').and('contain.text', 'Pesanan CB-');
        cy.get('.order-deadline').should('be.visible');
        cy.screenshot('TC-BOOK-01-02-booking-held');

        // Langkah 3: Batalkan booking melalui details + dialog konfirmasi (menjaga clean state)
        cy.contains('summary', 'Ingin membatalkan pesanan?').click();
        cy.get('form[data-confirm] button.danger-outline').click();
        cy.get('#confirm-dialog[open]').should('be.visible');
        cy.get('[data-dialog-accept]').click();

        cy.contains('Pesanan tidak aktif').should('be.visible');
        cy.screenshot('TC-BOOK-01-03-booking-cancelled');
    });
});
