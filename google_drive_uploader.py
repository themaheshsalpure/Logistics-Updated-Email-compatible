"""
Google Drive Uploader with OAuth2 Authentication
Uses YOUR personal Google Drive storage instead of service account
"""
import os
import pickle
from pathlib import Path
from typing import Optional

try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    GDRIVE_AVAILABLE = True
except ImportError:
    GDRIVE_AVAILABLE = False
    print("Google Drive libraries not installed. Run: pip install google-api-python-client google-auth-oauthlib")

# Import config
try:
    from config import GOOGLE_DRIVE_FOLDER_ID, BASE_DIR
except ImportError:
    GOOGLE_DRIVE_FOLDER_ID = ""
    BASE_DIR = Path(__file__).parent

# OAuth2 scopes - full access to Drive files
SCOPES = ['https://www.googleapis.com/auth/drive.file']

# Paths for OAuth2 credentials
OAUTH_CREDENTIALS_FILE = str(Path(BASE_DIR) / "Drive key" / "oauth_credentials.json")
TOKEN_FILE = str(Path(BASE_DIR) / "Drive key" / "token.pickle")


class GoogleDriveOAuthUploader:
    """
    Uploads files to Google Drive using OAuth2 (YOUR storage).
    First run will open browser for consent. After that, uses saved token.
    """
    
    def __init__(self, folder_id: str = None):
        """Initialize the OAuth uploader."""
        self.folder_id = folder_id or GOOGLE_DRIVE_FOLDER_ID
        self.service = None
        self.creds = None
        
        if GDRIVE_AVAILABLE:
            self._authenticate()
    
    def _authenticate(self):
        """Authenticate using OAuth2 flow."""
        try:
            # Check if we have saved token
            if os.path.exists(TOKEN_FILE):
                with open(TOKEN_FILE, 'rb') as token:
                    self.creds = pickle.load(token)
            
            # If no valid credentials, do OAuth flow
            if not self.creds or not self.creds.valid:
                if self.creds and self.creds.expired and self.creds.refresh_token:
                    # Refresh expired token
                    self.creds.refresh(Request())
                else:
                    # New OAuth flow - opens browser
                    if not os.path.exists(OAUTH_CREDENTIALS_FILE):
                        print(f"✗ OAuth credentials file not found: {OAUTH_CREDENTIALS_FILE}")
                        print("  Download 'OAuth 2.0 Client ID' from Google Cloud Console")
                        return
                    
                    flow = InstalledAppFlow.from_client_secrets_file(
                        OAUTH_CREDENTIALS_FILE, SCOPES
                    )
                    self.creds = flow.run_local_server(port=0)
                
                # Save token for next time
                with open(TOKEN_FILE, 'wb') as token:
                    pickle.dump(self.creds, token)
                print("✓ OAuth token saved for future use")
            
            # Build Drive service
            self.service = build('drive', 'v3', credentials=self.creds)
            print("✓ Google Drive OAuth service initialized")
            
        except Exception as e:
            print(f"✗ OAuth authentication failed: {e}")
            self.service = None
    
    def upload_file(self, file_path: str, file_name: str = None) -> Optional[str]:
        """Upload a file to Google Drive."""
        if not self.service:
            print("✗ Google Drive service not available")
            return None
        
        if not os.path.exists(file_path):
            print(f"✗ File not found: {file_path}")
            return None
        
        try:
            if not file_name:
                file_name = os.path.basename(file_path)
            
            mime_type = self._get_mime_type(file_path)
            
            file_metadata = {
                'name': file_name,
                'parents': [self.folder_id]
            }
            
            media = MediaFileUpload(file_path, mimetype=mime_type, resumable=True)
            
            file = self.service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id, name, webViewLink'
            ).execute()
            
            file_id = file.get('id')
            file_link = file.get('webViewLink', '')
            
            print(f"✓ File uploaded successfully!")
            print(f"  Name: {file.get('name')}")
            print(f"  ID: {file_id}")
            if file_link:
                print(f"  Link: {file_link}")
            
            return file_id
            
        except Exception as e:
            print(f"✗ Upload failed: {e}")
            return None
    
    def _get_mime_type(self, file_path: str) -> str:
        """Get MIME type based on file extension."""
        ext = Path(file_path).suffix.lower()
        mime_types = {
            '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            '.xls': 'application/vnd.ms-excel',
            '.csv': 'text/csv',
            '.pdf': 'application/pdf',
            '.html': 'text/html',
            '.json': 'application/json',
            '.txt': 'text/plain'
        }
        return mime_types.get(ext, 'application/octet-stream')
    
    def is_available(self) -> bool:
        """Check if uploader is ready."""
        return self.service is not None


def upload_to_drive(file_path: str, file_name: str = None) -> Optional[str]:
    """Upload file using OAuth2 (YOUR Drive storage)."""
    uploader = GoogleDriveOAuthUploader()
    return uploader.upload_file(file_path, file_name)


if __name__ == "__main__":
    print("Testing Google Drive OAuth Uploader...")
    print("=" * 50)
    print(f"OAuth credentials: {OAUTH_CREDENTIALS_FILE}")
    print(f"Token file: {TOKEN_FILE}")
    print()
    
    uploader = GoogleDriveOAuthUploader()
    if uploader.is_available():
        print("✓ Uploader is ready!")
    else:
        print("✗ Uploader not available")
