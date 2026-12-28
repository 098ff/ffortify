import os
import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

os.environ.setdefault("CHANNEL_ACCESS_TOKEN", "test_token")
os.environ.setdefault("CHANNEL_SECRET", "test_secret")
os.environ.setdefault("MONGO_URI", "mongodb://localhost:27017/test_db")
os.environ.setdefault("ADMIN_USER_ID", "U_ADMIN")
os.environ.setdefault("GROUP_ID_TO_ALERT", "G_ALERT")

from app.modules.handlers import follows, messages, postbacks
from app.modules import scheduler
from app.setup import database
from app.messages.no_param import (
    FOLLOW_WELCOME,
    UNREGISTERED_WELCOME,
    UNREGISTERED_TAP_ALREADY_REGISTERED,
    SLIP_SUBMISSION_PENDING_EXISTS,
    SLIP_SUBMISSION_SUCCESS,
    REGISTRATION_ERROR_INVALID_PHONE,
    REGISTRATION_ERROR_INVALID_EMAIL,
    MONTHLY_REMINDER_MSG,
)


def _make_text_event(user_id, text, reply_token="reply_tok", source_type="user"):
    return SimpleNamespace(
        reply_token=reply_token,
        source=SimpleNamespace(user_id=user_id, type=source_type, group_id="G_1"),
        message=SimpleNamespace(text=text),
    )


def _make_postback_event(user_id, data, reply_token="reply_tok"):
    return SimpleNamespace(
        reply_token=reply_token,
        source=SimpleNamespace(user_id=user_id),
        postback=SimpleNamespace(data=data),
    )


class TestFollowAndRegistrationFlows(unittest.TestCase):
    @patch("app.modules.rich_menu.link_admin_menu")
    @patch("app.modules.handlers.follows.check_is_registered", return_value=True)
    @patch("app.modules.handlers.follows.line_bot_api")
    def test_admin_follow_keeps_admin_menu(self, mock_api, mock_reg, mock_link_admin):
        event = SimpleNamespace(
            reply_token="rt",
            source=SimpleNamespace(user_id="U_ADMIN"),
        )
        follows.handle_follow(event)
        mock_api.reply_message.assert_called_once()
        self.assertEqual(mock_api.reply_message.call_args[0][1].text, FOLLOW_WELCOME)
        mock_link_admin.assert_called_once()

    @patch("app.modules.rich_menu.link_member_menu")
    @patch("app.modules.handlers.messages.register_user")
    @patch("app.modules.handlers.messages.check_nickname_available", return_value=True)
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_registration_success_links_member_menu(
        self, mock_api, mock_nick_ok, mock_reg_user, mock_link_member
    ):
        event = _make_text_event(
            "U_MEMBER_1",
            "#regis\n[REDACTED_NAME]\n[REDACTED_NICKNAME]\n[REDACTED_PHONE]\n[REDACTED_EMAIL]",
        )
        messages.handle_text_message(event)
        mock_reg_user.assert_called_once_with(
            "U_MEMBER_1", "[REDACTED_FIRSTNAME]", "[REDACTED_LASTNAME]", "[REDACTED_NICKNAME]", "[REDACTED_PHONE]", "[REDACTED_EMAIL]"
        )
        mock_link_member.assert_called_once_with("U_MEMBER_1")
        self.assertIn("ลงทะเบียนสำเร็จ", mock_api.reply_message.call_args[0][1].text)

    @patch("app.modules.handlers.messages.line_bot_api")
    def test_registration_rejects_invalid_phone_and_email(self, mock_api):
        bad_phone_event = _make_text_event(
            "U_1", "#regis\nสมชาย ใจดี\nชาย\nnot_a_phone\na@b.com"
        )
        messages.handle_text_message(bad_phone_event)
        self.assertIn(
            REGISTRATION_ERROR_INVALID_PHONE,
            mock_api.reply_message.call_args[0][1].text,
        )

        mock_api.reset_mock()
        bad_email_event = _make_text_event(
            "U_1", "#regis\nสมชาย ใจดี\nชาย\n[REDACTED_PHONE]\ninvalid_email"
        )
        messages.handle_text_message(bad_email_event)
        self.assertIn(
            REGISTRATION_ERROR_INVALID_EMAIL,
            mock_api.reply_message.call_args[0][1].text,
        )


class TestUnregisteredAndPostbackFlows(unittest.TestCase):
    @patch("app.modules.handlers.postbacks.check_is_registered", return_value=False)
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_unregistered_taps_start_registration(self, mock_api, mock_reg):
        event = _make_postback_event("U_NEW", "action=start_registration")
        postbacks.handle_postback(event)
        self.assertEqual(mock_api.reply_message.call_args[0][1].text, UNREGISTERED_WELCOME)

    @patch("app.modules.rich_menu.link_member_menu")
    @patch("app.modules.handlers.postbacks.check_is_registered", return_value=True)
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_registered_user_tapping_default_menu_relinks_member_menu(
        self, mock_api, mock_reg, mock_link_member
    ):
        event = _make_postback_event("U_REG", "action=start_registration")
        postbacks.handle_postback(event)
        mock_link_member.assert_called_once_with("U_REG")
        self.assertEqual(
            mock_api.reply_message.call_args[0][1].text,
            UNREGISTERED_TAP_ALREADY_REGISTERED,
        )


class TestPaymentAndAdminFlows(unittest.TestCase):
    @patch("app.modules.handlers.messages.has_pending_transaction", return_value=True)
    @patch("app.modules.handlers.messages.get_user", return_value={"user_id": "U_1", "nickname": "[REDACTED_NICKNAME]"})
    @patch("app.modules.handlers.messages.check_is_registered", return_value=True)
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_duplicate_pending_transfer_blocked(
        self, mock_api, mock_reg, mock_get_user, mock_pending
    ):
        event = _make_text_event("U_1", "#โอน\n[REDACTED_NICKNAME]\n41.5\n1\nม.ค. 68")
        messages.handle_text_message(event)
        self.assertEqual(
            mock_api.reply_message.call_args[0][1].text,
            SLIP_SUBMISSION_PENDING_EXISTS,
        )

    @patch("app.modules.handlers.messages.users_col")
    @patch("app.modules.handlers.messages.create_transaction")
    @patch("app.modules.handlers.messages.has_pending_transaction", return_value=False)
    @patch(
        "app.modules.handlers.messages.get_user",
        return_value={
            "user_id": "U_1",
            "nickname": "[REDACTED_NICKNAME]",
            "first_name": "[REDACTED_FIRSTNAME]",
            "last_name": "[REDACTED_LASTNAME]",
            "tel_number": "[REDACTED_PHONE]",
            "email": "a@b.com",
            "temp_slip_id": "507f1f77bcf86cd799439011",
        },
    )
    @patch("app.modules.handlers.messages.check_is_registered", return_value=True)
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_transfer_submission_success(
        self, mock_api, mock_reg, mock_get_user, mock_pending, mock_create_tx, mock_users_col
    ):
        event = _make_text_event("U_1", "#โอน\n[REDACTED_NICKNAME]\n41.5\n1\nม.ค. 68")
        messages.handle_text_message(event)
        mock_create_tx.assert_called_once()
        mock_api.push_message.assert_called_once()
        mock_users_col.update_one.assert_called_once()
        self.assertEqual(mock_api.reply_message.call_args[0][1].text, SLIP_SUBMISSION_SUCCESS)

    @patch("app.modules.handlers.postbacks.complete_transaction")
    @patch("app.modules.handlers.postbacks.update_user_payment")
    @patch(
        "app.modules.handlers.postbacks.get_transaction",
        return_value={"_id": "tx1", "uid": "U_1", "cnt_month": 1, "billing": "ม.ค. 68", "status": "pending"},
    )
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_approve_still_replies_admin_if_push_fails(
        self, mock_api, mock_get_tx, mock_update_pay, mock_complete
    ):
        mock_api.push_message.side_effect = RuntimeError("User blocked bot")
        event = _make_postback_event("U_ADMIN", "action=approve&txid=tx1")
        postbacks.handle_postback(event)
        mock_update_pay.assert_called_once()
        mock_complete.assert_called_once_with("tx1")
        mock_api.reply_message.assert_called_once()
        self.assertIn("13 ก.พ. 68", mock_api.reply_message.call_args[0][1].text)

    @patch("app.setup.database.users_col")
    @patch("app.setup.database.transactions_col")
    @patch("app.setup.database.delete_file_from_storage")
    def test_hard_delete_removes_slips_and_unsets_user_fields(
        self, mock_del_slip, mock_tx_col, mock_users_col
    ):
        mock_tx_col.find.return_value = [{"slip_id": "slip_1"}, {"slip_id": None}]
        mock_tx_col.delete_many.return_value = SimpleNamespace(deleted_count=2)

        count = database.hard_delete_transactions("U_1")
        self.assertEqual(count, 2)
        mock_del_slip.assert_called_once_with("slip_1")
        mock_users_col.update_one.assert_called_once_with(
            {"user_id": "U_1"},
            {"$unset": {"next_due_date": "", "last_transaction_id": ""}},
        )


class TestSchedulerFlows(unittest.TestCase):
    @patch("app.modules.scheduler.line_bot_api")
    def test_monthly_reminder_uses_central_message(self, mock_api):
        scheduler.monthly_reminder()
        mock_api.push_message.assert_called_once()
        self.assertEqual(mock_api.push_message.call_args[0][1].text, MONTHLY_REMINDER_MSG)


if __name__ == "__main__":
    unittest.main()
