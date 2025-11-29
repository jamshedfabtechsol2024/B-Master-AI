# LLM and AWS Settings Configuration 

## Overview
This configuration file sets up the necessary environment variables and initializes language models using OpenAI's ChatGPT and AWS S3 client. It provides a centralized configuration for managing API keys, model parameters, and AWS credentials.

## Dependencies
- `os`: Standard Python library for environment variables
- `boto3`: AWS SDK for Python
- `langchain_openai`: LangChain's OpenAI integration
- `python-dotenv`: Environment variable management

## Installation
```bash
pip install boto3 langchain-openai python-dotenv
```

## Environment Variables
The following environment variables should be set in a `.env` file:

### OpenAI Configuration
- `OPENAI_API_KEY`: Your OpenAI API key
- `OPENAI_MODEL_TEMPERATURE`: Temperature setting for model output randomness
- `OPENAI_MODEL_QA`: Model identifier for Q&A tasks
- `OPENAI_MODEL_IMAGE`: Model identifier for image-related tasks

### AWS Configuration
- `AWS_ACCESS_KEY_ID`: AWS access key identifier
- `AWS_SECRET_ACCESS_KEY`: AWS secret access key
- `RIGION_NAME`: AWS region name (e.g., "us-east-1")

## Example .env File
```env
OPENAI_API_KEY=sk-your-api-key
OPENAI_MODEL_TEMPERATURE=0.7
OPENAI_MODEL_QA=gpt-4
OPENAI_MODEL_IMAGE=gpt-4-vision-preview
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
RIGION_NAME=us-east-1
```

## Language Model Instances

### QA Model (llm)
```python
llm = ChatOpenAI(
    model=openai_model_qa,
    api_key=openai_api_key,
)
```
Purpose: Dedicated instance for question-answering tasks
- Uses the model specified in `OPENAI_MODEL_QA`
- Default temperature settings

### Analysis Model (llm_analyze)
```python
llm_analyze = ChatOpenAI(
    model=openai_model,
    api_key=openai_api_key,
    temperature=openai_model_temperature
)
```
Purpose: Configured for analysis tasks
- Uses the model specified in `OPENAI_MODEL_IMAGE`
- Custom temperature setting from environment variables

### Image Model (llm_image)
```python
llm_image = ChatOpenAI(
    model=openai_model,
    api_key=openai_api_key,
    temperature=openai_model_temperature
)
```
Purpose: Specialized for image-related tasks
- Uses the model specified in `OPENAI_MODEL_IMAGE`
- Custom temperature setting from environment variables

## AWS S3 Client Configuration
```python
s3_client = boto3.client(
    "s3",
    aws_access_key_id=AWS_ACCESS_KEY_ID,
    aws_secret_access_key=AWS_SECRET_ACCESS_KEY,
    region_name=RIGION_NAME,
)
```
Purpose: Initializes AWS S3 client for storage operations
- Configured with AWS credentials from environment variables
- Region-specific configuration

## Best Practices

### Security
1. Never commit the `.env` file to version control
2. Rotate AWS and OpenAI API keys regularly
3. Use appropriate IAM roles and permissions for AWS access
4. Keep environment variables secure and encrypted
5. Use different API keys for development and production

### Configuration Management
1. Maintain separate `.env` files for different environments
2. Document all environment variables and their purposes
3. Validate environment variables on application startup
4. Use version control for `.env.example` files
5. Keep model versions updated in configuration

## Using the Configuration

### Importing the Configuration
```python
from settings.llm_aws_settings import llm, llm_analyze, llm_image, s3_client
```

### Example Usage
```python
# Using QA model
response = llm.invoke("What is the capital of France?")

# Using analysis model
analysis = llm_analyze.invoke("Analyze this text...")

# Using image model
image_response = llm_image.invoke("Describe this image...")

# Using S3 client
s3_client.upload_file("local_file.txt", "bucket_name", "remote_file.txt")
```

## Troubleshooting

### Common Issues
1. Missing environment variables
   - Solution: Verify all required variables are in `.env`
2. Invalid API keys
   - Solution: Check and update API keys in `.env`
3. AWS region configuration
   - Solution: Verify region name matches AWS infrastructure
4. Model version compatibility
   - Solution: Ensure model versions are supported by API

### Environment Variable Validation
```python
def validate_env_vars():
    required_vars = [
        "OPENAI_API_KEY",
        "OPENAI_MODEL_TEMPERATURE",
        "OPENAI_MODEL_QA",
        "OPENAI_MODEL_IMAGE",
        "AWS_ACCESS_KEY_ID",
        "AWS_SECRET_ACCESS_KEY",
        "RIGION_NAME"
    ]
    missing = [var for var in required_vars if not os.getenv(var)]
    if missing:
        raise ValueError(f"Missing environment variables: {', '.join(missing)}")
```

## Limitations and Considerations
1. API rate limits may apply for OpenAI services
2. AWS service costs may apply for S3 operations
3. Model availability depends on OpenAI service status
4. Region-specific AWS features may vary
5. Temperature settings affect model output consistency