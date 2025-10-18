const bcrypt = require('bcrypt');
const jwt = require('jsonwebtoken');
const { userPool } = require('../config/database');

class AuthController {
    async register(req, res) {
        const { email, password, name, phone, location, farm_size, primary_crop_types } = req.body;

        try {
            // Check if user exists
            const existingUser = await userPool.query('SELECT * FROM users WHERE email = $1', [email]);
            if (existingUser.rows.length > 0) {
                return res.status(409).json({ error: 'User already exists' });
            }

            const hashedPassword = await bcrypt.hash(password, 12);
            const client = await userPool.connect();
            
            try {
                await client.query('BEGIN');
                
                // Create user
                const userResult = await client.query(
                    'INSERT INTO users (email, password_hash, name, phone) VALUES ($1, $2, $3, $4) RETURNING user_id',
                    [email, hashedPassword, name, phone]
                );
                const userId = userResult.rows[0].user_id;

                // Create farmer profile
                const farmerResult = await client.query(
                    'INSERT INTO farmer_profiles (user_id, location, farm_size, primary_crop_types) VALUES ($1, $2, $3, $4) RETURNING farmer_id',
                    [userId, location, farm_size, primary_crop_types]
                );
                const farmerId = farmerResult.rows[0].farmer_id;

                await client.query('COMMIT');
                
                res.status(201).json({ user_id: userId, farmer_id: farmerId, email });
            } catch (error) {
                await client.query('ROLLBACK');
                throw error;
            } finally {
                client.release();
            }
        } catch (error) {
            console.error('Registration error:', error);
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