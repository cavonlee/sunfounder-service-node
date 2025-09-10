import json
import os

class Config:
    """Config class"""
    def __init__(self, path: str, auto_save: bool = True):
        self.path = path
        self.auto_save = auto_save
        if path.endswith('.json'):
            self.mode = "json"
        else:
            raise ValueError('Config file must be json format')
        
        if not os.path.exists(path):
            dir = os.path.dirname(path)
            if dir != '':
                os.makedirs(os.path.dirname(path), exist_ok=True)

        if self.mode == "json":
            self.path = path
            if not os.path.exists(path):
                with open(path, 'w') as f:
                    json.dump({}, f)
                    self.config = {}
            else:
                with open(path, 'r') as f:
                    self.config = json.load(f)
        else:
            raise ValueError('Config file must be json format')

    def get(self, key: str, default=None):
        """Get config value by key"""
        return self.config.get(key, default)

    def set(self, key: str, value):
        """Set config value by key"""
        self.config[key] = value
        if self.auto_save:
            self.save()

    def save(self):
        """Save config to file"""
        with open(self.path, 'w') as f:
            if self.mode == "json":
                json.dump(self.config, f, indent=4)
            elif self.mode == "yaml":
                yaml.dump(self.config, f, default_flow_style=False)
            else:
                raise ValueError('Config file must be json or yaml format')

    def __getitem__(self, key: str):
        """Get config value by key"""
        return self.config[key]

    def __setitem__(self, key: str, value):
        """Set config value by key"""
        self.set(key, value)

    def update(self, new_config: dict):
        """Update config from dict"""
        self.config.update(new_config)
        if self.auto_save:
            self.save()

    def dict(self):
        """Return config as dict"""
        return self.config

    def __str__(self):
        """Return config as string"""
        return str(self.config)
