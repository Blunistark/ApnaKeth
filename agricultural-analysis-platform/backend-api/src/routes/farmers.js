const express = require('express');
const router = express.Router();
const farmerController = require('../controllers/farmerController');
const authMiddleware = require('../middleware/authMiddleware');

// Route to create a new farmer profile
router.post('/', authMiddleware, farmerController.createFarmerProfile);

// Route to get all farmer profiles
router.get('/', authMiddleware, farmerController.getAllFarmers);

// Route to get a specific farmer profile by ID
router.get('/:farmerId', authMiddleware, farmerController.getFarmerProfile);

// Route to update a farmer profile
router.put('/:farmerId', authMiddleware, farmerController.updateFarmerProfile);

// Route to delete a farmer profile
router.delete('/:farmerId', authMiddleware, farmerController.deleteFarmerProfile);

module.exports = router;