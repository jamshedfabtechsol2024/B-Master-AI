import os
import json
from pymongo import MongoClient
from langchain_community.chat_models import ChatOpenAI
from langchain_core.messages import AIMessage
from settings.llm_aws_settings import llm_for_invoice
from langchain_core.prompts.chat import (
    ChatPromptTemplate,
    HumanMessagePromptTemplate,
    MessagesPlaceholder,
)
from langchain.agents import create_openai_tools_agent, AgentExecutor
from langchain.tools import Tool
from dotenv import load_dotenv
load_dotenv()

MONGO_DB_URI = os.getenv("MONGO_DB_URL")
print(MONGO_DB_URI)
def initialize_database_connection():
    client = MongoClient(MONGO_DB_URI)
    db = client["BMaster"]
    collection = db["ResourceData"]
    return collection

def execute_mongo_query(query_str: str):
    try:
        # Convert string query to a valid dictionary
        if isinstance(query_str, str):
            query_str = query_str.replace("'", '"')
            if query_str.startswith("{") and query_str.endswith("}"):
                query = json.loads(query_str)
            else:
                query = {"doctor_name": {"$exists": True}}
        else:
            query = query_str

        
        collection = initialize_database_connection()
        result = list(collection.find(query, {"_id": 0}))  # Exclude `_id` field
        return json.dumps(result, indent=2)

    except json.JSONDecodeError as e:
        return json.dumps({"error": f"Invalid query format: {str(e)}"})
    except Exception as e:
        return json.dumps({"error": str(e)})

class MongoQueryExecutor:
    def __init__(self):
        self.collection = initialize_database_connection()
        self.llm = llm_for_invoice
        self.collection_name = "ResourceData"

        # Get the dynamic schema from MongoDB
        schema = self.get_collection_keys()
        self.schema_str = "\n".join(f"- {key}" for key in schema)
        print(self.schema_str)

        messages = [
    HumanMessagePromptTemplate.from_template("""
     **Role:**  
    You are a MongoDB agent specializing in converting natural language queries into valid MongoDB queries and executing them.  

    **Database Details:**  
    - **Collection Name:** `{collection_name}`  
    - **Schema:**  
    {schema_str}  

    **Instructions:**  
    1. Analyze the user query to determine if it requests all records or specific field-related data.  
    2. If the query requests "all data", "all records", or "everything", execute:
        ```python
        result = collection.find({{}})
        ```  
        -**User Query:** `{nlp_query}`                                     
    3. If the query specifies field-related data, construct a regex-based search across all fields in `{schema_str}`, then execute:
        ```python
        result = collection.find({{
            "$or": [
                {{"field1": {{"$regex": "user_input", "$options": "i"}}}},
                {{"field2": {{"$regex": "user_input", "$options": "i"}}}}
            ]
        }})
        ```  
        - **User Query:** `{nlp_query}`                             

    **Execution Process:**  
    - Use `pymongo` to connect to MongoDB and retrieve the results.  
    - Ensure results are returned in JSON format.  
    - Convert `ObjectId` fields to strings before returning.  

    **User Query:** `{nlp_query}`  

    **Response Format:**  
    - Return the actual query results in a structured JSON format.  
    - DO NOT return the query itself.  
    - NO ```json``` or ```python``` formatting markers.  
    - NO conversation or explanations. 
                                            
    """),
    MessagesPlaceholder(variable_name="agent_scratchpad"),
]
        #  all mobiles, all users, all doctors, all employees, etc.


        # Define the tool for executing MongoDB queries
        mongo_tool = Tool(
            name="mongodb_query_executor",
            func=execute_mongo_query,
            description="Executes a MongoDB query and returns the matching records. Input should be a valid MongoDB query as a Python dictionary string."
        )

        prompt = ChatPromptTemplate.from_messages(messages)
        agent = create_openai_tools_agent(self.llm, [mongo_tool], prompt)

        self.agent_executor = AgentExecutor(
            agent=agent,
            tools=[mongo_tool],
            verbose=True,
        )    

    def get_collection_keys(self):
        sample = self.collection.find_one()
        if not sample:
            return ["Collection is empty"]
        return list(sample.keys())

    def query_contact_info(self, query):
        
        try:
            response = self.agent_executor.invoke({"nlp_query": query, "schema_str": self.schema_str, "collection_name": self.collection_name})
            generated_query = response['output'].strip()

            

            # **Fix: Convert Mongo shell query to Python dict format**
            if generated_query.startswith("db.IT_related_data.find("):
                query_str = generated_query.replace("db.IT_related_data.find(", "").rstrip(")")
            else:
                query_str = generated_query

            try:
                query_str = query_str.replace("'", '"')  # Ensure valid JSON format
                # mongo_query = json.loads(query_str) if query_str else {}
                return query_str

            except json.JSONDecodeError as e:
                return json.dumps({"error": f"Invalid query format: {str(e)}"})
        except Exception as e:
            return json.dumps({"error": str(e)})

# You are a MongoDB agent. Convert the user's natural language query into a valid MongoDB query.

#         **Table:** Doctor_data  
#         **Schema:**  
#         {schema_str}

#         **Query Execution Rules:**  

#         1. If the user query contains "all data", "all records", "everything",etc Means it say all use: 
#          ```python                                     
#             {{}}
#         ```
#         2. If the user query explicitly request any field related data means does not explicitly request "all record", perform a keyword-based search across **all fields** in `{schema_str}`:
#             ```python
#             {{
#                 "$or": [
#                     {{"field1": {{"$regex": "user_input", "$options": "i"}}}},
#                     {{"field2": {{"$regex": "user_input", "$options": "i"}}}},
#                     ]                                
#             }}
#             ```

#         **User Query:** {nlp_query} 

#         **IMPORTANT:**    
#             - No additional text or explanations.  
#             - NO ```json``` or ```python``` formatting.  
#             - NO conversation or thoughts.  
       


#--------------------25.3.2025--------------------
# **Role:**  
#     You are a MongoDB agent specializing in converting natural language queries into valid MongoDB queries.  

#     **Table:** `{collection_name}`  
#     **Schema:**  
#     {schema_str}  

#     **Thought Process:**  
#         - Analyze the user query to determine if it requests all records or specific field-related data.  
#         - If the user query requests "all data", "all records", "everything", return `{{}}`.  
#             **User Query:** `{nlp_query}`                                          
#         - If the query specifies field-related data (without requesting all records), perform a keyword-based search across all fields in `{schema_str}`, return
#         ``python
#         {{
#             "$or": [
#                 {{"field1": {{"$regex": "user_input", "$options": "i"}}}},
#                 {{"field2": {{"$regex": "user_input", "$options": "i"}}}}
#             ]
#         }}                                      
#         ```
#             **User Query:** `{nlp_query}`
                                             
#     **Action:**  
#     - If "all data" is requested:  
#       ```python
#       {{}}
#       ```
#     - If specific field-related data is requested:  
#       ```python
#       {{
#           "$or": [
#               {{"field1": {{"$regex": "user_input", "$options": "i"}}}},
#               {{"field2": {{"$regex": "user_input", "$options": "i"}}}}
#           ]
#       }}
#       ```  
                                             

#     **User Query:** `{nlp_query}`  

#     **Response Format:**   
#         - No additional text or explanations.  
#         - NO ```json``` or ```python``` formatting.  
#         - NO conversation or thoughts. 