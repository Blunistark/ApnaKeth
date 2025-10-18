const express = require('express');
const router = express.Router();
const farmerController = require('../controllers/farmerController');
const authMiddleware = require('../middleware/authMiddleware');

// Route to create a new farmer profile
router.post('/', authMiddleware, farmerController.createFarmerProfile);

// Route to get current farmer profile
router.get('/profile', authMiddleware, farmerController.getFarmerProfile);

// Route to update current farmer profile
router.put('/profile', authMiddleware, farmerController.updateFarmerProfile);

// Route to delete current farmer profile
router.delete('/profile', authMiddleware, farmerController.deleteFarmerProfile);

// Route to get all land parcels for current farmer
router.get('/lands', authMiddleware, farmerController.getFarmerLands);

module.exports = router;