import re
from app.utils.const import MONTH_MAP
from app.utils.date_time import parse_month_year
from app.messages.no_param import (
    SLIP_FORMAT_MISSING_DATA,
    SLIP_FORMAT_INVALID_AMOUNT,
    SLIP_FORMAT_NON_POSITIVE_AMOUNT,
    SLIP_FORMAT_INVALID_MONTHS,
    SLIP_FORMAT_NON_POSITIVE_MONTHS,
)
from app.messages.with_param import (
    slip_billing_month_mismatch,
    slip_billing_unclear,
)

def validate_billing_period(billing_str, expected_months):
    """เช็คว่าจำนวนเดือนในข้อความ ตรงกับตัวเลขที่แจ้งไหม"""
    if "-" in billing_str or "ถึง" in billing_str:
        parts = re.split(r'\s*-\s*|\s*ถึง\s*', billing_str)
        if len(parts) >= 2:
            start_data = parse_month_year(parts[0])
            end_data = parse_month_year(parts[1])

            if start_data and end_data:
                start_m, start_y = start_data
                end_m, end_y = end_data
                diff_months = ((end_y * 12) + end_m) - ((start_y * 12) + start_m) + 1
                
                if diff_months != expected_months:
                    raise ValueError(slip_billing_month_mismatch(expected_months, diff_months))
                return

    found_count = 0
    for m in MONTH_MAP.keys():
        if m in billing_str:
            found_count += 1
    
    if expected_months > 1 and found_count == 1:
        raise ValueError(slip_billing_unclear(expected_months))

def validate_slip_format(msg):
    """ตรวจสอบ Format ข้อความ #โอน (แบบแยกบรรทัด)"""
    lines = [line.strip() for line in msg.split('\n') if line.strip()]

    # Format ที่คาดหวัง:
    # 0: #โอน
    # 1: ชื่อเล่น
    # 2: จำนวนเงิน
    # 3: จำนวนเดือน
    # 4: ช่วงเดือน
    
    if len(lines) < 5:
        raise ValueError(SLIP_FORMAT_MISSING_DATA)

    nickname = lines[1]
    
    try:
        amount = float(lines[2])
    except ValueError:
        raise ValueError(SLIP_FORMAT_INVALID_AMOUNT)
    if amount <= 0:
        raise ValueError(SLIP_FORMAT_NON_POSITIVE_AMOUNT)
        
    try:
        months_count = int(lines[3])
    except ValueError:
        raise ValueError(SLIP_FORMAT_INVALID_MONTHS)
    if months_count <= 0:
        raise ValueError(SLIP_FORMAT_NON_POSITIVE_MONTHS)

    billing_str = lines[4]
    
    # ตรวจสอบช่วงเดือน
    validate_billing_period(billing_str, months_count)

    return {
        "nickname": nickname,
        "amount": amount,
        "months": months_count,
        "billing": billing_str
    }