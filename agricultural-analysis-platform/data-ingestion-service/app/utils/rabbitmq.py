import pika
import json
import logging
from typing import Dict, Optional, Any

logger = logging.getLogger(__name__)

class RabbitMQManager:
    """
    RabbitMQ connection manager for publishing data ingestion events.
    Publishes to 'data_ingestion' exchange with topic routing.
    """
    
    def __init__(self, host: str, port: int, user: str, password: str):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.connection: Optional[Any] = None
        self.channel: Optional[Any] = None
        self.exchange_name = "data_ingestion"
    
    def connect(self):
        """Establish connection to RabbitMQ and declare exchange"""
        try:
            credentials = pika.PlainCredentials(self.user, self.password)
            parameters = pika.ConnectionParameters(
                host=self.host,
                port=self.port,
                credentials=credentials,
                heartbeat=600,
                blocked_connection_timeout=300
            )
            
            self.connection = pika.BlockingConnection(parameters)
            self.channel = self.connection.channel()
            
            # Declare topic exchange for data ingestion events
            self.channel.exchange_declare(
                exchange=self.exchange_name,
                exchange_type='topic',
                durable=True
            )
            
            logger.info(f"✓ Connected to RabbitMQ at {self.host}:{self.port}")
            logger.info(f"✓ Declared exchange '{self.exchange_name}' (type: topic)")
            
        except Exception as e:
            logger.error(f"✗ Failed to connect to RabbitMQ: {e}")
            raise
    
    def publish(self, routing_key: str, message: Dict):
        """
        Publish message to data_ingestion exchange
        
        Args:
            routing_key: Routing key (e.g., 'data.new.ndvi', 'data.new.weather')
            message: Message dict to publish
        """
        try:
            if not self.channel or self.channel.is_closed:
                logger.warning("Channel closed, reconnecting...")
                self.connect()
            
            self.channel.basic_publish(
                exchange=self.exchange_name,
                routing_key=routing_key,
                body=json.dumps(message),
                properties=pika.BasicProperties(
                    delivery_mode=2,  # Make message persistent
                    content_type='application/json'
                )
            )
            
            logger.info(f"✓ Published message to '{self.exchange_name}' with routing key '{routing_key}'")
            
        except Exception as e:
            logger.error(f"✗ Failed to publish message: {e}")
            raise
    
    def close(self):
        """Close connection to RabbitMQ"""
        try:
            if self.connection and not self.connection.is_closed:
                self.connection.close()
                logger.info("✓ RabbitMQ connection closed")
        except Exception as e:
            logger.error(f"Error closing RabbitMQ connection: {e}")