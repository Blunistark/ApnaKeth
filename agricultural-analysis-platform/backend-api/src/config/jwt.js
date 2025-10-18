const jwt = require('jsonwebtoken');
const dotenv = require('dotenv');

dotenv.config();

const JWT_SECRET = process.env.JWT_SECRET || 'your-default-secret';
const JWT_ACCESS_EXPIRY = process.env.JWT_ACCESS_EXPIRY || '1h';
const JWT_REFRESH_EXPIRY = process.env.JWT_REFRESH_EXPIRY || '7d';

const generateAccessToken = (user) => {
    return jwt.sign(user, JWT_SECRET, { expiresIn: JWT_ACCESS_EXPIRY });
};

const generateRefreshToken = (user) => {
    return jwt.sign(user, JWT_SECRET, { expiresIn: JWT_REFRESH_EXPIRY });
};

const verifyToken = (token) => {
    return jwt.verify(token, JWT_SECRET);
};

module.exports = {
    generateAccessToken,
    generateRefreshToken,
    verifyToken
};