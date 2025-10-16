from langchain.agents import AgentExecutor, create_openai_tools_agent
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import SystemMessage
from langchain.memory.buffer import ConversationBufferMemory
from tools.email_tools import EmailTools
from config import Config

class EmailAssistant:
    def __init__(self, gmail_service):
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.3,
            openai_api_key=Config.OPENAI_API_KEY
        )
        
        self.email_tools = EmailTools(gmail_service)
        self.tools = self.email_tools.get_tools()
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        self.agent = self._create_agent()
    
    def _create_agent(self):
        system_message = SystemMessage(content="""
        You are a helpful Personal Email Assistant. Your capabilities include:
        
        1. Reading and fetching recent emails
        2. Categorizing emails by type and priority
        3. Drafting and sending email replies
        4. Summarizing email content
        5. Managing email organization
        
        Always be polite and professional in your responses. When sending emails, 
        make sure the content is appropriate and well-formatted.
        
        Important rules:
        - Always ask for confirmation before sending emails
        - Be concise but helpful in your summaries
        - Respect privacy and handle email content carefully
        - If you're unsure about something, ask for clarification
        """)
        
        prompt = ChatPromptTemplate.from_messages([
            system_message,
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad")
        ])
        
        agent = create_openai_tools_agent(self.llm, self.tools, prompt)
        agent_executor = AgentExecutor(
            agent=agent,
            tools=self.tools,
            memory=self.memory,
            verbose=True,
            handle_parsing_errors=True
        )
        
        return agent_executor
    
    def process_request(self, user_input):
        try:
            response = self.agent.invoke({"input": user_input})
            return response["output"]
        except Exception as e:
            return f"An error occurred: {str(e)}"