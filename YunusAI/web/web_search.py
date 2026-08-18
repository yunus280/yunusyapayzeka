import ipaddress
import re
from html import unescape
from urllib.parse import parse_qs, quote, urlsplit

import requests


class SafeWebSearcher:
    """Güvenli ve kapsamlı web arama katmanı."""

    def __init__(self, timeout=20, max_results=5):
        self.timeout = timeout
        self.max_results = max_results

    def _sanitize_query(self, query):
        cleaned = " ".join(str(query).strip().split())
        if len(cleaned) < 2:
            raise ValueError("Arama için en az 2 karakter gerekli.")
        if len(cleaned) > 150:
            cleaned = cleaned[:150].strip()
        return cleaned

    def _is_allowed_host(self, host):
        if not host:
            return False
        lowered = host.lower()
        if lowered in {"localhost", "127.0.0.1", "::1"}:
            return False
        try:
            ip = ipaddress.ip_address(lowered)
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast:
                return False
        except ValueError:
            pass
        return True

    def _normalize_url(self, href):
        href = unescape(href or "").strip()
        if not href or href.startswith(("javascript:", "data:", "file:")):
            return None

        if href.startswith("//"):
            href = "https:" + href

        if href.startswith("/l/?"):
            params = parse_qs(urlsplit(href).query)
            for key in ("uddg", "q"):
                if key in params and params[key]:
                    candidate = params[key][0]
                    candidate = unescape(candidate)
                    if candidate.startswith("http"):
                        href = candidate
                        break

        if href.startswith("http://") or href.startswith("https://"):
            parsed = urlsplit(href)
            if parsed.hostname and parsed.hostname.lower().endswith("duckduckgo.com"):
                params = parse_qs(parsed.query)
                for key in ("uddg", "q"):
                    if key in params and params[key]:
                        candidate = params[key][0]
                        if candidate.startswith("http"):
                            return self._normalize_url(candidate)
            if not parsed.hostname:
                return None
            if not self._is_allowed_host(parsed.hostname):
                return None
            return href
        return None

    def _extract_title(self, text):
        cleaned = re.sub(r"<.*?>", " ", text or "")
        cleaned = re.sub(r"\s+", " ", cleaned).strip()
        cleaned = cleaned[:120]
        return cleaned if cleaned and cleaned.lower() not in {"here", "search", "result"} else ""

    def _parse_results(self, html_text):
        results = []
        seen = set()
        pattern = re.compile(r'<a[^>]*href="(.*?)"[^>]*>(.*?)</a>', re.IGNORECASE | re.DOTALL)

        for match in pattern.finditer(html_text or ""):
            href_raw = match.group(1)
            title_html = match.group(2)
            href = self._normalize_url(href_raw)
            title = self._extract_title(title_html)

            if not href or not title or href in seen:
                continue

            host = urlsplit(href).hostname.lower() if urlsplit(href).hostname else ""
            if host.endswith("duckduckgo.com"):
                continue

            seen.add(href)
            results.append({"title": title, "url": href})
            if len(results) >= self.max_results:
                break

        return results

    def _search_duckduckgo(self, query, limit=5):
        q = self._sanitize_query(query)
        url = "https://html.duckduckgo.com/html/?q=" + quote(q)
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36",
            "Accept-Language": "tr-TR,tr;q=0.9,en;q=0.8",
        }

        response = requests.get(url, headers=headers, timeout=self.timeout)
        response.raise_for_status()
        results = self._parse_results(response.text)
        return results[:limit]

    def search(self, query, max_results=None):
        q = self._sanitize_query(query)
        limit = max_results or self.max_results
        results = self._search_duckduckgo(q, limit=limit)
        if not results:
            encoded = quote(q)
            return f"Web arama: {q}\n1. DuckDuckGo arama\n   https://duckduckgo.com/?q={encoded}"

        lines = [f"Web arama: {q}"]
        for index, item in enumerate(results[:limit], start=1):
            lines.append(f"{index}. {item['title']}\n   {item['url']}")
        return "\n".join(lines)

    def youtube_search(self, query, max_results=None):
        q = self._sanitize_query(query)
        limit = max_results or max(2, min(self.max_results, 3))
        results = self._search_duckduckgo(f"{q} site:youtube.com", limit=limit)

        if not results:
            encoded = quote(q)
            direct_url = f"https://www.youtube.com/results?search_query={encoded}"
            return f"YouTube arama: {q}\n1. YouTube arama\n   {direct_url}"

        lines = [f"YouTube arama: {q}"]
        for index, item in enumerate(results[:limit], start=1):
            lines.append(f"{index}. {item['title']}\n   {item['url']}")
        return "\n".join(lines)

    def forum_search(self, query, max_results=None):
        q = self._sanitize_query(query)
        limit = max_results or max(2, min(self.max_results, 3))

        encoded = quote(q)
        candidates = [
            ("Reddit", f"https://www.reddit.com/search/?q={encoded}"),
            ("Stack Overflow", f"https://stackoverflow.com/search?q={encoded}"),
            ("GitHub", f"https://github.com/search?q={encoded}&type=issues"),
            ("Quora", f"https://www.quora.com/search?q={encoded}"),
            ("DuckDuckGo forum araması", f"https://duckduckgo.com/?q={encoded}+forum"),
        ]

        lines = [f"Forum / topluluk arama: {q}"]
        for index, (title, url) in enumerate(candidates[:limit], start=1):
            lines.append(f"{index}. {title}\n   {url}")
        return "\n".join(lines)

    def search_all(self, query, max_results=None):
        q = self._sanitize_query(query)
        limit = max_results or self.max_results
        general = self._search_duckduckgo(q, limit=max(3, min(limit, 3)))
        youtube = self._search_duckduckgo(f"{q} site:youtube.com", limit=max(2, min(limit, 2)))
        forum = []

        sections = [f"Genel arama: {q}"]
        if general:
            for index, item in enumerate(general[:max(2, limit)], start=1):
                sections.append(f"{index}. {item['title']}\n   {item['url']}")
        else:
            encoded = quote(q)
            sections.append(f"1. DuckDuckGo arama\n   https://duckduckgo.com/?q={encoded}")

        if youtube:
            sections.append("\nYouTube:")
            for index, item in enumerate(youtube[:max(2, min(limit, 2))], start=1):
                sections.append(f"{index}. {item['title']}\n   {item['url']}")
        else:
            encoded = quote(q)
            sections.append("\nYouTube:")
            sections.append(f"1. YouTube arama\n   https://www.youtube.com/results?search_query={encoded}")

        if forum:
            sections.append("\nForum / topluluklar:")
            for index, item in enumerate(forum[:max(2, min(limit, 2))], start=1):
                sections.append(f"{index}. {item['title']}\n   {item['url']}")

        return "\n".join(sections)
