import pynng
import json
from typing import Dict, Any, Callable

class MeshMessage:
    """Mesh Message"""

    def __init__(self, topic: str, data: Any, node_id: str):
        self.topic = topic
        self.data = data
        self.node_id = node_id

    def to_dict(self) -> Dict[str, Any]:
        return {
            "topic": self.topic,
            "data": self.data,
            "node_id": self.node_id,
        }

    def to_json(self) -> str:
        return json.dumps(self.to_dict())

class Mesh:
    """Pub Sub Mesh network"""
    RECEIVE_TIMEOUT = 100

    def __init__(self, bus_address: str="", node_id: str=""):
        self.bus_address = bus_address
        self.node_id = node_id
        self.bus = pynng.Bus0(recv_timeout=self.RECEIVE_TIMEOUT)

        self.subscribe_topics : Dict[str, Any] = {}

    def start(self):
        # Try as a server
        try:
            self.bus.listen(self.bus_address)
        except pynng.AddressInUse:
            self.bus.dial(self.bus_address)

    def subscribe(self, topic: str, callback: Callable):
        self.subscribe_topics[topic] = callback

    def unsubscribe(self, topic: str):
        del self.subscribe_topics[topic]

    def publish(self, topic: str, data: Any):
        message = MeshMessage(topic, data, self.node_id)
        self.bus.send(message.to_json().encode())

    def receive(self):
        try:
            data = self.bus.recv()
            message = MeshMessage(**json.loads(data.decode()))
            if message.topic in self.subscribe_topics and message.node_id != self.node_id:
                self.subscribe_topics[message.topic](message.data)
        except pynng.Timeout as e:
            pass

    def stop(self):
        self.bus.close()
        self.subscribe_topics = {}
        self.node_id = ""
        self.bus_address = ""
