"""
Credentials Manager for Satellite Data Access
Handles authentication for various satellite data providers
"""

import os
from typing import Dict, Optional
from pathlib import Path
import json
from cryptography.fernet import Fernet
import getpass


class CredentialsManager:
    """
    Secure credentials management for satellite data access
    Supports Copernicus, NASA Earthdata, and other providers
    """
    
    def __init__(self, credentials_file: str = ".credentials.enc"):
        """
        Initialize credentials manager
        
        Args:
            credentials_file: Path to encrypted credentials file
        """
        self.credentials_file = Path.home() / credentials_file
        self.key_file = Path.home() / ".credentials.key"
        self._ensure_encryption_key()
        
    def _ensure_encryption_key(self):
        """Generate or load encryption key"""
        if not self.key_file.exists():
            key = Fernet.generate_key()
            with open(self.key_file, 'wb') as f:
                f.write(key)
            # Set restrictive permissions
            os.chmod(self.key_file, 0o600)
        
        with open(self.key_file, 'rb') as f:
            self.cipher = Fernet(f.read())
    
    def set_copernicus_credentials(self, username: Optional[str] = None, 
                                  password: Optional[str] = None):
        """
        Set Copernicus Open Access Hub credentials
        
        Args:
            username: Copernicus username (will prompt if not provided)
            password: Copernicus password (will prompt if not provided)
        """
        if not username:
            username = input("Enter Copernicus username: ")
        if not password:
            password = getpass.getpass("Enter Copernicus password: ")
        
        self._save_credentials('copernicus', {
            'username': username,
            'password': password,
            'api_url': 'https://scihub.copernicus.eu/dhus'
        })
        
        print("✓ Copernicus credentials saved successfully")
    
    def set_nasa_earthdata_credentials(self, username: Optional[str] = None,
                                      password: Optional[str] = None):
        """
        Set NASA Earthdata credentials
        
        Args:
            username: NASA Earthdata username
            password: NASA Earthdata password
        """
        if not username:
            username = input("Enter NASA Earthdata username: ")
        if not password:
            password = getpass.getpass("Enter NASA Earthdata password: ")
        
        self._save_credentials('nasa_earthdata', {
            'username': username,
            'password': password,
            'api_url': 'https://urs.earthdata.nasa.gov'
        })
        
        print("✓ NASA Earthdata credentials saved successfully")
    
    def set_planet_api_key(self, api_key: Optional[str] = None):
        """
        Set Planet Labs API key
        
        Args:
            api_key: Planet API key
        """
        if not api_key:
            api_key = getpass.getpass("Enter Planet API key: ")
        
        self._save_credentials('planet', {
            'api_key': api_key,
            'api_url': 'https://api.planet.com'
        })
        
        print("✓ Planet API key saved successfully")
    
    def get_credentials(self, provider: str) -> Dict[str, str]:
        """
        Retrieve credentials for a specific provider
        
        Args:
            provider: Provider name ('copernicus', 'nasa_earthdata', 'planet')
            
        Returns:
            Dictionary containing credentials
        """
        all_creds = self._load_all_credentials()
        
        if provider not in all_creds:
            raise ValueError(f"No credentials found for provider: {provider}")
        
        return all_creds[provider]
    
    def _save_credentials(self, provider: str, credentials: Dict[str, str]):
        """Save encrypted credentials"""
        all_creds = self._load_all_credentials()
        all_creds[provider] = credentials
        
        # Encrypt and save
        encrypted_data = self.cipher.encrypt(json.dumps(all_creds).encode())
        
        with open(self.credentials_file, 'wb') as f:
            f.write(encrypted_data)
        
        # Set restrictive permissions
        os.chmod(self.credentials_file, 0o600)
    
    def _load_all_credentials(self) -> Dict[str, Dict[str, str]]:
        """Load all encrypted credentials"""
        if not self.credentials_file.exists():
            return {}
        
        with open(self.credentials_file, 'rb') as f:
            encrypted_data = f.read()
        
        try:
            decrypted_data = self.cipher.decrypt(encrypted_data)
            return json.loads(decrypted_data.decode())
        except:
            return {}
    
    def test_copernicus_connection(self) -> bool:
        """Test Copernicus credentials"""
        try:
            from sentinelsat import SentinelAPI
            creds = self.get_credentials('copernicus')
            
            api = SentinelAPI(
                creds['username'],
                creds['password'],
                creds['api_url']
            )
            
            # Test with a simple query
            products = api.query(
                area='POINT(34.45 31.5)',  # Gaza coordinates
                date=('20231001', '20231002'),
                platformname='Sentinel-2',
                limit=1
            )
            
            print(f"✓ Copernicus connection successful. Found {len(products)} products.")
            return True
            
        except Exception as e:
            print(f"✗ Copernicus connection failed: {str(e)}")
            return False
    
    def setup_all_credentials(self):
        """Interactive setup for all supported providers"""
        print("=== Satellite Data Credentials Setup ===\n")
        
        # Copernicus
        print("1. Copernicus Open Access Hub")
        print("   Register at: https://scihub.copernicus.eu/dhus/#/self-registration")
        if input("   Set up Copernicus credentials? (y/n): ").lower() == 'y':
            self.set_copernicus_credentials()
            self.test_copernicus_connection()
        
        print("\n2. NASA Earthdata")
        print("   Register at: https://urs.earthdata.nasa.gov/users/new")
        if input("   Set up NASA Earthdata credentials? (y/n): ").lower() == 'y':
            self.set_nasa_earthdata_credentials()
        
        print("\n3. Planet Labs (Commercial)")
        print("   Sign up at: https://www.planet.com/")
        if input("   Set up Planet API key? (y/n): ").lower() == 'y':
            self.set_planet_api_key()
        
        print("\n✓ Credentials setup complete!")


# Environment variable fallback
def get_copernicus_credentials_from_env() -> Optional[Dict[str, str]]:
    """Get Copernicus credentials from environment variables"""
    username = os.environ.get('COPERNICUS_USERNAME')
    password = os.environ.get('COPERNICUS_PASSWORD')
    
    if username and password:
        return {
            'username': username,
            'password': password,
            'api_url': 'https://scihub.copernicus.eu/dhus'
        }
    return None


if __name__ == "__main__":
    # Run interactive setup
    manager = CredentialsManager()
    manager.setup_all_credentials()
