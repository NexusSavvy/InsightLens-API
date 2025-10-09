# main.py

import uuid
import time
from typing import Dict, Any
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import your services
from services.news_fetcher import fetch_articles
from services.review_scraper import scrape_reviews
from services.ai_processor import summarize_text, classify_text, answer_question

# --- Application Setup ---
app = FastAPI(
    title="InsightLens API",
    description="API for a multi-source AI market analysis dashboard.",
    version="1.3.0", # Version bump for new feature
)

origins_regex = r"^https:\/\/insightlens-.*\.vercel\.app$"

app.add_middleware(
    CORSMiddleware,
    # allow_origins=["http://localhost:3000"], # We can keep this for local testing
    allow_origin_regex=origins_regex, # USE REGEX FOR PRODUCTION
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# --- In-Memory Storage & Caching ---
jobs: Dict[str, Dict] = {}
analysis_cache: Dict[str, Dict[str, Any]] = {}
CACHE_DURATION_SECONDS = 3600 # 1 hour

# --- Pydantic Models ---
class AnalyzeRequest(BaseModel):
    company_name: str
class QueryRequest(BaseModel):
    job_id: str
    question: str

# --- Background Task Function ---
# (The run_analysis_pipeline function remains the same as before)
def run_analysis_pipeline(job_id: str, company_name: str):
    try:
        jobs[job_id] = {"status": "processing", "result": None}
        candidate_labels = ["Financial Growth", "Product Launch", "Executive Change", "Customer Complaint", "Strategic Partnership", "Legal Issue"]
        
        articles = fetch_articles(company_name)
        reviews = scrape_reviews(company_name)

        if not articles and not reviews:
            raise ValueError(f"No articles or reviews could be found for '{company_name}'.")

        article_content = " ".join([a.get("content", "") for a in articles if a.get("content")])
        review_content = " ".join(reviews)
        combined_context = f"News articles report the following: {article_content}. Customer reviews say the following: {review_content}"

        processed_articles = []
        for article in articles:
            content = article.get("content")
            if not content: continue
            summary = summarize_text(content)
            if summary.startswith("Error:"): raise ConnectionError(summary)
            topics = classify_text(content, candidate_labels)
            processed_articles.append({"url": article.get("url"), "summary": summary, "topics": list(topics.keys())})

        result_data = { "articles": processed_articles, "reviews": reviews, "context": combined_context }
        jobs[job_id] = {"status": "complete", "result": result_data}
        
        # Add to cache on success
        analysis_cache[company_name.lower()] = { "timestamp": time.time(), "data": result_data }
        print(f"Job {job_id}: Analysis complete and result cached.")

    except Exception as e:
        print(f"Job {job_id}: An error occurred - {e}")
        jobs[job_id] = {"status": "error", "result": str(e)}


# --- API Endpoints ---
@app.get("/")
def read_root():
    return {"message": "Welcome to the InsightLens API (v1.3.0)!"}

@app.post("/analyze")
def analyze_company(request: AnalyzeRequest, background_tasks: BackgroundTasks):
    company_name_lower = request.company_name.lower()
    if company_name_lower in analysis_cache:
        cached_entry = analysis_cache[company_name_lower]
        if time.time() - cached_entry["timestamp"] < CACHE_DURATION_SECONDS:
            print(f"Returning cached result for {request.company_name}")
            job_id = str(uuid.uuid4())
            jobs[job_id] = {"status": "complete", "result": cached_entry["data"]}
            return {"job_id": job_id}
    job_id = str(uuid.uuid4())
    background_tasks.add_task(run_analysis_pipeline, job_id, request.company_name)
    return {"job_id": job_id}

# (The rest of the endpoints: /status, /results, /query remain the same)
@app.get("/status/{job_id}")
def get_job_status(job_id: str):
    job = jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    return {"status": job["status"]}

@app.get("/results/{job_id}")
def get_job_results(job_id: str):
    job = jobs.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found.")
    if job["status"] == "error":
        raise HTTPException(status_code=500, detail=job.get("result", "An unknown error occurred."))
    if job["status"] != "complete":
        raise HTTPException(status_code=400, detail="Job is not yet complete.")
    return job["result"]

@app.post("/query")
def ask_question(request: QueryRequest):
    job = jobs.get(request.job_id)
    if not job or job["status"] != "complete":
        raise HTTPException(status_code=404, detail="Completed analysis job not found.")
    
    context = job["result"].get("context")
    if not context:
        raise HTTPException(status_code=400, detail="No context is available for this analysis job.")
    
    answer = answer_question(request.question, context)
    return {"answer": answer}
