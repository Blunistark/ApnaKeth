const bcrypt = require('bcrypt');
const jwt = require('jsonwebtoken');
const { userPool } = require('../config/database');
const { v4: uuidv4 } = require('uuid');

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
            const userId = uuidv4();
            const farmerId = uuidv4();
            const client = await userPool.connect();
            
            try {
                await client.query('BEGIN');
                
                // Create user
                await client.query(
                    'INSERT INTO users (user_id, email, password_hash, name, phone) VALUES ($1, $2, $3, $4, $5)',
                    [userId, email, hashedPassword, name, phone]
                );

                // Create farmer profile
                await client.query(
                    'INSERT INTO farmer_profiles (farmer_id, user_id, location, farm_size, primary_crop_types) VALUES ($1, $2, $3, $4, $5)',
                    [farmerId, userId, location, farm_size, primary_crop_types || []]
                );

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
            const result = await userPool.query(
                `SELECT u.user_id, u.email, u.password_hash, u.name, u.phone,
                        f.farmer_id, f.location, f.farm_size, f.primary_crop_types
                 FROM users u
                 LEFT JOIN farmer_profiles f ON u.user_id = f.user_id
                 WHERE u.email = $1`,
                [email]
            );

            if (result.rows.length === 0) {
                return res.status(401).json({ error: 'Invalid credentials' });
            }

            const user = result.rows[0];
            const isValidPassword = await bcrypt.compare(password, user.password_hash);
            
            if (!isValidPassword) {
                return res.status(401).json({ error: 'Invalid credentials' });
            }

            const accessToken = jwt.sign(
                { user_id: user.user_id, farmer_id: user.farmer_id }, 
                process.env.JWT_SECRET, 
                { expiresIn: process.env.JWT_ACCESS_EXPIRY || '1h' }
            );
            const refreshToken = jwt.sign(
                { user_id: user.user_id }, 
                process.env.JWT_SECRET, 
                { expiresIn: process.env.JWT_REFRESH_EXPIRY || '7d' }
            );

            res.json({ accessToken, refreshToken, user: { 
                user_id: user.user_id, 
                farmer_id: user.farmer_id, 
                email: user.email, 
                name: user.name 
            }});
        } catch (error) {
            console.error('Login error:', error);
            res.status(500).json({ error: 'Login failed' });
        }
    }

    async refresh(req, res) {
        const { refreshToken } = req.body;

        if (!refreshToken) {
            return res.status(401).json({ error: 'Refresh token required' });
        }

        try {
            const decoded = jwt.verify(refreshToken, process.env.JWT_SECRET);
            
            const result = await userPool.query(
                `SELECT u.user_id, f.farmer_id 
                 FROM users u
                 LEFT JOIN farmer_profiles f ON u.user_id = f.user_id
                 WHERE u.user_id = $1`,
                [decoded.user_id]
            );

            if (result.rows.length === 0) {
                return res.status(404).json({ error: 'User not found' });
            }

            const user = result.rows[0];
            const accessToken = jwt.sign(
                { user_id: user.user_id, farmer_id: user.farmer_id }, 
                process.env.JWT_SECRET, 
                { expiresIn: process.env.JWT_ACCESS_EXPIRY || '1h' }
            );

            res.json({ accessToken });
        } catch (error) {
            console.error('Refresh token error:', error);
            res.status(403).json({ error: 'Invalid refresh token' });
        }
    }

    async getMe(req, res) {
        try {
            const result = await userPool.query(
                `SELECT u.user_id, u.email, u.name, u.phone, u.created_at,
                        f.farmer_id, f.location, f.farm_size, f.primary_crop_types
                 FROM users u
                 LEFT JOIN farmer_profiles f ON u.user_id = f.user_id
                 WHERE u.user_id = $1`,
                [req.user.user_id]
            );

            if (result.rows.length === 0) {
                return res.status(404).json({ error: 'User not found' });
            }

            const user = result.rows[0];
            res.json({
                user_id: user.user_id,
                email: user.email,
                name: user.name,
                phone: user.phone,
                created_at: user.created_at,
                farmer_profile: user.farmer_id ? {
                    farmer_id: user.farmer_id,
                    location: user.location,
                    farm_size: user.farm_size,
                    primary_crop_types: user.primary_crop_types
                } : null
            });
        } catch (error) {
            console.error('Get profile error:', error);
            res.status(500).json({ error: 'Failed to fetch user profile' });
        }
    }
}

module.exports = new AuthController();