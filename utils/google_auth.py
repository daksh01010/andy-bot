"""Google Authentication Helper for OAuth 2.0 flow"""

import os
import json
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from typing import Optional, List

class GoogleAuth:
    def __init__(self, credentials_file: str, token_file: str, scopes: List[str]):
        """
        Initialize Google Auth helper
        
        Args:
            credentials_file: Path to OAuth 2.0 credentials JSON file
            token_file: Path to store access tokens
            scopes: List of OAuth scopes needed
        """
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.scopes = scopes
        self.creds = None
        
    def authenticate(self) -> Optional[Credentials]:
        """
        Authenticate and return credentials
        
        Returns:
            Google OAuth credentials or None if failed
        """
        # Check if token file exists and load existing credentials
        if os.path.exists(self.token_file):
            self.creds = Credentials.from_authorized_user_file(self.token_file, self.scopes)
        
        # If there are no (valid) credentials available, let the user log in
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                try:
                    self.creds.refresh(Request())
                except Exception as e:
                    print(f"Failed to refresh token: {e}")
                    self.creds = None
            
            if not self.creds:
                if not os.path.exists(self.credentials_file):
                    print(f"Credentials file not found: {self.credentials_file}")
                    return None
                    
                try:
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, self.scopes)
                    self.creds = flow.run_local_server(port=0)
                except Exception as e:
                    print(f"Authentication failed: {e}")
                    return None
            
            # Save the credentials for the next run
            try:
                with open(self.token_file, 'w') as token:
                    token.write(self.creds.to_json())
            except Exception as e:
                print(f"Failed to save token: {e}")
        
        return self.creds
    
    def build_service(self, service_name: str, version: str):
        """
        Build and return a Google API service
        
        Args:
            service_name: Name of the Google service (e.g., 'blogger', 'youtube')
            version: API version (e.g., 'v3')
            
        Returns:
            Google API service object or None if failed
        """
        creds = self.authenticate()
        if not creds:
            return None
            
        try:
            service = build(service_name, version, credentials=creds)
            return service
        except Exception as e:
            print(f"Failed to build {service_name} service: {e}")
            return None

# Predefined scopes for different services
BLOGGER_SCOPES = ['https://www.googleapis.com/auth/blogger']
YOUTUBE_SCOPES = [
    'https://www.googleapis.com/auth/youtube.upload',
    'https://www.googleapis.com/auth/youtube'
]
COMBINED_SCOPES = BLOGGER_SCOPES + YOUTUBE_SCOPES
