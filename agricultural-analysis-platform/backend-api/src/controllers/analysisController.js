const AnalysisController = require('../controllers/analysisController');
const { LandParcel, MLVIResults, HVSIResults, ENVIResults, WeatherSoilResults, FCNNResults } = require('../models');

class AnalysisController {
    async getLatestAnalysis(req, res) {
        const { land_id } = req.params;
        const farmer_id = req.user.farmer_id;

        try {
            const land = await LandParcel.findByPk(land_id);
            if (!land || land.farmer_id !== farmer_id) {
                return res.status(403).json({ error: 'Access denied' });
            }

            const mlViResults = await MLVIResults.findOne({ where: { land_id }, order: [['timestamp', 'DESC']] });
            const hvsiResults = await HVSIResults.findOne({ where: { land_id }, order: [['timestamp', 'DESC']] });
            const enviResults = await ENVIResults.findOne({ where: { land_id }, order: [['timestamp', 'DESC']] });
            const weatherSoilResults = await WeatherSoilResults.findOne({ where: { land_id }, order: [['timestamp', 'DESC']] });
            const fcnnResults = await FCNNResults.findOne({ where: { land_id }, order: [['timestamp', 'DESC']] });

            const analysisResults = {
                ml_vi: mlViResults,
                hvsi: hvsiResults,
                envi: enviResults,
                weather_soil: weatherSoilResults,
                fcnn: fcnnResults,
            };

            return res.json(analysisResults);
        } catch (error) {
            console.error(error);
            return res.status(500).json({ error: 'Internal server error' });
        }
    }

    async getAnalysisHistory(req, res) {
        const { land_id } = req.params;
        const { start_date, end_date } = req.query;
        const farmer_id = req.user.farmer_id;

        try {
            const land = await LandParcel.findByPk(land_id);
            if (!land || land.farmer_id !== farmer_id) {
                return res.status(403).json({ error: 'Access denied' });
            }

            const mlViResults = await MLVIResults.findAll({ where: { land_id, timestamp: { [Op.between]: [start_date, end_date] } } });
            const hvsiResults = await HVSIResults.findAll({ where: { land_id, timestamp: { [Op.between]: [start_date, end_date] } } });
            const enviResults = await ENVIResults.findAll({ where: { land_id, timestamp: { [Op.between]: [start_date, end_date] } } });
            const weatherSoilResults = await WeatherSoilResults.findAll({ where: { land_id, timestamp: { [Op.between]: [start_date, end_date] } } });
            const fcnnResults = await FCNNResults.findAll({ where: { land_id, timestamp: { [Op.between]: [start_date, end_date] } } });

            const historyResults = {
                ml_vi: mlViResults,
                hvsi: hvsiResults,
                envi: enviResults,
                weather_soil: weatherSoilResults,
                fcnn: fcnnResults,
            };

            return res.json(historyResults);
        } catch (error) {
            console.error(error);
            return res.status(500).json({ error: 'Internal server error' });
        }
    }

    async getRecommendations(req, res) {
        const { land_id } = req.params;
        const farmer_id = req.user.farmer_id;

        try {
            const land = await LandParcel.findByPk(land_id);
            if (!land || land.farmer_id !== farmer_id) {
                return res.status(403).json({ error: 'Access denied' });
            }

            const latestResults = await MLVIResults.findOne({ where: { land_id }, order: [['timestamp', 'DESC']] });
            // Implement logic to generate recommendations based on latestResults
            const recommendations = this.generateRecommendations(latestResults);

            return res.json({ recommendations });
        } catch (error) {
            console.error(error);
            return res.status(500).json({ error: 'Internal server error' });
        }
    }

    generateRecommendations(latestResults) {
        // Placeholder for recommendation logic
        return "Consider applying nitrogen fertilizer based on the latest analysis.";
    }
}

module.exports = new AnalysisController();