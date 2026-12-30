# Connect your Instagram (about 15 minutes, once)

Do these yourself. Never paste a password or key into chat, with me or anyone.

**1. Prepare the account**
- In the Instagram app, signed in as **the account for the reels**: Settings, Account type and tools, switch to a **Creator** or **Business** account.
- Link it to a Facebook Page (create an empty Page if you have none).

**2. Create the app at Meta**
- Go to developers.facebook.com, log in, choose My Apps, then Create App.
- Pick the option to manage content on Instagram. If it asks for a login type, choose **Facebook Login** (Meta may call it Facebook Login for Business). The other type cannot upload videos from your PC.
- Leave the app in development mode. It only touches your own account, so no Meta review is needed.
- Under App settings, Basic, you will find the **App ID** and **App secret**.

**3. Make the access token**
- Open Tools, Graph API Explorer, and select your app.
- Add these permissions: `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`, `instagram_manage_insights`, `instagram_manage_messages`, `pages_show_list`, `pages_read_engagement`.
- Click Generate Access Token, and tick the Page linked to **that account**, and the account itself.

**4. Paste them on your PC**
Open a terminal in this folder and run:

```powershell
.\engine\.venv\Scripts\python.exe system\connect.py
```

It asks for the App ID, App secret and token, checks that the account is the one in `system/config.json` (it refuses any other), and saves the key in a private file on your PC. Nothing posts yet.

**5. Tell me "go live"**
I run a last check, and the 30 days start with the first post.

**6. Test the keyword message (2 minutes)**
Ask a friend to comment `SOURCES` on your reel. The next comments job sends them the links. Once one arrives, captions start offering it. If Meta refuses, it probably wants an app review first. Everything else keeps working without it.

**To stop everything at any time:** create a file called `PAUSE` in this folder. Delete it to continue.

Meta changes its menus often. If a step looks different, send me a screenshot with no keys visible.
