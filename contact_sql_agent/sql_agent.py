import os
import json
import logging
from dotenv import load_dotenv
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits.sql.prompt import SQL_FUNCTIONS_SUFFIX
from langchain.agents import AgentExecutor
from contact_sql_agent.agent_prompt import SQLAgent
from langchain_core.messages import AIMessage

from langchain_core.prompts.chat import (
    ChatPromptTemplate,
    HumanMessagePromptTemplate,
    MessagesPlaceholder,
)
from langchain.agents import create_openai_tools_agent
from settings.llm_aws_settings import llm

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("invoice_generator.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("invoice_generator")

def initialize_database_connection():
    load_dotenv()
    db_uri = f"postgresql://{os.getenv('PR_USER')}:{os.getenv('PR_PASSWORD')}@{os.getenv('PR_HOST')}:5432/{os.getenv('PR_NAME')}"
    return SQLDatabase.from_uri(db_uri)

class DatabaseQueryExecutor:
    def __init__(self, assistant_id):
        self.db = initialize_database_connection()
        self.llm = llm
        self.toolkit = SQLDatabaseToolkit(db=self.db, llm=self.llm)
        self.assistant_id = assistant_id
        context = self.toolkit.get_context()
        tools = self.toolkit.get_tools()
        self.prompt = SQLAgent(self.assistant_id)
        messages = [
            HumanMessagePromptTemplate.from_template(self.prompt.sql_agent_prompt()),
            AIMessage(content=SQL_FUNCTIONS_SUFFIX),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ]

        prompt = ChatPromptTemplate.from_messages(messages)
        prompt = prompt.partial(**context)

        agent = create_openai_tools_agent(self.llm, tools, prompt)

        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=True,
        )    

    def query_contact_info(self, query):
        logger.info(f"Querying database with: {query}")
        try:
            response = self.agent_executor.invoke({"input": query, "assistant_id": self.assistant_id})
            print(response)
            logger.info("Successfully retrieved contact information")
            return response['output']
        except Exception as e:
            logger.error(f"Error querying contact info: {e}")
            raise    