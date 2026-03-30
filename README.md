# Kriala - Self-Service Car Wash Website

Website for **Kriala** (კრიალა), a 24/7 self-service car wash in Tbilisi, Georgia.

## Structure

```
kriala-demo/
├── index.html          # Main website (static)
├── css/style.css       # Styles
├── assets/             # Images & logos
├── backend/
│   ├── app.py          # Flask chatbot server (Gemini + Groq)
│   ├── requirements.txt
│   └── .env            # API keys (not in repo)
```

## Run the chatbot backend

```bash
cd backend
pip install -r requirements.txt
python app.py
```

Server runs on `http://localhost:5000`.

## Environment variables

Create `backend/.env`:

```
GEMINI_API_KEY=your_key
GROQ_API_KEY=your_key
```
