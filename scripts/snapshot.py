"""Holt die öffentliche Wohnungsliste (RPC get_listings, öffentlicher anon-Key der App) und schreibt listings.json.
Die App lädt diese Datei über GitHub Pages statt aus Supabase → spart Supabase-Datenvolumen (Egress)."""
import gzip, json, sys, urllib.request
from datetime import datetime, timezone

URL = "https://jmrbcryfbgeelvfdwjrd.supabase.co/rest/v1/rpc/get_listings"
KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImptcmJjcnlmYmdlZWx2ZmR3anJkIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTc1MjYxNTksImV4cCI6MjExMzEwMjE1OX0.ndmF3kiVitwjWWpnBkYWLuFuhi2asp5fOnPHOlxS740"  # öffentlicher anon-Key (steht auch in der App), durch RLS abgesichert

rows, seen = [], set()
for page in range(30):
    req = urllib.request.Request(URL, data=b"{}", method="POST", headers={
        "apikey": KEY, "Authorization": "Bearer " + KEY, "Content-Type": "application/json",
        "Accept-Encoding": "gzip", "Range-Unit": "items", "Range": f"{page*1000}-{page*1000+999}",
    })
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip":
            raw = gzip.decompress(raw)
    data = json.loads(raw)
    added = 0
    for row in data:
        if row.get("id") and row["id"] not in seen:
            seen.add(row["id"]); rows.append(row); added += 1
    if len(data) < 1000 or added == 0:
        break

if len(rows) < 100:
    sys.exit(f"nur {len(rows)} Wohnungen – Datei nicht überschrieben")
out = {"stand": datetime.now(timezone.utc).isoformat(), "anzahl": len(rows), "rows": rows}
with open("site/listings.json", "w") as f:
    json.dump(out, f, ensure_ascii=False, separators=(",", ":"))
print(f"{len(rows)} Wohnungen")
