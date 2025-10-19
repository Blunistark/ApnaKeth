// Simple logger utility
const logger = {
    info: (message, data) => {
        const timestamp = new Date().toISOString();
        console.log(`[${timestamp}] INFO: ${message}`, data || '');
    },
    error: (message, error) => {
        const timestamp = new Date().toISOString();
        console.error(`[${timestamp}] ERROR: ${message}`, error || '');
    },
    warn: (message, data) => {
        const timestamp = new Date().toISOString();
        console.warn(`[${timestamp}] WARN: ${message}`, data || '');
    },
    debug: (message, data) => {
        const timestamp = new Date().toISOString();
        if (process.env.DEBUG) {
            console.log(`[${timestamp}] DEBUG: ${message}`, data || '');
        }
    }
};

module.exports = logger;
