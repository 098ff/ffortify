# 🎧 ffortify (N'foii Spotify Bot) — LINE Payment & Membership Bot

**N'foii (น้องฝอย)** is a LINE Messaging API Chatbot built with Python (**FastAPI**, **MongoDB**, **APScheduler**) to manage shared Spotify Family memberships, guide slip submissions, calculate Thai billing due dates, and let the admin approve/reject slips and manage members directly inside LINE via **White–Purple Flex Messages** and **role-based Rich Menus**.

---

## ✨ Key Features (v2)

- **🎨 Role-Based Rich Menus (3 Tiers):** Automatically created/updated on startup (`app/modules/rich_menu.py`) and linked per user role:
  - **Default (Unregistered — 2 zones):** `ลงทะเบียน` | `คำสั่ง`
  - **Member (Registered — 3 zones):** `ดูรายการ` | `ส่งสลิป` | `คำสั่ง`
  - **Admin (2 zones):** `สมาชิก` | `ดูสลิป`
- **💜 Interactive White–Purple Flex UX (`app/ui/flex_messages.py`):**
  - **Member Directory & Management:** Tap `สมาชิก` to view KPI summary counts (All / Overdue / Pending with conditional alert tint when `> 0`) and tap any member to inspect next due date & amount, view their latest slip, approve/reject pending payments, or Soft/Hard delete history.
  - **Slip Center:** Tap `ดูสลิป` to review a Carousel of pending slips awaiting approval plus quick latest-slip access and `#ดูสลิป` prefill search.
  - **Interactive Member & Group Guides:** Guided cards for `#regis`, `#โอน`, status/history, DM help, and group summon.
- **💬 Group Chat Support & Automated Reminders (`app/modules/scheduler.py`):**
  - Mentioning `น้องฝอย` anywhere in a group message summons N'foii with a Flex card and a 1-on-1 DM deep-link button (requires `LINE_BOT_BASIC_ID`).
  - Scheduled reminders in `Asia/Bangkok`:
    - **13th of every month at 09:00 (`monthly_reminder`):** Sends monthly payment reminder to `GROUP_ID_TO_ALERT`.
    - **28th of every month at 18:00 (`month_end_check`):** Alerts overdue members (`next_due_date <= now`) in `GROUP_ID_TO_ALERT`.
    - **Every 1 hour (`cleanup_expired_slips`):** Cleans up orphaned temporary slip uploads older than `SLIP_TIMEOUT_HOURS`.
- **🛡️ Reliability, Concurrency & UX Polish:**
  - **Typing / Loading Indicator (`start_chat_loading`):** Displays LINE's native loading dots in 1-on-1 chats while fetching DB data.
  - **Duplicate-Tap & Race Protection (`app/modules/request_guard.py`):** Per-user in-flight lock + 0.8s command/postback cooldown, atomic pending-to-completed/rejected transitions, and 10-minute expiring single-use confirmation cards for deletes.
  - **Centralized Bot Copy (`app/messages/`):** All user-facing Thai copy and Flex labels live in typed class namespaces (`CommonMsg`, `OnboardingMsg`, `MemberMsg`, `AdminMsg`, `ValidationMsg`, `RichMenuMsg`, `SchedulerMsg`).

---

## 🛠️ Tech Stack

- **Language:** Python 3
- **Web Framework & Server:** FastAPI + Uvicorn
- **Database:** MongoDB Atlas (`pymongo`, `dnspython`)
- **Messaging:** `line-bot-sdk` + LINE Messaging API HTTP calls (`requests`)
- **Scheduler:** APScheduler (`BackgroundScheduler`, timezone `Asia/Bangkok`)
- **Testing:** Python `unittest` (offline mocked test suite in `tests/`)

---

## 🔑 How to Obtain All `.env` Values

Create a `.env` file in the repository root with the following variables:

```env
PORT=8000
CHANNEL_ACCESS_TOKEN=your_line_channel_access_token
CHANNEL_SECRET=your_line_channel_secret
MONGO_URI=mongodb+srv://username:password@cluster.mongodb.net/?appName=ffortify
BASE_URL=https://your-public-https-url
ADMIN_USER_ID=Uxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
GROUP_ID_TO_ALERT=Cxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
LINE_BOT_BASIC_ID=@xxxxxxxx
SLIP_TIMEOUT_HOURS=1
```

### Step-by-Step Guide

1. **`CHANNEL_ACCESS_TOKEN` & `CHANNEL_SECRET` & `LINE_BOT_BASIC_ID`**
   - Open [LINE Developers Console](https://developers.line.biz/console/) → select your Provider → select your **Messaging API** channel.
   - Under **Basic settings** → copy **Channel secret** → set as `CHANNEL_SECRET`.
   - Under **Messaging API**:
     - Scroll to **Channel access token (long-lived)** → click **Issue** → copy to `CHANNEL_ACCESS_TOKEN`.
     - Copy **Bot basic ID** (starts with `@`, e.g., `@your_bot_id`) → set as `LINE_BOT_BASIC_ID` (optional; used for `https://line.me/R/oaMessage/<LINE_BOT_BASIC_ID>/...` DM deep links on group cards and prefill buttons).
   - **Important LINE Official Account Manager settings** (click the link inside the Messaging API tab):
     - Enable **Webhooks** (`Use webhook` = ON in LINE Developers Console).
     - Set **Allow bot to join group chats** (`Group and multi-person chats`) = **Enabled**, otherwise the bot cannot be invited to groups or read group messages.
     - Disable **Auto-reply messages** and **Greeting messages** so only your webhook bot replies.

2. **`MONGO_URI`**
   - Log in to [MongoDB Atlas](https://cloud.google.com/mongodb-atlas) / Atlas Dashboard → select your Cluster → click **Connect** → **Drivers (Python)**.
   - Copy the `mongodb+srv://...` connection string, replace `<password>`, and allow network access (`0.0.0.0/0` if hosting on Render).
   - The app automatically uses database `spotify_bot` and initializes indexes via `ensure_indexes()` on startup.

3. **`BASE_URL`**
   - Your public HTTPS base URL **without a trailing slash** (used to build HMAC-signed `/slip/<file_id>?token=...` image URLs sent to Admin and Members):
     - **Local testing:** Copy your `https://xxxx.ngrok-free.dev` URL from Ngrok (`BASE_URL=https://xxxx.ngrok-free.dev`).
     - **Production (Render):** Your Render service URL (e.g., `BASE_URL=https://<your-app>.onrender.com`).

4. **`PORT`**
   - Local default is `8000` (if omitted in `.env`, `Config.PORT` defaults to `8000`). On Render, `$PORT` is injected automatically when started with `--port $PORT`.

5. **`ADMIN_USER_ID`**
   - **Bootstrap tip:** In **LINE Developers Console → Basic settings → Your user ID** (or send `MyID` after temporarily setting your ID from Basic settings):
     - Scroll to the bottom of the **Basic settings** tab of your Messaging API channel to find **Your user ID** (starts with `U...`).
     - Put that value into `ADMIN_USER_ID` in `.env` and restart the server.
     - You can verify anytime by typing `MyID` to the bot in LINE chat.

6. **`GROUP_ID_TO_ALERT`**
   - Set `ADMIN_USER_ID` first and restart the bot.
   - Invite N'foii bot into your target LINE group chat.
   - Inside that group chat, the Admin sends **`MyGroup`**.
   - The bot will send the Group ID (`C...`) to the Admin's 1-on-1 DM.
   - Copy that ID into `GROUP_ID_TO_ALERT` in `.env` (or Render Environment Variables) and restart the server.

7. **`SLIP_TIMEOUT_HOURS`**
   - Optional integer (defaults to `1`). Controls how many hours an uploaded slip image waits before `cleanup_expired_slips` clears stale temporary uploads.

---

## ⚙️ Local Development Setup

1. **Clone & enter the project**
   ```bash
   git clone https://github.com/098ff/ffortify.git
   cd ffortify
   ```

2. **Create and activate virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify required Rich Menu assets exist in `assets/`**
   - `assets/default_rich_menu.png` (2500×843 PNG)
   - `assets/member_rich_menu.png` (2500×843 PNG)
   - `assets/admin_rich_menu.png` (2500×843 PNG)

5. **Run the server locally**
   ```bash
   python run.py
   ```
   Or run Uvicorn directly:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

6. **Expose Localhost with Ngrok (for live LINE testing)**
   ```bash
   ngrok http 8000
   ```
   - Update `BASE_URL` in `.env` to match the Ngrok HTTPS URL and restart Uvicorn.
   - In **LINE Developers Console → Messaging API → Webhook settings**, set Webhook URL to:
     ```text
     https://<your-ngrok-domain>/callback
     ```
   - Turn on **Use webhook** and click **Verify**.
   - *(Note: On LINE Developers Console, clicking **Verify** requires **POST** `/callback` — make sure your server is running and the URL ends with `/callback`, not the root URL.)*

---

## 📱 Features, Rich Menu & Commands Usage

### 1. Unregistered Users (Default Rich Menu)
- **`ลงทะเบียน` button / Follow greeting:** Sends Welcome Flex card with a button to copy/prefill `#regis`.
- **Register via text:**
  ```text
  #regis
  สมชาย ใจดี
  ชาย
  0800000000
  example@gmail.com
  ```
  - Validates full name (first + last name), unique case-insensitive nickname, 9–10 digit phone number, and valid email format (1-on-1 DM only).
  - **Admin Approval Required:** New `#regis` submissions enter `pending` status and notify the Admin (`ADMIN_USER_ID`) with an Approve/Reject Flex card before Member features and the Member Rich Menu are enabled. Existing approved users sending `#regis` update their profile without re-approval.

### 2. Registered Members (Member Rich Menu)
- **`ดูรายการ` button:** Displays current due date, overdue status, and recent approved/pending transactions.
- **`ส่งสลิป` button:** Sends step-by-step payment guide (1. Send slip image → 2. Send `#โอน` details).
  ```text
  #โอน
  ชาย
  41.50
  1
  ม.ค. 69
  ```
  - Multi-month range example: `ม.ค. 69 - มี.ค. 69` (month count must match billing span).
  - Blocks duplicate/overlapping billing periods and double pending submissions.
- **`คำสั่ง` button (or typing `น้องฝอย` in DM):** Shows Member Help Flex card.

### 3. Group Chat Behavior
- Typing any message containing **`น้องฝอย`** in a group replies with the Group Summon Flex card and a button to jump directly into 1-on-1 DM with N'foii.
- Automated alerts on the 13th and 28th are pushed as Group Flex cards (or text fallback if `LINE_BOT_BASIC_ID` is unset) with a button to open N'foii's 1-on-1 DM.

### 4. Admin Rich Menu & Commands (`ADMIN_USER_ID` only)
- **Rich Menu Buttons:**
  - **`สมาชิก`:** Opens Member Directory Flex card (tap any member for details, latest slip, approve/reject, or Soft/Hard delete).
  - **`ดูสลิป`:** Opens Slip Center (Carousel of pending slips with `รับยอด`/`ปฏิเสธ` + latest slips & search shortcut).
- **Admin Text Commands:**
  - `#members` — Text list of all registered members.
  - `#check [nickname]` — Quick lookup of a member's next billing date (e.g., `#check ชาย`).
  - `#ดูสลิป [nickname] [month] [year]` — Retrieve a specific slip image (e.g., `#ดูสลิป ชาย ม.ค. 68`).
  - `#ลบประวัติ [nickname]` — Open Delete Confirmation card (Soft Delete or Hard Delete, valid for 10 minutes, single-use).
  - `MyID` — Reply with your LINE User ID.
  - `MyGroup` — Send the current Group ID to Admin's 1-on-1 DM.
  - **`#test13`** — Immediately test sending the **13th-of-month reminder** to `GROUP_ID_TO_ALERT`.
  - **`#test28`** — Immediately test sending the **28th-of-month overdue alert** to `GROUP_ID_TO_ALERT` (uses real overdue users if present, or falls back to sample names `["ตัวอย่าง1", "ตัวอย่าง2"]` so you can preview the group UI anytime).

---

## 🧪 Running Tests

All automated tests run completely offline using `unittest.mock`:

```bash
./venv/bin/python -m compileall -q app tests
./venv/bin/python -m unittest discover -s tests -v
```

---

## 🚀 Deployment on Render.com (+ UptimeRobot)

1. Create a **Web Service** on [Render](https://render.com) connected to your GitHub repo.
2. **Build & Start Settings:**
   - **Runtime:** Python 3
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
3. **Environment Variables:** Add all `.env` keys (`CHANNEL_ACCESS_TOKEN`, `CHANNEL_SECRET`, `MONGO_URI`, `BASE_URL=https://<your-app>.onrender.com`, `ADMIN_USER_ID`, `GROUP_ID_TO_ALERT`, `LINE_BOT_BASIC_ID`, `SLIP_TIMEOUT_HOURS`, `TZ=Asia/Bangkok`).
4. **Update Webhook URL:** Set `https://<your-app>.onrender.com/callback` in LINE Developers Console and click **Verify**.
5. **Prevent Render Free-Tier Sleep (UptimeRobot):**
   - Create an HTTP(s) monitor in [UptimeRobot](https://uptimerobot.com) pointing to `https://<your-app>.onrender.com/` every **5 minutes** (`GET /` and `HEAD /` are both supported by `app/routes.py`) so scheduled jobs on the 13th & 28th remain active and webhooks don't cold-start.

---

## 🔄 Summary of Changes from v1 to v2

Compared to `main` (v1), v2 introduces the following architectural & UX changes:

- **Removed / Replaced from v1:**
  - Removed duplicate casual member text triggers: typing `"เช็คยอด"`, `"จ่ายเงิน"`, or `"ชำระเงิน"` no longer triggers status checks or payment instructions; members use Rich Menu buttons (`ดูรายการ`, `ส่งสลิป`) instead.
  - Changed `"น้องฝอย"` trigger: in v1 it matched `msg.startswith("น้องฝอย")` and sent an old hero-image Flex menu (`get_main_menu_flex()`); in v2 it matches `"น้องฝอย" in msg` anywhere in the sentence and responds contextually (Group Summon Flex in groups, Member Help Flex or Welcome/Register Flex in DMs).
  - Removed redundant `SLIP_TIMEOUT_HOURS` hardcoded `print`/duplicate `ADMIN_USER_ID` definition in `config.py`.
- **Added / Upgraded in v2:**
  - 3-tier automated Rich Menu lifecycle (`default`, `member`, `admin`) with version-based auto-refresh on startup.
  - Full White–Purple Flex UI suite replacing plain-text status lists and single-purpose v1 `create_admin_flex`.
  - Admin text commands `#members`, `#ดูสลิป`, `#ลบประวัติ` (Soft + Hard delete), `#test13`, and `#test28`.
  - Centralized `app/messages/` package, `app/modules/payment_service.py`, `app/modules/request_guard.py`, `start_chat_loading()`, group Flex scheduler alerts, MongoDB query optimization + startup indexes, and `tests/` suite.

---

## 📂 Project Structure

```text
ffortify/
├── app/
│   ├── messages/                # Centralized Bot Messages (Class Namespaces by Role)
│   │   ├── __init__.py          # Exports all *Msg namespaces
│   │   ├── common.py            # Shared brand, status badges, generic errors
│   │   ├── onboarding.py        # Welcome, #regis guide, Group Summon copy
│   │   ├── member.py            # Member transactions, #โอน & payment notifications
│   │   ├── admin.py             # Member directory, slip center, delete & #test13/#test28 copy
│   │   ├── validation.py        # Registration & slip validation errors
│   │   ├── rich_menu.py         # Rich Menu names, chat bar texts & displayText
│   │   └── scheduler.py         # Monthly reminder & month-end overdue Flex copy
│   ├── modules/
│   │   ├── handlers/            # LINE Event Handlers
│   │   │   ├── __init__.py
│   │   │   ├── follows.py       # Follow event (Welcome Flex + Rich Menu linking)
│   │   │   ├── messages.py      # Text/Image handlers (role-gated + guarded)
│   │   │   └── postbacks.py     # Postback actions (Rich Menu, approvals, deletes, expiry check)
│   │   ├── line_api.py          # LINE Bot API, WebhookHandler & start_chat_loading()
│   │   ├── payment_service.py   # Atomic approve/reject transaction helpers
│   │   ├── request_guard.py     # Per-user cooldown, in-flight lock & single-use token guard
│   │   ├── rich_menu.py         # Rich Menu creation, PNG upload & user linking
│   │   └── scheduler.py         # APScheduler jobs + #test13/#test28 alert helpers
│   ├── setup/
│   │   ├── config.py            # Environment variable configuration
│   │   └── database.py          # MongoDB operations & startup indexes
│   ├── ui/
│   │   └── flex_messages.py     # All White–Purple Flex Message builders
│   ├── utils/
│   │   ├── const.py             # Thai month mappings
│   │   ├── date_time.py         # Thai timezone & billing cycle helpers
│   │   ├── slip_token.py        # HMAC-SHA256 slip URL signing & verification
│   │   └── validators.py        # Slip format & billing period validation
│   ├── main.py                  # FastAPI entrypoint & startup/shutdown hooks
│   └── routes.py                # Routes: GET/HEAD /, signed GET /slip/{file_id}, POST /callback
├── assets/
│   ├── default_rich_menu.png    # 2500×843 (2 zones)
│   ├── member_rich_menu.png     # 2500×843 (3 zones)
│   └── admin_rich_menu.png      # 2500×843 (2 zones)
├── tests/
│   ├── test_validators_and_dates.py
│   └── test_flows.py
├── .env                         # Local environment variables (gitignored)
├── .gitignore
├── README.md
├── requirements.txt
└── run.py                       # Local Uvicorn launcher
```

---

## 📊 Database Schema & Indexes (MongoDB `spotify_bot`)

### `users` (Indexes: `user_id`, `is_registered`, `registration_status`)
| Field | Type | Description |
|-------|------|-------------|
| `user_id` | string | LINE User ID |
| `first_name` | string | First name |
| `last_name` | string | Last name |
| `nickname` | string | Nickname (unique, case-insensitive) |
| `tel_number` | string | Phone number (9–10 digits) |
| `email` | string | Email address |
| `is_registered` | boolean | Registration status (`True` once approved) |
| `registration_status` | string | `pending` / `approved` / `rejected` (legacy records without this field default to approved when `is_registered=True`) |
| `registration_requested_at` | datetime | Pending application timestamp |
| `registered_at` | datetime | Registration / approval timestamp |
| `next_due_date` | datetime | Next billing due date (`13 HH:MM:SS` -> `23:59:59`) |
| `last_transaction_id` | string | Latest completed transaction ID |
| `temp_slip_id` | string | Temporary uploaded slip ID (auto-cleared after submit or timeout) |

### `transactions` (Indexes: `(uid, is_deleted, created_at)`, `(status, is_deleted, created_at)`)
| Field | Type | Description |
|-------|------|-------------|
| `_id` | string (UUID) | Transaction ID |
| `uid` | string | LINE User ID |
| `amount` | float | Transfer amount (THB) |
| `cnt_month` | int | Number of months paid |
| `billing` | string | Billing period text |
| `slip_id` | string | Reference to `slips._id` |
| `status` | string | `pending` / `completed` / `rejected` |
| `is_deleted` | boolean | Soft delete flag |
| `created_at` | datetime | Creation timestamp |
| `approved_at` | datetime | Approval timestamp (if completed) |

### `slips`
| Field | Type | Description |
|-------|------|-------------|
| `_id` | ObjectId | Auto-generated slip ID |
| `filename` | string | Original filename |
| `data` | Binary | JPEG image bytes served via signed `GET /slip/{file_id}?token=...` |

### `rich_menus` (Index: `role`)
| Field | Type | Description |
|-------|------|-------------|
| `role` | string | `default` / `member` / `admin` / `_version` |
| `rich_menu_id` | string | LINE Rich Menu ID |
| `version` | string | Stored layout version (`_version` record) |
