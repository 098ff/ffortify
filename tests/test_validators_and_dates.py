import os
import unittest
from datetime import datetime

os.environ.setdefault("CHANNEL_ACCESS_TOKEN", "test_token")
os.environ.setdefault("CHANNEL_SECRET", "test_secret")
os.environ.setdefault("MONGO_URI", "mongodb://localhost:27017/test_db")
os.environ.setdefault("ADMIN_USER_ID", "U_ADMIN_TEST")

from app.utils.date_time import (
    parse_month_year,
    get_thai_month_year,
    calculate_next_due_date_from_text,
)
from app.utils.validators import validate_slip_format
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


class TestDateTimeUtils(unittest.TestCase):
    def test_parse_month_year_thai_2digit(self):
        self.assertEqual(parse_month_year("ม.ค. 68"), (1, 2025))
        self.assertEqual(parse_month_year("ธ.ค. 69"), (12, 2026))

    def test_parse_month_year_thai_4digit(self):
        self.assertEqual(parse_month_year("ก.พ. 2568"), (2, 2025))

    def test_calculate_next_due_date_single_month(self):
        due = calculate_next_due_date_from_text("ม.ค. 68", 1)
        self.assertEqual(due, datetime(2025, 2, 13, 23, 59, 59))

    def test_calculate_next_due_date_cross_year(self):
        due = calculate_next_due_date_from_text("ธ.ค. 68 - ม.ค. 69", 2)
        self.assertEqual(due, datetime(2026, 2, 13, 23, 59, 59))

    def test_get_thai_month_year(self):
        self.assertEqual(get_thai_month_year(datetime(2025, 3, 13)), "มี.ค. 68")
        self.assertEqual(get_thai_month_year(None), "ยังไม่มีข้อมูล")


class TestSlipValidators(unittest.TestCase):
    def test_valid_single_month_slip(self):
        msg = "#โอน\n[REDACTED_NICKNAME]\n41.5\n1\nม.ค. 68"
        result = validate_slip_format(msg)
        self.assertEqual(
            result,
            {"nickname": "[REDACTED_NICKNAME]", "amount": 41.5, "months": 1, "billing": "ม.ค. 68"},
        )

    def test_valid_multi_month_slip(self):
        msg = "#โอน\n[REDACTED_NICKNAME]\n83\n2\nธ.ค. 68 - ม.ค. 69"
        result = validate_slip_format(msg)
        self.assertEqual(result["months"], 2)
        self.assertEqual(result["amount"], 83.0)

    def test_missing_lines_raises(self):
        with self.assertRaises(ValueError) as ctx:
            validate_slip_format("#โอน\n[REDACTED_NICKNAME]\n41.5")
        self.assertEqual(str(ctx.exception), SLIP_FORMAT_MISSING_DATA)

    def test_invalid_and_non_positive_amount(self):
        with self.assertRaises(ValueError) as ctx:
            validate_slip_format("#โอน\n[REDACTED_NICKNAME]\nabc\n1\nม.ค. 68")
        self.assertEqual(str(ctx.exception), SLIP_FORMAT_INVALID_AMOUNT)

        with self.assertRaises(ValueError) as ctx2:
            validate_slip_format("#โอน\n[REDACTED_NICKNAME]\n0\n1\nม.ค. 68")
        self.assertEqual(str(ctx2.exception), SLIP_FORMAT_NON_POSITIVE_AMOUNT)

    def test_invalid_and_non_positive_months(self):
        with self.assertRaises(ValueError) as ctx:
            validate_slip_format("#โอน\n[REDACTED_NICKNAME]\n41.5\nabc\nม.ค. 68")
        self.assertEqual(str(ctx.exception), SLIP_FORMAT_INVALID_MONTHS)

        with self.assertRaises(ValueError) as ctx2:
            validate_slip_format("#โอน\n[REDACTED_NICKNAME]\n41.5\n-1\nม.ค. 68")
        self.assertEqual(str(ctx2.exception), SLIP_FORMAT_NON_POSITIVE_MONTHS)

    def test_billing_period_mismatch(self):
        with self.assertRaises(ValueError) as ctx:
            validate_slip_format("#โอน\n[REDACTED_NICKNAME]\n83\n2\nม.ค. 68 - มี.ค. 68")
        self.assertEqual(str(ctx.exception), slip_billing_month_mismatch(2, 3))

    def test_billing_period_unclear_multi_month(self):
        with self.assertRaises(ValueError) as ctx:
            validate_slip_format("#โอน\n[REDACTED_NICKNAME]\n83\n2\nม.ค. 68")
        self.assertEqual(str(ctx.exception), slip_billing_unclear(2))


if __name__ == "__main__":
    unittest.main()
