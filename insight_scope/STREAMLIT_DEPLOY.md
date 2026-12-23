# Deploy KnowLoom on Streamlit Community Cloud

KnowLoom runs as a Streamlit document-intelligence workspace. The entry point is:

`insight_scope/insight_scope/app/frontend/app.py`

The runtime dependencies are in `insight_scope/requirements.txt`.

## 1. Create a Gemini API key

1. Open Google AI Studio: https://aistudio.google.com/app/apikey
2. Sign in with your Google account.
3. Create an API key and copy it somewhere private.
4. Do not commit the key to GitHub or paste it into chat.

Your original Gemini 1.5 Flash model is no longer available. KnowLoom defaults to `gemini-3.8-flash`, the current Gemini Flash model recommended in Google's developer quick-start. You can override it with the `GEMINI_MODEL` environment variable.

## 2. Deploy

1. Sign in to https://share.streamlit.io/ using GitHub.
2. Select **Create app**.
3. Choose this repository: `sonia071202/Intelligent_Enterprise_Knowledge_Assistant`.
4. Select branch: `rebuild/ieka-streamlit-gemini`.
5. Set the main file path to `insight_scope/insight_scope/app/frontend/app.py`.
6. In **Advanced settings → Secrets**, add:

```toml
GEMINI_API_KEY = "paste-your-own-key-here"
GEMINI_MODEL = "gemini-3.8-flash"
```

7. Deploy the app and wait for the first build to finish.

## 3. Try the demo

Upload a PDF, TXT, or DOCX file in the sidebar. Wait for the indexing confirmation, then ask a question about the uploaded document. Expand the Evidence Trail under an answer to inspect the retrieved text chunks.

## Important demo limitations

- The first launch downloads the Hugging Face embedding model and can take several minutes.
- The FAISS index and uploaded files are stored on the app's local filesystem. On a free hosted instance, local files may be lost when the app restarts or is rebuilt. Upload your sample document again after a restart.
- This is a public portfolio demo. Do not upload confidential, personal, or sensitive documents.
- Gemini API usage may be subject to Google's quotas, rate limits, and billing terms.
