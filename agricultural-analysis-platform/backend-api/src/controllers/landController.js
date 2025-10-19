const { userPool } = require('../config/database');
const { v4: uuidv4 } = require('uuid');
const rabbitmq = require('../utils/rabbitmq');
const logger = require('../utils/logger');

exports.createLand = async (req, res) => {
    try {
        const { coordinates, name, crop_type } = req.body;
        const farmerId = req.user.farmer_id;

        // Validate coordinates (must be a valid polygon)
        if (!Array.isArray(coordinates) || coordinates.length < 3) {
            return res.status(400).json({ error: 'Invalid coordinates' });
        }

        // Calculate area from coordinates (simplified example)
        const area = calculateArea(coordinates);
        const land_id = uuidv4();

        const result = await userPool.query(
            `INSERT INTO land_parcels (land_id, farmer_id, name, coordinates, area, crop_type, is_active, registration_date)
             VALUES ($1, $2, $3, $4, $5, $6, true, NOW())
             RETURNING land_id, farmer_id, name, coordinates, area, crop_type, is_active, registration_date`,
            [land_id, farmerId, name, JSON.stringify(coordinates), area, crop_type]
        );

        const landData = result.rows[0];

        // Publish message to trigger data ingestion
        await rabbitmq.publishMessage('land.created', {
            event: 'land_created',
            land_id: landData.land_id,
            farmer_id: farmerId,
            name: landData.name,
            coordinates: coordinates,
            area: landData.area,
            crop_type: landData.crop_type,
            timestamp: new Date().toISOString()
        });

        logger.info(`✓ Land created and data ingestion triggered for land_id: ${landData.land_id}`);

        return res.status(201).json(landData);
    } catch (error) {
        console.error('Create land error:', error);
        return res.status(500).json({ error: 'Failed to create land parcel' });
    }
};

exports.getLands = async (req, res) => {
    try {
        const farmerId = req.user.farmer_id;
        const result = await userPool.query(
            'SELECT * FROM land_parcels WHERE farmer_id = $1 AND is_active = true ORDER BY registration_date DESC',
            [farmerId]
        );
        return res.status(200).json(result.rows);
    } catch (error) {
        console.error('Get lands error:', error);
        return res.status(500).json({ error: 'Failed to retrieve lands' });
    }
};

exports.getLandById = async (req, res) => {
    try {
        const { land_id } = req.params;
        const result = await userPool.query(
            'SELECT * FROM land_parcels WHERE land_id = $1',
            [land_id]
        );

        if (result.rows.length === 0 || result.rows[0].farmer_id !== req.user.farmer_id) {
            return res.status(404).json({ error: 'Land not found or access denied' });
        }

        return res.status(200).json(result.rows[0]);
    } catch (error) {
        console.error('Get land by ID error:', error);
        return res.status(500).json({ error: 'Failed to retrieve land' });
    }
};

exports.updateLand = async (req, res) => {
    try {
        const { land_id } = req.params;
        const { name, coordinates, crop_type } = req.body;

        // First check if land exists and belongs to farmer
        const checkResult = await userPool.query(
            'SELECT * FROM land_parcels WHERE land_id = $1',
            [land_id]
        );

        if (checkResult.rows.length === 0 || checkResult.rows[0].farmer_id !== req.user.farmer_id) {
            return res.status(404).json({ error: 'Land not found or access denied' });
        }

        // Build update query dynamically
        const updates = [];
        const values = [];
        let paramIndex = 1;

        if (name !== undefined) {
            updates.push(`name = $${paramIndex++}`);
            values.push(name);
        }
        if (coordinates !== undefined) {
            updates.push(`coordinates = $${paramIndex++}`);
            values.push(JSON.stringify(coordinates));
            // Recalculate area if coordinates changed
            const area = calculateArea(coordinates);
            updates.push(`area = $${paramIndex++}`);
            values.push(area);
        }
        if (crop_type !== undefined) {
            updates.push(`crop_type = $${paramIndex++}`);
            values.push(crop_type);
        }

        if (updates.length === 0) {
            return res.status(400).json({ error: 'No fields to update' });
        }

        values.push(land_id);
        const updateQuery = `UPDATE land_parcels SET ${updates.join(', ')} WHERE land_id = $${paramIndex} RETURNING *`;
        
        const result = await userPool.query(updateQuery, values);
        return res.status(200).json(result.rows[0]);
    } catch (error) {
        console.error('Update land error:', error);
        return res.status(500).json({ error: 'Failed to update land' });
    }
};

exports.deleteLand = async (req, res) => {
    try {
        const { land_id } = req.params;
        
        // Check if land exists and belongs to farmer
        const checkResult = await userPool.query(
            'SELECT * FROM land_parcels WHERE land_id = $1',
            [land_id]
        );

        if (checkResult.rows.length === 0 || checkResult.rows[0].farmer_id !== req.user.farmer_id) {
            return res.status(404).json({ error: 'Land not found or access denied' });
        }

        // Soft delete
        await userPool.query(
            'UPDATE land_parcels SET is_active = false WHERE land_id = $1',
            [land_id]
        );
        
        return res.status(204).send();
    } catch (error) {
        console.error('Delete land error:', error);
        return res.status(500).json({ error: 'Failed to delete land' });
    }
};

function calculateArea(coordinates) {
    // Simplified Shoelace formula for polygon area calculation
    // Assumes coordinates are [lat, lng] pairs
    if (coordinates.length < 3) return 0;
    
    let area = 0;
    for (let i = 0; i < coordinates.length; i++) {
        const j = (i + 1) % coordinates.length;
        area += coordinates[i][0] * coordinates[j][1];
        area -= coordinates[j][0] * coordinates[i][1];
    }
    return Math.abs(area / 2);
}