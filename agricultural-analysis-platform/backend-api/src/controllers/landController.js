const Land = require('../models/LandParcel');
const FarmerProfile = require('../models/FarmerProfile');

exports.createLand = async (req, res) => {
    try {
        const { coordinates, name } = req.body;
        const farmerId = req.user.farmer_id;

        // Validate coordinates (must be a valid polygon)
        if (!Array.isArray(coordinates) || coordinates.length < 3) {
            return res.status(400).json({ error: 'Invalid coordinates' });
        }

        // Calculate area from coordinates (simplified example)
        const area = calculateArea(coordinates);

        const newLand = await Land.create({
            farmer_id: farmerId,
            name,
            coordinates,
            area,
            is_active: true,
            registration_date: new Date(),
        });

        return res.status(201).json(newLand);
    } catch (error) {
        return res.status(500).json({ error: 'Failed to create land parcel' });
    }
};

exports.getLands = async (req, res) => {
    try {
        const farmerId = req.user.farmer_id;
        const lands = await Land.findAll({ where: { farmer_id: farmerId, is_active: true } });
        return res.status(200).json(lands);
    } catch (error) {
        return res.status(500).json({ error: 'Failed to retrieve lands' });
    }
};

exports.getLandById = async (req, res) => {
    try {
        const { land_id } = req.params;
        const land = await Land.findByPk(land_id);

        if (!land || land.farmer_id !== req.user.farmer_id) {
            return res.status(404).json({ error: 'Land not found or access denied' });
        }

        return res.status(200).json(land);
    } catch (error) {
        return res.status(500).json({ error: 'Failed to retrieve land' });
    }
};

exports.updateLand = async (req, res) => {
    try {
        const { land_id } = req.params;
        const { name, coordinates } = req.body;

        const land = await Land.findByPk(land_id);

        if (!land || land.farmer_id !== req.user.farmer_id) {
            return res.status(404).json({ error: 'Land not found or access denied' });
        }

        if (name) land.name = name;
        if (coordinates) land.coordinates = coordinates;

        await land.save();
        return res.status(200).json(land);
    } catch (error) {
        return res.status(500).json({ error: 'Failed to update land' });
    }
};

exports.deleteLand = async (req, res) => {
    try {
        const { land_id } = req.params;
        const land = await Land.findByPk(land_id);

        if (!land || land.farmer_id !== req.user.farmer_id) {
            return res.status(404).json({ error: 'Land not found or access denied' });
        }

        land.is_active = false;
        await land.save();
        return res.status(204).send();
    } catch (error) {
        return res.status(500).json({ error: 'Failed to delete land' });
    }
};

function calculateArea(coordinates) {
    // Placeholder for area calculation logic
    return 0; // Replace with actual area calculation
}