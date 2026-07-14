import requests
from bs4 import BeautifulSoup
import re
from typing import List, Dict, Any
import logging
import urllib.parse

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def search_arxiv(query: str, max_results: int = 10) -> List[str]:
    """
    Search arXiv directly by scraping its search page.
    """
    urls = []
    try:
        encoded_query = urllib.parse.quote(query)
        search_url = f"https://arxiv.org/search/?query={encoded_query}&searchtype=all"
        response = requests.get(search_url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Find all anchor tags that link to an abstract
        for a in soup.find_all('a', href=re.compile(r'^https://arxiv\.org/abs/')):
            href = a['href']
            # Avoid picking up version-specific links (like /abs/xxxx.xxxxxv1) if we want the generic one
            # The search page usually returns the base link for the title.
            if href not in urls:
                urls.append(href)
                if len(urls) >= max_results:
                    break
                    
    except Exception as e:
        logger.error(f"Error searching arXiv: {e}")
    return urls

def scrape_arxiv_page(url: str) -> Dict[str, Any]:
    """
    Scrape an arXiv abstract page and extract metadata.
    """
    paper = {
        "title": "",
        "authors": [],
        "published_date": "",
        "categories": [],
        "abstract": "",
        "pdf_url": "",
        "arxiv_url": url,
    }
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")
        
        title_tag = soup.find("h1", class_="title")
        if title_tag:
            paper["title"] = title_tag.text.replace("Title:", "").strip()
            
        authors_tag = soup.find("div", class_="authors")
        if authors_tag:
            paper["authors"] = [a.text.strip() for a in authors_tag.find_all("a")]
            
        date_tag = soup.find("div", class_="dateline")
        if date_tag:
            date_text = date_tag.text.strip()
            if "Submitted on" in date_text:
                parts = date_text.split("Submitted on")
                if len(parts) > 1:
                    paper["published_date"] = parts[1].replace(")", "").replace("(", "").strip()
                
        cat_tag = soup.find("td", class_="tablecell subjects")
        if cat_tag:
            paper["categories"] = [cat.strip() for cat in cat_tag.text.split(";")]
            
        abstract_tag = soup.find("blockquote", class_="abstract")
        if abstract_tag:
            paper["abstract"] = abstract_tag.text.replace("Abstract:", "").strip()
            
        pdf_tag = soup.find("a", string="Download PDF")
        if pdf_tag and pdf_tag.get("href"):
            pdf_href = pdf_tag.get("href")
            paper["pdf_url"] = f"https://arxiv.org{pdf_href}" if pdf_href.startswith("/") else pdf_href
            
    except Exception as e:
        logger.error(f"Error scraping {url}: {e}")
        
    return paper

def get_papers(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    """
    Pipeline to search arXiv and scrape each result.
    """
    urls = search_arxiv(query, max_results=max_results)
    papers = []
    for url in urls:
        if not any(p["arxiv_url"] == url for p in papers):
            paper_data = scrape_arxiv_page(url)
            if paper_data["title"]:
                papers.append(paper_data)
    return papers
