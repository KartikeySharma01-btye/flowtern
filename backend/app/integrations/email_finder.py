import httpx
import re
from bs4 import BeautifulSoup


def find_email_from_website(website_url: str) -> str | None:
    """Try to scrape email from the business website's contact page."""
    if not website_url:
        return None
    if not website_url.startswith("http"):
        website_url = "https://" + website_url

    urls_to_try = [
        website_url,
        website_url.rstrip("/") + "/contact",
        website_url.rstrip("/") + "/contact-us",
        website_url.rstrip("/") + "/about",
    ]

    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'

    for url in urls_to_try:
        try:
            with httpx.Client(timeout=10, follow_redirects=True) as client:
                resp = client.get(url, headers={"User-Agent": "Mozilla/5.0"})
                if resp.status_code == 200:
                    emails = re.findall(email_pattern, resp.text)
                    # Filter out common false positives
                    filtered = [e for e in emails if not any(x in e for x in [
                        "example.", "test.", "noreply", "no-reply", ".png", ".jpg", ".css"
                    ])]
                    if filtered:
                        return filtered[0]
        except Exception:
            continue
    return None
