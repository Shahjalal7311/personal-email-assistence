import os
import base64
import json
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

class GmailService:
    def __init__(self, credentials):
        self.SCOPES = ['https://www.googleapis.com/auth/gmail.readonly',
                      'https://www.googleapis.com/auth/gmail.send',
                      'https://www.googleapis.com/auth/gmail.modify']
        # Accept credentials as a dict (parsed from JSON)
        self.credentials = credentials
        self.service = self.authenticate()
    
    def authenticate(self):
        creds = None
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', self.SCOPES)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                import tempfile
                with tempfile.NamedTemporaryFile(mode='w+', delete=False, suffix='.json') as temp_cred_file:
                    json.dump(self.credentials, temp_cred_file)
                    temp_cred_file.flush()
                    flow = InstalledAppFlow.from_client_secrets_file(temp_cred_file.name, self.SCOPES)
                    creds = flow.run_local_server(port=0)
                os.remove(temp_cred_file.name)
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
        
        return build('gmail', 'v1', credentials=creds)
    
    def get_emails(self, max_results=10):
        try:
            result = self.service.users().messages().list(
                userId='me', maxResults=max_results
            ).execute()
            messages = result.get('messages', [])
            
            email_data = []
            for message in messages:
                msg = self.service.users().messages().get(
                    userId='me', id=message['id'], format='full'
                ).execute()
                
                email_info = self._parse_email(msg)
                email_data.append(email_info)
            
            return email_data
        except HttpError as error:
            print(f'An error occurred: {error}')
            return []
    
    def _parse_email(self, message):
        headers = message['payload'].get('headers', [])
        subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
        sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown Sender')
        date = next((h['value'] for h in headers if h['name'] == 'Date'), 'Unknown Date')
        
        # Extract email body
        body = self._extract_body(message['payload'])
        
        return {
            'id': message['id'],
            'subject': subject,
            'sender': sender,
            'date': date,
            'body': body,
            'snippet': message.get('snippet', '')
        }
    
    def _extract_body(self, payload):
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body']['data']
                    return base64.urlsafe_b64decode(data).decode('utf-8')
                elif part['mimeType'] == 'text/html':
                    data = part['body']['data']
                    html_content = base64.urlsafe_b64decode(data).decode('utf-8')
                    return self._html_to_text(html_content)
        else:
            if payload['mimeType'] == 'text/plain':
                data = payload['body']['data']
                return base64.urlsafe_b64decode(data).decode('utf-8')
        
        return ""
    
    def _html_to_text(self, html):
        import html2text
        h = html2text.HTML2Text()
        h.ignore_links = False
        return h.handle(html)
    
    def send_email(self, to, subject, body):
        try:
            message = self._create_message(to, subject, body)
            self.service.users().messages().send(
                userId='me', body=message
            ).execute()
            return True
        except HttpError as error:
            print(f'An error occurred: {error}')
            return False
    
    def _create_message(self, to, subject, body):
        import base64
        from email.mime.text import MIMEText
        
        message = MIMEText(body)
        message['to'] = to
        message['subject'] = subject
        
        raw = base64.urlsafe_b64encode(message.as_bytes()).decode()
        return {'raw': raw}