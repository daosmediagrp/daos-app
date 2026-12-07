import json, subprocess, sys

BASE = "https://hsgbmrtpwnyqkmfnveaz.supabase.co/rest/v1"
KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImhzZ2JtcnRwd255cWttZm52ZWF6Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTM4NDQ4NTcsImV4cCI6MjEwOTQyMDg1N30.UMb6rqV35IM16_Tu8HLDrrct0DNaDZdtIi29FsMe6fA"

# Check first — do not duplicate
r = subprocess.run([
    "curl", "-s",
    f"{BASE}/song_submissions?artist_name=eq.R.Q.%20Tek&status=eq.selected&select=artist_name,song_title,stream_url,status",
    "-H", f"apikey: {KEY}",
    "-H", f"Authorization: Bearer {KEY}",
], capture_output=True, text=True)
print("existing:", r.stdout)
if r.stdout.strip() not in ("[]", ""):
    print("Already present — skipping insert.")
    sys.exit(0)

row = {
    "artist_name": "R.Q. Tek",
    "song_title": "Fdr Drive (Knicks in 5)",
    "stream_url": "https://www.shazam.com/artist/rqtek/945423398",
    "status": "selected",
}

r = subprocess.run([
    "curl", "-s", "-w", "\nHTTP:%{http_code}",
    f"{BASE}/song_submissions",
    "-H", f"apikey: {KEY}",
    "-H", f"Authorization: Bearer {KEY}",
    "-H", "Content-Type: application/json",
    "-H", "Prefer: return=representation",
    "-d", json.dumps(row),
], capture_output=True, text=True)
print(r.stdout)
print(r.stderr, file=sys.stderr)
