from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
import re
from urllib.parse import urlparse
from dotenv import load_dotenv

load_dotenv()

def get_tavily_client():
    api_key = os.getenv("TAVILY_API_KEY")
    if not api_key:
        return None
    return TavilyClient(api_key=api_key)

@tool
def web_search(query: str) -> str:
    """Search the web for recent and reliable information on a topic. Returns Titles, URLs and snippets."""
    try:
        client = get_tavily_client()
        if not client:
            return "Error: TAVILY_API_KEY is missing or invalid in environment."
        
        results = client.search(query=query, max_results=5)
        out = []
        for r in results.get('results', []):
            title = r.get('title', 'Untitled')
            url = r.get('url', '')
            content = r.get('content', '')[:350]
            out.append(f"Title: {title}\nURL: {url}\nSnippet: {content}\n")

        if not out:
            return "No relevant search results found."
        return "\n----\n".join(out)
    except Exception as e:
        return f"Error executing web search: {str(e)}"

@tool
def scrape_url(url: str) -> str:
    """Scrape and return clean text content from a given URL for deeper reading."""
    if not url or not url.startswith("http"):
        return f"Invalid URL provided: {url}"
    try:
        resp = requests.get(
            url,
            timeout=10,
            headers={
                "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
        )
        if resp.status_code != 200:
            return f"Failed to fetch {url} (HTTP {resp.status_code})"
        
        soup = BeautifulSoup(resp.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header", "noscript", "aside"]):
            tag.decompose()
        
        text = soup.get_text(separator=" ", strip=True)
        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text)
        return text[:4000]
    except Exception as e:
        return f"Could not scrape URL {url}: {str(e)}"

def extract_sources_from_text(search_text: str, report_text: str = "") -> list:
    """Helper to parse structured source dictionaries with domain, title, and link."""
    sources = []
    seen_urls = set()
    combined = f"{search_text}\n{report_text}"

    # 1. Parse Markdown links: [Title](https://...)
    md_links = re.findall(r'\[([^\]]+)\]\((https?://[^\s\)]+)\)', combined)
    for title, url in md_links:
        url = url.strip().rstrip('.,;:)]>')
        if url not in seen_urls and len(url) > 10:
            seen_urls.add(url)
            domain = urlparse(url).netloc.replace("www.", "")
            sources.append({
                "title": title.strip() or f"Resource from {domain}",
                "url": url,
                "domain": domain or "external",
                "snippet": "Directly referenced in research synthesis."
            })

    # 2. Parse structured blocks: Title: ... URL: ... Snippet: ...
    blocks = search_text.split("----")
    for block in blocks:
        title_match = re.search(r'Title:\s*(.+)', block)
        url_match = re.search(r'URL:\s*(https?://[^\s\n\)]+)', block)
        snippet_match = re.search(r'Snippet:\s*(.+)', block, re.DOTALL)
        
        if url_match:
            url = url_match.group(1).strip().rstrip('.,;:)]>')
            if url not in seen_urls and len(url) > 10:
                seen_urls.add(url)
                domain = urlparse(url).netloc.replace("www.", "")
                title = title_match.group(1).strip() if title_match else f"Article on {domain}"
                snippet = snippet_match.group(1).strip().replace("\n", " ") if snippet_match else ""
                sources.append({
                    "title": title,
                    "url": url,
                    "domain": domain or "web",
                    "snippet": snippet[:220]
                })

    # 3. Parse all raw URLs
    all_urls = re.findall(r'https?://[^\s\)\>\]\"\'\,]+', combined)
    for url in all_urls:
        url = url.strip().rstrip('.,;:)]>')
        if url not in seen_urls and len(url) > 10:
            seen_urls.add(url)
            domain = urlparse(url).netloc.replace("www.", "")
            sources.append({
                "title": f"Intelligence Source ({domain})",
                "url": url,
                "domain": domain or "web",
                "snippet": "Referenced in research findings and data aggregation."
            })

    return sources


