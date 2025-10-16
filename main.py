from service.gmail_service import GmailService
from agent.email_agent import EmailAssistant
from config import Config
import json
import os

def main():
    print("🔧 Initializing Personal Email Assistant...")
    
    # Initialize Gmail service
    try:
        creds_json = os.getenv("GMAIL_CREDENTIALS")
        creds = json.loads(creds_json)
        gmail_service = GmailService(creds)
        print("✅ Gmail service authenticated successfully")
    except Exception as e:
        print(f"❌ Failed to authenticate Gmail: {e}")
        return
    
    # Initialize email assistant
    assistant = EmailAssistant(gmail_service)
    print("✅ Email Assistant initialized successfully")
    
    print("\n🤖 Personal Email Assistant Ready!")
    print("Available commands:")
    print("- 'read emails' - Fetch recent emails")
    print("- 'categorize emails' - Organize emails by type")
    print("- 'draft reply to [email]' - Draft a reply")
    print("- 'summarize emails' - Get email summaries")
    print("- 'quit' - Exit the assistant")
    
    while True:
        try:
            user_input = input("\n💬 How can I help with your emails? ").strip()
            
            if user_input.lower() in ['quit', 'exit', 'bye']:
                print("👋 Goodbye!")
                break
            
            if not user_input:
                continue
            
            print("\n⏳ Processing your request...")
            response = assistant.process_request(user_input)
            print(f"\n🤖 Assistant: {response}")
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ An error occurred: {e}")

if __name__ == "__main__":
    main()