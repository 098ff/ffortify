class OnboardingMsg:
    """Messages & Flex labels for unregistered / onboarding users."""

    REGIS_FORMAT_GUIDE = (
        "#regis\n"
        "[ชื่อจริง] [นามสกุล]\n"
        "[ชื่อเล่น]\n"
        "[เบอร์โทร]\n"
        "[อีเมล]\n\n"
        "💡 ตัวอย่าง:\n"
        "#regis\n"
        "สมชาย ใจดี\n"
        "ชาย\n"
        "0800000000\n"
        "example@gmail.com"
    )
    REGIS_PREFILL = "#regis\n[ชื่อจริง] [นามสกุล]\n[ชื่อเล่น]\n[เบอร์โทร]\n[อีเมล]"
    REGIS_EXAMPLE_HEADER = "ตัวอย่างการพิมพ์สมัครสมาชิก:"
    REGIS_EXAMPLE_BODY = (
        "#regis\n"
        "สมชาย ใจดี\n"
        "ชาย\n"
        "0800000000\n"
        "example@gmail.com"
    )

    WELCOME_TITLE = "ลงทะเบียนสมาชิกครั้งแรก"
    WELCOME_DESC = "กดปุ่มด้านล่าง แล้วกรอกชื่อ ชื่อเล่น เบอร์โทร และอีเมลส่งกลับมาได้เลยค่ะ"
    WELCOME_ALT_TEXT = "ลงทะเบียนสมาชิก Spotify 🎧"
    WELCOME_TEXT = (
        "สวัสดีค่า น้องฝอยพร้อมดูแลแล้วนะคะ 🥸\n\n"
        "📝 ลงทะเบียนครั้งแรก คัดลอกข้อความด้านล่างแล้วกรอกข้อมูลส่งกลับมาได้เลยค่ะ:\n\n"
        f"{REGIS_FORMAT_GUIDE}"
    )
    REGIS_FLEX_ALT_TEXT = "ลงทะเบียนสมาชิก Spotify"

    # Onboarding help card
    HELP_BADGE = "วิธีสมัครสมาชิก"
    HELP_TITLE = "สมัครง่าย ๆ ใน 3 ขั้นตอน"
    HELP_STEPS = (
        "1️⃣ กดปุ่ม 'สมัครสมาชิก' ด้านล่าง",
        "2️⃣ กรอกชื่อ ชื่อเล่น เบอร์ อีเมล แล้วกดส่ง",
        "3️⃣ รอแอดมินอนุมัติ แล้วเมนูจะเปลี่ยนเป็นเมนูสมาชิกอัตโนมัติ",
    )
    HELP_FOOTER_NOTE = "หากแอดมินอนุมัติแล้วเมนูยังไม่เปลี่ยน ติดต่อแอดมินได้เลยนะคะ"
    HELP_ALT_TEXT = "วิธีใช้งานและลงทะเบียน"
    HELP_TEXT = (
        "ℹ️ วิธีลงทะเบียนใช้งาน\n"
        "1. กดปุ่ม 'ลงทะเบียน' บนเมนูหลัก\n"
        "2. กรอกข้อมูลส่วนตัวให้ครบ แล้วกดส่งข้อความ\n"
        "3. รอแอดมินตรวจสอบและอนุมัติ จากนั้นเมนูจะเปลี่ยนเป็นเมนูสมาชิกโดยอัตโนมัติค่ะ\n\n"
        "หากแอดมินอนุมัติแล้วเมนูยังไม่เปลี่ยน ติดต่อแอดมินได้เลยนะคะ"
    )

    # Prompts & confirmations
    PROMPT_SIMPLE = "⛔️ กรุณาลงทะเบียนก่อนใช้งานนะคะ"
    PROMPT_WITH_FORMAT = (
        "⛔️ กรุณาลงทะเบียนก่อนใช้งานนะคะ\n\n"
        f"{REGIS_FORMAT_GUIDE}"
    )
    REQUIRE_PROMPT = (
        "⛔️ รบกวนลงทะเบียนกับน้องฝอยก่อนนะคะ\n\n"
        "พิมพ์ตามรูปแบบนี้ได้เลยค่ะ:\n"
        f"{REGIS_FORMAT_GUIDE}"
    )
    ALREADY_REGISTERED = "✅ ลงทะเบียนเรียบร้อยแล้วค่ะ สามารถใช้งานผ่านเมนูด้านล่างได้เลยนะคะ 👇🏼"
    REGIS_ALREADY_PENDING = "⏳ คำขอสมัครสมาชิกของพี่กำลังรอแอดมินตรวจสอบและอนุมัติอยู่นะคะ รอสักครู่น้า"
    REGISTRATION_REJECTED_PUSH = "❌ คำขอสมัครสมาชิกยังไม่ผ่านการอนุมัตินะคะ หากมีข้อสงสัยติดต่อแอดมินได้เลยค่ะ"

    # UI Buttons
    BTN_REGISTER = "📝 สมัครสมาชิก (#regis)"
    BTN_REGISTER_NOW = "📝 สมัครสมาชิกเลย"
    BTN_HELP = "❓ วิธีใช้งาน"

    # Group / DM summon ("น้องฝอย")
    SUMMON_BADGE = "N'FOII SPOTIFY BOT"
    SUMMON_TITLE = "สวัสดีค่า น้องฝอยมาแล้วนะคะ 🥸"
    SUMMON_GROUP_DESC = "เพื่อความเป็นส่วนตัว กดปุ่มด้านล่างเพื่อเปิดแชทส่วนตัวกับน้องฝอยได้เลยค่ะ"
    SUMMON_ALT_TEXT = "น้องฝอยมาแล้วค่า!"
    BTN_OPEN_DM = "💬 เปิดแชทส่วนตัว"

    @staticmethod
    def registration_pending(nickname: str, email: str) -> str:
        return (
            f"⏳ น้องฝอยได้รับคำขอสมัครสมาชิกของพี่ {nickname} ({email}) แล้วนะคะ\n"
            f"กรุณารอแอดมินตรวจสอบและอนุมัติก่อนเริ่มใช้งานน้า"
        )

    @staticmethod
    def registration_approved_push(nickname: str) -> str:
        return (
            f"✅ แอดมินอนุมัติการสมัครสมาชิกของพี่ {nickname} เรียบร้อยแล้วค่า!\n\n"
            f"น้องฝอยพร้อมดูแลแล้วนะคะ 🥸\n"
            f"กดเมนูด้านล่างเพื่อเริ่มใช้งานได้เลยค่า 👇🏼"
        )

    @staticmethod
    def registration_updated(nickname: str, email: str) -> str:
        return (
            f"✅ อัปเดตข้อมูลสมาชิกของพี่ {nickname} ({email}) เรียบร้อยแล้วค่ะ!"
        )

    @staticmethod
    def registration_success(nickname: str, email: str) -> str:
        return (
            f"✅ ลงทะเบียนสำเร็จแล้วค่ะ!\n"
            f"ยินดีต้อนรับพี่ {nickname} ({email}) นะคะ\n\n"
            f"น้องฝอยพร้อมดูแลแล้วค่า 🥸\n"
            f"กดเมนูด้านล่างเพื่อเริ่มใช้งานได้เลยนะคะ 👇🏼"
        )
