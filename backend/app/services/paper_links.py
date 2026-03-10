from __future__ import annotations

from functools import lru_cache
from html.parser import HTMLParser
from urllib.parse import parse_qs
from urllib.parse import urljoin
from urllib.parse import urlparse

import httpx


class _LinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[tuple[str, str]] = []
        self.video_candidates: list[str] = []
        self.gif_candidates: list[str] = []
        self.image_candidates: list[str] = []
        self._current_href = ""
        self._current_text = ""

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = dict(attrs)
        if tag == "a":
            href = attr_map.get("href")
            self._current_href = href or ""
            self._current_text = ""
        elif tag in {"video", "source"}:
            src = attr_map.get("src")
            if src:
                self.video_candidates.append(src)
        elif tag == "meta":
            prop = (attr_map.get("property") or attr_map.get("name") or "").lower()
            if prop in {"og:video", "og:video:url", "twitter:player:stream"}:
                content = attr_map.get("content")
                if content:
                    self.video_candidates.append(content)
            elif prop in {"og:image", "og:image:url", "twitter:image"}:
                content = attr_map.get("content")
                if content:
                    if _is_gif_url(content):
                        self.gif_candidates.append(content)
                    elif _is_image_url(content):
                        self.image_candidates.append(content)
        elif tag == "iframe":
            src = attr_map.get("src")
            if src:
                lowered = src.lower()
                if "youtube.com" in lowered or "youtu.be" in lowered or "vimeo.com" in lowered:
                    self.video_candidates.append(src)
        elif tag == "img":
            src = attr_map.get("src")
            if src:
                if _is_gif_url(src):
                    self.gif_candidates.append(src)
                elif _is_image_url(src):
                    self.image_candidates.append(src)

    def handle_data(self, data: str) -> None:
        if self._current_href:
            self._current_text += data.strip()

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._current_href:
            self.links.append((self._current_href, self._current_text.strip().lower()))
            self._current_href = ""
            self._current_text = ""


def _strip_query(url: str) -> str:
    return url.split("?", 1)[0].split("#", 1)[0].lower()


def _is_video_url(url: str) -> bool:
    lowered = _strip_query(url)
    return lowered.endswith(".mp4") or lowered.endswith(".webm") or lowered.endswith(".mov")


def _is_gif_url(url: str) -> bool:
    return _strip_query(url).endswith(".gif")


def _is_image_url(url: str) -> bool:
    lowered = _strip_query(url)
    return lowered.endswith(".png") or lowered.endswith(".jpg") or lowered.endswith(".jpeg") or lowered.endswith(".webp")


def _normalize_video_url(url: str) -> str:
    lowered = url.lower()
    if "youtube.com/watch" in lowered:
        parsed = urlparse(url)
        vid = parse_qs(parsed.query).get("v", [""])[0]
        if vid:
            return f"https://www.youtube.com/embed/{vid}"
    if "youtu.be/" in lowered:
        vid = urlparse(url).path.strip("/")
        if vid:
            return f"https://www.youtube.com/embed/{vid}"
    return url


def _discover_media_from_project(project_url: str) -> str | None:
    try:
        r = httpx.get(project_url, timeout=4, follow_redirects=True)
        if r.status_code != 200:
            return None
    except Exception:
        return None

    parser = _LinkParser()
    parser.feed(r.text)

    # 1) Prefer the first project video.
    for src in parser.video_candidates:
        absolute = urljoin(str(r.url), src)
        return _normalize_video_url(absolute)

    # 2) Fallback to GIFs from page metadata or img tags.
    for src in parser.gif_candidates:
        return urljoin(str(r.url), src)

    # 3) Then any image.
    for src in parser.image_candidates:
        return urljoin(str(r.url), src)

    # 4) Finally, media links in anchors.
    for href, _ in parser.links:
        absolute = urljoin(str(r.url), href)
        if _is_video_url(absolute):
            return absolute
        if _is_gif_url(absolute):
            return absolute
        if _is_image_url(absolute):
            return absolute
    return None


@lru_cache(maxsize=512)
def discover_paper_links(arxiv_id: str) -> dict[str, str | None]:
    abs_url = f"https://arxiv.org/abs/{arxiv_id}"
    try:
        r = httpx.get(abs_url, timeout=4, follow_redirects=True)
        if r.status_code != 200:
            return {"repo_url": None, "project_url": None, "demo_media_url": None}
    except Exception:
        return {"repo_url": None, "project_url": None, "demo_media_url": None}

    parser = _LinkParser()
    parser.feed(r.text)

    repo_url: str | None = None
    project_url: str | None = None

    for href, text in parser.links:
        absolute = urljoin(str(r.url), href)
        lower = absolute.lower()
        if "github.com/" in lower and repo_url is None:
            repo_url = absolute
        if project_url is None:
            if "project" in text and "arxiv.org" not in lower and "github.com" not in lower:
                project_url = absolute
            elif ".github.io/" in lower:
                project_url = absolute

    demo_media_url = _discover_media_from_project(project_url) if project_url else None
    return {"repo_url": repo_url, "project_url": project_url, "demo_media_url": demo_media_url}

