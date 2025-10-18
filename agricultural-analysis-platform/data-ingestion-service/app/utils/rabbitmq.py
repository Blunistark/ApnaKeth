from pika import BlockingConnection, ConnectionParameters, PlainCredentials

class RabbitMQManager:
    def __init__(self, host: str, user: str, password: str):
        self.host = host
        self.user = user
        self.password = password
        self.connection = None
        self.channel = None

    def connect(self):
        credentials = PlainCredentials(self.user, self.password)
        self.connection = BlockingConnection(ConnectionParameters(host=self.host, credentials=credentials))
        self.channel = self.connection.channel()

    def publish(self, exchange: str, routing_key: str, message: dict):
        self.channel.basic_publish(exchange=exchange, routing_key=routing_key, body=json.dumps(message))

    def close(self):
        if self.connection:
            self.connection.close()