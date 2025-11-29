# Image Processing and Prompt System

## Overview
This documentation covers two interconnected modules for image processing and AI-driven image analysis using GPT-4 Vision:
1. `image_processor.py`: Handles image processing and GPT-4 Vision interactions
2. `image_prompt.py`: Defines prompt templates and conversation management

## Dependencies
- base64
- logging
- os
- python-dotenv
- Custom LLM models (from models.llm_models import llm_image)

## Environment Setup
Required environment variables in `.env`:
```
OPENAI_MODEL_QA=your_model_name
```

## Module: image_processor.py

### Logging Configuration
```python
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("image_processor.log"),
        logging.StreamHandler()
    ]
)
```

### Class: ImageProcessor

#### Purpose
Handles image processing operations and interactions with GPT-4 Vision API.

#### Constructor
```python
def __init__(self)
```
- Initializes the ImageProcessor with LLM configurations
- Sets up logging

#### Methods

##### encode_image_to_base64(image_path: str) -> str
Converts an image file to base64 encoding.

Parameters:
- `image_path`: Path to the image file

Returns:
- Base64 encoded string of the image

Raises:
- Exception if encoding fails

##### create_image_prompt(base64_image: str, prompt: str) -> list
Creates a structured prompt for GPT-4 Vision.

Parameters:
- `base64_image`: Base64 encoded image
- `prompt`: Text prompt for image analysis

Returns:
- List containing formatted message structure

##### process_image_stream(image_path: str, prompt: str) -> None
Processes an image stream using GPT-4 Vision.

Parameters:
- `image_path`: Path to the image file
- `prompt`: Text prompt for analysis

### Class: ImageProcessingApp

#### Purpose
High-level application class managing image processing operations.

#### Constructor
```python
def __init__(self)
```
- Initializes ImageProcessor instance

#### Methods

##### run(image_path: str, prompt: str) -> None
Executes the image processing workflow.

Parameters:
- `image_path`: Path to the image file
- `prompt`: Text prompt for analysis

## Module: image_prompt.py

### Class: IMAGEPROMPT

#### Purpose
Defines the template and structure for AI-assisted image analysis conversations.

#### Attributes

##### image_prompt
A comprehensive template string containing:
- Core behavior guidelines
- Image understanding parameters
- Memory management rules
- Response formatting instructions

Key Components:
1. **Core Behavior Guidelines**
   - Follows template-specific instructions
   - Adapts response format to instruction structure

2. **Image Understanding Capabilities**
   - Object detection
   - Text extraction (OCR)
   - Pattern recognition
   - Color and shape analysis
   - Contextual understanding
   - Format preservation

3. **Memory Management System**
```python
chat_history = [
    {
        "Human_message": "<user_message>",
        "AI_message": "<assistant_response>",
        "context": "<relevant_context>"
    }
]
```

4. **Response Formatting**
   - General topics: Conversational paragraphs
   - Technical explanations: Step-by-step breakdown
   - Data analysis: Structured sections

## Usage Example
```python
from image_processor import ImageProcessingApp
from image_prompt import IMAGEPROMPT

def analyze_image():
    try:
        # Initialize the application
        app = ImageProcessingApp()
        
        # Create prompt using template
        prompt = IMAGEPROMPT.image_prompt.format(
            original_template="analysis_template",
            user_input="Describe this image",
            chat_history=[],
            date_time="2024-02-06 10:00:00"
        )
        
        # Process image
        app.run("path/to/image.jpg", prompt)
        
    except Exception as e:
        print(f"Error during image analysis: {e}")

if __name__ == "__main__":
    analyze_image()
```

## Best Practices
1. **Error Handling**
   - Implement comprehensive try-except blocks
   - Log errors appropriately
   - Provide meaningful error messages

2. **Image Processing**
   - Verify image file existence before processing
   - Handle large images appropriately
   - Support multiple image formats

3. **Memory Management**
   - Maintain contextual awareness
   - Avoid redundant information
   - Clear memory when starting new sessions

4. **Response Generation**
   - Adapt format to query type
   - Maintain consistency in responses
   - Follow template guidelines strictly

## Performance Considerations
1. Image file size and format optimization
2. Stream processing for large responses
3. Memory usage during batch processing
4. Logging impact on system performance
5. API rate limiting and quotas

## Security Notes
1. Secure handling of API keys
2. Image file validation
3. Base64 encoding security
4. Input sanitization
5. Access control implementation

## Maintenance
1. Regular log rotation
2. Template updates
3. API version compatibility
4. Error monitoring
5. Performance optimization
