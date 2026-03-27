"""Google API authentication for QBR slide generation."""

import os
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = [
    "https://www.googleapis.com/auth/presentations",
    "https://www.googleapis.com/auth/drive.file",
]

TOKEN_PATH = Path("token.json")
CREDENTIALS_PATH = Path("credentials.json")


def get_credentials(
    credentials_path: Path = CREDENTIALS_PATH,
    token_path: Path = TOKEN_PATH,
) -> Credentials:
    """Get or refresh Google API credentials.

    On first run, opens a browser for OAuth consent. Subsequent runs
    use the cached token.
    """
    creds = None

    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not credentials_path.exists():
                raise FileNotFoundError(
                    f"Missing {credentials_path}. Download OAuth credentials from "
                    "Google Cloud Console and save them to this path."
                )
            flow = InstalledAppFlow.from_client_secrets_file(
                str(credentials_path), SCOPES
            )
            creds = flow.run_local_server(port=0)

        token_path.write_text(creds.to_json())

    return creds


def get_slides_service(credentials: Credentials | None = None):
    """Build and return a Google Slides API service instance."""
    if credentials is None:
        credentials = get_credentials()
    return build("slides", "v1", credentials=credentials)


def get_drive_service(credentials: Credentials | None = None):
    """Build and return a Google Drive API service instance."""
    if credentials is None:
        credentials = get_credentials()
    return build("drive", "v3", credentials=credentials)
