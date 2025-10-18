from fastapi import FastAPI
import pika
import json
import asyncio

class RabbitMQConsumer:
    def __init__(self, rabbitmq_host: str, queue_name: str):
        self.rabbitmq_host = rabbitmq_host
        self.queue_name = queue_name
        self.connection = None
        self.channel = None

    async def connect(self):
        self.connection = pika.BlockingConnection(pika.ConnectionParameters(host=self.rabbitmq_host))
        self.channel = self.connection.channel()
        self.channel.queue_declare(queue=self.queue_name)

    async def consume(self):
        def callback(ch, method, properties, body):
            message = json.loads(body)
            asyncio.run(self.process_message(message))

        self.channel.basic_consume(queue=self.queue_name, on_message_callback=callback, auto_ack=True)
        print(f"Waiting for messages in {self.queue_name}. To exit press CTRL+C")
        self.channel.start_consuming()

    async def process_message(self, message):
        # Process the incoming message
        print(f"Received message: {message}")
        # Add your message processing logic here

    async def close(self):
        if self.connection:
            self.connection.close()

app = FastAPI()

@app.on_event("startup")
async def startup_event():
    consumer = RabbitMQConsumer(rabbitmq_host="rabbitmq", queue_name="data_ingestion")
    await consumer.connect()
    asyncio.create_task(consumer.consume())

@app.on_event("shutdown")
async def shutdown_event():
    await consumer.close()