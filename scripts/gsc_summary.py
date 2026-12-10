#!/usr/bin/env python3
"""On-demand Search Console snapshot: totals + top pages/queries.

Unlike analyze_performance.py (which only reports pages crossing an
impressions/CTR threshold, for the weekly title-improvement report),
this always prints what Search Console actually has for the lookback
window -- useful for a quick "how's traffic doing" check even when
everything is near zero. Prints to stdout; writes nothing to the repo.
"""

from __future__ import annotations

import datetime as dt
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LOOKBACK_DAYS = 28
GSC_DATA_LAG_DAYS = 2
TOP_N = 10


def date_range() -> tuple[str, str]:
    end_date = dt.date.today() - dt.timedelta(days=GSC_DATA_LAG_DAYS)
    start_date = end_date - dt.timedelta(days=LOOKBACK_DAYS)
    return start_date.isoformat(), end_date.isoformat()


def query(service, site_url: str, dimensions: list[str], row_limit: int = 1000) -> list[dict]:
    start, end = date_range()
    body = {"startDate": start, "endDate": end, "dimensions": dimensions, "rowLimit": row_limit}
    response = service.searchanalytics().query(siteUrl=site_url, body=body).execute()
    return response.get("rows", [])


def main() -> int:
    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    from gsc_client import GSCUnavailable, build_service

    try:
        service, site_url = build_service()
    except GSCUnavailable as exc:
        print(f"Search Console not configured: {exc}")
        return 0

    start, end = date_range()
    print(f"Search Console summary for {site_url}")
    print(f"Window: {start} to {end} ({LOOKBACK_DAYS} days, {GSC_DATA_LAG_DAYS}-day processing lag)")
    print()

    try:
        totals = query(service, site_url, dimensions=["date"])
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR: Search Console API call failed: {exc}", file=sys.stderr)
        return 1

    total_clicks = sum(r.get("clicks", 0) for r in totals)
    total_impressions = sum(r.get("impressions", 0) for r in totals)
    avg_ctr = (total_clicks / total_impressions) if total_impressions else 0.0
    avg_position = (
        sum(r.get("position", 0) * r.get("impressions", 0) for r in totals) / total_impressions
        if total_impressions
        else 0.0
    )

    print("=== Totals ===")
    print(f"Clicks: {total_clicks}")
    print(f"Impressions: {total_impressions}")
    print(f"Average CTR: {avg_ctr:.2%}")
    print(f"Average position: {avg_position:.1f}")
    print()

    pages = sorted(query(service, site_url, dimensions=["page"]), key=lambda r: r.get("impressions", 0), reverse=True)
    print(f"=== Top {TOP_N} pages by impressions ===")
    if not pages:
        print("(no page data in this window)")
    for row in pages[:TOP_N]:
        print(
            f"{row['keys'][0]} -- impressions={row.get('impressions', 0)}, "
            f"clicks={row.get('clicks', 0)}, ctr={row.get('ctr', 0):.2%}, "
            f"position={row.get('position', 0):.1f}"
        )
    print()

    queries = sorted(
        query(service, site_url, dimensions=["query"]), key=lambda r: r.get("impressions", 0), reverse=True
    )
    print(f"=== Top {TOP_N} queries by impressions ===")
    if not queries:
        print("(no query data in this window)")
    for row in queries[:TOP_N]:
        print(
            f"{row['keys'][0]} -- impressions={row.get('impressions', 0)}, "
            f"clicks={row.get('clicks', 0)}, ctr={row.get('ctr', 0):.2%}, "
            f"position={row.get('position', 0):.1f}"
        )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
