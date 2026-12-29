#!/usr/bin/env python3
"""SEO PDCA for the caregiving site (adapted from zaiaku-zero-ikuji seo-pdca).

Reads Google Search Console data for /qa/<slug>/ pages (last 28 days),
picks articles with enough impressions but weak CTR / position 4-20, asks
Gemini for improved title/description, and edits ONLY those frontmatter
fields in src/content/blog/*.md. The workflow then opens a PR for human
review (never auto-merges). With too little data (or GSC/Gemini
unavailable) it writes a summary and exits 0 with no changes.

Env: GSC_SERVICE_ACCOUNT_KEY, GSC_SITE_URL (via gsc_client),
     GEMINI_API_KEY, GEMINI_MODEL (optional), SEO_PDCA_SUMMARY (path).
"""
import argparse
import json
import os
import re
import sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gsc_client import GSCUnavailable, build_service  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
BLOG_DIR = ROOT / "src" / "content" / "blog"
MIN_IMPRESSIONS = 10
MAX_ARTICLES = 3


def write_summary(text):
    path = os.environ.get("SEO_PDCA_SUMMARY")
    if path:
        Path(path).write_text(text, encoding="utf-8")
    print(text)


def frontmatter(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    fields = {}
    if m:
        for line in m.group(1).splitlines():
            km = re.match(r"^(\w+):\s*(.*)$", line)
            if km:
                fields[km.group(1)] = km.group(2).strip().strip('"').strip("'")
    return text, fields


def fetch_rows():
    service, site_url = build_service()
    end = date.today() - timedelta(days=3)
    start = end - timedelta(days=27)
    resp = service.searchanalytics().query(
        siteUrl=site_url,
        body={
            "startDate": start.isoformat(),
            "endDate": end.isoformat(),
            "dimensions": ["page", "query"],
            "rowLimit": 1000,
        },
    ).execute()
    return start, end, resp.get("rows", [])


def candidates(rows):
    pages = defaultdict(lambda: {"clicks": 0, "impressions": 0, "pos": 0.0, "queries": []})
    for r in rows:
        page, query = r["keys"][0], r["keys"][1]
        m = re.match(r"^/qa/([^/]+)/?$", urlparse(page).path)
        if not m:
            continue
        p = pages[m.group(1)]
        p["clicks"] += r.get("clicks", 0)
        p["impressions"] += r.get("impressions", 0)
        p["pos"] += r.get("position", 0) * r.get("impressions", 0)
        p["queries"].append((query, r.get("impressions", 0), r.get("clicks", 0), r.get("position", 0)))
    out = []
    for slug, p in pages.items():
        if not (BLOG_DIR / f"{slug}.md").exists():
            continue
        imp = p["impressions"]
        ctr = p["clicks"] / imp if imp else 0
        pos = p["pos"] / imp if imp else 0
        if imp >= MIN_IMPRESSIONS and (ctr < 0.02 or 4 <= pos <= 20):
            p.update(slug=slug, ctr=ctr, position=pos)
            p["queries"].sort(key=lambda q: -q[1])
            out.append(p)
    out.sort(key=lambda p: -p["impressions"])
    return out[:MAX_ARTICLES], sum(p["impressions"] for p in pages.values())


def propose(cands):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not set")
    from google import genai

    items = []
    for c in cands:
        _, fm = frontmatter(BLOG_DIR / f"{c['slug']}.md")
        items.append({
            "slug": c["slug"], "title": fm.get("title", ""),
            "description": fm.get("description", ""),
            "keyword": fm.get("keyword", ""),
            "impressions": c["impressions"], "clicks": c["clicks"],
            "ctr": round(c["ctr"], 4), "position": round(c["position"], 1),
            "queries": [q[0] for q in c["queries"][:5]],
        })
    prompt = (
        "You improve SEO title/description for a Japanese caregiving blog. "
        "For each article, use its real search queries to write a more clickable "
        "title (15-45 Japanese chars, keep the main keyword, no clickbait, no "
        "medical/financial promises) and description (70-140 Japanese chars). "
        "Reply with ONLY a JSON array: "
        '[{"slug":...,"new_title":...,"new_description":...,"reason":...}]\n'
        + json.dumps(items, ensure_ascii=False)
    )
    client = genai.Client(api_key=api_key)
    resp = client.models.generate_content(
        model=os.environ.get("GEMINI_MODEL") or "gemini-2.5-flash",
        contents=prompt,
    )
    text = re.sub(r"^```(?:json)?|```$", "", (resp.text or "").strip(), flags=re.M).strip()
    return json.loads(text)


def apply_proposal(prop, dry_run):
    slug = str(prop.get("slug", ""))
    title = str(prop.get("new_title", "")).strip()
    desc = str(prop.get("new_description", "")).strip()
    path = BLOG_DIR / f"{slug}.md"
    if not path.exists() or not (10 <= len(title) <= 60) or not (40 <= len(desc) <= 180):
        return None
    if "\n" in title or "\n" in desc:
        return None
    text, fm = frontmatter(path)
    if title == fm.get("title") and desc == fm.get("description"):
        return None
    head, sep, body = text.partition("\n---\n")
    if not sep:
        return None
    head = re.sub(r"(?m)^title:.*$", "title: " + json.dumps(title, ensure_ascii=False), head, count=1)
    head = re.sub(r"(?m)^description:.*$", "description: " + json.dumps(desc, ensure_ascii=False), head, count=1)
    if not dry_run:
        path.write_text(head + sep + body, encoding="utf-8")
    return {"slug": slug, "old_title": fm.get("title", ""), "new_title": title,
            "old_description": fm.get("description", ""), "new_description": desc,
            "reason": str(prop.get("reason", ""))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    header = "## SEO PDCA weekly improvement proposals\n\n"
    try:
        start, end, rows = fetch_rows()
    except GSCUnavailable as e:
        write_summary(header + f"Search Console unavailable ({e}); no changes proposed.\n")
        return 0
    cands, total_imp = candidates(rows)
    period = f"Period: {start} to {end} / article (/qa/) impressions: {total_imp}\n\n"
    if not cands:
        write_summary(header + period + (
            "No article met the improvement threshold "
            f"(>= {MIN_IMPRESSIONS} impressions and CTR < 2% or position 4-20). "
            "Search data is still too small; no PR needed this week.\n"))
        return 0
    try:
        proposals = propose(cands)
    except Exception as e:  # keep the weekly run green; report in summary
        write_summary(header + period + f"Gemini proposal failed ({type(e).__name__}: {e}); no changes.\n")
        return 0
    applied = [a for a in (apply_proposal(p, args.dry_run) for p in proposals) if a]
    if not applied:
        write_summary(header + period + "Proposals did not pass validation; no changes.\n")
        return 0
    lines = [header, period]
    for a in applied:
        lines.append(f"### {a['slug']}\n- title: {a['old_title']} -> {a['new_title']}\n"
                     f"- description: {a['old_description']} -> {a['new_description']}\n"
                     f"- reason: {a['reason']}\n")
    lines.append("\nPlease review before merging. This PR is never auto-merged.\n")
    write_summary("".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
