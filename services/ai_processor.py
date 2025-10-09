# services/ai_processor.py

import requests
import os
from dotenv import load_dotenv

load_dotenv()

# --- Constants ---
HF_API_KEY = os.getenv("HF_API_KEY")
SUMMARIZATION_API_URL = "https://api-inference.huggingface.co/models/facebook/bart-large-cnn"
CLASSIFICATION_API_URL = "https://api-inference.huggingface.co/models/facebook/bart-large-mnli"
QA_API_URL = "https://api-inference.huggingface.co/models/deepset/roberta-base-squad2"
HEADERS = {"Authorization": f"Bearer {HF_API_KEY}"}

# --- AI Service Functions with Improved Error Handling ---

def _call_hf_api(api_url: str, payload: dict):
    """A helper function to centralize API calls and error handling."""
    if not HF_API_KEY:
        return {"error": "Hugging Face API key is not configured."}
    try:
        response = requests.post(api_url, headers=HEADERS, json=payload, timeout=20) # Added timeout
        response.raise_for_status() # Raises HTTPError for bad responses (4xx or 5xx)
        return response.json()
    except requests.exceptions.HTTPError as http_err:
        if response.status_code == 401:
            return {"error": "Invalid Hugging Face API key."}
        if response.status_code == 503:
             return {"error": "The AI model is currently loading, please try again in a moment."}
        return {"error": f"AI model service returned status {response.status_code}."}
    except requests.exceptions.RequestException as e:
        return {"error": "Could not connect to the AI model service. Check your network."}

def summarize_text(text: str):
    """Summarizes text, now using the centralized API caller."""
    if not text: return "Error: No text provided."
    payload = {"inputs": text, "parameters": {"min_length": 30, "max_length": 150}}
    data = _call_hf_api(SUMMARIZATION_API_URL, payload)
    if "error" in data:
        return f"Error during summarization: {data['error']}"
    return data[0].get("summary_text", "Summary not available.")

def classify_text(text: str, labels: list):
    """Classifies text, now using the centralized API caller."""
    if not text or not labels: return {}
    payload = {"inputs": text, "parameters": {"candidate_labels": labels}}
    data = _call_hf_api(CLASSIFICATION_API_URL, payload)
    if "error" in data:
        print(f"Classification Error: {data['error']}")
        return {}
    threshold = 0.10
    return {label: score for label, score in zip(data.get('labels', []), data.get('scores', [])) if score > threshold}

def answer_question(question: str, context: str):
    """Answers a question, now using the centralized API caller."""
    if not question or not context: return "Error: Question and context required."
    payload = {"inputs": {"question": question, "context": context}}
    data = _call_hf_api(QA_API_URL, payload)
    if "error" in data:
        return f"Error during Q&A: {data['error']}"
    if data.get("score", 0) < 0.1:
        return "I'm not confident I can answer that based on the provided articles."
    return data.get("answer", "No answer found.")
