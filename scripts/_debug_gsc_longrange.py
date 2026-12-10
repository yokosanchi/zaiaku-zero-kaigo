#!/usr/bin/env python3
"""Temporary diagnostic: confirm Search Console access and check for any
historical data over a long window. Not part of the regular pipeline;
delete after use."""

import datetime as dt
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))


def main():
    from gsc_client import GSCUnavailable, build_service

    try:
        service, site_url = build_service()
    except GSCUnavailable as exc:
        print("unavailable:", exc)
        return 1

    print("=== sites this service account can see ===")
    sites_resp = service.sites().list().execute()
    for s in sites_resp.get("siteEntry", []):
        print(s)
    print()

    end_date = dt.date.today() - dt.timedelta(days=2)
    start_date = end_date - dt.timedelta(days=480)
    body = {
        "startDate": start_date.isoformat(),
        "endDate": end_date.isoformat(),
        "dimensions": ["date"],
        "rowLimit": 1000,
    }
    resp = service.searchanalytics().query(siteUrl=site_url, body=body).execute()
    rows = resp.get("rows", [])
    print(f"site_url queried: {site_url}")
    print(f"window: {start_date} to {end_date}")
    print(f"rows with any data: {len(rows)}")
    print(f"total clicks (full window): {sum(r.get('clicks', 0) for r in rows)}")
    print(f"total impressions (full window): {sum(r.get('impressions', 0) for r in rows)}")
    for r in rows[:20]:
        print(r)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
