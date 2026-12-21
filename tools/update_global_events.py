#!/usr/bin/env python3
"""Refresh the public Global-server event index from the publisher only."""
import argparse
from datetime import datetime, date, timezone
from html import unescape
import json
from pathlib import Path
import re
import sys
from urllib.parse import urljoin, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

HOST = "www.thegreatmerchant.com"
HOME = "https://" + HOST + "/"
EVENTS = HOME + "board/bbsEvent.gs?GSbid=42102"
NOTICES = HOME + "board/bbsNotice.gs?GSbid=95801"
PROMO = re.compile(r"^/event/(20\d\d)/((?:20\d{6})_[A-Za-z0-9_-]{2,64})/(intro|main(?:_\d+)?)\.gs$", re.I)
CATEGORY = re.compile(r"\b(?:events?|exp boost|discount|costume sales|double exp|attendance)\b", re.I)
EXCLUDE = re.compile(r"\b(?:maintenance|server restart|manual patch|update notice)\b", re.I)
FOLLOWUP = re.compile(r"\b(?:errors?|issues?|winner|winners|results?|compensation|correction)\b", re.I)
ROWS = re.compile(r"<tr\b[^>]*\bonclick=[\"']\s*showContent\(\s*(\d+)\s*\)[\"'][^>]*>(.*?)</tr>", re.I | re.S)
CELL = re.compile(r"<td\b[^>]*>(.*?)</td>", re.I | re.S)
COMMENT = re.compile(r"<!--.*?-->", re.S)
TITLE = re.compile(r"<title\b[^>]*>(.*?)</title>", re.I | re.S)
REWARD = re.compile(r"\bevent rewards can be (?:claimed|received) until\s+(\d\d:\d\d:\d\d)\s+on\s+([A-Za-z]{3,9}\s+\d{1,2},?\s+20\d\d)\b", re.I)


def clean(s):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", s)).split())


def official(u):
    p = urlsplit(u)
    return p.scheme == "https" and p.netloc == HOST and not p.fragment


class PublisherRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not official(newurl):
            raise ValueError("Official source redirected outside the publisher.")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url):
    if not official(url):
        raise ValueError("Not a publisher URL.")
    req = Request(url, headers={"User-Agent": "Gersang Wiki public event index (read-only)", "Accept": "text/html"})
    with build_opener(PublisherRedirect).open(req, timeout=12) as res:
        if not official(res.geturl()):
            raise ValueError("Unexpected response host.")
        raw = res.read(1_500_001)
        if not raw or len(raw) > 1_500_000:
            raise ValueError("Empty or oversized official page.")
        charset = res.headers.get_content_charset()
    for enc in (charset, "utf-8", "cp949"):
        if not enc:
            continue
        try:
            return raw.decode(enc)
        except (UnicodeDecodeError, LookupError):
            pass
    if url == HOME:
        # Legacy homepage interleaves encodings; the required link markup is ASCII.
        return raw.decode("utf-8", errors="replace")
    raise ValueError("Cannot decode official page: " + urlsplit(url).path)


def promo_paths(markup):
    # Explicit event links and the publisher's homepage popup click targets only.
    markup = COMMENT.sub("", markup)
    if "GSbid=42102" not in markup or "thegreatmerchant.com" not in markup:
        raise ValueError("Publisher homepage changed or unavailable.")
    out = {}
    candidates = re.findall(r"""(?:\bhref\s*=\s*|\bevent_Move\(\s*)['"]([^'"]+)['"]""", markup, re.I)
    for val in candidates:
        u = urljoin(HOME, unescape(val))
        m = PROMO.fullmatch(urlsplit(u).path) if official(u) and not urlsplit(u).query else None
        if not m or m[1] != m[2][:4]:
            continue
        key = m[2]
        priority = {"intro": 0, "main": 1, "main_1": 2}.get(m[3].lower(), 3)
        if key not in out or priority < out[key][0]:
            out[key] = (priority, u)
    return [x[1] for k, x in sorted(out.items(), reverse=True)][:8]


def absolute_date(s):
    s = s.strip().replace(".", "", 1) if re.match(r"^[A-Za-z]{3}\.", s) else s.strip()
    for fmt in ("%y.%m.%d", "%b %d. %Y", "%b %d %Y", "%B %d, %Y", "%B %d %Y", "%b %d, %Y"):
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            pass
    raise ValueError("Unrecognized publisher date: " + s[:40])


def board(markup, archive):
    out, seen, recognized = [], set(), 0
    for uid, body in ROWS.findall(COMMENT.sub("", markup)):
        cells = CELL.findall(body)
        if len(cells) < 3 or 'class="news"' not in cells[0].lower():
            continue
        title = clean(cells[0])
        if not title or len(title) > 200:
            continue
        d = clean(cells[2])
        try:
            if archive:
                start, end = map(absolute_date, d.split("~"))
                if end < start:
                    raise ValueError("Backwards event dates.")
            else:
                posted = absolute_date(d)
        except (TypeError, ValueError):
            continue
        recognized += 1
        if uid in seen:
            continue
        seen.add(uid)
        if archive:
            url = EVENTS + "&GSuid=" + uid + "&page=1"
            out.append({"title": title, "url": url, "start": start, "end": end})
        elif CATEGORY.search(title) and not EXCLUDE.search(title):
            url = NOTICES + "&GSuid=" + uid + "&page=1"
            out.append({"title": title, "url": url, "published": posted,
                        "followup": bool(FOLLOWUP.search(title))})
    if not recognized:
        raise ValueError("Publisher board rows were not recognized.")
    return out[:10]


def promo_record(url, fetcher):
    page = fetcher(url)
    m = TITLE.search(page)
    title = clean(m[1]) if m else ""
    if not title or len(title) > 200 or re.search(r"access denied|not found|^error\b", title, re.I):
        raise ValueError("Missing event page title.")
    item = {"title": title, "url": url}
    rights = clean(page)
    reward = REWARD.search(rights)
    # Intro pages sometimes link a separate Stage 1 rules page within the same campaign.
    if not reward and url.endswith("/intro.gs") and re.search(r"""href=['"]main_1\.gs['"]""", page, re.I):
        reward = REWARD.search(clean(fetcher(urljoin(url, "main_1.gs"))))
    if reward:
        try:
            item["claimBy"] = absolute_date(reward[2]) + "T" + reward[1]
            datetime.fromisoformat(item["claimBy"])
        except ValueError:
            item.pop("claimBy", None)
    return item


def snapshot(fetcher=fetch):
    home = fetcher(HOME)
    archive = board(fetcher(EVENTS), True)
    announcements = board(fetcher(NOTICES), False)
    highlighted = [promo_record(u, fetcher) for u in promo_paths(home)]
    return {"schema": 1, "highlights": highlighted, "archive": archive, "announcements": announcements}


def publish(path, data, now=None):
    try:
        prior = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        prior = {}
    if isinstance(prior, dict) and prior.get("updatedAt") and {k: v for k, v in prior.items() if k != "updatedAt"} == data:
        return False
    dt = now or datetime.now(timezone.utc)
    result = {**data, "updatedAt": dt.isoformat(timespec="seconds").replace("+00:00", "Z")}
    tmp = path.with_suffix(".json.tmp")
    with tmp.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    tmp.replace(path)
    return True


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        data = snapshot()
        updated = publish(args.output, data)
    except (ValueError, OSError) as exc:
        print("Official event sync did not replace the previous snapshot: " + str(exc), file=sys.stderr)
        return 1
    print("UPDATED" if updated else "UNCHANGED",
          len(data["highlights"]), "promoted;", len(data["archive"]), "archive;",
          len(data["announcements"]), "event notices")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
