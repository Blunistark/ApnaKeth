from fastapi import FastAPI
import pika
import json
from app.services.analysis_service import AnalysisService

app = FastAPI()
analysis_service = AnalysisService()

def callback(ch, method, properties, body):
    message = json.loads(body)
    if message['event'] == 'new_data_available':
        land_id = message['land_id']
        # Trigger analysis for the land_id
        analysis_service.analyze_land(land_id)
        ch.basic_ack(delivery_tag=method.delivery_tag)

def start_rabbitmq_consumer():
    connection = pika.BlockingConnection(pika.ConnectionParameters(host='rabbitmq'))
    channel = connection.channel()
    channel.queue_declare(queue='data_ingestion', durable=True)
    channel.basic_consume(queue='data_ingestion', on_message_callback=callback, auto_ack=False)
    print('Waiting for messages. To exit press CTRL+C')
    channel.start_consuming()

@app.on_event("startup")
async def startup_event():
    start_rabbitmq_consumer()