import httpx

PAGESPEED_URL = "https://www.googleapis.com/pagespeedonline/v5/runPagespeed"
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"


def run_audit(url: str) -> dict:
    if not url.startswith("http"):
        url = "https://" + url

    results = {
        "speed_score": None,
        "mobile_friendly": None,
        "has_ssl": url.startswith("https://"),
        "has_contact_form": None,
        "has_booking_system": None,
        "has_whatsapp_button": None,
        "broken_links_count": 0,
        "raw": {},
    }

    # Step 1: Scrape website HTML to check features
    html = fetch_html(url)
    if html:
        results["has_contact_form"] = detect_contact_form(html)
        results["has_booking_system"] = detect_booking_system(html)
        results["has_whatsapp_button"] = detect_whatsapp(html)
    else:
        results["has_contact_form"] = False
        results["has_booking_system"] = False
        results["has_whatsapp_button"] = False

    # Step 2: PageSpeed Insights (free, no API key needed)
    try:
        with httpx.Client(timeout=45) as client:
            resp = client.get(PAGESPEED_URL, params={
                "url": url,
                "strategy": "mobile",
                "category": "performance",
            })
            if resp.status_code == 200:
                data = resp.json()
                cats = data.get("lighthouseResult", {}).get("categories", {})
                perf = cats.get("performance", {}).get("score")
                if perf is not None:
                    results["speed_score"] = int(perf * 100)
                audits = data.get("lighthouseResult", {}).get("audits", {})
                viewport = audits.get("viewport", {})
                if viewport.get("score") is not None:
                    results["mobile_friendly"] = viewport.get("score") == 1
    except Exception as e:
        results["pagespeed_error"] = str(e)

    results["raw"] = {k: v for k, v in results.items() if k != "raw"}
    return results


def fetch_html(url: str) -> str | None:
    for attempt_url in [url, url.replace("https://", "http://", 1) if url.startswith("https://") else None]:
        if not attempt_url:
            continue
        try:
            with httpx.Client(timeout=15, follow_redirects=True) as client:
                resp = client.get(attempt_url, headers={"User-Agent": USER_AGENT})
                if resp.status_code == 200:
                    return resp.text
        except Exception:
            continue
    return None


def detect_contact_form(html: str) -> bool:
    h = html.lower()
    if "<form" not in h:
        return False
    signals = [
        'type="email"', "type='email'",
        'name="email"', "name='email'",
        'placeholder="email"', "contact",
        "enquir", "get in touch", "send message",
        "contact-form", "contactform", "wpcf7",
        "gravityforms", "ninjaforms",
    ]
    return any(s in h for s in signals)


def detect_booking_system(html: str) -> bool:
    h = html.lower()
    signals = [
        "book now", "book an appointment", "book a table",
        "make a reservation", "schedule appointment",
        "calendly.com", "acuityscheduling", "booksy",
        "fresha", "vagaro", "mindbody", "opentable",
        "simplybook", "setmore", "online booking",
        "book online", "reserve a table", "reservations",
        "/book", "/booking", "/appointments",
        "book-now", "booking-form", "appointment-form",
    ]
    return any(s in h for s in signals)


def detect_whatsapp(html: str) -> bool:
    h = html.lower()
    signals = [
        "wa.me/", "api.whatsapp.com",
        "whatsapp.com/send", "whatsapp-button",
        "whatsapp-chat", "wp-whatsapp",
        "click-to-chat whatsapp", "whatsapp float",
    ]
    return any(s in h for s in signals)