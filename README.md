# B-master

## 🔒 Private Repository

This is a private repository. Please ensure you have proper access rights before attempting to access or modify the contents.

## Prerequisites

- Python 3.10 or higher
- Git

## Getting Started

1. Clone the repository:
```bash
git clone https://github.com/huzaifa-fabtechsol/B-Master-AI.git
cd B-master
```

2. Create and activate a virtual environment:
```bash
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate
```
3. Using Conda
```bash
# Create new conda environment
conda create --name b-master python=3.10

# Activate the environment
conda activate b-master

# Verify Python version
python --version
```

4. Install dependencies:
```bash
pip install -r requirements.txt
```

## Installing and Running MkDocs

1. Install MkDocs:
```bash
pip install mkdocs
```

2. Install MkDocs Material Theme:
```bash
pip install mkdocs-material
```

3. Install MkDocs Plugins:
```bash
pip install mkdocs-search mkdocs-mkdocstrings
```

4. Run MkDocs Locally:
```bash
mkdocs serve
```
This will start a local server, and you can access the documentation at `http://127.0.0.1:8000/`.

5. Build Static Site:
```bash
mkdocs build
```
This will generate static files in the `site/` directory.

## Development

### Setting Up Development Environment

1. Ensure you have Python 3.10 installed:
```bash
python --version
```

2. Install development dependencies:
```bash
pip install -r requirements-dev.txt
```

## Project Structure

 ```bash
rag-sql-system/
│
├── .env                        # Environment variables
├── .gitignore                 # Git ignore file
├── README.md                  # Project documentation
│
├── documentation/             # Documentation root        
│   ├── docs/                  # Documentation markdown files
│   │   ├── image-generator.md
│   │   ├── image-processing.md
│   │   ├── index.md
│   │   ├── RAG.md
│   │   ├── transcriber.md
│   ├── mkdocs.yml              # MkDocs configuration file
│
├── data/
│   ├── audio/
│
├── doc_editor_ai/
│   ├── inteli.py               # Doc editor AI module
│
├── Settings/
│   ├── llm_aws_settings.py          # LLM models
│
├── image_Processing/
│   ├── image_processor.py     # Image processing module
│   ├── image_prompt.py         # Image prompt module
│
├── Image_Generation/
│   ├── image_generation_dalle.py     # Image generation module
│
├── Documents Processing/
│   ├── document_processor.py
│   ├── document_prompt.py
│   ├── document_qa.py
│
├── RAG/
│   ├── __init__.py
│   ├── retrieve_data_from_pinecone.py  
│   ├── document_parser.py              # Vector store implementations
│
├── stt_deepgram/
│   ├── transcriber.py             # Transcriber module
│
├── QA/
│   ├── contact_query.py             # Contact QA module
│   ├── db.py                        # General QA module
│   ├── qa_prompt.py                 # QA module
│   ├── query_analyzer.py            # Query analyzer module
│   ├── simple_qa.py                 # Simple QA module
│
└── tests/
    ├── __init__.py
    ├── conftest.py           # Test configuration
    ├── test_agents/

```

### Code Style

This project follows PEP 8 guidelines. Please ensure your code is properly formatted before submitting any changes.

## Contributing

Since this is a private repository, please coordinate with the repository administrators for contribution guidelines and access rights.

## License

This project is private and confidential. All rights reserved.

---

📝 **Note**: This README is a template and should be updated with specific project details, dependencies, and setup instructions as the project evolves.

