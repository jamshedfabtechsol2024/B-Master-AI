# DocumentParser Class 

## Overview
The `DocumentParser` class is a Python utility designed to handle various document processing tasks, including PDF OCR processing and text extraction from different file formats. It integrates with AWS S3 for file storage and an external OCR API service for PDF processing.

## Dependencies
- `os`: Standard Python library for OS operations
- `requests`: HTTP library for making API calls
- `boto3`: AWS SDK for Python
- `python-docx`: Library for handling .docx files
- `python-dotenv`: Environment variable management

## Installation
```bash
pip install requests boto3 python-docx python-dotenv
```

## Configuration
The class requires the following environment variables to be set:
- `UPSTAGE_API_KEY`: API key for the OCR service
- `UPSTAGE_API_URL`: URL endpoint for the OCR service
- AWS credentials should be configured for boto3

## Class Initialization
```python
parser = DocumentParser(
    upstage_api_key="your_api_key",
    upstage_api_url="https://api.example.com",
    bucket_name="your-s3-bucket"
)
```

## Methods

### get_pdf_from_s3
Retrieves a PDF file from an AWS S3 bucket.

```python
def get_pdf_from_s3(self, file_key, bucket_name)
```

#### Parameters:
- `file_key` (str): The key (path) of the file in S3
- `bucket_name` (str): Name of the S3 bucket

#### Returns:
- `bytes`: The PDF file contents if successful
- `None`: If an error occurs

#### Example:
```python
pdf_bytes = parser.get_pdf_from_s3("path/to/file.pdf", "my-bucket")
```

### process_pdf_with_ocr
Sends a PDF file to the OCR API for text extraction.

```python
def process_pdf_with_ocr(self, file_bytes)
```

#### Parameters:
- `file_bytes` (bytes): The PDF file contents

#### Returns:
- `str`: Extracted text if successful
- `None`: If an error occurs

#### Example:
```python
text = parser.process_pdf_with_ocr(pdf_bytes)
```

### extract_text_from_docx
Extracts text content from a .docx file.

```python
def extract_text_from_docx(self, filename)
```

#### Parameters:
- `filename` (str): Path to the .docx file

#### Returns:
- `str`: Extracted text if successful
- `str`: Error message if unsuccessful

#### Example:
```python
text = parser.extract_text_from_docx("document.docx")
```

### extract_text_from_txt
Extracts text content from a plain text file.

```python
def extract_text_from_txt(self, filename)
```

#### Parameters:
- `filename` (str): Path to the text file

#### Returns:
- `str`: File contents if successful
- `str`: Error message if unsuccessful

#### Example:
```python
text = parser.extract_text_from_txt("document.txt")
```

## Error Handling
The class implements robust error handling for various scenarios:
- S3 access errors
- API communication failures
- File reading/parsing errors
- Invalid file formats

All methods catch exceptions and provide appropriate error messages or return `None`/error strings.

## Best Practices
1. Always check return values for None or error strings
2. Ensure proper AWS credentials are configured
3. Validate file existence before processing
4. Handle API rate limits appropriately
5. Monitor memory usage when processing large files

## Complete Usage Example
```python
from document_parser import DocumentParser
from dotenv import load_dotenv
load_dotenv()

# Initialize parser
parser = DocumentParser(
    upstage_api_key=os.getenv("UPSTAGE_API_KEY"),
    upstage_api_url=os.getenv("UPSTAGE_API_URL"),
    bucket_name="my-documents"
)

# Process PDF from S3
pdf_bytes = parser.get_pdf_from_s3("documents/sample.pdf", "my-bucket")
if pdf_bytes:
    text = parser.process_pdf_with_ocr(pdf_bytes)
    if text:
        print("Extracted text:", text)

# Process local documents
docx_text = parser.extract_text_from_docx("local_document.docx")
txt_text = parser.extract_text_from_txt("local_document.txt")
```

## Security Considerations
1. Store API keys and credentials securely using environment variables
2. Implement proper access controls for S3 buckets
3. Validate file types before processing
4. Implement rate limiting for API calls
5. Monitor and log error responses for security analysis

## Performance Optimization
1. Consider implementing caching for frequently accessed documents
2. Use async operations for large-scale processing
3. Implement batch processing for multiple documents
4. Monitor memory usage when processing large files
5. Consider implementing retry mechanisms for failed API calls

## Limitations
1. OCR accuracy depends on PDF quality
2. Large files may require additional memory management
3. API rate limits may affect processing speed
4. Network connectivity required for S3 and API operations
5. Limited to supported file formats (.pdf, .docx, .txt)