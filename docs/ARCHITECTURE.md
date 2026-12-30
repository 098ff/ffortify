# 🗂️ Architecture & MongoDB Schema

[← Back to README](../README.md)

---

## 📂 Project Structure

```text
ffortify/
├── app/
│   ├── messages/                # Centralized Bot Copy (Class Namespaces by Role)
│   │   ├── __init__.py          # Exports *Msg classes
│   │   ├── common.py            # CommonMsg: brand, status badges, generic errors
│   │   ├── onboarding.py        # OnboardingMsg: welcome, #regis guide, group summon
│   │   ├── member.py            # MemberMsg: member status, #โอน & notifications
│   │   ├── admin.py             # AdminMsg: member directory, slip center, delete & #test13/#test28
│   │   ├── validation.py        # ValidationMsg: input & format errors
│   │   ├── rich_menu.py         # RichMenuMsg: menu names, chat bars & displayText
│   │   └── scheduler.py         # SchedulerMsg: automated reminder & overdue copy
│   ├── modules/
│   │   ├── handlers/            # LINE Event Handlers
│   │   │   ├── __init__.py
│   │   │   ├── follows.py       # FollowEvent: Welcome Flex + Rich Menu linking
│   │   │   ├── messages.py      # MessageEvent: text/image handling + RequestGuard
│   │   │   └── postbacks.py     # PostbackEvent: Rich Menu, approvals, deletes
│   │   ├── line_api.py          # LineBotApi, WebhookHandler & start_chat_loading()
│   │   ├── payment_service.py   # Atomic approve/reject transaction helpers
│   │   ├── request_guard.py     # In-flight lock, cooldown & single-use token guard
│   │   ├── rich_menu.py         # Rich Menu creation, PNG upload & user linking
│   │   └── scheduler.py         # APScheduler jobs (day 13, day 28, hourly cleanup)
│   ├── setup/
│   │   ├── config.py            # Environment config (Config)
│   │   └── database.py          # MongoDB CRUD, aggregations & ensure_indexes()
│   ├── ui/
│   │   └── flex_messages.py     # All White–Purple Flex Message builders
│   ├── utils/
│   │   ├── const.py             # Thai month mappings
│   │   ├── date_time.py         # Thai timezone & billing cycle helpers
│   │   ├── slip_token.py        # HMAC-SHA256 slip URL signing & verification
│   │   └── validators.py        # Slip & billing period validators
│   ├── main.py                  # FastAPI entrypoint & startup/shutdown hooks
│   └── routes.py                # GET/HEAD /, signed GET /slip/{file_id}, POST /callback
├── assets/
│   ├── default_rich_menu.png    # 2500×843 PNG (2 zones)
│   ├── member_rich_menu.png     # 2500×843 PNG (3 zones)
│   ├── admin_rich_menu.png      # 2500×843 PNG (2 zones)
│   └── nfoii_profile.png        # 1024×1024 LINE OA mascot avatar
├── docs/                        # Detailed project documentation
├── tests/
│   ├── test_validators_and_dates.py
│   └── test_flows.py
├── requirements.txt
└── run.py
```

---

## 📊 MongoDB Schema (`spotify_bot`)

### `users` (Indexes: `user_id`, `is_registered`, `registration_status`)
| Field | Type | Description |
|---|---|---|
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
| `next_due_date` | datetime | Next due date (`13 HH:MM:SS` → `23:59:59`) |
| `last_transaction_id` | string | Latest completed transaction ID |
| `temp_slip_id` | string | Temporary uploaded slip ID (auto-cleared) |

### `transactions` (Indexes: `(uid, is_deleted, created_at)`, `(status, is_deleted, created_at)`)
| Field | Type | Description |
|---|---|---|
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
|---|---|---|
| `_id` | ObjectId | Auto-generated slip ID |
| `filename` | string | Original filename |
| `data` | Binary | JPEG image bytes served via signed `GET /slip/{file_id}?token=...` |

### `rich_menus` (Index: `role`)
| Field | Type | Description |
|---|---|---|
| `role` | string | `default` / `member` / `admin` / `_version` |
| `rich_menu_id` | string | LINE Rich Menu ID |
| `version` | string | Stored layout version (`_version` record) |
