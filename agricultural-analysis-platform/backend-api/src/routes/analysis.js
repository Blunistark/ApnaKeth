const express = require('express');
const router = express.Router();
const analysisController = require('../controllers/analysisController');
const authMiddleware = require('../middleware/authMiddleware');

// Get latest analysis results for a specific land
router.get('/:land_id/latest', authMiddleware, (req, res) => analysisController.getLatestAnalysis(req, res));

// Get historical analysis results for a specific land
router.get('/:land_id/history', authMiddleware, (req, res) => analysisController.getAnalysisHistory(req, res));

// Get AI-generated recommendations for a specific land
router.get('/:land_id/recommendations', authMiddleware, (req, res) => analysisController.getRecommendations(req, res));

module.exports = router;