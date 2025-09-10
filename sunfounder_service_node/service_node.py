import signal
import json
import asyncio
from typing import Dict, List, Any, Callable

from .config import Config
from .logger import Logger
from .mesh import Mesh

class ServiceNode:
    """SunFounder Service Node Base Class"""
    REFRESH_TIMEOUT = 1
    BASE_ADDRESS = "ipc:///tmp/sunfounder/"

    def __init__(self,
        node_id: str,
        config_file: str,
        app_name: str = None,
        peripherals: List[str] = [],
    ):
        # Basic data
        self.node_id = node_id
        self.bus_address = self.BASE_ADDRESS + node_id
        self.subscribers: Dict[str, Callable] = {}
        self.task_receive: asyncio.Task = None
        self.task_main: asyncio.Task = None

        # Node data
        self.data: Dict[str, Any] = {}
        self.peripherals = set(peripherals)
        self.config = Config(config_file)
        self.app_name = "Not Set"

        # init
        self.mesh = Mesh(bus_address=self.bus_address, node_id=self.node_id)
        self.log = Logger(node_id=self.node_id)
        self.running = False

        # settings
        self._handle_config_changed(self.config.dict(), init=True)
        self._setup_signal_handlers()
        self.subscribe("basic/config", self._handle_config_changed)
        self.subscribe("basic/peripherals", self._handle_peripherals_changed)
        self.subscribe("basic/data", self._handle_set_data)
        self.subscribe("basic/app_name", self._handle_set_app_name)
        if len(self.peripherals) > 0:
            self._register_peripherals(self.peripherals)
        if app_name:
            self.app_name = app_name
            self.publish("basic/app_name", app_name)

    # ------------------------------
    # Internal methods
    # ------------------------------
    def _setup_signal_handlers(self) -> None:
        """Setup signal handlers for clean shutdown"""
        signal.signal(signal.SIGINT, self._handle_signal)
        signal.signal(signal.SIGTERM, self._handle_signal)
        self.log.debug(f"Set signal handlers done")

    def _handle_signal(self, signum: int, frame) -> None:
        """Handle signal for clean shutdown"""
        self.log.info(f"Signal {signum} received, prepare to exit")
        self.running = False
        if self.task_receive:
            self.task_receive.cancel()
        if self.task_main:
            self.task_main.cancel()

    def _register_peripherals(self, peripherals: List[str]) -> None:
        """Register a peripheral"""
        self._handle_peripherals_changed(peripherals)
        self.log.debug(f"Register peripherals {peripherals}")
        self.publish("basic/peripherals", list(self.peripherals))

    def _handle_config_changed(self, new_config, init=False) -> None:
        """Update config from file"""
        if "debug_level" in new_config:
            self.log.info(f"Set debug_level to {new_config['debug_level']}")
            self.log.set_level(new_config["debug_level"])
        patch = self.on_config_changed(new_config, init=init)
        self.config.update(patch)
        self.log.debug(f"Config updated, new config: {self.config}")

    def _handle_peripherals_changed(self, new_peripherals: List[str]) -> None:
        """Update peripherals from file"""
        self.log.info(f"Set peripherals to {new_peripherals}")
        self.peripherals.update(new_peripherals)
        self.on_peripherals_changed(new_peripherals)
        self.log.debug(f"Peripherals updated, new peripherals: {self.peripherals}")

    def _handle_set_data(self, new_data: Dict[str, Any]) -> None:
        """Update data from file"""
        self.log.info(f"Set data to {new_data}")
        self.data.update(new_data)
        self.on_data_changed(new_data)
        self.log.debug(f"Data updated, new data: {self.data}")

    def _handle_set_app_name(self, new_app_name: str) -> None:
        """Update app name from file"""
        self.log.info(f"Set app name to {new_app_name}")
        self.app_name = new_app_name

    async def _task_receive(self) -> None:
        """Receive data from mesh"""
        try:
            while self.running:
                self.mesh.receive()
                await asyncio.sleep(self.REFRESH_TIMEOUT/1000)
        except asyncio.CancelledError:
            self.log.info("Receive loop cancelled")
        except Exception as e:
            self.log.exception(f"Error in _task_receive: {e}")

    async def _task_main(self) -> None:
        """Main loop"""
        try:
            await self.main()
        except asyncio.CancelledError:
            self.log.info("Main loop cancelled")
        except Exception as e:
            self.log.exception(f"Error in _main: {e}")

    # ------------------------------
    # Control methods
    # ------------------------------
    def subscribe(self, topic: str, callback: Callable) -> None:
        """Subscribe to a topic"""
        self.mesh.subscribe(topic, callback)
        self.log.debug(f"Subscribe to topic {topic}")

    def unsubscribe(self, topic: str) -> None:
        """Unsubscribe from a topic"""
        self.mesh.unsubscribe(topic)
        self.log.debug(f"Unsubscribe from topic {topic}")

    def publish(self, topic: str, data: Dict[str, Any]) -> None:
        """Publish data to a topic"""
        self.mesh.publish(topic, data)
        self.log.debug(f"Publish data to topic {topic}: {json.dumps(data)}")

    async def sleep(self, seconds: float) -> None:
        """Sleep for a while"""
        await asyncio.sleep(seconds)

    def publish_data(self, data: Dict[str, Any]) -> None:
        """Publish data to the mesh"""
        self.publish("basic/data", data)

    def publish_config(self, config: Dict[str, Any]) -> None:
        """Publish config to the mesh"""
        self.publish("basic/config", config)

    # ------------------------------
    # Node life cycle
    # ------------------------------
    async def _run(self) -> None:
        """Run the node"""
        self.running = True
        self.mesh.start()
        self.on_start()

        self.task_receive = asyncio.create_task(self._task_receive())
        self.task_main = asyncio.create_task(self._task_main())
        await asyncio.gather(self.task_receive, self.task_main)

        self.on_stop()
        self.mesh.stop()

    def run(self) -> None:
        """Run the node"""
        asyncio.run(self._run())

    # ------------------------------
    # Preset function for child class
    # ------------------------------
    def on_peripherals_changed(self, new_peripherals: List[str]) -> None:
        """Called when the peripherals is changed"""
        pass

    def on_config_changed(self, new_config: Dict[str, Any], init=False) -> None:
        """Called when the config is changed"""
        return {}

    def on_data_changed(self, new_data: Dict[str, Any]) -> None:
        """Called when the data is changed"""
        pass

    def on_start(self) -> None:
        """Called when the node starts"""
        pass

    def on_stop(self) -> None:
        """Called when the node stops"""
        pass

    async def main(self) -> None:
        """Called in the main"""
        while self.running:
            await asyncio.sleep(1)
