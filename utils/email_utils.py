import re
from datetime import datetime
from typing import List, Dict

class EmailUtils:
    @staticmethod
    def extract_important_info(email_body: str) -> Dict:
        """Extract important information from email body"""
        info = {
            'deadlines': [],
            'action_items': [],
            'contacts': [],
            'key_points': []
        }
        
        # Extract dates that might be deadlines
        date_pattern = r'\b(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}\s+(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4})\b'
        dates = re.findall(date_pattern, email_body, re.IGNORECASE)
        info['deadlines'] = [date[0] for date in dates]
        
        # Extract action items (lines with action verbs)
        action_verbs = ['please', 'need', 'required', 'action', 'do', 'complete', 'submit']
        sentences = email_body.split('.')
        for sentence in sentences:
            if any(verb in sentence.lower() for verb in action_verbs):
                info['action_items'].append(sentence.strip())
        
        return info
    
    @staticmethod
    def format_email_summary(emails: List[Dict]) -> str:
        """Format email list into a readable summary"""
        summary = f"Found {len(emails)} emails:\n\n"
        
        for i, email in enumerate(emails, 1):
            summary += f"{i}. From: {email['sender']}\n"
            summary += f"   Subject: {email['subject']}\n"
            summary += f"   Date: {email['date']}\n"
            summary += f"   Preview: {email['snippet'][:150]}...\n\n"
        
        return summary
    
    @staticmethod
    def suggest_reply_tone(email_content: str) -> str:
        """Suggest appropriate tone for email reply"""
        email_lower = email_content.lower()
        
        if any(word in email_lower for word in ['urgent', 'asap', 'emergency']):
            return "professional and urgent"
        elif any(word in email_lower for word in ['thanks', 'thank you', 'appreciate']):
            return "grateful and warm"
        elif any(word in email_lower for word in ['complaint', 'issue', 'problem']):
            return "apologetic and solution-oriented"
        elif any(word in email_lower for word in ['meeting', 'schedule', 'calendar']):
            return "professional and precise"
        else:
            return "professional and friendly"