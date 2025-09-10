from .service_node import ServiceNode
from .version import __version__

def create_launcher(
    Node: ServiceNode,
    description: str,
) -> None:
    def main() -> None:
        import argparse

        parser = argparse.ArgumentParser(description=description)
        parser.add_argument("-n", "--name", type=str, required=True, help="App name")
        parser.add_argument("-c", "--config", type=str, required=True, help="Config file")
        args = parser.parse_args()

        node = Node(args.name, args.config)
        node.run()

    return main()