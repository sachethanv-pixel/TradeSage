import os
import gspread
from google.oauth2.service_account import Credentials
from typing import List, Dict, Any
from datetime import datetime

class GoogleSheetsService:
    def __init__(self):
        self.sheet_id = os.getenv("GOOGLE_SHEET_ID")
        self.credentials_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        self.client = None
        self.sheet = None

        if not self.sheet_id:
            print("⚠️ GOOGLE_SHEET_ID not found in environment variables.")

    def _authenticate(self):
        if self.client:
            return True

        try:
            scopes = [
                'https://www.googleapis.com/auth/spreadsheets',
                'https://www.googleapis.com/auth/drive'
            ]

            if self.credentials_path and os.path.exists(self.credentials_path):
                credentials = Credentials.from_service_account_file(
                    self.credentials_path, scopes=scopes)
            else:
                # Fallback to default credentials if path not provided/invalid
                import google.auth
                credentials, _ = google.auth.default(scopes=scopes)

            self.client = gspread.authorize(credentials)
            return True
        except Exception as e:
            print(f"❌ Failed to authenticate with Google Sheets: {e}")
            return False

    def append_news(self, articles: List[Dict[str, Any]], query: str = ""):
        if not self.sheet_id or not self._authenticate():
            return False

        try:
            spreadsheet = self.client.open_by_key(self.sheet_id)
            # Try to find a sheet named "News", otherwise use the first one
            try:
                worksheet = spreadsheet.worksheet("News")
            except gspread.exceptions.WorksheetNotFound:
                worksheet = spreadsheet.get_worksheet(0)

            # Prepare rows
            rows = []
            for article in articles:
                rows.append([
                    datetime.now().isoformat(),
                    query,
                    article.get('title', ''),
                    article.get('summary', ''),
                    article.get('source', ''),
                    article.get('url', ''),
                    article.get('published', ''),
                    article.get('sentiment', 0)
                ])

            if rows:
                # Add header if empty
                if not worksheet.get_all_values():
                    worksheet.append_row([
                        "Timestamp", "Query", "Title", "Summary", "Source", "URL", "Published", "Sentiment"
                    ])

                worksheet.append_rows(rows)
                print(f"✅ Appended {len(rows)} news articles to Google Sheet.")
                return True
        except Exception as e:
            print(f"❌ Error appending to Google Sheet: {e}")
            return False

    def get_news_data(self) -> List[Dict[str, Any]]:
        if not self.sheet_id or not self._authenticate():
            return []

        try:
            spreadsheet = self.client.open_by_key(self.sheet_id)
            try:
                worksheet = spreadsheet.worksheet("News")
            except gspread.exceptions.WorksheetNotFound:
                worksheet = spreadsheet.get_worksheet(0)

            records = worksheet.get_all_records()
            return records
        except Exception as e:
            print(f"❌ Error reading from Google Sheet: {e}")
            return []

# Singleton instance
_sheets_service = None

def get_sheets_service() -> GoogleSheetsService:
    global _sheets_service
    if _sheets_service is None:
        _sheets_service = GoogleSheetsService()
    return _sheets_service
