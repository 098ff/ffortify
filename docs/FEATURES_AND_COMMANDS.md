# 📱 Features, Rich Menus, Commands & v1 → v2 Changes

[← Back to README](../README.md)

---

## 🎛️ Rich Menus (3 Tiers)

Rich Menus are built at `2500×843 px` in White–Purple card UI and auto-synced via `RICH_MENU_VERSION` in [rich_menu.py](../app/modules/rich_menu.py):

### 1. Default / Unregistered (2 buttons)
- **`ลงทะเบียน`** — Sends the Welcome & Registration Flex card with a `#regis` prefill button.
- **`คำสั่ง`** — Explains the 3-step onboarding process.

### 2. Member / Registered (3 buttons)
- **`ดูรายการ`** — Shows White–Purple Flex status card (next due date, overdue indicator, paid & pending history).
- **`ส่งสลิป`** — Sends payment guide (1. Upload slip image → 2. Submit `#โอน` details).
- **`คำสั่ง`** — Shows Member Help Flex card.

### 3. Admin (2 buttons)
- **`สมาชิก`** — Opens Member Directory Flex card with KPI counts (All / Overdue / Pending; conditional tint when `> 0`) and per-member drill-down (next due amount, latest slip, approve/reject, Soft/Hard delete).
- **`ดูสลิป`** — Opens Slip Center (Carousel of pending slips awaiting review + latest member slips & `#ดูสลิป` lookup shortcut).

---

## ⌨️ Text & Group Commands

### Unregistered & Members
- **Register / Update profile:**
  ```text
  #regis
  สมชาย ใจดี
  ชาย
  0800000000
  example@gmail.com
  ```
  Validates full name, unique case-insensitive nickname, 9–10 digit phone number, and email format (1-on-1 DM only). New registrations enter `pending` status and notify the Admin with an Approve/Reject Flex card before Member access and the Member Rich Menu are enabled. Existing approved members can also use `#regis` to update their profile details.
- **Submit transfer details (after uploading slip photo):**
  ```text
  #โอน
  ชาย
  41.50
  1
  ม.ค. 69
  ```
  Multi-month ranges (e.g., `ม.ค. 69 - มี.ค. 69`) validate against the month count and reject duplicate/overlapping periods or double pending submissions.
- **Summon N'foii (`น้องฝอย` anywhere in message):**
  - **In Group chat:** Replies with Group Summon Flex card and a 1-on-1 DM deep-link button.
  - **In DM:** Sends Member Help Flex (registered) or Welcome Flex (unregistered).

### Admin Only (`ADMIN_USER_ID`)
- `#members` — Plain-text list of all registered members.
- `#check [nickname]` — Quick lookup of a member's next billing date.
- `#ดูสลิป [nickname] [month] [year]` — Retrieve a specific slip image (e.g., `#ดูสลิป ชาย ม.ค. 68`).
- `#ลบประวัติ [nickname]` — Open Delete Confirmation card (Soft Delete or Hard Delete; single-use & expires after 10 minutes).
- `MyID` — Reply with the sender's LINE User ID.
- `MyGroup` — Send current Group ID to Admin's 1-on-1 DM.
- `#test13` — Immediately push the **13th-of-month** reminder to `GROUP_ID_TO_ALERT`.
- `#test28` — Immediately push the **28th-of-month** overdue alert to `GROUP_ID_TO_ALERT` (uses real overdue members if any exist, or sample preview names `["ตัวอย่าง1", "ตัวอย่าง2"]` otherwise).

---

## 🔄 Summary of Changes from v1 → v2

### Removed / Changed from v1 (`main`)
- **Removed duplicate member text triggers:** `"เช็คยอด"`, `"จ่ายเงิน"`, and `"ชำระเงิน"` no longer trigger bot responses; members use Rich Menu buttons (`ดูรายการ`, `ส่งสลิป`) instead.
- **Replaced v1 hero menu (`get_main_menu_flex`) on `"น้องฝอย"`:**
  - *v1:* `msg.startswith("น้องฝอย")` required registration and sent a hero-image menu.
  - *v2:* `"น้องฝอย" in msg` works anywhere in a sentence and replies contextually (Group Summon Flex in groups, Member Help / Welcome Flex in DMs).
- **Removed hardcoded inline Thai copy** from handlers/UI and removed the duplicate `ADMIN_USER_ID` assignment in `config.py`.

### Added in v2 (`feat/v-2`)
- White–Purple Flex UX suite replacing plain-text member lists and single-purpose v1 admin cards.
- 3-tier automated Rich Menu lifecycle + custom White–Purple PNGs (`assets/`) + `nfoii_profile.png`.
- Centralized `app/messages/` namespaces (`CommonMsg`, `OnboardingMsg`, `MemberMsg`, `AdminMsg`, `ValidationMsg`, `RichMenuMsg`, `SchedulerMsg`).
- `RequestGuard` (per-user lock, cooldown, single-use tokens), `start_chat_loading()`, atomic `pending` payment & registration approval/rejection, HMAC-signed `/slip/{file_id}` image URLs, strict Admin role gating on all postback/command actions, batched DB queries + startup indexes, group Flex reminders, and offline unit test suite (`tests/`).
