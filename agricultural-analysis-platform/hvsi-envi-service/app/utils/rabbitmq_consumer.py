import asynciofrom fastapi import FastAPI

import jsonimport pika

import loggingimport json

import threadingimport asyncio

from typing import Callable, Any

import pikaclass RabbitMQConsumer:

from pika.adapters.blocking_connection import BlockingChannel    def __init__(self, rabbitmq_host: str, queue_name: str):

        self.rabbitmq_host = rabbitmq_host

logger = logging.getLogger(__name__)        self.queue_name = queue_name

        self.connection = None

class RabbitMQConsumer:        self.channel = None

    """

    RabbitMQ consumer for HVSI-ENVI Analysis service.    async def connect(self):

    Listens for new_data_available events and triggers land analysis.        self.connection = pika.BlockingConnection(pika.ConnectionParameters(host=self.rabbitmq_host))

    """        self.channel = self.connection.channel()

            self.channel.queue_declare(queue=self.queue_name)

    def __init__(self, host: str, port: int, user: str, password: str, callback: Callable):

        self.host = host    async def consume(self):

        self.port = port        def callback(ch, method, properties, body):

        self.user = user            message = json.loads(body)

        self.password = password            asyncio.run(self.process_message(message))

        self.callback = callback

        self.connection: Any = None        self.channel.basic_consume(queue=self.queue_name, on_message_callback=callback, auto_ack=True)

        self.channel: Any = None        print(f"Waiting for messages in {self.queue_name}. To exit press CTRL+C")

        self.exchange_name = "data_ingestion"        self.channel.start_consuming()

        self.queue_name = "hvsi_envi_analysis_queue"

        self.routing_keys = ["data.new.all", "data.new.ndvi"]  # Listen for NDVI data    async def process_message(self, message):

        self.consumer_thread: Any = None        # Process the incoming message

        self.should_stop = False        print(f"Received message: {message}")

            # Add your message processing logic here

    def connect(self):

        """Establish connection to RabbitMQ"""    async def close(self):

        try:        if self.connection:

            credentials = pika.PlainCredentials(self.user, self.password)            self.connection.close()

            parameters = pika.ConnectionParameters(

                host=self.host,app = FastAPI()

                port=self.port,

                credentials=credentials,@app.on_event("startup")

                heartbeat=600,async def startup_event():

                blocked_connection_timeout=300    consumer = RabbitMQConsumer(rabbitmq_host="rabbitmq", queue_name="data_ingestion")

            )    await consumer.connect()

                asyncio.create_task(consumer.consume())

            self.connection = pika.BlockingConnection(parameters)

            self.channel = self.connection.channel()@app.on_event("shutdown")

            async def shutdown_event():

            # Declare exchange (idempotent)    await consumer.close()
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
            
            logger.info(f"✓ HVSI-ENVI Consumer connected to RabbitMQ at {self.host}:{self.port}")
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
                    logger.info(f"Triggering HVSI-ENVI analysis for land_id: {land_id}")
                    
                    # Call the async callback in a new event loop
                    try:
                        # Run async callback in sync context
                        asyncio.run(self.callback(land_id))
                        
                        # Acknowledge message only after successful processing
                        ch.basic_ack(delivery_tag=method.delivery_tag)
                        logger.info(f"✓ Successfully processed and acknowledged message for land {land_id}")
                        
                    except Exception as e:
                        logger.error(f"✗ Error processing land {land_id}: {e}")
                        # Reject and requeue message on failure
                        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
                else:
                    # Acknowledge message without processing
                    ch.basic_ack(delivery_tag=method.delivery_tag)
                    logger.info(f"Skipped message - no NDVI data available")
            else:
                # Unknown event type, acknowledge to remove from queue
                ch.basic_ack(delivery_tag=method.delivery_tag)
                logger.warning(f"Unknown event type: {message.get('event')}")
                
        except json.JSONDecodeError as e:
            logger.error(f"✗ Failed to decode message: {e}")
            ch.basic_ack(delivery_tag=method.delivery_tag)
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
                auto_ack=False
            )
            
            logger.info("✓ HVSI-ENVI Consumer is now listening for messages.")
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
