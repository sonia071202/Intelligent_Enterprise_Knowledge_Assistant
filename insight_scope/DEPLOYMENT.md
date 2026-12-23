# KnowLoom deployment

For the maintained Streamlit Community Cloud instructions, use [STREAMLIT_DEPLOY.md](STREAMLIT_DEPLOY.md).

Application entrypoint: `insight_scope/insight_scope/app/frontend/app.py`

Required secret:

```toml
GEMINI_API_KEY = "your-key"
GEMINI_MODEL = "gemini-2.5-flash"
```

Do not commit API keys or upload sensitive documents to the public demo. The current FAISS index and uploaded files are local-disk based and may not survive restarts on ephemeral hosting.