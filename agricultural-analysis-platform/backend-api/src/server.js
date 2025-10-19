const express = require('express');
const cors = require('cors');
const { connectDB } = require('./config/database');
const rabbitmq = require('./utils/rabbitmq');
const logger = require('./utils/logger');
require('dotenv').config();

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());

// Health check endpoint
app.get('/health', (req, res) => {
  res.json({ status: 'ok', service: 'Backend API' });
});

// Routes
const authRoutes = require('./routes/auth');
const farmerRoutes = require('./routes/farmers');
const landRoutes = require('./routes/lands');
const analysisRoutes = require('./routes/analysis');

app.use('/api/auth', authRoutes);
app.use('/api/farmers', farmerRoutes);
app.use('/api/lands', landRoutes);
app.use('/api/analysis', analysisRoutes);

// Error handling middleware
const errorHandler = require('./middleware/errorHandler');
app.use(errorHandler);

// Database connection and server start
const startServer = async () => {
    try {
        await connectDB();
        
        // Connect to RabbitMQ
        await rabbitmq.connect();
        
        app.listen(PORT, () => {
            logger.info(`Server is running on port ${PORT}`);
        });
    } catch (error) {
        logger.error('Unable to start server:', error);
        process.exit(1);
    }
};

startServer();