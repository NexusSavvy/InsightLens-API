# services/news_fetcher.py

import requests
import os
from dotenv import load_dotenv

# Load environment variables from the .env file in the project root
load_dotenv()

# Retrieve the NewsAPI key from the environment variables
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
NEWS_API_URL = "https://newsapi.org/v2/everything"

def fetch_articles(company_name: str):
    """
    Fetches the top 3 recent English articles for a given company name from NewsAPI.

    Args:
        company_name (str): The name of the company to search for (e.g., "Nvidia").

    Returns:
        list: A list of article dictionaries, each containing a URL and content snippet.
              Returns an empty list if the API call fails or no articles are found.
    """
    # Check if the API key is available. If not, print an error and exit.
    if not NEWS_API_KEY:
        print("Error: NEWS_API_KEY not found in environment variables.")
        return []

    # Define the parameters for the API request
    params = {
        "q": company_name,
        "pageSize": 6,
        "apiKey": NEWS_API_KEY,
        "language": "en",
        "sortBy": "publishedAt", # Get the most recent articles
    }

    try:
        # Make the GET request to the NewsAPI
        response = requests.get(NEWS_API_URL, params=params)
        # Raise an HTTPError for bad responses (4xx or 5xx)
        response.raise_for_status()

        # Parse the JSON response and get the list of articles
        articles_data = response.json().get("articles", [])

        # Process the articles to extract only the necessary information.
        # NewsAPI sometimes returns articles with None for content. We filter those out.
        processed_articles = [
            {"url": article["url"], "content": article["content"]}
            for article in articles_data
            if article.get("content")
        ]
        
        return processed_articles

    except requests.exceptions.RequestException as e:
        # Handle potential network errors, timeouts, etc.
        print(f"Error fetching news from NewsAPI: {e}")
        return []
    except Exception as e:
        # Handle other unexpected errors
        print(f"An unexpected error occurred in fetch_articles: {e}")
        return []
