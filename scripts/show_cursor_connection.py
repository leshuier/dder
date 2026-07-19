import http.cookiejar
import json
import urllib.request

op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
op.open(urllib.request.Request(
    "http://127.0.0.1:20128/api/auth/login",
    data=json.dumps({"password": "123456"}).encode(),
    headers={"Content-Type": "application/json"},
    method="POST",
))
r = op.open("http://127.0.0.1:20128/api/providers")
data = json.loads(r.read().decode())
for c in data.get("connections", []):
    if c.get("provider") == "cursor":
        print(json.dumps(c, ensure_ascii=False, indent=2))
