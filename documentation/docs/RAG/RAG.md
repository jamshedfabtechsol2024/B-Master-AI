# Pinecone Data Retrieval and Storage
##### FileName: `retrieve_data_from_pinecone.py`

## Overview
This module provides functionality for generating embeddings, storing them in Pinecone, and retrieving relevant information using vector similarity search. The implementation consists of two main classes: `EmbeddingGenerator` and `PineconeRetriever`.

## Dependencies
- pinecone
- langchain_openai
- langchain_text_splitters
- python-dotenv
- logging
- typing

## Environment Setup
The module uses environment variables loaded through `python-dotenv`. Ensure you have a `.env` file with the necessary configuration:
- OpenAI API key
- Pinecone API key
- Other required environment variables

## Logging Configuration
The module implements error-level logging using Python's built-in logging module:
```python
logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)
```

## Class: EmbeddingGenerator

### Purpose
Handles text splitting and embedding generation using OpenAI's embedding models.

### Constructor
```python
def __init__(self, model_name: str)
```
- `model_name`: Name of the OpenAI embedding model to use

### Methods

#### split_text(data)
Splits input text into smaller chunks for processing.

Parameters:
- `data`: Input text to be split

Configuration:
- Chunk size: 500 characters
- Chunk overlap: 200 characters
- Uses RecursiveCharacterTextSplitter for intelligent text splitting

Returns:
- List of text chunks

#### generate_embedding(text: str)
Generates embeddings for given text using OpenAI's embedding model.

Parameters:
- `text`: Input text for embedding generation

Returns:
- Embedding vector if successful
- None if an error occurs

## Class: PineconeRetriever

### Purpose
Manages interactions with Pinecone vector database for storing and retrieving embeddings.

### Constructor
```python
def __init__(self, api_key: str, index_name: str)
```
- `api_key`: Pinecone API key
- `index_name`: Name of the Pinecone index to use

### Methods

####  Store Chunks

```python 
store_chunks(embeddings, chunks, id_name: str, pdf_id: str, namespace: str = "default")
```
Stores text chunks and their embeddings in Pinecone.

Parameters:
- `embeddings`: List of embedding vectors
- `chunks`: List of text chunks
- `id_name`: Identifier prefix for chunks
- `pdf_id`: Unique identifier for the PDF document
- `namespace`: Pinecone namespace (default: "default")

#### Retrieve Text from Pinecone

```python
retrieve_text_from_pinecone(query_embedding: list, namespace: str, top_k: int = 2)
```
Retrieves relevant text based on query embedding.

Parameters:
- `query_embedding`: Embedding vector for the query
- `namespace`: Pinecone namespace to search in
- `top_k`: Number of results to return (default: 2)

Returns:
- Dictionary containing query results
- None if an error occurs

#### Delete Data from Pinecone

```python
delete_data_from_pinecone(namespace: str, pdf_id: str)
```
Deletes all chunks associated with a specific PDF ID.

Parameters:
- `namespace`: Pinecone namespace
- `pdf_id`: Identifier of the PDF to delete

#### Delete Namespace

```python
delete_namesapce(namespace: str)
```
Deletes an entire namespace from Pinecone.

Parameters:
- `namespace`: Name of the namespace to delete

#### Retrieve All Namespaces

```python
retrieve_all_namespace()
```
Retrieves statistics about all namespaces in the index.

Returns:
- Index statistics including namespace information

## Error Handling
- All methods include try-except blocks for error handling
- Errors are logged using the configured logger
- Failed operations return None instead of raising exceptions

## Usage Example
```python
# Initialize embedding generator
generator = EmbeddingGenerator("text-embedding-ada-002")

# Initialize Pinecone retriever
retriever = PineconeRetriever("your-api-key", "your-index-name")

# Process and store text
text = "Your input text here"
chunks = generator.split_text(text)
embeddings = [generator.generate_embedding(chunk) for chunk in chunks]
retriever.store_chunks(embeddings, chunks, "doc1", "pdf123")

# Retrieve similar text
query = "Your query text"
query_embedding = generator.generate_embedding(query)
results = retriever.retrieve_text_from_pinecone(query_embedding, "default")
```

## Best Practices
1. Always handle the None return values from methods that might fail
2. Use meaningful namespace names for better organization
3. Implement proper cleanup by deleting unnecessary data
4. Monitor index statistics regularly using retrieve_all_namespace()

## Notes
- The module is designed to work with PDF documents primarily
- Vector dimension should match the embedding model's output dimension
- Proper API keys and permissions are required for both OpenAI and Pinecone
