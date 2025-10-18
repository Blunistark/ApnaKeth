const { userPool } = require('../config/database');
const { v4: uuidv4 } = require('uuid');

// Create a new farmer profile
exports.createFarmerProfile = async (req, res) => {
    try {
        const { location, farm_size, primary_crop_types } = req.body;
        const farmer_id = uuidv4();
        
        const result = await userPool.query(
            `INSERT INTO farmer_profiles (farmer_id, user_id, location, farm_size, primary_crop_types)
             VALUES ($1, $2, $3, $4, $5)
             RETURNING farmer_id, user_id, location, farm_size, primary_crop_types`,
            [farmer_id, req.user.user_id, location, farm_size, primary_crop_types || []]
        );
        
        res.status(201).json(result.rows[0]);
    } catch (error) {
        console.error('Create farmer profile error:', error);
        res.status(500).json({ error: 'Failed to create farmer profile' });
    }
};

// Get farmer profile by ID
exports.getFarmerProfile = async (req, res) => {
    try {
        const result = await userPool.query(
            'SELECT * FROM farmer_profiles WHERE user_id = $1',
            [req.user.user_id]
        );
        
        if (result.rows.length === 0) {
            return res.status(404).json({ error: 'Farmer profile not found' });
        }
        
        res.status(200).json(result.rows[0]);
    } catch (error) {
        console.error('Get farmer profile error:', error);
        res.status(500).json({ error: 'Failed to retrieve farmer profile' });
    }
};

// Update farmer profile
exports.updateFarmerProfile = async (req, res) => {
    try {
        const { location, farm_size, primary_crop_types } = req.body;
        
        // Build update query dynamically
        const updates = [];
        const values = [];
        let paramIndex = 1;

        if (location !== undefined) {
            updates.push(`location = $${paramIndex++}`);
            values.push(location);
        }
        if (farm_size !== undefined) {
            updates.push(`farm_size = $${paramIndex++}`);
            values.push(farm_size);
        }
        if (primary_crop_types !== undefined) {
            updates.push(`primary_crop_types = $${paramIndex++}`);
            values.push(primary_crop_types);
        }

        if (updates.length === 0) {
            return res.status(400).json({ error: 'No fields to update' });
        }

        values.push(req.user.user_id);
        const updateQuery = `UPDATE farmer_profiles SET ${updates.join(', ')} WHERE user_id = $${paramIndex} RETURNING *`;
        
        const result = await userPool.query(updateQuery, values);
        
        if (result.rows.length === 0) {
            return res.status(404).json({ error: 'Farmer profile not found' });
        }
        
        res.status(200).json(result.rows[0]);
    } catch (error) {
        console.error('Update farmer profile error:', error);
        res.status(500).json({ error: 'Failed to update farmer profile' });
    }
};

// Delete farmer profile
exports.deleteFarmerProfile = async (req, res) => {
    try {
        const result = await userPool.query(
            'DELETE FROM farmer_profiles WHERE user_id = $1 RETURNING *',
            [req.user.user_id]
        );
        
        if (result.rows.length === 0) {
            return res.status(404).json({ error: 'Farmer profile not found' });
        }
        
        res.status(204).send();
    } catch (error) {
        console.error('Delete farmer profile error:', error);
        res.status(500).json({ error: 'Failed to delete farmer profile' });
    }
};

// Get all land parcels for the farmer
exports.getFarmerLands = async (req, res) => {
    try {
        const result = await userPool.query(
            'SELECT * FROM land_parcels WHERE farmer_id = $1 AND is_active = true ORDER BY registration_date DESC',
            [req.user.farmer_id]
        );
        
        res.status(200).json(result.rows);
    } catch (error) {
        console.error('Get farmer lands error:', error);
        res.status(500).json({ error: 'Failed to retrieve land parcels' });
    }
};