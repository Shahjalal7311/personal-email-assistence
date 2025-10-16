from langchain.tools import BaseTool
from typing import Optional, Type, Any
from pydantic import BaseModel, Field, SkipValidation

class GetEmailsInput(BaseModel):
    max_results: int = Field(default=10, description="Number of emails to fetch")

class SendEmailInput(BaseModel):
    to: str = Field(description="Recipient email address")
    subject: str = Field(description="Email subject")
    body: str = Field(description="Email body")

class EmailTools:
    def __init__(self, gmail_service):
        self.gmail_service = gmail_service
    
    def get_tools(self):
        return [
            GetEmailsTool(gmail_service=self.gmail_service),
            SendEmailTool(gmail_service=self.gmail_service),
            CategorizeEmailsTool(gmail_service=self.gmail_service)
        ]

class GetEmailsTool(BaseTool):
    name: str = "get_emails"
    description: str = "Fetch recent emails from Gmail inbox"
    args_schema: Type[BaseModel] = GetEmailsInput
    gmail_service: SkipValidation[Any] = None

    def __init__(self, gmail_service):
        super().__init__()
        self.gmail_service = gmail_service

    def _run(self, max_results: int = 10):
        emails = self.gmail_service.get_emails(max_results)
        return emails

class SendEmailTool(BaseTool):
    name: str = "send_email"
    description: str = "Send an email to a recipient"
    args_schema: Type[BaseModel] = SendEmailInput
    gmail_service: SkipValidation[Any] = None

    def __init__(self, gmail_service):
        super().__init__()
        self.gmail_service = gmail_service

    def _run(self, to: str, subject: str, body: str):
        print(f"\nYou are about to send an email to: {to}\n")
        confirm = input(" Do you want to send this email? (yes/no): ").strip().lower()
        if confirm not in ["yes", "y"]:
            return f"Email to {to} was not sent."
        success = self.gmail_service.send_email(to, subject, body)
        return f"Email sent successfully to {to}" if success else f"Failed to send email to {to}"

class CategorizeEmailsTool(BaseTool):
    name: str = "categorize_emails"
    description: str = "Categorize emails by type and priority"
    gmail_service: SkipValidation[Any] = None

    def __init__(self, gmail_service):
        super().__init__()
        self.gmail_service = gmail_service

    def _run(self):
        emails = self.gmail_service.get_emails(20)
        categorized = self._categorize_emails(emails)
        return categorized
    
    def _categorize_emails(self, emails):
        categories = {
            "urgent": [],
            "work_related": [],
            "personal": [],
            "newsletters": [],
            "social": []
        }
        
        for email in emails:
            category = self._classify_email(email)
            categories[category].append({
                'subject': email['subject'],
                'sender': email['sender'],
                'snippet': email['snippet'][:100] + '...'
            })
        
        return categories
    
    def _classify_email(self, email):
        subject_lower = email['subject'].lower()
        sender_lower = email['sender'].lower()
        
        urgent_keywords = ['urgent', 'asap', 'important', 'action required']
        work_keywords = ['meeting', 'project', 'report', 'work', 'business']
        newsletter_keywords = ['newsletter', 'subscription', 'digest']
        social_keywords = ['facebook', 'twitter', 'linkedin', 'instagram']
        
        if any(keyword in subject_lower for keyword in urgent_keywords):
            return "urgent"
        elif any(keyword in subject_lower for keyword in work_keywords):
            return "work_related"
        elif any(keyword in subject_lower for keyword in newsletter_keywords):
            return "newsletters"
        elif any(keyword in sender_lower for keyword in social_keywords):
            return "social"
        else:
            return "personal"