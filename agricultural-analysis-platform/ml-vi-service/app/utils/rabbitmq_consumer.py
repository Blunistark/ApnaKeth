import asyncio
import json
import logging
import threading
from typing import Callable, Any
import pika
from pika.adapters.blocking_connection import BlockingChannel

logger = logging.getLogger(__name__)

class RabbitMQConsumer:
    """
    RabbitMQ consumer for ML-VI Analysis service.
    Listens for new_data_available events and triggers land analysis.
    """
    
    def __init__(self, host: str, port: int, user: str, password: str, callback: Callable):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.callback = callback
        self.connection: Any = None
        self.channel: Any = None
        self.exchange_name = "data_ingestion"
        self.queue_name = "ml_vi_analysis_queue"
        self.routing_keys = ["data.new.all", "data.new.ndvi"]  # Listen for NDVI data
        self.consumer_thread: Any = None
        self.should_stop = False
    
    def connect(self):
        """Establish connection to RabbitMQ"""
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
            
            # Declare exchange (idempotent)
            self.channel.exchange_declare(
                exchange=self.exchange_name,
                exchange_type='topic',
                durable=True
            )
            
            # Declare queue for this service
            self.channel.queue_declare(queue=self.queue_name, durable=True)
            
            # Bind queue to exchange with routing keys
            for routing_key in self.routing_keys:
                self.channel.queue_bind(
                    exchange=self.exchange_name,
                    queue=self.queue_name,
                    routing_key=routing_key
                )
            
            # Set QoS to process one message at a time
            self.channel.basic_qos(prefetch_count=1)
            
            logger.info(f"✓ ML-VI Consumer connected to RabbitMQ at {self.host}:{self.port}")
            logger.info(f"✓ Listening on queue '{self.queue_name}' for routing keys: {self.routing_keys}")
            
        except Exception as e:
            logger.error(f"✗ Failed to connect to RabbitMQ: {e}")
            raise
    
    def _message_callback(self, ch: BlockingChannel, method: Any, properties: Any, body: bytes):
        """Handle incoming messages"""
        try:
            message = json.loads(body)
            logger.info(f"Received message: {message}")
            
            if message.get('event') == 'new_data_available':
                land_id = message.get('land_id')
                data_types = message.get('data_types', [])
                
                # Only process if NDVI data is available
                if 'ndvi' in data_types or 'all' in data_types:
                    logger.info(f"Triggering ML-VI analysis for land_id: {land_id}")
                    
                    # Call the async callback in a new event loop
                    try:
                        # Run async callback in sync context
                        asyncio.run(self.callback(land_id))
                        
                        # Acknowledge message only after successful processing
                        ch.basic_ack(delivery_tag=method.delivery_tag)
                        logger.info(f"✓ Successfully processed and acknowledged message for land {land_id}")
                        
                    except Exception as e:
                        logger.error(f"✗ Error processing land {land_id}: {e}")
                        # Reject and requeue message on failure (max 3 retries handled by RabbitMQ)
                        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                else:
                    # Acknowledge message without processing (not relevant for this service)
                    ch.basic_ack(delivery_tag=method.delivery_tag)
                    logger.info(f"Skipped message - no NDVI data available")
            else:
                # Unknown event type, acknowledge to remove from queue
                ch.basic_ack(delivery_tag=method.delivery_tag)
                logger.warning(f"Unknown event type: {message.get('event')}")
                
        except json.JSONDecodeError as e:
            logger.error(f"✗ Failed to decode message: {e}")
            ch.basic_ack(delivery_tag=method.delivery_tag)  # Remove malformed message
        except Exception as e:
            logger.error(f"✗ Unexpected error in message callback: {e}")
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
    
    def start_consuming(self):
        """Start consuming messages (blocking call)"""
        try:
            logger.info("Starting message consumption...")
            self.channel.basic_consume(
                queue=self.queue_name,
                on_message_callback=self._message_callback,
                auto_ack=False  # Manual acknowledgment for reliability
            )
            
            logger.info("✓ ML-VI Consumer is now listening for messages. Press CTRL+C to exit.")
            self.channel.start_consuming()
            
        except KeyboardInterrupt:
            logger.info("Consumer interrupted by user")
            self.stop()
        except Exception as e:
            logger.error(f"✗ Error during message consumption: {e}")
            raise
    
    def start_in_background(self):
        """Start consumer in a background thread"""
        def run_consumer():
            try:
                self.connect()
                self.start_consuming()
            except Exception as e:
                logger.error(f"Consumer thread error: {e}")
        
        self.consumer_thread = threading.Thread(target=run_consumer, daemon=True)
        self.consumer_thread.start()
        logger.info("✓ RabbitMQ consumer started in background thread")
    
    def stop(self):
        """Stop consuming and close connection"""
        try:
            if self.channel and self.channel.is_open:
                self.channel.stop_consuming()
            
            if self.connection and self.connection.is_open:
                self.connection.close()
            
            logger.info("✓ RabbitMQ consumer stopped")
            
        except Exception as e:
            logger.error(f"Error stopping consumer: {e}")