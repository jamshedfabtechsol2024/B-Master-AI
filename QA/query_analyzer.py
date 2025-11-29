import json
import logging
from typing import Dict
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate


# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QueryAnalyzer:
    """Class to analyze user queries and determine if they are contact or QA queries."""

    def __init__(self, llm: ChatOpenAI, query_template: str):
        """Initialize the QueryAnalyzer with a language model and a query analyzer template."""
        self.llm = llm
        self.query_analyzer_prompt = PromptTemplate(
            input_variables=["user_input"],
            template=query_template
        )
        self.chain = self.query_analyzer_prompt | self.llm

    def analyze(self, user_input: str) -> Dict[str, str]:
        """Analyze whether the input is a contact query or QA query."""
        try:
            # Invoke the chain synchronously
            response = self.chain.invoke({"user_input": user_input})
            
            # Extract response text from AIMessage
            response_text = response.content  
            print(response_text)  # Debugging output
            
            # Parse JSON response
            response_data = json.loads(response_text)  

            return response_data
        except json.JSONDecodeError:
            logger.error("Failed to parse JSON response from query analyzer.")
            return {"query_type": "QA", "contact_name": ""}