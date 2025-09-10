import configparser
import os

class ConfigTxt:
    PATH = "/boot/firmware/config.txt"
    BACKUP_PATH = "/boot/config.txt"
    def __init__(self, config_file: str = None):
        if config_file is not None:
            if not os.path.exists(config_file):
                raise FileNotFoundError(f'Config file not found: {config_file}')
            self.config_file = config_file
        else:
            # check if config file exists
            if not os.path.exists(self.PATH):
                if os.path.exists(self.BACKUP_PATH):
                    self.config_file = self.BACKUP_PATH
                else:
                    raise FileNotFoundError(f'Config file not found: {self.PATH} and {self.BACKUP_PATH}')
        self.config = configparser.ConfigParser()
        self.config.read(self.config_file)

    def get(self, section: str, option: str) -> str:
        """
        Get the value of the option in the section.
        """
        return self.config.get(section, option)

    def set(self, section: str, option: str, value: str):
        """
        Set the value of the option in the section.
        """
        self.config.set(section, option, value)

    def set_dt_param(self, name: str, value: str):
        """
        Set the dt_param in the config file.
        """
        self.config.set('all', f'dt_param={name}', value)

    def get_dt_param(self, name: str) -> str:
        """
        Get the dt_param in the config file.
        """
        return self.config.get('all', f'dt_param={name}')

    def save(self):
        """
        Save the config file.
        """
        with open(self.config_file, 'w') as f:
            self.config.write(f)
