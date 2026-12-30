# 🛠️ Environment Variables, LINE Setup & Production Deployment

[← Back to README](../README.md)

---

## 🔑 How to Obtain `.env` Values

### 1. `CHANNEL_ACCESS_TOKEN`, `CHANNEL_SECRET` & `LINE_BOT_BASIC_ID`
1. Open [LINE Developers Console](https://developers.line.biz/console/) → select your Provider → select your **Messaging API** channel.
2. Under **Basic settings**, copy **Channel secret** → `CHANNEL_SECRET`.
3. Under **Messaging API**:
   - Copy **Bot basic ID** (starts with `@`, e.g., `@your_bot_id`) → `LINE_BOT_BASIC_ID` (optional; used for 1-on-1 DM deep links on group Flex cards and prefill buttons).
   - Under **Channel access token (long-lived)**, click **Issue** → `CHANNEL_ACCESS_TOKEN`.
4. Open **LINE Official Account Manager** (linked inside the Messaging API tab):
   - Enable **Allow bot to join group chats** (`Group and multi-person chats`).
   - Disable **Auto-reply messages** so webhook replies do not collide with LINE default replies.
   - *(Optional security tip)* Turn off **"Allow others to add by ID"** / search visibility if you only share the bot via invite link or group chat.
   - *(Optional)* Set a short **Greeting message** pairing with the app's Welcome Flex card (and check *"Send only on first friend add"*).

### 2. `MONGO_URI`
1. Open [MongoDB Atlas](https://cloud.google.com/mongodb-atlas) → **Connect → Drivers (Python)**.
2. Copy the `mongodb+srv://...` connection string and fill in your DB user & password.
3. Under **Network Access**, allow `0.0.0.0/0` if deploying on Render.
4. The app connects to database `spotify_bot` and creates indexes automatically via `ensure_indexes()` on startup.

### 3. `ADMIN_USER_ID`
- In **LINE Developers Console → Basic settings → Your user ID** (scroll to bottom), copy the ID starting with `U...` → `ADMIN_USER_ID`.
- Once running, you can also send `MyID` to the bot in LINE chat.

### 4. `GROUP_ID_TO_ALERT`
1. Ensure `ADMIN_USER_ID` is set and the server is running.
2. Invite the bot into your target LINE group chat.
3. Inside that group, the admin sends **`MyGroup`**.
4. The bot sends the Group ID (`C...`) directly to the admin's 1-on-1 DM → paste into `GROUP_ID_TO_ALERT`.

### 5. `BASE_URL`, `PORT` & `SLIP_TIMEOUT_HOURS`
- **`BASE_URL`**: Public HTTPS URL **without trailing slash**, used to build HMAC-signed `/slip/<file_id>?token=...` image URLs:
  - Local testing: `https://<your-ngrok-domain>`
  - Production: `https://<your-app>.onrender.com`
- **`PORT`**: Defaults to `8000` locally (`Config.PORT`). On Render, `$PORT` is injected automatically.
- **`SLIP_TIMEOUT_HOURS`**: Integer (defaults to `1`). Controls how long orphaned uploaded slip images wait before `cleanup_expired_slips` deletes them.

---

## 🌐 Local Webhook Testing with Ngrok

```bash
ngrok http 8000
```
1. Copy the HTTPS forwarding URL from Ngrok into `BASE_URL` inside `.env` and restart the server.
2. In **LINE Developers Console → Messaging API → Webhook settings**:
   - Set **Webhook URL** to `https://<your-ngrok-domain>/callback`
   - Turn **Use webhook** ON and click **Verify** *(must be `/callback`, not root `/`, because LINE Verify sends `POST`)*.

---

## 🚀 Production Deployment on Render.com (+ UptimeRobot)

1. Create a **Web Service** on [Render](https://render.com) linked to your GitHub repo.
2. **Settings:**
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. **Environment Variables:** Add all `.env` keys (`CHANNEL_ACCESS_TOKEN`, `CHANNEL_SECRET`, `MONGO_URI`, `BASE_URL`, `ADMIN_USER_ID`, `GROUP_ID_TO_ALERT`, `LINE_BOT_BASIC_ID`, `SLIP_TIMEOUT_HOURS`). *(Optional: `TZ=Asia/Bangkok` for server log timestamps; scheduler & Thai date helpers already enforce `Asia/Bangkok` in code.)*
4. **Update LINE Webhook:** Change Webhook URL to `https://<your-app>.onrender.com/callback` and click **Verify**.
5. **Keep Free Tier Awake (UptimeRobot):**
   - Add an HTTP(s) monitor in [UptimeRobot](https://uptimerobot.com) pinging `https://<your-app>.onrender.com/` every **5 minutes** (`GET /` and `HEAD /` are both supported) so scheduled jobs on the 13th and 28th continue firing reliably.
