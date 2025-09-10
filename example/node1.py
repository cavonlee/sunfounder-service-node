# Node 1
#
# Node 1 is a temperature sensor with LED
#
from sunfounder_service_node.service_node import ServiceNode
import random
from typing import Dict, Any

class Node1(ServiceNode):
    def __init__(self, app_name: str, bus_address: str, config_file: str):
        node_id = "node1"
        super().__init__(node_id, app_name, bus_address, config_file)
        self.subscribe("command/set_led", self.set_led)
        self.unit = "C"

    def set_led(self, data: Dict[str, Any]) -> None:
        """Set led"""
        self.log.info(f"Set led to {data['led']}")
        self.data["led"] = data["led"]

    def get_temperature(self) -> int:
        temperature_c = random.randint(30,40)
        if self.unit == "C":
            return temperature_c
        else:
            return temperature_c * 9 / 5 + 32

    def on_config_changed(self, new_config: dict, init=False) -> None:
        if "unit" in new_config:
            self.unit = new_config["unit"]

    def on_start(self) -> None:
        """Start the node"""
        self.log.info(f"Node {self.node_id} started")

    async def main(self) -> None:
        """Loop the node"""
        while True:
            if "temperature" in self.peripherals:
                temperature = self.get_temperature()
                self.data["temperature"] = temperature
            if "led" in self.peripherals:
                self.data["led"] = self.config.get("led", 0)
            self.publish("node1/data", self.data)
            await self.sleep(1)

    def on_stop(self) -> None:
        """Stop the node"""
        self.log.info(f"Node {self.node_id} stopped")

if __name__ == "__main__":
    node = Node1("app1", "ipc:///tmp/test", "config.json")
    node.run()
