"""
Configuration settings for the Logistics Status Update System
"""
import os
from pathlib import Path

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent

# Output directory for updated Excel files
OUTPUT_DIR = BASE_DIR / "output file"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# ========================================
# SafeExpress Tracking API Configuration
# ========================================
TRACKING_API_URL = "https://dgapi.safexpress.com/sfxweb/waybillinvoicetracking/v1/trackingbytype"
TRACKING_API_TIMEOUT = 30  # seconds
TRACKING_API_TOKEN = "eyJraWQiOiJ4ZStWNmxscE9XWHM4NitFZ1JhWTdSTkIwdzhFZGNWR1UwZm5qWWw3bkNzPSIsImFsZyI6IlJTMjU2In0.eyJzdWIiOiI1YzFscnBoNzYxNW92czE2c245cnBwdmwzYSIsInRva2VuX3VzZSI6ImFjY2VzcyIsInNjb3BlIjoic2VydmVyXC9ib29raW5ncG9kIiwiYXV0aF90aW1lIjoxNzY2ODIyNzI3LCJpc3MiOiJodHRwczpcL1wvY29nbml0by1pZHAuYXAtc291dGgtMS5hbWF6b25hd3MuY29tXC9hcC1zb3V0aC0xXzJrR25OTFQwMiIsImV4cCI6MTc2NjkwOTEyNywiaWF0IjoxNzY2ODIyNzI3LCJ2ZXJzaW9uIjoyLCJqdGkiOiI0YWM1Y2FmMi04ZTM1LTQ1YjYtOGE4Yy1jMWRmOGVjYWU5MmYiLCJjbGllbnRfaWQiOiI1YzFscnBoNzYxNW92czE2c245cnBwdmwzYSJ9.eXysVTGXUeQwS965BUKA4wo9NXSuFA5BlvHfaP4DY-S7m3JkNFQRQsCJBgxOKggYILBVv4V83Jm2VwOh2fjkJsjTCFkzq2haD2Cb3CJhzeWmq23b7rmtSDlhiv0UCq-TKicpxesaseJJD4EHDG25VolOIa8V6bgE0TUVPXFKiwDJO4UXetimJWaSZCIBGO3bn8ksdiankWCxOU5b_HyhuO66IOtuq5yy590RKS85oAAm3_bnej_PW0CEll7MD9oepwjOSC0YFBThTaeYhESctvroA4kfG28Bf7fl1sbQ4MuXkVhpfmUcxMkHqt1XU02fxTlTO2fFCmYarj0AHty3Mg"
TRACKING_USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"

# ========================================
# Processing Configuration
# ========================================
LR_NUMBER_LENGTH = 12  # Valid LR numbers must be exactly 12 characters
BATCH_SIZE = 25  # Number of LR numbers to process in each batch
MAX_CONCURRENT_REQUESTS = 5  # Maximum concurrent API calls
BATCH_DELAY = 5  # Seconds to wait between batches

# API Retry Configuration
MAX_RETRIES = 3
RETRY_DELAY = 1  # Initial delay in seconds (exponential backoff)
RETRY_BACKOFF_FACTOR = 2

# ========================================
# Excel Column Names
# ========================================
EXCEL_COLUMNS = {
    "LR_NUMBER": "LrNumber",
    "LSP_NAME": "LSPName",
    "EDD": "EDD",
    "DELIVERY_FORMAT": "Delivery Format",
    "CURRENT_STATUS": "Current Status",
    "DELAY_BY": "Delay by",
}

REQUIRED_COLUMNS = ["LrNumber", "Delivery Format", "Current Status"]

# ========================================
# Claude AI Configuration (Optional)
# ========================================
CLAUDE_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")  # Set via environment variable
CLAUDE_MODEL = "claude-3-5-sonnet-20241022"
CLAUDE_TIMEOUT = 30  # seconds

# ========================================
# Google Drive Configuration (OAuth2)
# ========================================
# Folder ID: Get from Google Drive folder URL
# Example: https://drive.google.com/drive/folders/YOUR_FOLDER_ID_HERE
GOOGLE_DRIVE_FOLDER_ID = "1S5IZ0O1jhM_QeWFyQpRB12_Mc78OOBCt"

# Enable/disable Google Drive upload
GOOGLE_DRIVE_UPLOAD_ENABLED = True

# Storage Control:
# - False: Save to Google Drive ONLY (no local copy)
# - True: Save to BOTH Google Drive AND local output folder
SAVE_TO_LOCAL_ALSO = False

# ========================================
# Logging
# ========================================
LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

LOST_THRESHOLD_DAYS = 30

# ========================================
# Dashboard Configuration
# ========================================
DASHBOARD_URL = "https://drive.google.com/file/d/1p-qQgnPaT-gkPo5GV4yAZWQpccPiJEEb/view?usp=sharing"