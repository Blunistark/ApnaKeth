const express = require('express');
const router = express.Router();
const landController = require('../controllers/landController');
const authMiddleware = require('../middleware/authMiddleware');

// Route to create a new land parcel
router.post('/', authMiddleware, landController.createLandParcel);

// Route to get all lands for the authenticated farmer
router.get('/', authMiddleware, landController.getAllLands);

// Route to get specific land details
router.get('/:land_id', authMiddleware, landController.getLandDetails);

// Route to update land information
router.put('/:land_id', authMiddleware, landController.updateLand);

// Route to soft delete a land parcel
router.delete('/:land_id', authMiddleware, landController.deleteLand);

module.exports = router;