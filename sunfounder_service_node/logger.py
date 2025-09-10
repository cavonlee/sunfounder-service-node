import logging

class Logger(logging.Logger):
    def __init__(self, node_id=None, level=0):
        super().__init__(node_id, level=level)

        # Create a handler, used for output to the console
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)

        # Define the output format of handler
        console_logger_formatter = f'[{self.name}][%(levelname)s] %(message)s'
        console_handler.setFormatter(console_logger_formatter)

        # Add the handler to the logger
        self.addHandler(console_handler)

    def setLevel(self, level):
        super().setLevel(level)
        for handler in self.handlers:
            handler.setLevel(level)
