import requests
from bs4 import BeautifulSoup
import sqlite3
import time
from urllib.parse import urljoin

BASE_URL = "https://www.sju.edu.in"
VISITED_URLS = set()

def save_to_db(url, title, content):
    """Saves scraped data into the SQLite database."""
    conn = sqlite3.connect('college_faq.db')
    c = conn.cursor()
    c.execute('INSERT INTO website_data (url, title, content) VALUES (?, ?, ?)', (url, title, content))
    conn.commit()
    conn.close()

def scrape_page(url):
    """Scrapes content from a webpage and extracts links for further crawling."""
    if url in VISITED_URLS:
        return
    VISITED_URLS.add(url)

    print(f"Scraping: {url}")
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Failed to fetch {url}: {e}")
        return

    soup = BeautifulSoup(response.text, 'html.parser')

    # Extract title
    title = soup.title.string.strip() if soup.title else "No Title"

    # Extract main content
    content = ' '.join([p.get_text(strip=True) for p in soup.find_all('p')])
    if not content:
        content = "No meaningful text found"

    save_to_db(url, title, content)

    # Extract links and continue crawling
    for link in soup.find_all('a', href=True):
        full_link = urljoin(url, link['href'])
        if BASE_URL in full_link and full_link not in VISITED_URLS:
            scrape_page(full_link)  # Recursive call

def start_scraping():
    """Starts the website scraping process."""
    print("Starting website crawl...")
    scrape_page(BASE_URL)
    print("Scraping completed!")

if __name__ == "__main__":
    start_scraping()
