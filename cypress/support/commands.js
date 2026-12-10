Cypress.Commands.add('loginCustomer', (email, password) => {
    cy.visit('/login');
    cy.get('input[name="email"]').clear().type(email);
    cy.get('input[name="password"]').clear().type(password, { log: false });
    cy.get('button[type="submit"].sports-login-submit').click();
    cy.url().should('include', '/bookings');
});
