import os
from pathlib import Path
from configparser import ConfigParser


class ConfigReader:
    """Configuration reader for loading properties from config file"""
    
    _properties = None
    _config_path = None
    
    @classmethod
    def _load_config(cls):
        """Load the config file once (lazy loading)"""
        if cls._properties is None:
            cls._properties = ConfigParser()
            
            # Try multiple possible config file locations
            possible_paths = [
                "src/main/resources/config.properties",
                "config.properties",
                "resources/config.properties",
                os.path.join(Path(__file__).parent.parent, "config.properties")
            ]
            
            config_loaded = False
            for config_path in possible_paths:
                if os.path.exists(config_path):
                    try:
                        # For .properties files, we need to add a section header
                        # or read as key-value pairs
                        with open(config_path, 'r') as f:
                            content = f.read()
                            
                        # Check if file has sections (INI format) or is plain properties
                        if '[' not in content:
                            # Plain properties file - add default section
                            content = '[DEFAULT]\n' + content
                        
                        cls._properties.read_string(content)
                        cls._config_path = config_path
                        config_loaded = True
                        print(f"Config loaded from: {config_path}")
                        break
                    except Exception as e:
                        print(f"Failed to load config from {config_path}: {e}")
                        continue
            
            if not config_loaded:
                raise RuntimeError(
                    f"Failed to load config.properties. Tried paths: {possible_paths}"
                )
    
    @classmethod
    def get_property(cls, key, default=None):
        """
        Get a property value by key
        
        Args:
            key: The property key to retrieve
            default: Default value if key is not found
            
        Returns:
            The property value as a string, or default if not found
        """
        cls._load_config()
        
        # Try to get from DEFAULT section first
        try:
            value = cls._properties.get('DEFAULT', key)
            return value
        except:
            pass
        
        # Try all sections
        for section in cls._properties.sections():
            if cls._properties.has_option(section, key):
                return cls._properties.get(section, key)
        
        # Return default if not found
        if default is not None:
            return default
        
        raise KeyError(f"Property '{key}' not found in config file")
    
    @classmethod
    def get_all_properties(cls):
        """Get all properties as a dictionary"""
        cls._load_config()
        all_props = {}
        
        # Get DEFAULT section properties
        all_props.update(dict(cls._properties.items('DEFAULT')))
        
        # Get properties from other sections
        for section in cls._properties.sections():
            all_props.update(dict(cls._properties.items(section)))
        
        return all_props
    
    @classmethod
    def has_property(cls, key):
        """Check if a property exists"""
        cls._load_config()
        
        if cls._properties.has_option('DEFAULT', key):
            return True
        
        for section in cls._properties.sections():
            if cls._properties.has_option(section, key):
                return True
        
        return False


# Convenience function for backward compatibility
def get_property(key, default=None):
    """Get a property value by key"""
    return ConfigReader.get_property(key, default)