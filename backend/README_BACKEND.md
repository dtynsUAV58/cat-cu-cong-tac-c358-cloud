# Backend C358 Cloud

FastAPI backend cho app cắt cử công tác C358.

## Chạy local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Docs API:

```text
http://localhost:8000/api/docs
```

Admin mặc định được tạo nếu chưa có user nào:

```text
DTYNS / 040820044@
```
