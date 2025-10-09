# InsightLens API (Backend)

**Companion Repository:** This is the backend API for InsightLens. The frontend dashboard is located in a separate repository.
➡️ **[View the Frontend Repository (Insightlens Dashboard)](https://github.com/NexusSavvy/InsightLens-Dashboard)**

This repository contains the backend service for InsightLens, an AI-powered market analysis platform. It's a robust FastAPI application that orchestrates multiple AI models from Hugging Face to process unstructured data from various sources into actionable business intelligence.

---

## 🚀 About The Project

InsightLens solves the problem of information overload for business analysts, marketers, and investors. Instead of manually sifting through news articles and customer reviews, a user can simply enter a company name and receive a consolidated, interactive dashboard with AI-generated summaries, topic analysis, and a powerful Q&A feature.

This backend is designed to be asynchronous, handling long-running AI tasks in the background without blocking the user interface, providing a smooth and professional user experience.

---

## 🏛️ System Architecture

The API acts as an intelligent orchestrator. A user request initiates a background job that manages a pipeline of data fetching, AI processing, and caching tasks.

```
                               +--------------------------+
 [User Request]--------------> |    FastAPI Web Server    |
                               |   (/analyze endpoint)    |
                               +------------+-------------+
                                            |
                                            | 1. Check Cache
                                            |
                               +------------v-------------+
                               |                          |
             +-----------------+      In-Memory Cache     <-----------------+
             |                 |    (Redis-like logic)    |                 | 6. Store Result
             |                 |                          |                 |
             |                 +--------------------------+                 |
             |                                                              |
             | 2. If Cache Miss, Start Background Job                       |
             |                                                              |
+------------v-------------+                                                |
|                          |                                                |
|  Asynchronous Pipeline   |                                                |
|  (Background Task)       |                                                |
|                          |                                                |
|  [NewsAPI Fetcher] ------+-->+--------------------------+                 |
|                          |   |                          |                 |
|  [Web Scraper] ----------+-->|   Combined Text Context  |                 |
|                          |   |                          |                 |
+--------------------------+   +------------+-------------+                 |
                                            |                               |
                                            | 3. Process with AI            |
                                            |                               |
                               +------------v-------------+                 |
                               |                          |                 |
                               |      AI Processor        |                 |
                               | (Summarize, Classify, QA)|                 |
                               |                          |                 |
                               +------------+-------------+                 |
                                            |                               |
                                            | 4. Call Models                |
                                            |                               |
                               +------------v-------------+                 |
                               |                          |                 |
                               |      Hugging Face        |                 |
                               |      Inference API       |                 |
                               |                          |                 |
                               +--------------------------+                 |
                                            |                               |
                                            | 5. Return Insights            |
                                            |                               |
                                            +-------------------------------+

```

---

## ✨ Features

- **Asynchronous Task Processing:** Uses FastAPI's `BackgroundTasks` to handle slow AI model inference without freezing the API.
- **Multi-Source Data Ingestion:** Fetches news articles from NewsAPI and attempts to scrape customer reviews.
- **AI Analysis Pipeline:**
    - **Summarization:** Condenses lengthy articles into concise summaries.
    - **Zero-Shot Classification:** Categorizes articles into relevant business topics (e.g., "Financial Growth", "Product Launch").
    - **Question Answering:** Allows users to ask specific questions and get answers extracted directly from the source texts.
- **In-Memory Caching:** Caches successful analysis results for one hour to improve performance and reduce redundant API calls.
- **Robust Error Handling:** Gracefully manages failures from external APIs or web scrapers without crashing.

---

## 🛠️ Built With

- **[FastAPI](https://fastapi.tiangolo.com/)**: The core web framework.
- **[Pydantic](https://pydantic-docs.helpmanual.io/)**: For data validation.
- **[Hugging Face](https://huggingface.co/inference-api)**: For accessing pre-trained transformer models.
- **[Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/)**: For parsing HTML for web scraping.
- **[HTTPX](https://www.python-httpx.org/)**: Modern HTTP client for making API calls and scraping.

---

## ⚙️ Getting Started

To get a local copy up and running, follow these simple steps.

### Prerequisites

- Python 3.9+
- An account on [NewsAPI](https://newsapi.org/) to get an API key.
- An account on [Hugging Face](https://huggingface.co/) to get an API token.

### Installation

1.  **Clone the repo**
    ```sh
    git clone https://github.com/NexusSavvy/InsightLens-API.git
    cd insightlens-api
    ```
2.  **Create and activate a virtual environment**
    ```sh
    python -m venv venv
    .\venv\Scripts\activate
    ```
3.  **Install Python packages**
    ```sh
    pip install -r requirements.txt
    ```
4.  **Create your environment file**
    - Open `.env` and enter your API keys:
      ```
      NEWS_API_KEY=YOUR_NEWS_API_KEY_HERE
      HF_API_KEY=YOUR_HUGGING_FACE_API_KEY_HERE
      ```
5.  **Run the server**
    ```sh
    uvicorn main:app --reload
    ```
    The API will be available at `http://127.0.0.1:8000`.
