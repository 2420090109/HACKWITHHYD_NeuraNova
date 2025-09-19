# Backend (demo-friendly)

This backend includes a DEMO_MODE that performs rule-based contradiction detection so judges can test the app without LLM credentials or heavy model installs.

To run locally:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
# (optional) create a .env file from config.example.env
python app.py
```

The server will listen on port 8000 by default. Upload text files (or small PDFs if you install PyMuPDF) via POST /upload using the frontend UI.
