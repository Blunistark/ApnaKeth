const amqp = require('amqplib');
const logger = require('./logger');

class RabbitMQManager {
    constructor() {
        this.connection = null;
        this.channel = null;
        this.host = process.env.RABBITMQ_HOST || 'rabbitmq';
        this.port = process.env.RABBITMQ_PORT || 5672;
        this.user = process.env.RABBITMQ_USER || 'admin';
        this.password = process.env.RABBITMQ_PASSWORD || 'admin';
        this.vhost = process.env.RABBITMQ_VHOST || '/';
    }

    async connect() {
        try {
            const url = `amqp://${this.user}:${this.password}@${this.host}:${this.port}${this.vhost}`;
            this.connection = await amqp.connect(url);
            this.channel = await this.connection.createChannel();

            // Declare exchange
            await this.channel.assertExchange('data_ingestion', 'topic', { durable: true });

            logger.info(`✓ RabbitMQ connected at ${this.host}:${this.port}`);
            return this.channel;
        } catch (error) {
            logger.error(`✗ Failed to connect to RabbitMQ: ${error.message}`);
            // Retry connection after 5 seconds
            setTimeout(() => this.connect(), 5000);
        }
    }

    async publishMessage(routingKey, message) {
        try {
            if (!this.channel) {
                await this.connect();
            }

            const messageBuffer = Buffer.from(JSON.stringify(message));
            this.channel.publish(
                'data_ingestion',
                routingKey,
                messageBuffer,
                { persistent: true, contentType: 'application/json' }
            );

            logger.info(`✓ Published message to ${routingKey}:`, message);
            return true;
        } catch (error) {
            logger.error(`✗ Failed to publish message: ${error.message}`);
            return false;
        }
    }

    async close() {
        try {
            if (this.channel) await this.channel.close();
            if (this.connection) await this.connection.close();
            logger.info('✓ RabbitMQ connection closed');
        } catch (error) {
            logger.error(`Error closing RabbitMQ: ${error.message}`);
        }
    }
}

module.exports = new RabbitMQManager();
