# 🤖 ffortify (N'foii Spotify Bot)

**N'foii (น้องฝอย)** is a LINE Messaging API Chatbot built with Python (**FastAPI**, **MongoDB**, **APScheduler**) to manage shared Spotify Family memberships, verify payment slips, automate billing reminders, and manage members via **White–Purple Flex Messages** and **role-based Rich Menus**.

---

## ✨ Highlights

- **3-Tier Rich Menus:** Auto-linked for Default (`ลงทะเบียน | คำสั่ง`), Member (`ดูรายการ | ส่งสลิป | คำสั่ง`), and Admin (`สมาชิก | ดูสลิป`).
- **White–Purple Flex UI:** Interactive member directory, slip approval cards, payment guides, and group alerts.
- **Automated Reminders:** Group reminders on the **13th** (`09:00`) and overdue checks on the **28th** (`18:00`, `Asia/Bangkok`), plus hourly stale-slip cleanup.
- **Reliable & Guarded:** Native typing/loading indicator, duplicate-tap debounce, atomic slip approval, and 10-minute single-use delete confirmations.

---

## ⚙️ Local Quick Start

1. **Clone & enter the project**
   ```bash
   git clone https://github.com/098ff/ffortify.git
   cd ffortify
   ```

2. **Create a virtual environment & install dependencies**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Create `.env` in the project root**
   ```env
   PORT=8000
   CHANNEL_ACCESS_TOKEN=your_line_channel_access_token
   CHANNEL_SECRET=your_line_channel_secret
   MONGO_URI=your_mongodb_connection_string
   BASE_URL=https://your-ngrok-or-render-url
   ADMIN_USER_ID=your_line_user_id
   GROUP_ID_TO_ALERT=your_group_id
   LINE_BOT_BASIC_ID=@your_bot_basic_id
   SLIP_TIMEOUT_HOURS=1
   ```
   > Need help finding any of these values? See **[Environment & Deployment Guide](docs/SETUP_ENV.md)**.

4. **Run the server**
   ```bash
   python run.py
   ```
   Or with Uvicorn directly:
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

5. **Expose localhost for LINE webhook testing (optional)**
   ```bash
   ngrok http 8000
   ```
   Set `BASE_URL` in `.env` to the Ngrok HTTPS URL, and set LINE Webhook URL to `https://<your-ngrok-domain>/callback`.

---

## 🧪 Run Tests

```bash
./venv/bin/python -m compileall -q app tests
./venv/bin/python -m unittest discover -s tests -v
```

---

## 📚 Detailed Documentation

| Guide | What's Inside |
|---|---|
| 🛠️ **[Environment, LINE Setup & Render Deploy](docs/SETUP_ENV.md)** | Step-by-step guide to obtain all `.env` keys, configure LINE OA Manager, expose Ngrok, and deploy to Render + UptimeRobot. |
| 📱 **[Features, Commands & v1 → v2 Changes](docs/FEATURES_AND_COMMANDS.md)** | Rich Menus, Member/Group/Admin workflows, `#test13`/`#test28` test commands, and differences from v1. |
| 🗂️ **[Architecture & Database Schema](docs/ARCHITECTURE.md)** | Project folder tree, `app/messages/` structure, concurrency guards, and MongoDB collections & indexes. |

---

## 🛠️ Tech Stack

- **Backend:** Python 3, FastAPI, Uvicorn
- **Database:** MongoDB Atlas (`pymongo`, `dnspython`)
- **Messaging:** LINE Messaging API (`line-bot-sdk`, `requests`)
- **Scheduler:** APScheduler (`Asia/Bangkok`)
