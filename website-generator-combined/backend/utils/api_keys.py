"""Utility for managing multiple Gemini API keys with automatic rotation on rate limits"""

import os
import random
from typing import Optional, List

class GeminiKeyManager:
    """Manages multiple Gemini API keys with automatic rotation on 429 errors"""
    
    def __init__(self):
        self.keys: List[str] = []
        self.current_key_index = 0
        self._load_keys()
    
    def _load_keys(self):
        """Load all available API keys from environment variables"""
        # First, load from comma-separated GEMINI_API_KEYS (preferred method)
        keys_env = os.getenv('GEMINI_API_KEYS', '')
        if keys_env:
            additional_keys = [k.strip() for k in keys_env.split(',') if k.strip()]
            for key in additional_keys:
                if key and key not in self.keys:
                    self.keys.append(key)
        
        # Primary key (backward compatibility) - add if not already in list
        primary_key = os.getenv('GEMINI_API_KEY')
        if primary_key and primary_key not in self.keys:
            self.keys.append(primary_key)
        
        # Additional keys (GEMINI_API_KEY_1, GEMINI_API_KEY_2, etc.)
        key_index = 1
        while True:
            key = os.getenv(f'GEMINI_API_KEY_{key_index}')
            if key and key not in self.keys:
                self.keys.append(key)
                key_index += 1
            elif not key:
                break
            else:
                key_index += 1  # Skip if duplicate
        
        # Shuffle keys for better distribution
        if len(self.keys) > 1:
            random.shuffle(self.keys)
        
        print(f"[LOG] Loaded {len(self.keys)} Gemini API key(s)")
        if len(self.keys) > 1:
            print(f"[LOG] Keys will be rotated automatically on rate limit errors")
    
    def get_key(self) -> Optional[str]:
        """Get the current API key"""
        if not self.keys:
            return None
        return self.keys[self.current_key_index]
    
    def get_all_keys(self) -> List[str]:
        """Get all available API keys"""
        return self.keys.copy()
    
    def rotate_key(self):
        """Switch to the next API key (call this when getting 429 error)"""
        if len(self.keys) <= 1:
            print("[WARN] Only one key available, cannot rotate")
            return False
        
        self.current_key_index = (self.current_key_index + 1) % len(self.keys)
        print(f"[LOG] Rotated to API key {self.current_key_index + 1}/{len(self.keys)}")
        return True
    
    def has_multiple_keys(self) -> bool:
        """Check if multiple keys are available"""
        return len(self.keys) > 1
    
    def is_rate_limit_error(self, error: Exception) -> bool:
        """Check if the error is a 429 rate limit error"""
        error_str = str(error)
        error_lower = error_str.lower()
        error_type = type(error).__name__.lower()
        
        # Check for 429 status code in error string
        if '429' in error_str:
            return True
        
        # Check for Google's RESOURCE_EXHAUSTED error (case-insensitive)
        if 'resource_exhausted' in error_lower:
            return True
        
        # Check for quota/rate limit keywords
        if 'rate limit' in error_lower or 'quota' in error_lower or 'exceeded' in error_lower:
            return True
        
        # Check for specific exception types that might indicate rate limits
        if '429' in error_type or 'ratelimit' in error_type or 'resourceexhausted' in error_type:
            return True
        
        # Check HTTP status if available
        if hasattr(error, 'status_code') and error.status_code == 429:
            return True
        
        if hasattr(error, 'status') and error.status == 429:
            return True
        
        # Check error.args (Google API exceptions often have error info in args)
        if hasattr(error, 'args') and error.args:
            for arg in error.args:
                arg_str = str(arg).lower()
                if '429' in str(arg) or 'resource_exhausted' in arg_str or 'quota' in arg_str:
                    return True
                # Check if arg is a dict
                if isinstance(arg, dict):
                    if 'error' in arg:
                        nested = arg.get('error', {})
                        if isinstance(nested, dict):
                            code = nested.get('code')
                            status = nested.get('status', '')
                            if code == 429 or status == 'RESOURCE_EXHAUSTED':
                                return True
        
        # Check if error has a dict with error code 429
        if hasattr(error, '__dict__'):
            error_dict = error.__dict__
            if isinstance(error_dict, dict):
                # Check nested error dictionaries
                if 'error' in error_dict:
                    nested = error_dict.get('error', {})
                    if isinstance(nested, dict):
                        code = nested.get('code')
                        status = nested.get('status', '')
                        if code == 429 or status == 'RESOURCE_EXHAUSTED':
                            return True
        
        # Check error message/args for 429
        if hasattr(error, 'message'):
            msg_str = str(error.message).lower()
            if '429' in str(error.message) or 'resource_exhausted' in msg_str:
                return True
        
        return False

# Global instance
_key_manager = GeminiKeyManager()

def get_gemini_key() -> Optional[str]:
    """Get the current Gemini API key"""
    return _key_manager.get_key()

def rotate_gemini_key() -> bool:
    """Rotate to the next Gemini API key"""
    return _key_manager.rotate_key()

def has_multiple_keys() -> bool:
    """Check if multiple API keys are available"""
    return _key_manager.has_multiple_keys()

def is_rate_limit_error(error: Exception) -> bool:
    """Check if error is a rate limit (429) error"""
    return _key_manager.is_rate_limit_error(error)

