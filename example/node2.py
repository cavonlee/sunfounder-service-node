# Node 2
#
# Node 2 is main node with fan
#
# Node 2 set peripherals to node 1
# and they communicated to each other
# 
from sunfounder_service_node.service_node import ServiceNode
from typing import Dict, Any

PERIPHERALS = {
    # "temperature",
    "fan",
    "led",
}

class Node2(ServiceNode):
    def __init__(self, app_name: str, bus_address: str, config_file: str):
        node_id = "node2"
        # Set peripherals will automatically publish set peripheral
        super().__init__(node_id, app_name, bus_address, config_file, peripherals=PERIPHERALS)

        self.subscribe("node1/temperature", self.handle_fan)

    def handle_fan(self, data: Dict[str, Any]) -> None:
        """Handle fan"""
        self.log.info(f"Handle fan: {data}")
        temperature = data["temperature"]
        if temperature > 30:
            self.data["fan"] = "on"
        else:
            self.data["fan"] = "off"
        self.publish("node2/fan", self.data)

    def on_start(self) -> None:
        """Start the node"""
        self.log.info(f"Node {self.node_id} started")

    async def main(self) -> None:
        """Loop the node"""
        while True:
            self.publish("command/set_led", {"led": "on"})
            await self.sleep(1)
            self.publish("command/set_led", {"led": "off"})
            await self.sleep(1)

    def on_stop(self) -> None:
        """Stop the node"""
        self.log.info(f"Node {self.node_id} stopped")

if __name__ == "__main__":
    node = Node2("app1", "ipc:///tmp/test", "config.json")
    node.run()
