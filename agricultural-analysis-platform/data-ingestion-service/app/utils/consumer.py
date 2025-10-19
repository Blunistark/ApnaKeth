"""
RabbitMQ consumer for data ingestion events
Listens for land.created events and triggers data ingestion
"""

import pika
import json
import logging
import asyncio
from typing import Callable
import aiohttp
from app.config import settings

logger = logging.getLogger(__name__)

class RabbitMQConsumer:
    def __init__(self, host: str, port: int, user: str, password: str):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.connection = None
        self.channel = None
        self.exchange_name = "data_ingestion"
        self.queue_name = "data_ingestion_queue"
        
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
            
            # Declare topic exchange
            self.channel.exchange_declare(
                exchange=self.exchange_name,
                exchange_type='topic',
                durable=True
            )
            
            # Declare queue
            self.channel.queue_declare(queue=self.queue_name, durable=True)
            
            # Bind queue to land.created routing key
            self.channel.queue_bind(
                exchange=self.exchange_name,
                queue=self.queue_name,
                routing_key='land.created'
            )
            
            logger.info(f"✓ RabbitMQ consumer connected at {self.host}:{self.port}")
            logger.info(f"✓ Listening for 'land.created' events on queue '{self.queue_name}'")
            
        except Exception as e:
            logger.error(f"✗ Failed to connect to RabbitMQ: {e}")
            raise
    
    async def consume(self, callback: Callable):
        """
        Start consuming messages from queue
        
        Args:
            callback: Async function to handle messages
        """
        try:
            if not self.channel:
                self.connect()
            
            def message_callback(ch, method, properties, body):
                try:
                    message = json.loads(body)
                    logger.info(f"✓ Received message: {message}")
                    
                    # Run async callback
                    asyncio.run(callback(message))
                    
                    # Acknowledge message
                    ch.basic_ack(delivery_tag=method.delivery_tag)
                    logger.info(f"✓ Message processed and acknowledged")
                    
                except Exception as e:
                    logger.error(f"✗ Error processing message: {e}")
                    # Negative acknowledge to requeue
                    ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
            
            self.channel.basic_qos(prefetch_count=1)
            self.channel.basic_consume(
                queue=self.queue_name,
                on_message_callback=message_callback
            )
            
            logger.info("✓ Started consuming messages from RabbitMQ")
            self.channel.start_consuming()
            
        except Exception as e:
            logger.error(f"✗ Consumer error: {e}")
            raise
    
    def close(self):
        """Close connection to RabbitMQ"""
        try:
            if self.connection and not self.connection.is_closed:
                self.connection.close()
                logger.info("✓ RabbitMQ consumer connection closed")
        except Exception as e:
            logger.error(f"Error closing RabbitMQ consumer: {e}")


async def trigger_data_ingestion(message: dict):
    """
    Handle land.created event by triggering data ingestion
    
    Args:
        message: Event message containing land_id and coordinates
    """
    try:
        land_id = message.get('land_id')
        if not land_id:
            logger.error("No land_id in message")
            return
        
        logger.info(f"🌾 Triggering data ingestion for land_id: {land_id}")
        
        # Call local ingestion endpoint
        ingestion_url = f"http://localhost:8001/ingest/{land_id}?use_real_apis=false"
        
        async with aiohttp.ClientSession() as session:
            async with session.post(ingestion_url) as response:
                if response.status == 200:
                    result = await response.json()
                    logger.info(f"✓ Data ingestion completed for {land_id}: {result}")
                else:
                    error = await response.text()
                    logger.error(f"✗ Data ingestion failed for {land_id}: {error}")
    
    except Exception as e:
        logger.error(f"✗ Error triggering data ingestion: {e}")
        raise


def start_consumer():
    """Start RabbitMQ consumer in background"""
    import time
    
    max_retries = 5
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            logger.info(f"Attempting to start RabbitMQ consumer (attempt {retry_count + 1}/{max_retries})")
            consumer = RabbitMQConsumer(
                host=settings.RABBITMQ_HOST,
                port=settings.RABBITMQ_PORT,
                user=settings.RABBITMQ_USER,
                password=settings.RABBITMQ_PASSWORD
            )
            consumer.connect()
            
            # Run consumer (blocking)
            asyncio.run(consumer.consume(trigger_data_ingestion))
            
            # If we reach here, consumer was running and stopped gracefully
            break
            
        except Exception as e:
            retry_count += 1
            if retry_count < max_retries:
                logger.error(f"✗ Consumer initialization failed (attempt {retry_count}): {e}")
                logger.info(f"Retrying in 5 seconds...")
                time.sleep(5)
            else:
                logger.error(f"✗ Consumer failed after {max_retries} attempts. Giving up.")
                break
