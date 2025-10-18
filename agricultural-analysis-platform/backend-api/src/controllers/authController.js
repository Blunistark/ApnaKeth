const bcrypt = require('bcrypt');
const jwt = require('jsonwebtoken');
const User = require('../models/User');
const FarmerProfile = require('../models/FarmerProfile');

class AuthController {
    async register(req, res) {
        const { email, password, name, phone } = req.body;

        try {
            const hashedPassword = await bcrypt.hash(password, 12);
            const user = await User.create({ email, password_hash: hashedPassword, name, phone });
            res.status(201).json({ user_id: user.user_id, email: user.email });
        } catch (error) {
            res.status(500).json({ error: 'User registration failed' });
        }
    }

    async login(req, res) {
        const { email, password } = req.body;

        try {
            const user = await User.findOne({ where: { email } });
            if (!user || !(await bcrypt.compare(password, user.password_hash))) {
                return res.status(401).json({ error: 'Invalid credentials' });
            }

            const accessToken = jwt.sign({ user_id: user.user_id }, process.env.JWT_SECRET, { expiresIn: process.env.JWT_ACCESS_EXPIRY });
            const refreshToken = jwt.sign({ user_id: user.user_id }, process.env.JWT_SECRET, { expiresIn: process.env.JWT_REFRESH_EXPIRY });

            res.json({ accessToken, refreshToken });
        } catch (error) {
            res.status(500).json({ error: 'Login failed' });
        }
    }

    async refresh(req, res) {
        const { refreshToken } = req.body;

        if (!refreshToken) {
            return res.sendStatus(401);
        }

        jwt.verify(refreshToken, process.env.JWT_SECRET, (err, user) => {
            if (err) return res.sendStatus(403);

            const accessToken = jwt.sign({ user_id: user.user_id }, process.env.JWT_SECRET, { expiresIn: process.env.JWT_ACCESS_EXPIRY });
            res.json({ accessToken });
        });
    }

    async getMe(req, res) {
        try {
            const user = await User.findByPk(req.user.user_id, {
                include: [{ model: FarmerProfile }]
            });
            res.json(user);
        } catch (error) {
            res.status(500).json({ error: 'Failed to fetch user profile' });
        }
    }
}

module.exports = new AuthController();