
import os.path
import pickle
import base64
from email.mime.text import MIMEText
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from src.core.logger import logger
import datetime

# Scopes required for the application
SCOPES = [
    'https://www.googleapis.com/auth/gmail.send',
    'https://www.googleapis.com/auth/gmail.readonly',
    'https://www.googleapis.com/auth/calendar',
    'https://www.googleapis.com/auth/drive.file'
]

class GoogleWorkspaceManager:
    def __init__(self):
        self.creds = None
        self.service_gmail = None
        self.service_calendar = None
        self.service_drive = None
        self.authenticate()

    def authenticate(self):
        """Authenticates with Google using OAuth2."""
        creds_path = os.path.join(os.getcwd(), 'config', 'credentials.json')
        token_path = os.path.join(os.getcwd(), 'config', 'token.pickle')

        if os.path.exists(token_path):
            with open(token_path, 'rb') as token:
                self.creds = pickle.load(token)

        # If there are no (valid) credentials available, let the user log in.
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                try:
                    self.creds.refresh(Request())
                except Exception as e:
                    logger.warning(f"Token refresh failed: {e}. Re-authenticating.")
                    self.creds = None
            
            if not self.creds:
                if not os.path.exists(creds_path):
                    logger.error("credentials.json not found for Google Workspace.")
                    return

                try:
                    flow = InstalledAppFlow.from_client_secrets_file(creds_path, SCOPES)
                    self.creds = flow.run_local_server(port=0)
                    with open(token_path, 'wb') as token:
                        pickle.dump(self.creds, token)
                except Exception as e:
                    logger.error(f"Authentication failed: {e}")
                    return

        # Build services
        try:
            self.service_gmail = build('gmail', 'v1', credentials=self.creds)
            self.service_calendar = build('calendar', 'v3', credentials=self.creds)
            self.service_drive = build('drive', 'v3', credentials=self.creds)
            logger.info("Google Workspace Services initialized.")
        except Exception as e:
            logger.error(f"Failed to build services: {e}")

    # --- Gmail ---
    def send_email(self, recipient: str, subject: str, message_text: str):
        if not self.service_gmail: return "Gmail service not available."
        
        try:
            message = MIMEText(message_text)
            message['to'] = recipient
            message['subject'] = subject
            raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
            body = {'raw': raw}
            
            sent_message = self.service_gmail.users().messages().send(userId='me', body=body).execute()
            logger.info(f"Email sent: {sent_message['id']}")
            return "Email sent successfully."
        except Exception as e:
            logger.error(f"Send email failed: {e}")
            return f"Failed to send email: {e}"

    def read_emails(self, limit=3):
        if not self.service_gmail: return ["Gmail service not available."]
        
        try:
            results = self.service_gmail.users().messages().list(userId='me', maxResults=limit, labelIds=['UNREAD', 'INBOX']).execute()
            messages = results.get('messages', [])
            
            if not messages:
                return ["No unread emails."]
            
            summary = []
            for msg in messages:
                txt = self.service_gmail.users().messages().get(userId='me', id=msg['id']).execute()
                headers = txt['payload']['headers']
                subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '(No Subject)')
                sender = next((h['value'] for h in headers if h['name'] == 'From'), '(Unknown)')
                snippet = txt.get('snippet', '')
                summary.append(f"From {sender}: {subject}. {snippet}")
                
            return summary
        except Exception as e:
             logger.error(f"Read email failed: {e}")
             return ["Couldn't read emails."]
            
    def get_unread_emails(self):
        """Alias for read_emails to match command processor expectations."""
        return self.read_emails()

    # --- Calendar ---
    def add_event(self, summary: str, start_time_str: str):
        if not self.service_calendar: return "Calendar service not available."
        
        try:
            # Assuming start_time_str is ISO format
            start_dt = datetime.datetime.fromisoformat(start_time_str)
            end_dt = start_dt + datetime.timedelta(hours=1)
            
            event = {
                'summary': summary,
                'start': {'dateTime': start_dt.isoformat(), 'timeZone': 'UTC'},
                'end': {'dateTime': end_dt.isoformat(), 'timeZone': 'UTC'},
            }
            
            event = self.service_calendar.events().insert(calendarId='primary', body=event).execute()
            logger.info(f"Event created: {event.get('htmlLink')}")
            return f"Event '{summary}' created."
        except Exception as e:
             logger.error(f"Add event failed: {e}")
             return f"Failed to add event: {e}"

    def create_meet(self):
        """Creates a Google Meet instant meeting."""
        if not self.service_calendar: return "Calendar service not available."
        
        try:
            now = datetime.datetime.utcnow().isoformat() + 'Z'
            event = {
                'summary': 'Instant Meeting via EyeVoice',
                'start': {'dateTime': now},
                'end': {'dateTime': now},
                'conferenceData': {
                    'createRequest': {
                        'requestId': f"meet-{int(datetime.datetime.now().timestamp())}",
                        'conferenceSolutionKey': {'type': 'hangoutsMeet'}
                    }
                }
            }
            
            event = self.service_calendar.events().insert(
                calendarId='primary', 
                body=event, 
                conferenceDataVersion=1
            ).execute()
            
            link = event.get('conferenceData', {}).get('entryPoints', [{}])[0].get('uri')
            if link:
                import webbrowser
                webbrowser.open(link)
                return f"Meeting created: {link}"
            return "Meeting created but link not found."
            
        except Exception as e:
            logger.error(f"Create meet failed: {e}")
            return "Failed to create meeting."

    def get_upcoming_events(self, max_results=3):
        if not self.service_calendar: return ["Calendar service not available."]
        
        try:
            now = datetime.datetime.utcnow().isoformat() + 'Z'
            events_result = self.service_calendar.events().list(calendarId='primary', timeMin=now,
                                              maxResults=max_results, singleEvents=True,
                                              orderBy='startTime').execute()
            events = events_result.get('items', [])

            if not events:
                return ["No upcoming events found."]
            
            event_list = []
            for event in events:
                start = event['start'].get('dateTime', event['start'].get('date'))
                try:
                    dt = datetime.datetime.fromisoformat(start.replace('Z', '+00:00'))
                    time_str = dt.strftime("%I:%M %p")
                    date_str = dt.strftime("%b %d")
                    start = f"{date_str} at {time_str}"
                except: pass 
                event_list.append(f"{event['summary']} on {start}")
                
            return event_list
        except Exception as e:
            logger.error(f"List events failed: {e}")
            return ["Failed to retrieve events."]

    # --- Drive ---
    def upload_file(self, file_path: str):
        if not self.service_drive: return "Drive service not available."
        
        if not os.path.exists(file_path):
            return "File not found."
            
        try:
            file_metadata = {'name': os.path.basename(file_path)}
            media = MediaFileUpload(file_path, resumable=True)
            
            file = self.service_drive.files().create(body=file_metadata, media_body=media, fields='id').execute()
            logger.info(f"File ID: {file.get('id')}")
            return f"File uploaded successfully."
        except Exception as e:
            logger.error(f"Upload failed: {e}")
            return "Failed to upload file."

    def list_drive_files(self, limit=5):
        if not self.service_drive: return ["Drive service not available."]
        
        try:
            results = self.service_drive.files().list(
                pageSize=limit, fields="nextPageToken, files(id, name)").execute()
            items = results.get('files', [])

            if not items:
                return ["No files found in Drive."]
            
            return [str(item['name']) for item in items]
        except Exception as e:
            logger.error(f"List drive files failed: {e}")
            return ["Failed to list files."]

    def create_doc(self, title):
        if not self.service_drive: return "Drive service missing.", None
        
        try:
            file_metadata = {
                'name': title,
                'mimeType': 'application/vnd.google-apps.document'
            }
            file = self.service_drive.files().create(body=file_metadata, fields='id, webViewLink').execute()
            return f"Document created: {title}", file.get('webViewLink')
        except Exception as e:
            logger.error(f"Create doc failed: {e}")
            return "Failed to create document.", None

workspace_manager = GoogleWorkspaceManager()
