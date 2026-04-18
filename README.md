# Intelligent Enterprise Knowledge Assistant (IEKA)
### RAG-Based AI System for Secure Enterprise Data Management

## Overview
IEKA is a Retrieval-Augmented Generation (RAG) based system designed for secure, 
private, and scalable enterprise knowledge management. It allows organizations to 
query their internal documents intelligently using local LLMs — no data ever leaves 
the system.

## Features
- 🔍 **Smart Document Retrieval** — Vector search using ChromaDB for accurate, context-aware answers
- 🧠 **Local LLM Integration** — Runs completely offline using Ollama/GPT4All (100% private)
- 📄 **Multi-format Support** — Processes PDFs, text files, and enterprise documents
- ⚡ **Optimized Chunking** — Advanced document chunking logic for improved retrieval accuracy
- 🔐 **Secure by Design** — Multi-tiered architecture ensures data never leaves your system
- 📊 **NLP-Powered** — Nonlinear optimization for improved query response relevance

## Tech Stack
| Category | Tools |
|----------|-------|
| Language | Python |
| RAG Framework | LangChain |
| Vector Database | ChromaDB |
| Local LLM | Ollama, GPT4All |
| NLP | Custom NLP pipeline |
| Architecture | Distributed, Multi-tiered |

## Project Structure
Intelligent_Enterprise_Knowledge_Assistant/
├── insight_scope/
│   ├── main.py
│   ├── retriever.py
│   ├── embeddings.py
│   └── ...
└── README.md
## How It Works
1. **Document Ingestion** — Upload enterprise documents into the system
2. **Chunking & Embedding** — Documents are split and converted to vector embeddings
3. **Storage** — Embeddings stored in ChromaDB vector database
4. **Query** — User asks a question in natural language
5. **Retrieval** — Most relevant chunks retrieved using similarity search
6. **Generation** — Local LLM generates an accurate, context-aware answer

## Installation
```bash
# Clone the repository
git clone https://github.com/sonia071202/Intelligent_Enterprise_Knowledge_Assistant.git
cd Intelligent_Enterprise_Knowledge_Assistant

# Install dependencies
pip install -r requirements.txt

# Run the app
python main.py
```

## Requirements
- Python 3.8+
- Ollama installed locally → [Download here](https://ollama.ai)
- ChromaDB
- LangChain

