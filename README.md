# Candidate Management API

A FastAPI backend + interactive frontend dashboard for managing recruitment candidates.

---

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload
```

- API: **http://localhost:8000**
- Dashboard UI: **http://localhost:8000/ui**
- Swagger docs: **http://localhost:8000/docs**

---

## Project structure

```
.
├── main.py           # FastAPI backend (with CORS)
├── index.html        # Interactive frontend dashboard
├── requirements.txt  # Python dependencies
├── test_main.py      # Pytest tests
└── README.md
```

---

## API Endpoints

### POST /candidates — Add a candidate
```bash
curl -X POST http://localhost:8000/candidates \
  -H "Content-Type: application/json" \
  -d '{"name":"Jane Doe","email":"jane@example.com","skill":"Python","status":"applied"}'
```

### GET /candidates — List all candidates
```bash
curl http://localhost:8000/candidates
```

### GET /candidates?status=interview — Filter by status
```bash
curl "http://localhost:8000/candidates?status=interview"
```

### PUT /candidates/{id}/status — Update status
```bash
curl -X PUT http://localhost:8000/candidates/<id>/status \
  -H "Content-Type: application/json" \
  -d '{"status":"interview"}'
```

Valid statuses: `applied` · `interview` · `selected` · `rejected`

---

## Run Tests

```bash
pip install pytest httpx
pytest test_main.py -v
```

---

## Using the Dashboard

1. Run the server with `uvicorn main:app --reload`
2. Open **http://localhost:8000/ui** in your browser
3. The API base URL field defaults to `http://127.0.0.1:8000` — change it if needed
4. Add candidates via the form on the left
5. Filter and search candidates on the right
6. Change a candidate's status directly from the dropdown in their card
