import os
import boto3
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Retrieve environment variables
openai_api_key = os.getenv("OPENAI_API_KEY")
openai_model_temperature = os.getenv("OPENAI_MODEL_TEMPERATURE")
OPENAI_MODEL_TEMPERATURE_ANALYZER=os.getenv("OPENAI_MODEL_TEMPERATURE_ANALYZER")
openai_model_qa = os.getenv("OPENAI_MODEL_QA")
openai_model = os.getenv("OPENAI_MODEL_IMAGE")
AWS_ACCESS_KEY_ID=os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY=os.getenv("AWS_SECRET_ACCESS_KEY")
RIGION_NAME=os.getenv("RIGION_NAME")

# llm_for_invoice = ChatOpenAI(
#     model="o1",
#     api_key=openai_api_key,
# )

llm_for_invoice = ChatOpenAI(
    model=openai_model_qa,
    api_key=openai_api_key,
    temperature=0.5
)

# Initialize the language model
llm = ChatOpenAI(
    model=openai_model_qa,
    api_key=openai_api_key,
    temperature=0.5
)

llm_analyze = ChatOpenAI(
    model=openai_model_qa,
    api_key=openai_api_key,
    temperature=OPENAI_MODEL_TEMPERATURE_ANALYZER
)

llm_image = ChatOpenAI(
    model=openai_model,
    api_key=openai_api_key,
    temperature=OPENAI_MODEL_TEMPERATURE_ANALYZER
)


s3_client = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=RIGION_NAME,  
)

bucket_name = "bmaster-storage"
