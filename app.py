from transformers import pipeline

mood_model = pipeline("text-classification", model="j-hartmann/emotion-english-distilroberta-base")

from flask import Flask, render_template, request, jsonify
import json, random, os, requests

app = Flask(__name__)

# Load local "memory" (quotes) - this simulates Retrieval NIM
with open('quotes.json','r', encoding='utf-8') as f:
    QUOTES = json.load(f)

# Simple mood detector (rule-based)
def detect_mood(text):
    t = (text or "").lower()
    if any(w in t for w in ['sad','depressed','unhappy','lonely']): return 'sad'
    if any(w in t for w in ['anxious','worried','nervous']): return 'anxious'
    if any(w in t for w in ['tired','exhausted','sleep']): return 'tired'
    return 'neutral'

# ---------- Mock LLM (used when no real NIM available) ----------
def call_llama_mock(user_text, context_list):
    mood = detect_mood(user_text)
    quote = random.choice(context_list) if context_list else "Keep going!"
    plan = (
        f"Detected mood: *{mood}*.\n\n"
        f"Suggestion: {quote}\n\n"
        "3-step plan:\n"
        "1) Take a 5-minute break (walk/stretch).\n"
        "2) Do 3 deep breaths.\n"
        "3) Drink water and note one thing you're grateful for.\n\n"
        "Would you like me to remind you in 2 days?"
    )
    return plan

# ---------- Real Llama-3 NIM call (if you get endpoint later) ----------
def call_llama_nim(prompt):
    """
    Replace mock with real Llama-3 NIM endpoint by setting env vars:
    LLAMA_NIM_URL and LLAMA_NIM_KEY
    """
    url = os.getenv("LLAMA_NIM_URL")
    key = os.getenv("LLAMA_NIM_KEY")
    if not url or not key:
        return None  # signal to use mock
    try:
        headers = {"Authorization": f"Bearer {key}"}
        payload = {"prompt": prompt, "max_tokens": 250}
        r = requests.post(url, json=payload, headers=headers, timeout=20)
        r.raise_for_status()
        data = r.json()
        return data.get("text") or data.get("generated_text") or str(data)
    except Exception as e:
        return f"(LLM call failed: {e})"

# ---------- Retrieval NIM wrapper (direct search) ----------
def retrieve_with_retrieval_nim_direct(query, top_k=3):
    """
    If you later have a Retrieval NIM search endpoint, set:
    RETRIEVAL_NIM_URL and RETRIEVAL_NIM_KEY as env vars.
    Otherwise this returns None -> fallback to local QUOTES.
    """
    url = os.getenv("RETRIEVAL_NIM_URL")
    key = os.getenv("RETRIEVAL_NIM_KEY")
    if not url or not key:
        return None
    try:
        payload = {"query": query, "top_k": top_k}
        headers = {"Authorization": f"Bearer {key}"}
        r = requests.post(url, json=payload, headers=headers, timeout=10)
        r.raise_for_status()
        res = r.json()
        results = [item.get("text") for item in res.get("results", [])][:top_k]
        return results
    except Exception:
        return None

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/ask', methods=['POST'])
def ask():
    user = request.form.get('user_input','').strip()
    if not user:
        return jsonify({"response": "Please type how you feel or what you need."})

    # 1) Try Retrieval NIM (if configured)
    retrieved = retrieve_with_retrieval_nim_direct(user)
    # 2) Fallback to local quotes
    if not retrieved:
        mood = detect_mood(user)
        retrieved = QUOTES.get(mood, QUOTES.get("neutral"))

    # 3) Build prompt for LLM
    context_text = "\n".join(retrieved)
    prompt = f"User said: {user}\nContext:\n{context_text}\n\nRespond kindly, detect mood, and give a short 3-step plan."

    # 4) Try real LLM NIM; if not available, use mock
    lmm_response = call_llama_nim(prompt)
    if not lmm_response:
        lmm_response = call_llama_mock(user, retrieved)

    return jsonify({"response": lmm_response})

if __name__ == '__main__':
    app.run(debug=True)
