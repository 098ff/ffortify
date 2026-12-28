# Static messages (no parameters)

_REGIS_FORMAT_GUIDE = (
    "#regis\n"
    "[ชื่อจริง] [นามสกุล]\n"
    "[ชื่อเล่น]\n"
    "[เบอร์โทร]\n"
    "[อีเมล]\n\n"
    "💡 ตัวอย่าง:\n"
    "#regis\n"
    "[REDACTED_NAME]\n"
    "[REDACTED_NICKNAME]\n"
    "[REDACTED_PHONE]\n"
    "[REDACTED_EMAIL]"
)

# --- Follow Welcome ---
FOLLOW_WELCOME = (
    "สวัสดีค่า น้องฝอยพร้อมให้บริการค้าบ 🥸☝🏼\n\n"
    "📝 ลงทะเบียนครั้งแรก คัดลอกข้อความด้านล่างแล้วกรอกข้อมูลส่งกลับมาได้เลยค่ะ:\n\n"
    f"{_REGIS_FORMAT_GUIDE}"
)

# --- Common Postbacks / Member Portal ---
CANCEL_DELETE = "✅ ยกเลิกการลบข้อมูลแล้วค่ะ"
NOT_FOUND_TRANSACTION = "❌ ไม่พบข้อมูลรายการนี้"
REGISTRATION_PROMPT = "⛔️ กรุณาลงทะเบียนก่อนนะคะ"
REGISTRATION_PROMPT_WITH_FORMAT = (
    "⛔️ กรุณาลงทะเบียนก่อนนะคะ\n\n"
    f"{_REGIS_FORMAT_GUIDE}"
)

MEMBER_HELP = (
    "💡 คู่มือใช้งานสำหรับสมาชิก 💡\n\n"
    "🎛️ เมนูด้านล่างกดใช้งานได้เลย:\n"
    "[ ดูรายการ | ส่งสลิป | คำสั่ง ]\n\n"
    "⌨️ คำสั่งพิมพ์ข้อความ:\n\n"
    "• #regis\n"
    "  สมัครสมาชิก (ชื่อ-สกุล, ชื่อเล่น, เบอร์)\n\n"
    "• #โอน\n"
    "  แจ้งโอนเงิน (ต้องส่งรูปสลิปก่อนพิมพ์)\n\n"
    "📌 4 สเต็ปจ่ายเงินง่ายๆ:\n"
    "1️⃣ กดปุ่ม [💸 ส่งสลิป] ในเมนู\n"
    "2️⃣ ส่งรูปสลิปการโอนเงินเข้ามา\n"
    "3️⃣ พิมพ์คำสั่ง #โอน\n"
    "4️⃣ รอแอดมินกดยืนยันยอด ✅"
)

START_PAYMENT = (
    "เข้าสู่โหมดชำระเงินคับ 🧾\n"
    "1. ส่ง \"รูปสลิป\" มาก่อนได้เลย\n"
    "2. แล้วค่อยพิมพ์แจ้งรายละเอียดในขั้นตอนถัดไป!"
)

# --- Admin Area ---
ADMIN_ONLY = "⛔️ คำสั่งนี้สำหรับแอดมินเท่านั้น"
ADMIN_DELETE_MENU_PROMPT = (
    "🗑️ ลบประวัติรายการ\n\n"
    "พิมพ์คำสั่งตามนี้:\n"
    "#ลบประวัติ [ชื่อเล่น]\n\n"
    "ตัวอย่าง:\n"
    "#ลบประวัติ [REDACTED_NICKNAME]"
)

ADMIN_VIEW_SLIP_PROMPT = (
    "🖼️ ดูสลิปรายการ\n\n"
    "พิมพ์คำสั่งตามนี้:\n"
    "#ดูสลิป [ชื่อเล่น] [เดือน] [ปี]\n\n"
    "ตัวอย่าง:\n"
    "#ดูสลิป [REDACTED_NICKNAME] ม.ค. 68"
)

ADMIN_HELP = (
    "👑 คู่มือแอดมิน 👑\n\n"
    "🎛️ เมนูด้านล่างกดเพื่อดู:\n"
    "[ สถานะสมาชิก | ลบประวัติ | ดูสลิป | คำสั่ง ]\n\n"
    "⌨️ หรือพิมพ์คำสั่งตามนี้:\n\n"
    "• #members\n"
    "  ดูรายชื่อสมาชิกทั้งหมด\n\n"
    "• #check [ชื่อ]\n"
    "  เช่น: #check [REDACTED_NICKNAME]\n\n"
    "• #ดูสลิป [ชื่อ] [เดือน] [ปี]\n"
    "  เช่น: #ดูสลิป [REDACTED_NICKNAME] ม.ค. 68\n\n"
    "• #ลบประวัติ [ชื่อ]\n"
    "  เช่น: #ลบประวัติ [REDACTED_NICKNAME]\n\n"
    "💡 เช็ค ID: พิมพ์ MyID, MyGroup"
)

ADMIN_CONFIRM_DELETE_MISSING_DATA = "❌ ข้อมูลไม่ครบ"
REJECT_REPLY = "กดปฏิเสธเรียบร้อย"
REJECT_PUSH_MSG = "❌ ยอดโอนถูกปฏิเสธ (ข้อมูลไม่ถูกต้อง) ทักแชทหาแอดมิน[REDACTED_ADMIN]ได้เลยค่ะ!"

# --- Unregistered UI ---
UNREGISTERED_WELCOME = FOLLOW_WELCOME

UNREGISTERED_HELP = (
    "ℹ️ วิธีการลงทะเบียนใช้งาน\n"
    "1. กดปุ่ม 'ลงทะเบียน' บนเมนูหลัก\n"
    "2. คัดลอกรูปแบบข้อความที่ได้รับ เติมข้อมูลของตนเองให้ถูกต้อง แล้วกดส่งข้อความ\n"
    "3. เมื่อลงทะเบียนสำเร็จ เมนูของคุณจะเปลี่ยนเป็นเมนูสมาชิกปกติโดยอัตโนมัติ เพื่อส่งสลิปและเช็คยอดบิล\n\n"
    "หากลงทะเบียนแล้วเมนูไม่เปลี่ยนแปลง หรือพบปัญหาการใช้งาน กรุณาติดต่อแอดมินโดยตรงค่ะ!"
)

UNREGISTERED_TAP_ALREADY_REGISTERED = "✅ คุณลงทะเบียนเรียบร้อยแล้วค่ะ สามารถใช้งานผ่านเมนูด้านล่างได้เลย 👇🏼"

ADMIN_GROUP_ID_REPLY = "ส่ง ID ไปที่แชทส่วนตัว[REDACTED_NICKNAME]นะ!"
REGISTRATION_ERROR_MISSING_DATA = "ข้อมูลไม่ครบ! พี่ ๆ สามารถดูตัวอย่างการพิมพ์ตามข้างล่างได้เลย 👇🏼"
REGISTRATION_ERROR_NAME_INCOMPLETE = "ฝากพี่ ๆ พิมพ์ 'ชื่อ' และ 'นามสกุล' ให้ครบด้วยน้า (มีเว้นวรรค)"
REGISTRATION_ERROR_INVALID_PHONE = "รูปแบบเบอร์โทรไม่ถูกต้อง (กรุณากรอกตัวเลข 9-10 หลัก)"
REGISTRATION_ERROR_INVALID_EMAIL = "รูปแบบอีเมลไม่ถูกต้อง (ตัวอย่าง: name@gmail.com)"

# --- Slip Validation Errors ---
SLIP_FORMAT_MISSING_DATA = (
    "❌ ข้อมูลไม่ครบถ้วน! กรุณาพิมพ์แยกบรรทัดตามตัวอย่าง:\n\n"
    "#โอน\n[ชื่อเล่น]\n[จำนวนเงิน]\n[จำนวนเดือน]\n[ช่วงเดือน]"
)
SLIP_FORMAT_INVALID_AMOUNT = "❌ 'จำนวนเงิน' ต้องเป็นตัวเลข"
SLIP_FORMAT_NON_POSITIVE_AMOUNT = "❌ 'จำนวนเงิน' ต้องมากกว่า 0 บาท"
SLIP_FORMAT_INVALID_MONTHS = "❌ 'จำนวนเดือน' ต้องเป็นตัวเลขจำนวนเต็ม"
SLIP_FORMAT_NON_POSITIVE_MONTHS = "❌ 'จำนวนเดือน' ต้องมากกว่า 0 เดือน"
SLIP_SUBMISSION_PENDING_EXISTS = "⏳ คุณมีรายการแจ้งโอนที่รอแอดมินตรวจสอบอยู่แล้ว กรุณารอสักครู่ค่ะ"

SLIP_SUBMISSION_FLOW_STEP2 = (
    "ได้รับสลิปแล้วค่ะ 📥\n\n"
    "พิมพ์รายละเอียด **แยกบรรทัด** ตามนี้นะคะ:\n\n"
    "#โอน\n"
    "[ชื่อเล่น]\n"
    "[จำนวนเงิน]\n"
    "[จำนวนเดือน]\n"
    "[ช่วงเดือน]\n\n"
    "ตัวอย่าง:\n"
    "#โอน\n"
    "[REDACTED_NICKNAME]\n"
    "41.50\n"
    "2\n"
    "ธ.ค. 68 - ม.ค. 69"
)

SLIP_SAVE_ERROR = "เกิดข้อผิดพลาดในการบันทึกรูป ลองใหม่อีกครั้งนะคะ"
USER_NOT_FOUND = "❌ ไม่พบข้อมูล"
SLIP_SUBMISSION_NICKNAME_MISMATCH = "❌ ชื่อเล่นไม่ถูกต้อง (ไม่ตรงกับที่ลงทะเบียนไว้)"
SLIP_SUBMISSION_INVALID_DATE = "❌ รูปแบบเดือนไม่ถูกต้อง (เช่น 'ม.ค. 68' หรือ 'ม.ค. 68 - มี.ค. 68')"
SLIP_SUBMISSION_MISSING_IMAGE = "⚠️ ไม่พบรูปสลิป! ส่งรูปมาก่อนนะคะ"
SLIP_SUBMISSION_SUCCESS = "✅ น้องฝอยบันทึกข้อมูลเรียบร้อยค่ะ! รอแอดมิน[REDACTED_ADMIN]ตรวจสอบนะคะ ⏳\n\nขอบคุณที่ใช้บริการค้าบ 🤓🫶🏼"
SLIP_SUBMISSION_SYSTEM_ERROR = "ระบบขัดข้อง ลองใหม่อีกครั้งนะคะ"

ADMIN_VIEW_SLIP_USAGE_ERROR = (
    "❌ กรุณาระบุข้อมูลให้ครบ!\n\n"
    "รูปแบบ: #ดูสลิป [ชื่อเล่น] [เดือน] [ปี]\n"
    "ตัวอย่าง: #ดูสลิป [REDACTED_NICKNAME] ม.ค. 68"
)

ADMIN_VIEW_SLIP_FORMAT_ERROR = "❌ รูปแบบเดือน/ปีไม่ถูกต้อง!\nตัวอย่าง: ม.ค. 68, ก.พ. 69"
ADMIN_VIEW_SLIP_INVALID_MONTH = "❌ เดือนที่ระบุไม่ถูกต้อง"
ADMIN_VIEW_SLIP_NO_SLIP = "❌ พบรายการแต่ไม่มีรูปสลิปในระบบ"
ADMIN_VIEW_SLIP_SYSTEM_ERROR = "ระบบขัดข้อง ลองใหม่อีกครั้งค่ะ"

ADMIN_DELETE_USAGE_ERROR = (
    "❌ กรุณาระบุชื่อเล่นสมาชิก!\n\n"
    "รูปแบบ: #ลบประวัติ [ชื่อเล่น]\n"
    "ตัวอย่าง: #ลบประวัติ [REDACTED_NICKNAME]"
)
ADMIN_DELETE_SYSTEM_ERROR = "ระบบขัดข้อง ลองใหม่อีกครั้งค่ะ"

ADMIN_CHECK_USAGE_ERROR = "❌ คำสั่งผิด! ตัวอย่าง: #check [REDACTED_NICKNAME]"

REQUIRE_REGISTRATION_PROMPT = (
    "⛔️ พี่ ๆ ลงทะเบียนกับน้องฝอยก่อนน้า\n\n"
    "พิมพ์ตามรูปแบบนี้นะคับ:\n"
    f"{_REGIS_FORMAT_GUIDE}"
)

# --- Scheduler ---
MONTHLY_REMINDER_MSG = "📢 แจ้งเตือน: วันที่ 13 แล้ว พี่ ๆ อย่าลืมจ่ายค่า Spotify น้า"
