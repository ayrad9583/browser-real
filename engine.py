import os, re, time, sqlite3, hashlib
from urllib.parse import urlparse, urljoin, urldefrag
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

USER_AGENT = "NexusSearchBot/1.0 (+respectful independent search index)"
TIMEOUT = 12
DELAY_SECONDS = 1.5
MAX_BYTES = 2_000_000

class SearchEngine:
    def __init__(self, data_dir="data"):
        os.makedirs(data_dir, exist_ok=True)
        self.db_path = os.path.join(data_dir, "nexus.sqlite3")
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT})
        self._init_db()

    def _connect(self):
        con = sqlite3.connect(self.db_path)
        con.row_factory = sqlite3.Row
        return con

    def _init_db(self):
        with self._connect() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS pages (
                url TEXT PRIMARY KEY, title TEXT, body TEXT, snippet TEXT,
                content_hash TEXT, fetched_at INTEGER
            )""")
            con.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS pages_fts
                USING fts5(url UNINDEXED, title, body, tokenize='unicode61')""")

    @staticmethod
    def _clean_url(url):
        url, _ = urldefrag(url.strip())
        p = urlparse(url)
        if p.scheme not in ("http", "https") or not p.netloc:
            return None
        if p.username or p.password:
            return None
        return url

    def _robots_allowed(self, base, target):
        parsed = urlparse(base)
        robots_url = f"{parsed.scheme}://{parsed.netloc}/robots.txt"
        try:
            rp = RobotFileParser()
            rp.set_url(robots_url)
            rp.read()
            return rp.can_fetch(USER_AGENT, target)
        except Exception:
            # Fail closed when robots.txt cannot be checked.
            return False

    def _fetch(self, url):
        try:
            response = self.session.get(url, timeout=TIMEOUT, stream=True, allow_redirects=True)
            ctype = response.headers.get("Content-Type", "").lower()
            if response.status_code != 200 or "text/html" not in ctype:
                response.close()
                return None
            chunks, size = [], 0
            for chunk in response.iter_content(16384):
                size += len(chunk)
                if size > MAX_BYTES:
                    response.close()
                    return None
                chunks.append(chunk)
            response.close()
            html = b"".join(chunks).decode(response.encoding or "utf-8", errors="replace")
            soup = BeautifulSoup(html, "html.parser")
            for node in soup(["script", "style", "noscript", "svg", "nav", "footer"]):
                node.decompose()
            title = soup.title.get_text(" ", strip=True) if soup.title else url
            body = re.sub(r"\s+", " ", soup.get_text(" ", strip=True)).strip()
            links = []
            for a in soup.find_all("a", href=True):
                link = self._clean_url(urljoin(response.url, a["href"]))
                if link:
                    links.append(link)
            if not body:
                return None
            return {"url": response.url, "title": title[:300], "body": body[:100000], "links": links}
        except requests.RequestException:
            return None

    def _save(self, page):
        digest = hashlib.sha256(page["body"].encode("utf-8")).hexdigest()
        snippet = page["body"][:320]
        with self._connect() as con:
            con.execute("""INSERT OR REPLACE INTO pages
                (url,title,body,snippet,content_hash,fetched_at)
                VALUES(?,?,?,?,?,?)""",
                (page["url"], page["title"], page["body"], snippet, digest, int(time.time())))
            con.execute("DELETE FROM pages_fts WHERE url=?", (page["url"],))
            con.execute("INSERT INTO pages_fts(url,title,body) VALUES(?,?,?)",
                        (page["url"], page["title"], page["body"]))

    def crawl_seeds(self, seeds, max_pages=10):
        max_pages = max(1, min(int(max_pages), 30))
        queue, seen, messages = [], set(), []
        allowed_hosts = set()
        for raw in seeds:
            url = self._clean_url(raw)
            if url:
                queue.append(url)
                allowed_hosts.add(urlparse(url).netloc.lower())
        added = 0
        while queue and len(seen) < max_pages:
            url = queue.pop(0)
            if url in seen:
                continue
            seen.add(url)
            host = urlparse(url).netloc.lower()
            if host not in allowed_hosts:
                continue
            if not self._robots_allowed(url, url):
                messages.append(f"Ignoré (robots.txt ou robots inaccessible) : {url}")
                continue
            page = self._fetch(url)
            if not page:
                messages.append(f"Non indexé (page inaccessible ou non HTML) : {url}")
                continue
            self._save(page)
            added += 1
            messages.append(f"Indexé : {page['title']} — {page['url']}")
            for link in page["links"]:
                if urlparse(link).netloc.lower() == host and link not in seen and len(queue) < 200:
                    queue.append(link)
            time.sleep(DELAY_SECONDS)
        return added, messages

    def search(self, query, limit=10):
        # Quote tokens to avoid arbitrary FTS syntax from user input.
        terms = re.findall(r"[\wÀ-ÿ-]+", query, flags=re.UNICODE)
        if not terms:
            return []
        fts_query = " AND ".join('"' + t.replace('"', '""') + '"' for t in terms[:12])
        with self._connect() as con:
            rows = con.execute("""
                SELECT p.url, p.title, p.snippet, bm25(pages_fts) AS rank
                FROM pages_fts JOIN pages p ON p.url = pages_fts.url
                WHERE pages_fts MATCH ?
                ORDER BY rank LIMIT ?
            """, (fts_query, max(1, min(int(limit), 20)))).fetchall()
        return [{"url": r["url"], "title": r["title"] or r["url"],
                 "snippet": r["snippet"] or "", "score": round(-r["rank"], 4)} for r in rows]

    def stats(self):
        with self._connect() as con:
            count = con.execute("SELECT COUNT(*) FROM pages").fetchone()[0]
        return f"{count} page(s) dans l'index indépendant NEXUS."
