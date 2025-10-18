from pika import BlockingConnection, ConnectionParameters, BasicProperties
import json
import os
import asyncio
from aio_pika import connect, IncomingMessage

class RabbitMQConsumer:
    def __init__(self):
        self.connection = None
        self.channel = None
        self.queue_name = 'weather_soil_analysis_queue'

    async def connect(self):
        self.connection = await connect(
            host=os.getenv('RABBITMQ_HOST'),
            login=os.getenv('RABBITMQ_USER'),
            password=os.getenv('RABBITMQ_PASSWORD')
        )
        self.channel = await self.connection.channel()
        await self.channel.set_qos(prefetch_count=1)
        await self.channel.default_exchange

    async def consume(self):
        await self.connect()
        queue = await self.channel.declare_queue(self.queue_name, durable=True)

        async with queue:
            async for message in queue:
                await self.on_message(message)

    async def on_message(self, message: IncomingMessage):
        async with message.process():
            data = json.loads(message.body)
            await self.process_data(data)

    async def process_data(self, data):
        # Implement the logic to process the incoming data
        print(f"Processing data: {data}")

    async def close(self):
        await self.connection.close()

if __name__ == "__main__":
    consumer = RabbitMQConsumer()
    loop = asyncio.get_event_loop()
    try:
        loop.run_until_complete(consumer.consume())
    except KeyboardInterrupt:
        loop.run_until_complete(consumer.close())