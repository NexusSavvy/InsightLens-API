# services/review_scraper.py

import httpx
from bs4 import BeautifulSoup

# This is a template URL. We will try to find a matching product page on G2.
# For example, searching for "Slack" would go to "https://www.g2.com/products/slack/reviews".
TARGET_URL_TEMPLATE = "https://www.g2.com/products/{product_name}/reviews"

def scrape_reviews(product_name: str):
    """
    Scrapes the top 5 reviews for a given product name from G2.com.

    Args:
        product_name (str): The name of the product/company (e.g., "Slack", "Salesforce").

    Returns:
        list: A list of strings, where each string is the text of a review.
    """
    # Format the product name for the URL (lowercase, spaces replaced with hyphens)
    formatted_name = product_name.lower().replace(' ', '-')
    url = TARGET_URL_TEMPLATE.format(product_name=formatted_name)
    
    # Using a realistic User-Agent header is important to mimic a real browser
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }
    
    try:
        # httpx.Client allows us to manage connections and headers efficiently
        with httpx.Client(headers=headers, follow_redirects=True, timeout=20.0) as client:
            print(f"Scraping reviews from: {url}")
            response = client.get(url)
            # This will raise an error if the page returned a 4xx or 5xx status
            response.raise_for_status()

        # Parse the HTML content of the page
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # --- THIS IS THE CRITICAL PART ---
        # This selector is based on G2's HTML structure as of late 2023.
        # It targets the main text block of each review.
        # If G2 changes their site, this selector will need to be updated.
        review_elements = soup.select('div[itemprop="reviewBody"]', limit=5)
        
        if not review_elements:
            print(f"No reviews found for '{product_name}'. The page structure may have changed.")
            return []

        # Extract the plain text from each review element
        reviews = [elem.get_text(strip=True) for elem in review_elements]
        print(f"Successfully scraped {len(reviews)} reviews.")
        return reviews

    except httpx.RequestError as e:
        print(f"Error during web scraping request for {product_name}: {e}")
        return [] # Return an empty list on failure
    except Exception as e:
        print(f"An error occurred during HTML parsing for {product_name}: {e}")
        return []
