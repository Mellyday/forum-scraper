from __future__ import annotations

import base64
import io
import re
from dataclasses import dataclass
from typing import List, Optional, Tuple

import requests
from bs4 import BeautifulSoup, NavigableString, Tag

from ..schemas import (
    AssetBundle,
    ImageResult,
    PageResult,
    PostResult,
    ScrapeRequest,
    ScrapeResponse,
)
from .image_fetchers.imagebam import resolve_imagebam

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36"
)


def _session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": USER_AGENT})
    return s


@dataclass
class ParsedPost:
    author: str
    posted_at: Optional[str]
    permalink: Optional[str]
    markdown: str
    images: List[ImageResult]


def sanitize_title(title: str, max_len: int) -> str:
    title = re.sub(r"\s+", " ", title).strip()
    # Remove dangerous file chars
    title = re.sub(r"[\\/:*?\"<>|]", "_", title)
    if len(title) > max_len:
        title = title[: max_len - 1] + "…"
    return title


def absolute_url(base: str, url: str) -> str:
    if url.startswith("http://") or url.startswith("https://"):
        return url
    # basic absolute join
    from urllib.parse import urljoin

    return urljoin(base, url)


IMG_BAM_RX = re.compile(r"https?://(www\.)?imagebam\.com/(view|image)/[A-Za-z0-9]+", re.I)


def parse_post_body(base_url: str, container: Tag) -> Tuple[str, List[ImageResult]]:
    markdown_parts: List[str] = []
    images: List[ImageResult] = []

    def handle_image(tag: Tag, spoiler: bool = False):
        nonlocal images, markdown_parts
        src = tag.get("src") or tag.get("data-url")
        if not src:
            return
        src = absolute_url(base_url, src)
        # If image is inside a link, prefer the href (e.g., imagebam thumb linking to view page)
        parent_link = tag.find_parent("a")
        source_url = parent_link.get("href") if parent_link and parent_link.get("href") else src
        source_url = absolute_url(base_url, source_url)

        final_url: Optional[str] = None
        status = "ok"
        error: Optional[str] = None

        try:
            if IMG_BAM_RX.match(source_url):
                final_url = resolve_imagebam(source_url)
            else:
                # Direct image URL if it looks like an image
                if re.search(r"\.(png|jpe?g|gif|webp)(?:\?|$)", source_url, re.I):
                    final_url = source_url
        except Exception as e:
            status = "error"
            error = str(e)

        img_id = f"img-{len(images)+1}"
        images.append(
            ImageResult(
                id=img_id,
                source_url=source_url,
                final_url=final_url,
                filename=None,
                status=status,
                error=error,
            )
        )

        alt_text = tag.get("alt") or "Image"
        if final_url:
            md = f"![{alt_text}]({final_url})"
        else:
            # Represent failures as a link with note
            note = error or "failed to resolve image"
            md = f"[image failed: {note}]({source_url})"
        if spoiler:
            markdown_parts.append("<details>\n<summary>Spoiler</summary>\n\n" + md + "\n\n</details>")
        else:
            markdown_parts.append(md)

    def walk(node: Tag, in_spoiler: bool = False):
        for child in node.children:
            if isinstance(child, NavigableString):
                text = str(child)
                if text.strip():
                    markdown_parts.append(text)
                continue
            if not isinstance(child, Tag):
                continue

            # Spoiler blocks (XenForo bbCodeSpoiler)
            if child.name == "div" and "bbCodeSpoiler" in child.get("class", []):
                # content
                content = child.select_one(".bbCodeSpoiler-content") or child
                walk(content, in_spoiler=True)
                continue

            # images
            if child.name == "img":
                handle_image(child, spoiler=in_spoiler)
                continue

            # line breaks
            if child.name == "br":
                markdown_parts.append("\n")
                continue

            # Recurse
            walk(child, in_spoiler)

    # XenForo: main content in .message-userContent .bbWrapper
    body = container.select_one(".message-userContent .bbWrapper") or container
    walk(body, False)

    # Normalize whitespace: collapse multiple blank lines
    md = "\n".join([line.rstrip() for line in "".join(markdown_parts).splitlines()])
    md = re.sub(r"(?:\n\s*){3,}", "\n\n", md).strip()
    return md, images


def parse_posts(base_url: str, html: str) -> Tuple[str, List[ParsedPost]]:
    soup = BeautifulSoup(html, "html.parser")
    # Title
    title_tag = soup.find("title")
    title = title_tag.get_text(strip=True) if title_tag else "Thread"

    posts: List[ParsedPost] = []
    for art in soup.select("article.message.message--post"):
        author = art.get("data-author") or art.select_one("h4.message-name a")
        if not isinstance(author, str):
            author = author.get_text(strip=True) if author else "Unknown"
        posted_at = None
        time_el = art.select_one("header .u-dt")
        if time_el and isinstance(time_el, Tag):
            posted_at = time_el.get("datetime") or time_el.get_text(strip=True)
        permalink = None
        link_el = art.select_one("header .message-attribution-main a[href]")
        if link_el and isinstance(link_el, Tag):
            permalink = absolute_url(base_url, link_el.get("href"))

        content_md, images = parse_post_body(base_url, art)
        posts.append(
            ParsedPost(
                author=author,
                posted_at=posted_at,
                permalink=permalink,
                markdown=content_md,
                images=images,
            )
        )

    return title, posts


def download_images(imgs: List[ImageResult]) -> Tuple[List[ImageResult], Optional[AssetBundle]]:
    sess = _session()
    zip_buffer = io.BytesIO()
    import zipfile

    wrote_any = False
    with zipfile.ZipFile(zip_buffer, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for i, ir in enumerate(imgs, start=1):
            if not ir.final_url:
                continue
            try:
                r = sess.get(ir.final_url, timeout=20)
                r.raise_for_status()
                # filename: use last path segment
                from urllib.parse import urlparse

                path = urlparse(ir.final_url).path
                name = path.split("/")[-1] or f"image_{i}.bin"
                ir.filename = name
                zf.writestr(name, r.content)
                wrote_any = True
            except Exception as e:
                ir.status = "error"
                ir.error = str(e)

    if not wrote_any:
        return imgs, None

    zip_bytes = zip_buffer.getvalue()
    bundle = AssetBundle(
        filename="images.zip",
        content_type="application/zip",
        base64_data=base64.b64encode(zip_bytes).decode("ascii"),
    )
    return imgs, bundle


def build_page_markdown(title: str, page_no: int, posts: List[ParsedPost]) -> str:
    parts: List[str] = [f"# {title} - Page {page_no}"]
    for p in posts:
        parts.append("---")
        parts.append(f"author: {p.author}")
        if p.posted_at:
            parts.append(f"date: {p.posted_at}")
        if p.permalink:
            parts.append(f"permalink: {p.permalink}")
        parts.append("")
        parts.append(p.markdown)
        parts.append("")
    return "\n".join(parts).strip() + "\n"


def scrape_thread(req: ScrapeRequest) -> ScrapeResponse:
    sess = _session()

    # Determine OP if needed from the first requested page's first post
    detected_op: Optional[str] = None
    pages_sorted = sorted(req.pages)

    all_page_results: List[PageResult] = []
    combined_parts: List[str] = []
    warnings: List[str] = []
    all_images: List[ImageResult] = []

    sanitized_title: Optional[str] = None

    for page_no in pages_sorted:
        # XenForo often uses page-<n> appended
        from urllib.parse import urljoin

        page_url = req.thread_url
        if page_no > 1:
            # heuristic: append /page-<n>
            if not str(req.thread_url).rstrip("/").endswith(f"page-{page_no}"):
                sep = "/" if not str(req.thread_url).endswith("/") else ""
                page_url = f"{req.thread_url}{sep}page-{page_no}"

        r = sess.get(page_url, timeout=30)
        r.raise_for_status()
        html = r.text

        title, parsed_posts = parse_posts(str(req.thread_url), html)
        if sanitized_title is None:
            sanitized_title = sanitize_title(title, req.max_title_length)

        if req.only_op_posts:
            if req.op_username:
                op = req.op_username
            else:
                # First post on first requested page determines OP
                if detected_op is None:
                    if parsed_posts:
                        detected_op = parsed_posts[0].author
                    else:
                        warnings.append("Could not detect OP from first page; no posts found.")
                op = detected_op or ""
            parsed_posts = [p for p in parsed_posts if p.author == op]

        # Accumulate images
        for p in parsed_posts:
            all_images.extend(p.images)

        page_md = build_page_markdown(sanitized_title or title, page_no, parsed_posts)
        all_page_results.append(PageResult(page_number=page_no, markdown=page_md, posts=[
            PostResult(author=p.author, posted_at=p.posted_at, permalink=p.permalink, markdown=p.markdown, images=p.images)
            for p in parsed_posts
        ]))
        combined_parts.append(page_md)

    asset_bundle: Optional[AssetBundle] = None
    if req.download_images and all_images:
        all_images, asset_bundle = download_images(all_images)

    return ScrapeResponse(
        title=sanitized_title or "Thread",
        combined_markdown="\n\n".join(combined_parts).strip() + "\n",
        pages=all_page_results,
        asset_bundle=asset_bundle,
        detected_op=detected_op,
        warnings=warnings,
    )
