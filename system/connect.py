"""Connects the Instagram account. The owner runs this in their own terminal. What they paste stays in secrets.env on this PC."""
import getpass, json, os, subprocess, urllib.parse, urllib.request
from common import *
G = f"https://graph.facebook.com/{cfg['graph_version']}"
def get(path, **q):
    try:
        with urllib.request.urlopen(f"{G}/{path}?{urllib.parse.urlencode(q)}", timeout=30) as r: return json.load(r)
    except urllib.error.HTTPError as e: raise SystemExit("Meta said no: " + json.loads(e.read()).get("error", {}).get("message", "unknown"))
W = cfg["ig_username"]; print(f"This connects @{W} and no other account.\n"); print("Paste each value and press Enter. Secret values stay invisible while you paste.\n"); app = input("App ID: ").strip(); sec = getpass.getpass("App secret (invisible): ").strip(); tok = getpass.getpass("Access token from the Graph API Explorer (invisible): ").strip()
long = get("oauth/access_token", grant_type="fb_exchange_token", client_id=app, client_secret=sec, fb_exchange_token=tok)["access_token"]
P = [p for p in get("me/accounts", fields="name,access_token,instagram_business_account{id,username}", access_token=long).get("data", []) if p.get("instagram_business_account")]
if not P: raise SystemExit("No Facebook Page with a linked Instagram Business or Creator account was found. Link them, tick the Page when making the token, and try again.")
p = next((p for p in P if p["instagram_business_account"].get("username") == W), None)
if not p: raise SystemExit(f"@{W} is not in the list Meta gave back. Found: " + ", ".join("@" + str(p["instagram_business_account"].get("username")) for p in P) + f". Link @{W} to a Facebook Page, tick both when making the token, and try again. Nothing was saved.")
f = f"{SYS}/secrets.env"
with open(f, "w", encoding="utf-8") as o: o.write(f"IG_USER_ID={p['instagram_business_account']['id']}\nIG_USERNAME={p['instagram_business_account']['username']}\nACCESS_TOKEN={p['access_token']}\n")
if os.name == "nt": subprocess.run(["icacls", f, "/inheritance:r", "/grant:r", f"{os.environ['USERNAME']}:F"], capture_output=True)
print(f"\nConnected to @{p['instagram_business_account']['username']}. The system is still in practice mode: nothing posts until you tell Claude to go live.")
