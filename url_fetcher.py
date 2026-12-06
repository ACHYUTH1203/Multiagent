import re
from typing import Dict, Any, List
from urllib.parse import urljoin, urlparse
import httpx
from bs4 import BeautifulSoup


def fetch_url_assets(
    url: str,
    timeout_seconds: float = 8.0,
    max_script_files: int = 5,
    max_style_files: int = 4,
) -> Dict[str, Any]:
    """
    Fetches a target URL and extracts HTML, inline/linked CSS, inline/linked JavaScript,
    visible text, forms/inputs, and external links for downstream security agents.
    """
    normalized_url = (url or "").strip()
    if normalized_url and not normalized_url.startswith(("http://", "https://")):
        normalized_url = "https://" + normalized_url

    result: Dict[str, Any] = {
        "url": normalized_url,
        "fetch_success": False,
        "status_code": None,
        "error": None,
        "page_text": "",
        "html": "",
        "css": "",
        "javascript": "",
        "forms_and_inputs": [],
        "external_links": [],
    }

    if not normalized_url:
        return result

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; CyberSentinelSOC/1.0)"
    }

    try:
        with httpx.Client(timeout=timeout_seconds, follow_redirects=True, headers=headers) as client:
            resp = client.get(normalized_url)
            result["status_code"] = resp.status_code
            html_text = resp.text or ""
            result["html"] = html_text[:25000]
            result["fetch_success"] = True

            # Extract clean visible page text
            text_soup = BeautifulSoup(html_text, "html.parser")
            for tag in text_soup(["script", "style", "noscript"]):
                tag.decompose()
            visible_text = re.sub(r"\s+", " ", text_soup.get_text(separator=" ", strip=True))
            result["page_text"] = visible_text[:8000]

            raw_soup = BeautifulSoup(html_text, "html.parser")

            # Collect inline and linked CSS
            inline_css: List[str] = [
                s.get_text(" ", strip=True)
                for s in raw_soup.find_all("style")
                if s.get_text(strip=True)
            ]
            style_urls: List[str] = []
            for link in raw_soup.find_all("link", href=True):
                rel = " ".join(link.get("rel", [])).lower()
                if "stylesheet" in rel or link["href"].lower().endswith(".css"):
                    full_css_url = urljoin(normalized_url, link["href"])
                    if full_css_url not in style_urls:
                        style_urls.append(full_css_url)

            for css_url in style_urls[:max_style_files]:
                try:
                    c_resp = client.get(css_url)
                    if c_resp.status_code == 200 and c_resp.text:
                        inline_css.append(f"/* {css_url} */\n" + c_resp.text[:4000])
                except Exception:
                    continue

            result["css"] = "\n\n".join(inline_css)[:12000]

            # Collect inline and linked JavaScript
            inline_js: List[str] = [
                sc.get_text()
                for sc in raw_soup.find_all("script")
                if not sc.get("src") and sc.get_text().strip()
            ]
            script_urls: List[str] = []
            for sc in raw_soup.find_all("script", src=True):
                full_js_url = urljoin(normalized_url, sc["src"])
                if full_js_url not in script_urls:
                    script_urls.append(full_js_url)

            for js_url in script_urls[:max_script_files]:
                try:
                    j_resp = client.get(js_url)
                    if j_resp.status_code == 200 and j_resp.text:
                        inline_js.append(f"// {js_url}\n" + j_resp.text[:5000])
                except Exception:
                    continue

            result["javascript"] = "\n\n".join(inline_js)[:18000]

            # Collect forms and inputs
            forms_info: List[Dict[str, Any]] = []
            for form in raw_soup.find_all("form"):
                inputs = [
                    {
                        "name": inp.get("name", ""),
                        "type": inp.get("type", "text"),
                        "id": inp.get("id", ""),
                    }
                    for inp in form.find_all(["input", "textarea", "select"])
                ]
                forms_info.append({
                    "action": urljoin(normalized_url, form.get("action", "")),
                    "method": (form.get("method") or "GET").upper(),
                    "inputs": inputs,
                })
            result["forms_and_inputs"] = forms_info[:15]

            # Collect external links
            base_host = urlparse(normalized_url).netloc.lower()
            ext_links: List[str] = []
            for a in raw_soup.find_all("a", href=True):
                full_href = urljoin(normalized_url, a["href"])
                host = urlparse(full_href).netloc.lower()
                if host and host != base_host and full_href not in ext_links:
                    ext_links.append(full_href)
            result["external_links"] = ext_links[:25]

    except Exception as exc:
        result["error"] = str(exc)

    return result