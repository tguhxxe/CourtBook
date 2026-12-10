import { defineConfig } from 'cypress';

export default defineConfig({
    e2e: {
        baseUrl: 'http://127.0.0.1:8000',
        viewportWidth: 1440,
        viewportHeight: 900,
        defaultCommandTimeout: 8000,
        video: true,
        screenshotsFolder: 'cypress/screenshots',
        videosFolder: 'cypress/videos',
        specPattern: 'cypress/e2e/**/*.cy.js',
        setupNodeEvents(on, config) {
            return config;
        },
    },
});
