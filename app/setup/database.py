import re
from datetime import datetime, timedelta
from pymongo import MongoClient
import bson.binary
from bson.objectid import ObjectId

from app.setup.config import Config
from app.utils.date_time import get_thai_time

# -------------------------------
# Database Connection
# -------------------------------
client = MongoClient(Config.MONGO_URI)
db = client["spotify_bot"] 

# Collections
users_col = db["users"]
transactions_col = db["transactions"]
slips_col = db["slips"]

APPROVED_USER_FILTER = {
    "is_registered": True,
    "registration_status": {"$nin": ["pending", "rejected"]},
}


def ensure_indexes():
    """Create MongoDB indexes so lookups and status dashboards stay fast."""
    users_col.create_index("user_id")
    users_col.create_index("is_registered")
    users_col.create_index("registration_status")
    transactions_col.create_index([("uid", 1), ("is_deleted", 1), ("created_at", -1)])
    transactions_col.create_index([("status", 1), ("is_deleted", 1), ("created_at", -1)])
    db["rich_menus"].create_index("role")


# -------------------------------
# User Functions
# -------------------------------

def is_user_approved(user) -> bool:
    """
    Return True if user is approved (including legacy records with is_registered=True
    and no registration_status field).
    """
    return (
        user is not None
        and user.get("is_registered") is True
        and user.get("registration_status") not in ("pending", "rejected")
    )


def get_registration_status(user_id) -> str:
    """Return 'approved', 'pending', 'rejected', or 'unregistered'."""
    user = users_col.find_one({"user_id": user_id})
    if not user:
        return "unregistered"
    if is_user_approved(user):
        return "approved"
    reg_status = user.get("registration_status")
    if reg_status in ("pending", "rejected"):
        return reg_status
    return "unregistered"


def check_nickname_available(nickname, user_id):
    """
    เช็คว่าชื่อเล่นว่างไหม (Case Insensitive)
    True = ว่าง / เป็นชื่อเดิมตัวเอง
    False = มีคนอื่นใช้แล้ว (ไม่รวมคำขอที่ถูกปฏิเสธ)
    """
    existing_user = users_col.find_one({
        "nickname": {"$regex": f"^{re.escape(nickname)}$", "$options": "i"},
        "user_id": {"$ne": user_id},
        "registration_status": {"$ne": "rejected"},
    })
    return existing_user is None


def request_registration(user_id, firstname, lastname, nickname, tel, email):
    """บันทึกคำขอลงทะเบียนในสถานะรออนุมัติจากแอดมิน"""
    users_col.update_one(
        {"user_id": user_id},
        {"$set": {
            "first_name": firstname,
            "last_name": lastname,
            "nickname": nickname,
            "tel_number": tel,
            "email": email,
            "is_registered": False,
            "registration_status": "pending",
            "registration_requested_at": datetime.now(),
        }},
        upsert=True,
    )


def register_user(user_id, firstname, lastname, nickname, tel, email):
    """ลงทะเบียน/อัปเดตข้อมูลผู้ใช้ที่อนุมัติแล้ว"""
    users_col.update_one(
        {"user_id": user_id},
        {"$set": {
            "first_name": firstname,
            "last_name": lastname,
            "nickname": nickname,
            "tel_number": tel,
            "email": email,
            "is_registered": True,
            "registration_status": "approved",
            "registered_at": datetime.now(),
        }},
        upsert=True,
    )


def approve_registration(user_id) -> bool:
    """Atomically approve a pending registration request. Returns True if claimed."""
    now = datetime.now()
    result = users_col.update_one(
        {"user_id": user_id, "registration_status": "pending"},
        {"$set": {
            "is_registered": True,
            "registration_status": "approved",
            "registered_at": now,
            "approved_at": now,
        }},
    )
    return result.modified_count > 0


def reject_registration(user_id) -> bool:
    """Atomically reject a pending registration request. Returns True if claimed."""
    result = users_col.update_one(
        {"user_id": user_id, "registration_status": "pending"},
        {"$set": {
            "is_registered": False,
            "registration_status": "rejected",
            "rejected_at": datetime.now(),
        }},
    )
    return result.modified_count > 0


def get_pending_registrations():
    """ดึงคำขอลงทะเบียนที่รอแอดมินอนุมัติทั้งหมด"""
    return list(users_col.find(
        {"registration_status": "pending"},
        sort=[("registration_requested_at", 1)],
    ))


def check_is_registered(user_id):
    """เช็คว่าผู้ใช้ลงทะเบียนและได้รับการอนุมัติแล้วหรือยัง"""
    user = users_col.find_one({"user_id": user_id})
    return is_user_approved(user)


def get_user(user_id):
    """ดึงข้อมูล User"""
    return users_col.find_one({"user_id": user_id})


def get_all_users():
    """ดึง User ทั้งหมด (ใช้กับ Scheduler)"""
    return users_col.find()


def find_users_by_nickname(nickname):
    """ค้นหา User จากชื่อเล่น (Admin)"""
    regex_query = {"$regex": f"^{re.escape(nickname)}$", "$options": "i"}
    return list(users_col.find({"nickname": regex_query}))


def update_user_payment(user_id, tx_id, new_due_date):
    """อัปเดตวันครบกำหนดชำระ"""
    users_col.update_one(
        {"user_id": user_id},
        {"$set": {
            "next_due_date": new_due_date,
            "last_transaction_id": tx_id
        }}
    )

# -------------------------------
# Transaction Functions
# -------------------------------

def create_transaction(tx_id, user_id, amount, months, billing, slip_id=None):
    """สร้าง Transaction (Lean schema)"""
    data = {
        "_id": tx_id,
        "uid": user_id,
        "amount": amount,
        "cnt_month": months,
        "billing": billing,
        "slip_id": slip_id,
        "status": "pending",
        "is_deleted": False,
        "created_at": datetime.now()
    }
    transactions_col.insert_one(data)


def get_transaction(tx_id):
    return transactions_col.find_one({"_id": tx_id, "is_deleted": {"$ne": True}})


def complete_transaction(tx_id):
    """Atomically transition a pending transaction to completed. Returns True if claimed."""
    result = transactions_col.update_one(
        {"_id": tx_id, "status": "pending", "is_deleted": {"$ne": True}},
        {"$set": {
            "status": "completed",
            "approved_at": datetime.now()
        }}
    )
    return result.modified_count > 0


def reject_transaction(tx_id):
    """Atomically transition a pending transaction to rejected. Returns True if claimed."""
    result = transactions_col.update_one(
        {"_id": tx_id, "status": "pending", "is_deleted": {"$ne": True}},
        {"$set": {
            "status": "rejected",
            "rejected_at": datetime.now()
        }}
    )
    return result.modified_count > 0


def get_user_transactions(user_id):
    """
    ดึง Transaction ทั้งหมดของ User (ไม่รวม soft-deleted)
    เรียงจากใหม่ -> เก่า
    เฉพาะ user ของตัวเองเท่านั้น (security)
    """
    return list(transactions_col.find(
        {"uid": user_id, "is_deleted": {"$ne": True}},
        sort=[("created_at", -1)]
    ))


def has_pending_transaction(user_id):
    """เช็คว่ามี Transaction สถานะ pending ค้างอยู่หรือไม่"""
    return transactions_col.find_one({
        "uid": user_id,
        "status": "pending",
        "is_deleted": {"$ne": True}
    }) is not None


def get_all_registered_users():
    """ดึง User ที่ลงทะเบียนและได้รับการอนุมัติแล้วทั้งหมด"""
    return list(users_col.find(APPROVED_USER_FILTER))


def get_all_member_statuses():
    """
    ดึงสถานะสมาชิกทุกคน พร้อมข้อมูลการจ่ายล่าสุด (2 queries รวม แทน N+1)
    Returns: list of dicts with user info + latest transaction info
    """
    members = list(users_col.find(APPROVED_USER_FILTER))
    all_txs = list(transactions_col.find(
        {"is_deleted": {"$ne": True}},
        sort=[("created_at", -1)]
    ))

    most_recent_by_uid = {}
    latest_completed_by_uid = {}
    has_pending_by_uid = {}

    for tx in all_txs:
        uid = tx.get("uid")
        if not uid:
            continue
        if uid not in most_recent_by_uid:
            most_recent_by_uid[uid] = tx
        status = tx.get("status")
        if status == "pending":
            has_pending_by_uid[uid] = True
        elif status == "completed":
            prev = latest_completed_by_uid.get(uid)
            prev_dt = (prev.get("approved_at") or datetime.min) if prev else datetime.min
            curr_dt = tx.get("approved_at") or datetime.min
            if prev is None or curr_dt > prev_dt:
                latest_completed_by_uid[uid] = tx

    now = get_thai_time().replace(tzinfo=None)
    result = []

    for member in members:
        user_id = member.get("user_id")
        nickname = member.get("nickname", "ไม่ทราบ")
        first_name = member.get("first_name", "")
        next_due = member.get("next_due_date")

        latest_tx = latest_completed_by_uid.get(user_id)
        most_recent_tx = most_recent_by_uid.get(user_id)
        last_paid_date = latest_tx.get("approved_at") if latest_tx else None

        # เช็คว่า overdue หรือไม่ (อ้างอิงเวลาไทย UTC+7)
        is_overdue = bool(next_due and next_due <= now)

        result.append({
            "user_id": user_id,
            "first_name": first_name,
            "last_name": member.get("last_name", ""),
            "nickname": nickname,
            "tel_number": member.get("tel_number", ""),
            "email": member.get("email", ""),
            "next_due_date": next_due,
            "next_amount": Config.MONTHLY_PRICE,
            "last_paid_date": last_paid_date,
            "is_overdue": is_overdue,
            "has_pending": bool(has_pending_by_uid.get(user_id)),
            "billing": latest_tx.get("billing", "-") if latest_tx else "-",
            "latest_tx": most_recent_tx,
            "latest_slip_id": most_recent_tx.get("slip_id") if most_recent_tx else None,
        })

    return result


def update_user_profile(user_id, first_name=None, last_name=None, nickname=None, tel=None, email=None, next_due_date=None):
    """อัปเดตข้อมูลโปรไฟล์หรือวันครบกำหนดชำระของสมาชิก"""
    updates = {}
    if first_name is not None:
        updates["first_name"] = first_name
    if last_name is not None:
        updates["last_name"] = last_name
    if nickname is not None:
        updates["nickname"] = nickname
    if tel is not None:
        updates["tel_number"] = tel
    if email is not None:
        updates["email"] = email
    if next_due_date is not None:
        updates["next_due_date"] = next_due_date

    if updates:
        users_col.update_one({"user_id": user_id}, {"$set": updates})


def get_slips_archive(nickname=None, status=None):
    """ดึงรายการธุรกรรมและสลิปทั้งหมด (ไม่รวม soft-deleted) สำหรับหน้า Admin ดูสลิป"""
    query = {"is_deleted": {"$ne": True}}
    if status and status != "all":
        query["status"] = status

    txs = list(transactions_col.find(query, sort=[("created_at", -1)]))
    users_by_id = {
        u.get("user_id"): u
        for u in users_col.find(APPROVED_USER_FILTER)
    }

    items = []
    q_nick = nickname.strip().lower() if nickname else ""
    for tx in txs:
        uid = tx.get("uid")
        user = users_by_id.get(uid, {})
        u_nick = user.get("nickname", "ไม่ทราบ")
        u_fname = user.get("first_name", "")
        if q_nick and q_nick not in u_nick.lower() and q_nick not in u_fname.lower():
            continue
        items.append({
            "tx_id": str(tx.get("_id")),
            "user_id": uid,
            "nickname": u_nick,
            "first_name": u_fname,
            "amount": tx.get("amount", 0),
            "cnt_month": tx.get("cnt_month", 1),
            "billing": tx.get("billing", "-"),
            "status": tx.get("status", "pending"),
            "slip_id": tx.get("slip_id"),
            "created_at": tx.get("created_at"),
            "approved_at": tx.get("approved_at"),
        })

    return items


def soft_delete_transactions(user_id):
    """Soft Delete - mark all transactions of a user as deleted"""
    result = transactions_col.update_many(
        {"uid": user_id, "is_deleted": {"$ne": True}},
        {"$set": {
            "is_deleted": True,
            "deleted_at": datetime.now()
        }}
    )
    # Clear user's cached next_due_date so status updates immediately
    users_col.update_one(
        {"user_id": user_id},
        {"$unset": {
            "next_due_date": "",
            "last_transaction_id": ""
        }}
    )
    return result.modified_count


def hard_delete_transactions(user_id):
    """Hard Delete - permanently remove all transactions (and associated slips) of a user from MongoDB"""
    txs = list(transactions_col.find({"uid": user_id}, {"slip_id": 1}))
    for tx in txs:
        slip_id = tx.get("slip_id")
        if slip_id:
            delete_file_from_storage(slip_id)

    result = transactions_col.delete_many({"uid": user_id})
    # Clear user's cached next_due_date so status updates immediately
    users_col.update_one(
        {"user_id": user_id},
        {"$unset": {
            "next_due_date": "",
            "last_transaction_id": ""
        }}
    )
    return result.deleted_count


def get_transaction_slip_by_details(nickname, month, year):
    """
    ค้นหาสลิป Transaction จาก ชื่อเล่น, เดือน, ปี (รองรับการจ่ายแบบเหมาหลายเดือน)
    Returns: slip file_doc or None, status_code
    """
    # หา user จาก nickname
    user = users_col.find_one({
        "nickname": {"$regex": f"^{re.escape(nickname)}$", "$options": "i"},
        **APPROVED_USER_FILTER,
    })
    if not user:
        return None, "not_found_user"

    user_id = user.get("user_id")

    # ดึง transaction ที่สำเร็จทั้งหมดของผู้ใช้
    transactions = list(transactions_col.find({
        "uid": user_id,
        "status": "completed",
        "is_deleted": {"$ne": True}
    }, sort=[("created_at", -1)]))

    if not transactions:
        return None, "not_found_tx"

    from app.utils.date_time import parse_month_year

    # กรองหา transaction ที่ครอบคลุมเดือนและปีที่ต้องการ
    matching_tx = None
    for tx in transactions:
        billing_str = tx.get("billing", "")
        cnt_month = int(tx.get("cnt_month", 1))
        
        # ล้างช่องว่างและแปลงคำเชื่อม
        clean_txt = billing_str.replace("ถึง", "-").replace(" ", "")
        start_str = clean_txt.split("-")[0]
        
        parsed = parse_month_year(start_str)
        if not parsed:
            continue
            
        start_month, start_year = parsed
        
        # ตรวจสอบว่า target อยู่ในครอบคลุมของช่วงเดือนนี้หรือไม่
        is_match = False
        for i in range(cnt_month):
            current_m = start_month + i
            y_offset = (current_m - 1) // 12
            m_val = (current_m - 1) % 12 + 1
            y_val = start_year + y_offset
            if m_val == month and y_val == year:
                is_match = True
                break
                
        if is_match:
            matching_tx = tx
            break

    if not matching_tx:
        return None, "not_found_tx"

    slip_id = matching_tx.get("slip_id")
    if not slip_id:
        return None, "not_found_slip"

    try:
        slip = slips_col.find_one({"_id": ObjectId(slip_id)})
        if slip:
            return slip, "found"
    except Exception:
        pass

    return None, "not_found_slip"


# -------------------------------
# Slip (Image) Functions
# -------------------------------

def save_temp_slip_id(user_id, file_id):
    users_col.update_one(
        {"user_id": user_id},
        {"$set": {
            "temp_slip_id": file_id,
            "slip_uploaded_at": datetime.now()
        }}
    )


def save_slip_image(file_stream, filename):
    file_bytes = file_stream.read()
    file_doc = {
        "filename": filename,
        "data": bson.binary.Binary(file_bytes),
        "created_at": datetime.now()
    }
    result = slips_col.insert_one(file_doc)
    return str(result.inserted_id)


def get_slip_image(file_id):
    try:
        return slips_col.find_one({"_id": ObjectId(file_id)})
    except Exception:
        return None


def delete_file_from_storage(file_id):
    """
    ลบไฟล์จริง 
    """
    try:
        slips_col.delete_one({"_id": ObjectId(file_id)})
    except Exception as e:
        print(f"Error deleting file {file_id}: {e}")


def cleanup_expired_slips():
    """ลบสลิปที่ค้างเกินเวลาที่กำหนด"""
    timeout_hours = Config.SLIP_TIMEOUT_HOURS
    cutoff_time = datetime.now() - timedelta(hours=timeout_hours)

    expired_users = users_col.find({
        "temp_slip_id": {"$exists": True},
        "slip_uploaded_at": {"$lt": cutoff_time}
    })

    count = 0
    for user in expired_users:
        file_id = user.get("temp_slip_id")
        if file_id:
            delete_file_from_storage(file_id)
            users_col.update_one(
                {"_id": user["_id"]},
                {"$unset": {
                    "temp_slip_id": "",
                    "slip_uploaded_at": ""
                }}
            )
            count += 1

    if count > 0:
        print(f"🧹 Cleaned up {count} expired slips.")
