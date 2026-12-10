/// <reference types="cypress" />

// =========================================================================
// TC-AUTH-01 - Autentikasi Pelanggan CourtBook (FR-AUTH-01 / RQ-001, RQ-002)
// Tujuan   : Memverifikasi halaman login, penolakan kredensial salah,
//            dan keberhasilan login akun demo pelanggan ke /bookings.
// Prasyarat: Server lokal CourtBook berjalan di http://127.0.0.1:8000
//            dan akun demo pelanggan@courtbook.test tersedia.
// Jalankan : npx cypress run --spec cypress/e2e/tc-auth-01.cy.js
// =========================================================================

const CUSTOMER_EMAIL = 'pelanggan@courtbook.test';
const CUSTOMER_PASSWORD = 'CourtBook123!';
const WRONG_PASSWORD = 'SalahPassword999!';

describe('TC-AUTH-01 - Autentikasi Pelanggan CourtBook', () => {
    beforeEach(() => {
        cy.viewport(1440, 900);
    });

    it('1. Pelanggan membuka halaman login dan melihat form email serta kata sandi.', () => {
        cy.visit('/login');
        cy.get('#login-title').should('be.visible').and('contain.text', 'Masuk untuk main.');
        cy.get('input[name="email"]').should('be.visible');
        cy.get('input[name="password"]').should('be.visible');
        cy.get('button[type="submit"].sports-login-submit').should('be.visible');
        cy.screenshot('TC-AUTH-01-01-login-page');
    });

    it('2. Pelanggan gagal masuk dengan kata sandi salah dan melihat pesan error autentikasi.', () => {
        cy.visit('/login');
        cy.get('input[name="email"]').type(CUSTOMER_EMAIL);
        cy.get('input[name="password"]').type(WRONG_PASSWORD, { log: false });
        cy.get('button[type="submit"].sports-login-submit').click();

        cy.url().should('include', '/login');
        cy.get('.field-error, .notice').should('be.visible');
        cy.screenshot('TC-AUTH-01-02-login-invalid');
    });

    it('3. Pelanggan masuk dengan akun demo pelanggan yang valid dan diarahkan ke daftar booking miliknya.', () => {
        cy.loginCustomer(CUSTOMER_EMAIL, CUSTOMER_PASSWORD);
        cy.url().should('include', '/bookings');
        cy.get('h1').should('be.visible');
        cy.screenshot('TC-AUTH-01-03-login-success');
    });
});
