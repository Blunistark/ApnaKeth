const express = require('express');
const router = express.Router();
const analysisController = require('../controllers/analysisController');
const authMiddleware = require('../middleware/authMiddleware');

// Get latest analysis results for a specific land
router.get('/:land_id/latest', authMiddleware, analysisController.getLatestAnalysis);

// Get historical analysis results for a specific land
router.get('/:land_id/history', authMiddleware, analysisController.getHistoricalAnalysis);

// Get AI-generated recommendations for a specific land
router.get('/:land_id/recommendations', authMiddleware, analysisController.getRecommendations);

module.exports = router;