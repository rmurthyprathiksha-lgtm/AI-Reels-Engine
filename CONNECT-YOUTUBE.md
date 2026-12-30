# Connect YouTube

Once this is done, every reel that goes on Instagram also goes on your YouTube channel as a Short, with the AI label on. It takes about 5 minutes, once. It is free.

Never paste a password or key into chat, with me or anyone. Google moves its buttons now and then, so a name may be slightly different on your screen.

## 1. Make the key
Open https://console.cloud.google.com/auth/overview/personal with the Google account that owns the channel. This is Google's Personal mode: only your account can use the key, it needs no verification, and the connection does not end every 7 days. You do not need to add a payment card.
- Project: **Create a new project**
- Application type: **Desktop app**
- Tick **Use this client for an AI-powered agent**, because Claude starts the posting script
- Read and accept Google's policy, then click **Continue**

Google shows a **Client ID** and a **Client secret**. Keep that window open: the secret is shown only once.

## 2. Turn on YouTube for it
In a second tab, open https://console.cloud.google.com/apis/library/youtube.googleapis.com, choose the project **personal-mode-app** at the top, and click **Enable**.

## 3. Connect
In the project folder, run:

```powershell
.\engine\.venv\Scripts\python.exe system\connect_youtube.py
```

Paste the Client ID, then the Client secret. The secret stays invisible while you paste. Your browser opens: choose your account and channel, and allow both permissions.

The script checks that it is the right channel before it saves anything. The keys stay on this PC, in `system/youtube.env`, which is never uploaded.

## To stop it
Put a file called `PAUSE` in the project folder, or remove "personal-mode-app" at https://myaccount.google.com/connections.
