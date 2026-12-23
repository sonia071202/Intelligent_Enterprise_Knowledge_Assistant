# KnowLoom — Document Intelligence Workspace

**KnowLoom** is a document-grounded question-answering application built as an evolution of the Intelligent Enterprise Knowledge Assistant (IEKA) project.

Upload PDF, TXT, or DOCX files, ask questions in natural language, and inspect the retrieved passages used to compose each answer.

## What it does

- **Multi-format ingestion:** extracts text from PDF, TXT, and DOCX files.
- **Traceable chunking:** splits content into overlapping passages and retains document metadata and PDF page numbers.
- **Semantic retrieval:** creates embeddings with `sentence-transformers/all-MiniLM-L6-v2` and searches them using a local FAISS index.
- **Grounded generation:** sends the retrieved context to Google's Gemini Flash model and instructs it not to invent information missing from the uploaded files.
- **Evidence trail:** shows retrieved passages, source filenames, page information when available, and retrieval similarity scores.
- **Flexible responses:** standard, formal, analyst-summary, and concise-bullet response styles.
- **Workspace controls:** view indexed files, clear the index, clear the chat, and export a conversation as Markdown.

## How the RAG flow works

```text
PDF / TXT / DOCX
       |
       v
Text extraction + overlapping chunks
       |
       v
Hugging Face sentence embeddings
       |
       v
FAISS similarity search <--- User question
       |
       v
Top matching passages
       |
       v
Gemini Flash (context-grounded prompt)
       |
       v
Answer + inspectable source passages
```

## Technology

| Layer | Technology |
|---|---|
| UI | Streamlit |
| Language | Python |
| Document extraction | PyMuPDF, python-docx |
| Embeddings | Sentence Transformers |
| Vector search | FAISS |
| Generative model | Google Gemini API |
| Configuration | Environment variables / Streamlit Secrets |

## Run locally

Python 3.11 is recommended.

```bash
git clone https://github.com/sonia071202/Intelligent_Enterprise_Knowledge_Assistant.git
cd Intelligent_Enterprise_Knowledge_Assistant
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Set your Gemini key as an environment variable (do not commit it):

**Windows PowerShell**
```powershell
$env:GEMINI_API_KEY="your-key"
```

**macOS/Linux**
```bash
export GEMINI_API_KEY="your-key"
```

Launch the app:

```bash
streamlit run insight_scope/insight_scope/app/frontend/app.py
```

## Deploy on Streamlit Community Cloud

Use the entrypoint:

`insight_scope/insight_scope/app/frontend/app.py`

Add these values in the app's **Settings → Secrets**:

```toml
GEMINI_API_KEY = "your-key"
GEMINI_MODEL = "gemini-2.5-flash"
```

See [the deployment guide](insight_scope/STREAMLIT_DEPLOY.md) for the complete steps.

> Gemini 1.5 Flash has been retired. The current default is `gemini-2.5-flash`; the model can be overridden with `GEMINI_MODEL` when required.

## Demo limitations

- The first start downloads the sentence-transformer model and may take a few minutes.
- The FAISS index and uploaded files currently use local disk. On ephemeral hosting, they may be lost when the app restarts or rebuilds.
- The demo is not an authenticated multi-user document service. Do not upload confidential or sensitive documents.
- Gemini API quotas, availability, and billing are controlled by Google.

## Project structure

```text
.
├── insight_scope/
│   ├── insight_scope/
│   │   ├── app/frontend/app.py
│   │   ├── config/config.py
│   │   ├── models/
│   │   │   ├── embeddings/
│   │   │   └── llm/
│   │   └── utils/preprocessing/document_loader.py
│   └── STREAMLIT_DEPLOY.md
├── requirements.txt
└── README.md
```

---
*KnowLoom is the portfolio-facing product name for the rebuilt IEKA application.*
