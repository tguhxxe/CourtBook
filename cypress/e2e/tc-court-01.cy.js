/// <reference types="cypress" />

// =========================================================================
// TC-COURT-01 - Pencarian & Filter Katalog Lapangan (FR-COURT-01 / RQ-007..009)
// Tujuan   : Memverifikasi katalog lapangan, filter jenis olahraga,
//            kondisi pencarian kosong, dan tombol reset filter.
// Prasyarat: Server lokal CourtBook berjalan di http://127.0.0.1:8000
//            dengan data lapangan default (Tennis & Mini Soccer).
// Jalankan : npx cypress run --spec cypress/e2e/tc-court-01.cy.js
// =========================================================================

describe('TC-COURT-01 - Pencarian dan Filter Katalog Lapangan', () => {
    beforeEach(() => {
        cy.viewport(1440, 900);
    });

    it('1. Pengunjung membuka katalog lapangan dan melihat daftar lapangan aktif beserta kontrol pencarian.', () => {
        cy.visit('/courts');
        cy.get('#catalog-title').should('be.visible').and('contain.text', 'Pilih lapanganmu.');
        cy.get('input[name="q"]').should('be.visible');
        cy.get('select[name="sport"]').should('be.visible');
        cy.get('.home-court-grid').should('be.visible');
        cy.screenshot('TC-COURT-01-01-catalog');
    });

    it('2. Pengunjung memfilter lapangan berdasarkan olahraga Tenis dan melihat hasil lapangan tenis.', () => {
        cy.visit('/courts');
        cy.get('select[name="sport"]').select('tennis');
        cy.get('form.catalog-filters button[type="submit"]').click();

        cy.url().should('include', 'sport=tennis');
        cy.get('#catalog-results-title').should('be.visible');
        cy.get('.home-court-grid').should('contain.text', 'Tennis');
        cy.screenshot('TC-COURT-01-02-filter-tennis');
    });

    it('3. Pengunjung mencari nama lapangan yang tidak ada, melihat status kosong, lalu mereset filter.', () => {
        cy.visit('/courts');
        cy.get('input[name="q"]').type('LapanganTidakAdaXYZ');
        cy.get('form.catalog-filters button[type="submit"]').click();

        cy.get('.catalog-empty').should('be.visible').and('contain.text', 'Lapangan tidak ditemukan');
        cy.screenshot('TC-COURT-01-03-empty-search');

        cy.get('a.catalog-reset').click();
        cy.url().should('match', /\/courts$/);
        cy.get('.home-court-grid').should('be.visible');
    });
});
