const express = require('express');
const router = express.Router();
const authController = require('../controllers/authController');
const { validateRegistration, validateLogin } = require('../utils/validation');

// POST /register - Create farmer account
router.post('/register', validateRegistration, authController.register);

// POST /login - Returns JWT access + refresh tokens
router.post('/login', validateLogin, authController.login);

// POST /refresh - Get new access token
router.post('/refresh', authController.refresh);

// GET /me - Current user profile (requires auth)
router.get('/me', authController.getProfile);

module.exports = router;