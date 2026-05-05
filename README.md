# AI Document Chat

A simple no-LangChain Python project that uploads documents, stores embeddings in local Qdrant, and answers questions through LM Studio using retrieved chunks from the uploaded files.

## Features

- Upload `PDF`, `DOCX`, `TXT`, `MD`, and `CSV`
- Extract and chunk document text
- Create embeddings with a local model running in LM Studio
- Store chunk vectors in local Qdrant
- Ask questions against all documents or selected document ids
- Return source chunks with each answer

## Project Structure

```text
app/
  api/
  models/
  parsers/
  services/
  utils/
data/
  uploads/
  extracted/
tests/
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Start LM Studio, load:

- one chat model for answering questions
- one embedding model for vector search

Then start the local API server from LM Studio's Developer tab. LM Studio's docs say its OpenAI-compatible server typically runs at `http://localhost:1234/v1`.

Start Qdrant locally as well, for example with Docker:

```bash
docker run -p 6333:6333 qdrant/qdrant
```
Start local MongoDB using Docker Compose:

```bash
docker compose up -d
```

MongoDB will be available at `mongodb://localhost:27017` and chat session history will be persisted in the local `data/mongo` folder.
Update `.env` with the exact loaded model names from LM Studio.

## Run

Backend:

```bash
uvicorn app.main:app --reload
```

Frontend:

```bash
streamlit run frontend/streamlit_app.py
```

## Example `.env`

```bash
LLM_BASE_URL=http://localhost:1234/v1
LLM_API_KEY=lm-studio
CHAT_MODEL=qwen2.5-7b-instruct
EMBEDDING_MODEL=text-embedding-nomic-embed-text-v1.5
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=
QDRANT_COLLECTION=document_chunks
```

## API Endpoints

- `GET /health`
- `POST /documents/upload`
- `GET /documents`
- `DELETE /documents/{document_id}`
- `POST /chat`

## UI

- Backend docs UI: `http://127.0.0.1:8000/docs`
- Streamlit app: `http://localhost:8501`

## Example Chat Request

```json
{
  "query": "Summarize the main points from the uploaded files",
  "document_ids": [],
  "top_k": 4
}
```

## Notes

- This first version keeps storage local for simplicity.
- Vectors are stored in Qdrant, so Docker Qdrant needs to be running before uploads or chat requests.
- For LM Studio, make sure both the chat model and the embedding model are actually loaded before calling the API.
- If you want a frontend next, `Streamlit` is a very natural next step for this backend.
