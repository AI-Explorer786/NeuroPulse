# NeuroPulse — Emotional AI Companion

**Tagline:** NeuroPulse is an agentic AI companion that listens, understands, and suggests simple steps to help you feel better.

---

## Summary
NeuroPulse is a lightweight web app that detects emotions from user text and provides an empathetic 3-step action plan.  
It uses a Hugging Face emotion detection model and is ready for integration with NVIDIA NIM and AWS SageMaker in the future.

**Note:**  
This version is a local working prototype. Cloud integrations are not active yet, but the structure and hooks for NIM and AWS are already in place.

---

## What it does
1. User types how they feel in the web app.  
2. The app detects emotion using a small Hugging Face model.  
3. It retrieves a motivational quote from `quotes.json`.  
4. It generates a friendly 3-step plan (mocked locally).  
5. Response is shown instantly on the web UI.

---

## Tech Stack
- Python (Flask)  
- HTML, CSS, JS (Frontend)  
- Hugging Face Transformers (Emotion Detection)  
- Ready for NVIDIA NIM and AWS SageMaker integration

---

## Files
- `app.py` — main Flask app  
- `templates/index.html` — frontend UI  
- `quotes.json` — local data for quotes  
- `.gitignore` — ignore virtual environment  

---

## How to Run
```bash
git clone https://github.com/AI-Explorer786/NeuroPulse.git
cd NeuroPulse
pip install -r requirements.txt
python app.py
