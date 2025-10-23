from __future__ import annotations

import re
from typing import Optional

import requests
from bs4 import BeautifulSoup

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36"
)


def resolve_imagebam(url: str, timeout: int = 20) -> Optional[str]:
    sess = requests.Session()
    sess.headers.update({"User-Agent": UA, "Referer": "https://www.imagebam.com/"})

    # Try with cookie that bypasses interstitial
    sess.cookies.set("nsfw_inter", "1", domain="imagebam.com")

    r = sess.get(url, timeout=timeout)
    r.raise_for_status()

    # If redirected directly to image host
    if re.search(r"images\d+\.imagebam\.com/.*\.(png|jpe?g|gif|webp)", r.url, re.I):
        return r.url

    html = r.text
    soup = BeautifulSoup(html, "html.parser")

    # Look for main image
    main = soup.find("img", {"class": re.compile(r"(^|\s)main-image(\s|$)")})
    if main and main.get("src"):
        return main.get("src")

    # Sometimes there's a meta refresh or direct link
    link = soup.find("a", href=re.compile(r"images\d+\.imagebam\.com/"))
    if link and link.get("href"):
        return link.get("href")

    # Last resort: follow the "Continue to your image" link if present
    cont = soup.find("a", string=re.compile(r"Continue to your image", re.I))
    if cont and cont.get("href"):
        r2 = sess.get(cont.get("href"), timeout=timeout)
        r2.raise_for_status()
        soup2 = BeautifulSoup(r2.text, "html.parser")
        main2 = soup2.find("img", {"class": re.compile(r"(^|\s)main-image(\s|$)")})
        if main2 and main2.get("src"):
            return main2.get("src")

    return None
