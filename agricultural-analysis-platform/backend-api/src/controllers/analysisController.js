const { userPool, analyzedPool } = require('../config/database');

class AnalysisController {
    async getLatestAnalysis(req, res) {
        const { land_id } = req.params;
        const farmer_id = req.user.farmer_id;

        try {
            // Verify land ownership
            const landResult = await userPool.query(
                'SELECT * FROM land_parcels WHERE land_id = $1',
                [land_id]
            );
            
            if (landResult.rows.length === 0 || landResult.rows[0].farmer_id !== farmer_id) {
                return res.status(403).json({ error: 'Access denied' });
            }

            // Fetch latest results from each ML model table
            const mlViResults = await analyzedPool.query(
                'SELECT * FROM ml_vi_results WHERE land_id = $1 ORDER BY timestamp DESC LIMIT 1',
                [land_id]
            );
            
            const hvsiResults = await analyzedPool.query(
                'SELECT * FROM hvsi_results WHERE land_id = $1 ORDER BY timestamp DESC LIMIT 1',
                [land_id]
            );
            
            const enviResults = await analyzedPool.query(
                'SELECT * FROM envi_results WHERE land_id = $1 ORDER BY timestamp DESC LIMIT 1',
                [land_id]
            );
            
            const weatherSoilResults = await analyzedPool.query(
                'SELECT * FROM weather_soil_results WHERE land_id = $1 ORDER BY timestamp DESC LIMIT 1',
                [land_id]
            );
            
            const fcnnResults = await analyzedPool.query(
                'SELECT * FROM fcnn_results WHERE land_id = $1 ORDER BY timestamp DESC LIMIT 1',
                [land_id]
            );

            const analysisResults = {
                ml_vi: mlViResults.rows[0] || null,
                hvsi: hvsiResults.rows[0] || null,
                envi: enviResults.rows[0] || null,
                weather_soil: weatherSoilResults.rows[0] || null,
                fcnn: fcnnResults.rows[0] || null,
            };

            return res.json(analysisResults);
        } catch (error) {
            console.error('Get latest analysis error:', error);
            return res.status(500).json({ error: 'Internal server error' });
        }
    }

    async getAnalysisHistory(req, res) {
        const { land_id } = req.params;
        const { start_date, end_date, page = 1, limit = 50 } = req.query;
        const farmer_id = req.user.farmer_id;

        try {
            // Verify land ownership
            const landResult = await userPool.query(
                'SELECT * FROM land_parcels WHERE land_id = $1',
                [land_id]
            );
            
            if (landResult.rows.length === 0 || landResult.rows[0].farmer_id !== farmer_id) {
                return res.status(403).json({ error: 'Access denied' });
            }

            const offset = (page - 1) * limit;
            const dateFilter = start_date && end_date 
                ? 'AND timestamp BETWEEN $2 AND $3'
                : '';
            const queryParams = start_date && end_date 
                ? [land_id, start_date, end_date, limit, offset]
                : [land_id, limit, offset];

            // Fetch historical results from each ML model table
            const mlViResults = await analyzedPool.query(
                `SELECT * FROM ml_vi_results WHERE land_id = $1 ${dateFilter} ORDER BY timestamp DESC LIMIT $${start_date ? 4 : 2} OFFSET $${start_date ? 5 : 3}`,
                queryParams
            );
            
            const hvsiResults = await analyzedPool.query(
                `SELECT * FROM hvsi_results WHERE land_id = $1 ${dateFilter} ORDER BY timestamp DESC LIMIT $${start_date ? 4 : 2} OFFSET $${start_date ? 5 : 3}`,
                queryParams
            );
            
            const enviResults = await analyzedPool.query(
                `SELECT * FROM envi_results WHERE land_id = $1 ${dateFilter} ORDER BY timestamp DESC LIMIT $${start_date ? 4 : 2} OFFSET $${start_date ? 5 : 3}`,
                queryParams
            );
            
            const weatherSoilResults = await analyzedPool.query(
                `SELECT * FROM weather_soil_results WHERE land_id = $1 ${dateFilter} ORDER BY timestamp DESC LIMIT $${start_date ? 4 : 2} OFFSET $${start_date ? 5 : 3}`,
                queryParams
            );
            
            const fcnnResults = await analyzedPool.query(
                `SELECT * FROM fcnn_results WHERE land_id = $1 ${dateFilter} ORDER BY timestamp DESC LIMIT $${start_date ? 4 : 2} OFFSET $${start_date ? 5 : 3}`,
                queryParams
            );

            const historyResults = {
                ml_vi: mlViResults.rows,
                hvsi: hvsiResults.rows,
                envi: enviResults.rows,
                weather_soil: weatherSoilResults.rows,
                fcnn: fcnnResults.rows,
                pagination: {
                    page: parseInt(page),
                    limit: parseInt(limit),
                    total: mlViResults.rows.length
                }
            };

            return res.json(historyResults);
        } catch (error) {
            console.error('Get analysis history error:', error);
            return res.status(500).json({ error: 'Internal server error' });
        }
    }

    async getRecommendations(req, res) {
        const { land_id } = req.params;
        const farmer_id = req.user.farmer_id;

        try {
            // Verify land ownership
            const landResult = await userPool.query(
                'SELECT * FROM land_parcels WHERE land_id = $1',
                [land_id]
            );
            
            if (landResult.rows.length === 0 || landResult.rows[0].farmer_id !== farmer_id) {
                return res.status(403).json({ error: 'Access denied' });
            }

            // Fetch latest results from all models
            const mlViResults = await analyzedPool.query(
                'SELECT * FROM ml_vi_results WHERE land_id = $1 ORDER BY timestamp DESC LIMIT 1',
                [land_id]
            );
            
            const hvsiResults = await analyzedPool.query(
                'SELECT * FROM hvsi_results WHERE land_id = $1 ORDER BY timestamp DESC LIMIT 1',
                [land_id]
            );
            
            const weatherSoilResults = await analyzedPool.query(
                'SELECT * FROM weather_soil_results WHERE land_id = $1 ORDER BY timestamp DESC LIMIT 1',
                [land_id]
            );

            // Generate recommendations based on all available data
            const recommendations = this.generateRecommendations(
                mlViResults.rows[0],
                hvsiResults.rows[0],
                weatherSoilResults.rows[0]
            );

            return res.json({ recommendations, land_id });
        } catch (error) {
            console.error('Get recommendations error:', error);
            return res.status(500).json({ error: 'Internal server error' });
        }
    }

    generateRecommendations(mlViData, hvsiData, weatherSoilData) {
        const recommendations = [];

        // Placeholder recommendation logic based on ML results
        if (mlViData) {
            // Example: Check NDVI-based vegetation health
            recommendations.push({
                type: 'vegetation',
                priority: 'medium',
                message: 'ML VI analysis suggests monitoring crop health. Latest NDVI data available.',
                confidence: mlViData.confidence || 'N/A'
            });
        }

        if (hvsiData) {
            recommendations.push({
                type: 'spectral',
                priority: 'medium',
                message: 'Hybrid spectral analysis completed. Review detailed spectral indices.',
                confidence: hvsiData.confidence || 'N/A'
            });
        }

        if (weatherSoilData) {
            recommendations.push({
                type: 'environment',
                priority: 'high',
                message: 'Weather and soil conditions analyzed. Consider irrigation adjustments based on soil moisture levels.',
                confidence: weatherSoilData.confidence || 'N/A'
            });
        }

        if (recommendations.length === 0) {
            recommendations.push({
                type: 'info',
                priority: 'low',
                message: 'No recent analysis data available for this land parcel. Please wait for next data collection cycle.',
                confidence: 'N/A'
            });
        }

        // Convert array of recommendations to a single formatted string
        return recommendations.map(rec => rec.message).join(' ');
    }
}

module.exports = new AnalysisController();