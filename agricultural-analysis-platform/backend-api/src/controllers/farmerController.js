const Farmer = require('../models/FarmerProfile');
const LandParcel = require('../models/LandParcel');

// Create a new farmer profile
exports.createFarmerProfile = async (req, res) => {
    try {
        const { name, location, farm_size, primary_crop_types } = req.body;
        const farmerProfile = await Farmer.create({
            user_id: req.user.user_id,
            name,
            location,
            farm_size,
            primary_crop_types,
        });
        res.status(201).json(farmerProfile);
    } catch (error) {
        res.status(500).json({ error: 'Failed to create farmer profile' });
    }
};

// Get farmer profile by ID
exports.getFarmerProfile = async (req, res) => {
    try {
        const farmerProfile = await Farmer.findOne({ where: { user_id: req.user.user_id } });
        if (!farmerProfile) {
            return res.status(404).json({ error: 'Farmer profile not found' });
        }
        res.status(200).json(farmerProfile);
    } catch (error) {
        res.status(500).json({ error: 'Failed to retrieve farmer profile' });
    }
};

// Update farmer profile
exports.updateFarmerProfile = async (req, res) => {
    try {
        const { name, location, farm_size, primary_crop_types } = req.body;
        const [updated] = await Farmer.update(
            { name, location, farm_size, primary_crop_types },
            { where: { user_id: req.user.user_id } }
        );
        if (!updated) {
            return res.status(404).json({ error: 'Farmer profile not found' });
        }
        const updatedProfile = await Farmer.findOne({ where: { user_id: req.user.user_id } });
        res.status(200).json(updatedProfile);
    } catch (error) {
        res.status(500).json({ error: 'Failed to update farmer profile' });
    }
};

// Delete farmer profile
exports.deleteFarmerProfile = async (req, res) => {
    try {
        const deleted = await Farmer.destroy({ where: { user_id: req.user.user_id } });
        if (!deleted) {
            return res.status(404).json({ error: 'Farmer profile not found' });
        }
        res.status(204).send();
    } catch (error) {
        res.status(500).json({ error: 'Failed to delete farmer profile' });
    }
};

// Get all land parcels for the farmer
exports.getFarmerLands = async (req, res) => {
    try {
        const lands = await LandParcel.findAll({ where: { farmer_id: req.user.user_id } });
        res.status(200).json(lands);
    } catch (error) {
        res.status(500).json({ error: 'Failed to retrieve land parcels' });
    }
};