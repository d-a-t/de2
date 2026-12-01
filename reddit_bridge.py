"""Dev-only HTTP receiver and Tampermonkey userscript for pulling example Reddit posts from a live browser session.
Runs a ThreadingHTTPServer on 127.0.0.1:8766 when DEV_MODE is enabled and stores deduplicated posts
into ./cache/live_browser_posts.json and ./cache/reddit_posts.json."""
import http.server
import json
import re
import threading
import time
from pathlib import Path
import streamlit as st

BRIDGE_HOST = "127.0.0.1"
BRIDGE_PORT = 8766
CACHE_FILE = Path(__file__).parent / "cache" / "live_browser_posts.json"
EXAMPLE_FILE = Path(__file__).parent / "sample_reddit_posts.json"
_LOCK = threading.Lock()


def _clean_sub(val):
    s = re.sub(r"^/?r/", "", str(val or "all").strip(), flags=re.IGNORECASE).lstrip("/")
    return s or "all"


def _clean_author(val):
    s = re.sub(r"^/?u/", "", str(val or "unknown").strip(), flags=re.IGNORECASE).lstrip("/")
    return s or "unknown"


def _dedup_key(post):
    """Canonical deduplication key for a post based on subreddit and normalized title."""
    sub = _clean_sub(post.get("subreddit")).lower()
    title = re.sub(r"\s+", " ", str(post.get("title") or "").strip()).lower()
    return (sub, title)


def _normalize_post(raw, default_comments_fn=None):
    """Normalize a browser-extracted Reddit post dict into Formicapunk OS schema."""
    title = re.sub(r"\s+", " ", str(raw.get("title") or "").strip())
    if not title:
        return None
    sub = _clean_sub(raw.get("subreddit"))
    author = _clean_author(raw.get("author"))
    try:
        score = int(raw.get("score")) if raw.get("score") is not None else 0
    except (TypeError, ValueError):
        score = 0
    try:
        num_comments = int(raw.get("num_comments")) if raw.get("num_comments") is not None else 0
    except (TypeError, ValueError):
        num_comments = 0

    selftext = str(raw.get("selftext") or "").strip()
    if not selftext:
        selftext = f"Pulled from live browser session (r/{sub})."

    img = raw.get("image")
    if isinstance(img, str):
        img = img.strip()
        if not img.startswith(("http://", "https://")):
            img = None
    else:
        img = None

    comments = raw.get("comments")
    if not isinstance(comments, list) or not comments:
        comments = default_comments_fn(title, sub) if default_comments_fn else []

    return {
        "subreddit": sub,
        "title": title,
        "author": author,
        "score": score,
        "num_comments": max(num_comments, len(comments)),
        "selftext": selftext,
        "image": img,
        "src": "BROWSER",
        "comments": comments,
    }


def save_browser_posts(posts, source_url="", default_comments_fn=None, merge=True):
    """Normalize, deduplicate, and persist all browser-pulled posts without item caps."""
    existing_posts, _ = load_browser_posts() if merge else ([], {})
    cleaned = []
    seen = set()

    for item in list(posts or []) + list(existing_posts or []):
        if not isinstance(item, dict):
            continue
        norm = _normalize_post(item, default_comments_fn=default_comments_fn)
        if not norm:
            continue
        key = _dedup_key(norm)
        if key in seen:
            continue
        seen.add(key)
        cleaned.append(norm)

    payload = {
        "updated_at": time.time(),
        "source_url": str(source_url or ""),
        "count": len(cleaned),
        "posts": cleaned,
    }
    with _LOCK:
        CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        tmp = CACHE_FILE.with_suffix(".tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(CACHE_FILE)
    try:
        from data import save_reddit_cache
        save_reddit_cache(cleaned, source="BROWSER", merge=True)
    except Exception:
        pass
    return payload


def load_browser_posts():
    """Return (posts_list, meta_dict) from cache/live_browser_posts.json, or ([], {})."""
    with _LOCK:
        if not CACHE_FILE.exists():
            return [], {}
        try:
            data = json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        except Exception:
            return [], {}
    posts = data.get("posts") if isinstance(data, dict) else None
    if not isinstance(posts, list):
        return [], {}
    meta = {
        "updated_at": data.get("updated_at", 0),
        "source_url": data.get("source_url", ""),
        "count": len(posts),
    }
    return posts, meta


def clear_browser_posts():
    """Remove cached browser-synced posts."""
    with _LOCK:
        try:
            CACHE_FILE.unlink()
        except OSError:
            pass


def export_example_posts(posts):
    """Write a deduplicated list of posts to sample_reddit_posts.json for bundled examples."""
    deduped = []
    seen = set()
    for p in posts or []:
        if not isinstance(p, dict) or not p.get("title"):
            continue
        k = _dedup_key(p)
        if k in seen:
            continue
        seen.add(k)
        item = dict(p)
        item.pop("src", None)
        deduped.append(item)
    EXAMPLE_FILE.write_text(json.dumps(deduped, ensure_ascii=False, indent=1), encoding="utf-8")
    return len(deduped)


class _BridgeHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Access-Control-Allow-Private-Network", "true")

    def _send_json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self._send_cors_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self):
        _, meta = load_browser_posts()
        self._send_json(200, {"ok": True, **meta})

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length <= 0 or length > 50_000_000:
            self._send_json(400, {"ok": False, "error": "Invalid payload size"})
            return
        try:
            raw = self.rfile.read(length).decode("utf-8")
            body = json.loads(raw)
        except Exception as exc:
            self._send_json(400, {"ok": False, "error": f"Invalid JSON: {exc}"})
            return

        if isinstance(body, list):
            raw_posts, source_url = body, ""
        elif isinstance(body, dict):
            raw_posts = body.get("posts") or []
            source_url = body.get("source_url") or ""
        else:
            self._send_json(400, {"ok": False, "error": "Expected JSON object or array"})
            return

        from data import generate_default_comments
        saved = save_browser_posts(raw_posts, source_url=source_url, default_comments_fn=generate_default_comments, merge=True)
        self._send_json(200, {"ok": True, "count": saved["count"], "updated_at": saved["updated_at"]})


@st.cache_resource
def start_reddit_bridge():
    """Start the dev-only local HTTP bridge on 127.0.0.1:8766."""
    srv = None
    for port in (BRIDGE_PORT, 0):
        try:
            srv = http.server.ThreadingHTTPServer((BRIDGE_HOST, port), _BridgeHandler)
            break
        except OSError:
            continue
    if srv is None:
        return BRIDGE_PORT
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


def build_userscript(port=BRIDGE_PORT):
    """Return the dev-only Tampermonkey userscript that paginates up to 10 pages (~1,000 posts) without duplicates."""
    return f"""// ==UserScript==
// TAMPERMONKEY SCRIPT
// 1. Paste the Tampermonkey script below and open old.reddit.com or www.reddit.com.
// 2. Click DEV: PULL ALL POSTS (pulls <1,000 unique posts)
// 3. Click PULL INTO FEED or EXPORT AS EXAMPLE JSON (sample_reddit_posts.json)
// @name         Formicapunk OS - Dev Reddit Example Puller
// @namespace    formicapunk-os
// @version      1.2
// @description  Dev-only helper: pull as many unique Reddit posts as possible into Formicapunk OS cache
// @match        https://www.reddit.com/*
// @match        https://old.reddit.com/*
// @match        https://sh.reddit.com/*
// @match        https://reddit.com/*
// @run-at       document-idle
// @grant        GM_xmlhttpRequest
// @connect      127.0.0.1
// @connect      localhost
// ==/UserScript==

(() => {{
    "use strict";
    const ENDPOINT = "http://127.0.0.1:{int(port)}/reddit";
    const MAX_JSON_PAGES = 10; // Up to ~1,000 posts per pull
    const IMG_EXT = /\\.(jpe?g|png|gif|webp)(\\?|$)/i;

    function parseCompactNum(txt) {{
        const s = String(txt || "").trim().toLowerCase().replace(/,/g, "");
        if (!s) return 0;
        const m = s.match(/([\\d.]+)\\s*([km]?)/);
        if (!m) return 0;
        let n = parseFloat(m[1]) || 0;
        if (m[2] === "k") n *= 1000;
        else if (m[2] === "m") n *= 1000000;
        return Math.round(n);
    }}

    function cleanImage(url) {{
        if (!url || typeof url !== "string") return null;
        const u = url.replace(/&amp;/g, "&").trim();
        if (!u.startsWith("http")) return null;
        if (u.includes("redditmedia.com") || u.includes("redd.it") || u.includes("imgur.com") || IMG_EXT.test(u)) {{
            return u;
        }}
        return null;
    }}

    function dedupPosts(list) {{
        const out = [];
        const seen = new Set();
        for (const p of list) {{
            if (!p || !p.title) continue;
            const sub = String(p.subreddit || "all").trim().toLowerCase();
            const title = String(p.title).replace(/\\s+/g, " ").trim().toLowerCase();
            const key = sub + "::" + title;
            if (seen.has(key)) continue;
            seen.add(key);
            out.push(p);
        }}
        return out;
    }}

    async function extractAllJsonPages(onProgress) {{
        const collected = [];
        const path = location.pathname.replace(/\\/$/, "") || "/r/all";
        if (path.includes("/comments/")) return collected;
        let after = "";
        for (let page = 0; page < MAX_JSON_PAGES; page++) {{
            try {{
                const qs = `limit=100&raw_json=1${{after ? "&after=" + encodeURIComponent(after) : ""}}`;
                const res = await fetch(location.origin + path + ".json?" + qs, {{ credentials: "include" }});
                if (!res.ok) break;
                const json = await res.json();
                const children = json?.data?.children || [];
                if (!children.length) break;
                for (const c of children) {{
                    const d = c?.data;
                    if (!d || !d.title) continue;
                    collected.push({{
                        subreddit: d.subreddit || "all",
                        title: d.title,
                        author: d.author || "unknown",
                        score: Number(d.score || 0),
                        num_comments: Number(d.num_comments || 0),
                        selftext: (d.selftext || "").slice(0, 800) || (d.domain ? `[${{d.domain}}]` : ""),
                        image: cleanImage(d.preview?.images?.[0]?.source?.url) || cleanImage(d.url_overridden_by_dest) || cleanImage(d.thumbnail),
                    }});
                }}
                if (onProgress) onProgress(collected.length, page + 1);
                after = json?.data?.after || "";
                if (!after) break;
                await new Promise(r => setTimeout(r, 250));
            }} catch (e) {{
                break;
            }}
        }}
        return collected;
    }}

    function extractFromDom() {{
        const posts = [];
        document.querySelectorAll(".thing.link").forEach(el => {{
            const titleEl = el.querySelector("a.title");
            if (!titleEl) return;
            const sub = (el.dataset.subreddit || el.querySelector("a.subreddit")?.textContent || "all").replace(/^r\\//i, "").trim();
            const author = (el.dataset.author || el.querySelector("a.author")?.textContent || "unknown").trim();
            const scoreTxt = el.dataset.score || el.querySelector(".score.unvoted")?.getAttribute("title") || el.querySelector(".score.unvoted")?.textContent || "0";
            const cmtTxt = el.querySelector("a.comments")?.textContent || "0";
            const domain = el.querySelector(".domain a")?.textContent?.trim() || "";
            const body = el.querySelector(".expando .md")?.textContent?.trim() || (domain ? `[${{domain}}]` : "");
            const img = cleanImage(el.dataset.url) || cleanImage(el.querySelector("a.thumbnail img")?.src);
            posts.push({{
                subreddit: sub,
                title: titleEl.textContent.trim(),
                author,
                score: parseCompactNum(scoreTxt),
                num_comments: parseCompactNum(cmtTxt),
                selftext: body.slice(0, 800),
                image: img,
            }});
        }});
        document.querySelectorAll("shreddit-post").forEach(el => {{
            const title = el.getAttribute("post-title") || el.querySelector('[slot="title"]')?.textContent?.trim();
            if (!title) return;
            const sub = (el.getAttribute("subreddit-prefixed-name") || "all").replace(/^r\\//i, "").trim();
            const author = (el.getAttribute("author") || "unknown").replace(/^u\\//i, "").trim();
            const score = parseInt(el.getAttribute("score") || "0", 10) || 0;
            const num_comments = parseInt(el.getAttribute("comment-count") || "0", 10) || 0;
            const body = el.querySelector('[slot="text-body"]')?.textContent?.trim() || "";
            const img = cleanImage(el.getAttribute("content-href")) || cleanImage(el.querySelector("img.preview-img, [slot='post-media-container'] img")?.src);
            posts.push({{ subreddit: sub, title, author, score, num_comments, selftext: body.slice(0, 800), image: img }});
        }});
        return posts;
    }}

    function sendToOs(payload, onDone) {{
        const data = JSON.stringify(payload);
        if (typeof GM_xmlhttpRequest === "function") {{
            GM_xmlhttpRequest({{
                method: "POST",
                url: ENDPOINT,
                headers: {{ "Content-Type": "application/json" }},
                data,
                onload: res => {{
                    let cnt = 0;
                    try {{ cnt = JSON.parse(res.responseText || "{{}}").count || 0; }} catch (e) {{}}
                    onDone(res.status >= 200 && res.status < 300, cnt);
                }},
                onerror: () => onDone(false, 0),
            }});
        }} else {{
            fetch(ENDPOINT, {{ method: "POST", headers: {{ "Content-Type": "application/json" }}, body: data }})
                .then(r => r.json().then(j => onDone(r.ok, j?.count || 0)))
                .catch(() => onDone(false, 0));
        }}
    }}

    function ensurePill() {{
        if (!document.body) return null;
        let pill = document.getElementById("formica-sync-pill");
        if (pill) return pill;
        pill = document.createElement("button");
        pill.id = "formica-sync-pill";
        pill.type = "button";
        pill.textContent = "✦ DEV: PULL ALL POSTS";
        pill.style.cssText = "position:fixed;right:18px;bottom:18px;z-index:999999;background:#0b0e14;color:#ffe600;border:2px solid #00f5ff;box-shadow:3px 3px 0 #ff007f;padding:8px 12px;font:700 11px monospace;cursor:pointer;letter-spacing:.08em;";
        pill.onclick = () => pullNow(true);
        document.body.appendChild(pill);
        return pill;
    }}

    let pulling = false;
    async function pullNow(manual) {{
        if (pulling) return;
        pulling = true;
        const pill = ensurePill();
        if (pill) pill.textContent = "✦ PULLING PAGES...";
        try {{
            const jsonPosts = await extractAllJsonPages((n, pg) => {{
                if (pill) pill.textContent = `✦ PULLED ${{n}} (PG ${{pg}})...`;
            }});
            const domPosts = extractFromDom();
            const uniquePosts = dedupPosts([...jsonPosts, ...domPosts]);
            if (!uniquePosts.length) {{
                if (pill) pill.textContent = "✦ NO POSTS FOUND ON PAGE";
                return;
            }}
            sendToOs({{ source_url: location.href, posts: uniquePosts }}, (ok, totalSaved) => {{
                if (!pill) return;
                pill.textContent = ok
                    ? `✦ SAVED ${{uniquePosts.length}} (${{totalSaved}} TOTAL CACHED)`
                    : "✦ BRIDGE BLOCKED — ENABLE DEV MODE IN SETTINGS";
                if (ok) setTimeout(() => {{ pill.textContent = "✦ DEV: PULL ALL POSTS"; }}, 4500);
            }});
        }} finally {{
            pulling = false;
        }}
    }}

    setInterval(ensurePill, 1500);
    setTimeout(() => pullNow(false), 1200);
}})();
"""


def build_console_snippet(port=BRIDGE_PORT):
    """One-line JS snippet to paste in Reddit's DevTools Console if Tampermonkey isn't used."""
    return (
        f'(async()=>{{const out=[],seen=new Set(),p=location.pathname.replace(/\\/$/,"")||"/r/all";'
        f'let a="";for(let i=0;i<10;i++){{const r=await fetch(location.origin+p+".json?limit=100&raw_json=1"+(a?"&after="+encodeURIComponent(a):""),{{credentials:"include"}});'
        f'if(!r.ok)break;const j=await r.json(),ch=j?.data?.children||[];if(!ch.length)break;'
        f'for(const c of ch){{const d=c?.data;if(!d?.title)continue;const k=(d.subreddit||"all").toLowerCase()+"::"+d.title.trim().toLowerCase();'
        f'if(seen.has(k))continue;seen.add(k);out.push({{subreddit:d.subreddit||"all",title:d.title,author:d.author||"unknown",score:d.score||0,num_comments:d.num_comments||0,selftext:(d.selftext||"").slice(0,800),image:d.preview?.images?.[0]?.source?.url?.replace(/&amp;/g,"&")||d.url_overridden_by_dest||null}});}}'
        f'a=j?.data?.after||"";if(!a)break;}}copy(JSON.stringify(out));console.log("Copied "+out.length+" posts! Paste in Formicapunk SETTINGS.");}})();'
    )
