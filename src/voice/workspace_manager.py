import os
import pickle
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from src.core.logger import logger

# The scopes required for the assistant
SCOPES = [
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/calendar',
    'https://www.googleapis.com/auth/drive.file'
]

class WorkspaceManager:
    def __init__(self, credentials_path='config/credentials.json', token_path='config/token.pickle'):
        self.credentials_path = credentials_path
        self.token_path = token_path
        self.creds = None
        self.services = {}

    def authenticate(self):
        """Authenticates the user and returns the credentials."""
        if os.path.exists(self.token_path):
            with open(self.token_path, 'rb') as token:
                self.creds = pickle.load(token)
        
        # If there are no (valid) credentials available, let the user log in.
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                logger.info("Refreshing Google Workspace token...")
                self.creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_path):
                    logger.error(f"Credentials file not found at {self.credentials_path}. Please follow the setup guide.")
                    return False
                
                logger.info("Opening browser for Google Workspace authentication...")
                flow = InstalledAppFlow.from_client_secrets_file(self.credentials_path, SCOPES)
                self.creds = flow.run_local_server(port=0)
            
            # Save the credentials for the next run
            with open(self.token_path, 'wb') as token:
                pickle.dump(self.creds, token)
        
        return True

    def _get_service(self, service_name, version):
        """Lazy load and reuse service instances."""
        key = f"{service_name}_{version}"
        if key not in self.services:
            if not self.creds:
                if not self.authenticate():
                    return None
            self.services[key] = build(service_name, version, credentials=self.creds)
        return self.services[key]

    # --- Gmail ---
    def get_unread_emails(self, max_results=5):
        """Fetches unread emails from the inbox."""
        service = self._get_service('gmail', 'v1')
        if not service: return "Authentication failed."
        
        try:
            results = service.users().messages().list(userId='me', q='is:unread', maxResults=max_results, fields='messages(id)').execute()
            messages = results.get('messages', [])
            
            if not messages:
                return "You have no unread emails."
            
            summaries = []
            for msg in messages:
                # get subject and snippet
                m = service.users().messages().get(userId='me', id=msg['id'], format='metadata', metadataHeaders=['Subject', 'From']).execute()
                headers = {h['name']: h['value'] for h in m['payload']['headers']}
                summaries.append(f"From {headers.get('From', 'Unknown')} regarding {headers.get('Subject', 'No Subject')}")
            
            return summaries
        except Exception as e:
            logger.error(f"Gmail Error: {e}")
            return f"Error accessing Gmail: {e}"

    # --- Calendar ---
    def get_upcoming_events(self, max_results=5):
        """Lists upcoming events on the primary calendar."""
        service = self._get_service('calendar', 'v3')
        if not service: return "Authentication failed."
        
        try:
            from datetime import datetime
            now = datetime.utcnow().isoformat() + 'Z' # 'Z' indicates UTC time
            
            events_result = service.events().list(calendarId='primary', timeMin=now,
                                                maxResults=max_results, singleEvents=True,
                                                orderBy='startTime', fields='items(summary,start)').execute()
            events = events_result.get('items', [])
            
            if not events:
                return "No upcoming events found."
            
            summaries = []
            for event in events:
                start = event['start'].get('dateTime', event['start'].get('date'))
                summaries.append(f"{event['summary']} at {start}")
            
            return summaries
        except Exception as e:
            logger.error(f"Calendar Error: {e}")
            return f"Error accessing Calendar: {e}"

    # --- Drive ---
    def list_drive_files(self, max_results=5):
        """Lists files in the user's Google Drive."""
        service = self._get_service('drive', 'v3')
        if not service: return "Authentication failed."
        
        try:
            results = service.files().list(
                pageSize=max_results, fields="nextPageToken, files(id, name)").execute()
            items = results.get('files', [])

            if not items:
                return "No files found in your Google Drive."
            
            return [item['name'] for item in items]
        except Exception as e:
            logger.error(f"Drive Error: {e}")
            return f"Error accessing Google Drive: {e}"

    def create_doc(self, title):
        """Creates a new Google Doc."""
        service = self._get_service('docs', 'v1')
        if not service: return "Authentication failed."
        
        try:
            body = {'title': title}
            doc = service.documents().create(body=body, fields='documentId,title').execute()
            url = f"https://docs.google.com/document/d/{doc.get('documentId')}/edit"
            logger.info(f"Created Google Doc: {url}")
            return f"Created document {title}. opening it now.", url
        except Exception as e:
            logger.error(f"Docs Error: {e}")
            return f"Error creating Google Doc: {e}", None

workspace_manager = WorkspaceManager()
