import json
import os
from pathlib import Path
from typing import Dict, Optional


class XPathUtils:
    """Utility class for loading and retrieving XPath expressions from JSON file"""
    
    _xpath_map: Dict[str, str] = {}
    _loaded = False
    _file_path = None
    
    @classmethod
    def load_xpaths(cls, file_path: str):
        """
        Load XPath key-value pairs from JSON file
        
        Args:
            file_path: Path to the JSON file containing XPath mappings
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            json.JSONDecodeError: If the file is not valid JSON
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"XPath configuration file not found: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                json_data = json.load(f)
            
            # Clear existing mappings
            cls._xpath_map.clear()
            
            # Load all key-value pairs
            for key, value in json_data.items():
                cls._xpath_map[key] = value
            
            cls._loaded = True
            cls._file_path = file_path
            print(f"Loaded {len(cls._xpath_map)} XPath mappings from {file_path}")
            
        except json.JSONDecodeError as e:
            raise json.JSONDecodeError(
                f"Invalid JSON in XPath configuration file: {file_path}",
                e.doc, e.pos
            )
        except Exception as e:
            raise RuntimeError(f"Failed to load XPath configuration: {e}")
    
    @classmethod
    def get(cls, key: str, default: Optional[str] = None) -> Optional[str]:
        """
        Get XPath value by key
        
        Args:
            key: The XPath key to retrieve
            default: Default value if key is not found
            
        Returns:
            The XPath string, or default if not found
            
        Raises:
            RuntimeError: If XPaths haven't been loaded yet
            KeyError: If key is not found and no default is provided
        """
        if not cls._loaded:
            raise RuntimeError(
                "XPaths not loaded. Call XPathUtils.load_xpaths(file_path) first."
            )
        
        if key in cls._xpath_map:
            return cls._xpath_map[key]
        elif default is not None:
            return default
        else:
            raise KeyError(
                f"XPath key '{key}' not found in loaded configuration. "
                f"Available keys: {list(cls._xpath_map.keys())}"
            )
    
    @classmethod
    def has_key(cls, key: str) -> bool:
        """
        Check if an XPath key exists
        
        Args:
            key: The XPath key to check
            
        Returns:
            True if key exists, False otherwise
        """
        return key in cls._xpath_map
    
    @classmethod
    def get_all_keys(cls) -> list:
        """
        Get all available XPath keys
        
        Returns:
            List of all XPath keys
        """
        return list(cls._xpath_map.keys())
    
    @classmethod
    def get_all_xpaths(cls) -> Dict[str, str]:
        """
        Get all XPath mappings
        
        Returns:
            Dictionary of all XPath key-value pairs
        """
        return cls._xpath_map.copy()
    
    @classmethod
    def reload(cls):
        """Reload XPaths from the previously loaded file"""
        if cls._file_path is None:
            raise RuntimeError("No file path available for reload. Load XPaths first.")
        cls.load_xpaths(cls._file_path)
    
    @classmethod
    def is_loaded(cls) -> bool:
        """Check if XPaths have been loaded"""
        return cls._loaded
    
    @classmethod
    def clear(cls):
        """Clear all loaded XPath mappings"""
        cls._xpath_map.clear()
        cls._loaded = False
        cls._file_path = None


# Convenience functions for backward compatibility
def load_xpaths(file_path: str):
    """Load XPath mappings from JSON file"""
    XPathUtils.load_xpaths(file_path)


def get(key: str, default: Optional[str] = None) -> Optional[str]:
    """Get XPath value by key"""
    return XPathUtils.get(key, default)