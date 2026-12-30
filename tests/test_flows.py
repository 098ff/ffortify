import os
import unittest
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("CHANNEL_ACCESS_TOKEN", "test_token")
os.environ.setdefault("CHANNEL_SECRET", "test_secret")
os.environ.setdefault("MONGO_URI", "mongodb://localhost:27017/test_db")
os.environ.setdefault("ADMIN_USER_ID", "U_ADMIN")
os.environ.setdefault("GROUP_ID_TO_ALERT", "G_ALERT")

from fastapi.testclient import TestClient
from linebot.models import FlexSendMessage, ImageSendMessage
from app.main import app
from app.modules.handlers import follows, messages, postbacks
from app.modules import line_api, payment_service, rich_menu, scheduler
from app.modules.request_guard import RequestGuard, request_guard
from app.setup import database
from app.ui import flex_messages
from app.utils.slip_token import build_slip_url, verify_slip_token
from app.messages import AdminMsg, MemberMsg, OnboardingMsg, SchedulerMsg, ValidationMsg


def setUpModule():
    # Prevent real HTTP calls from start_chat_loading during offline unit tests
    for mod in (follows, messages, postbacks):
        mod._orig_start_chat_loading = mod.start_chat_loading
        mod.start_chat_loading = lambda *args, **kwargs: None


def tearDownModule():
    for mod in (follows, messages, postbacks):
        if hasattr(mod, "_orig_start_chat_loading"):
            mod.start_chat_loading = mod._orig_start_chat_loading


class _ResetGuardMixin:
    def setUp(self):
        request_guard.reset()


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


class TestFollowAndRegistrationFlows(_ResetGuardMixin, unittest.TestCase):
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
        reply_msg = mock_api.reply_message.call_args[0][1]
        self.assertIsInstance(reply_msg, FlexSendMessage)
        self.assertEqual(reply_msg.contents.type, "bubble")
        mock_link_admin.assert_called_once()

    @patch("app.modules.rich_menu.link_member_menu")
    @patch("app.modules.handlers.messages.request_registration")
    @patch("app.modules.handlers.messages.get_registration_status", return_value="unregistered")
    @patch("app.modules.handlers.messages.check_nickname_available", return_value=True)
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_new_registration_enters_pending_and_notifies_admin(
        self, mock_api, mock_nick_ok, mock_reg_status, mock_req_regis, mock_link_member
    ):
        event = _make_text_event(
            "U_MEMBER_1",
            "#regis\nสมชาย ใจดี\nชาย\n0800000000\nexample@gmail.com",
        )
        messages.handle_text_message(event)
        mock_req_regis.assert_called_once_with(
            "U_MEMBER_1", "สมชาย", "ใจดี", "ชาย", "0800000000", "example@gmail.com"
        )
        mock_link_member.assert_not_called()
        mock_api.push_message.assert_called_once()
        self.assertEqual(mock_api.push_message.call_args[0][0], "U_ADMIN")
        self.assertIsInstance(mock_api.push_message.call_args[0][1], FlexSendMessage)
        self.assertIn("รอแอดมินตรวจสอบ", mock_api.reply_message.call_args[0][1].text)

    @patch("app.modules.handlers.messages.request_registration")
    @patch("app.modules.handlers.messages.get_registration_status", return_value="pending")
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_pending_user_resending_regis_gets_pending_notice(
        self, mock_api, mock_reg_status, mock_req_regis
    ):
        event = _make_text_event(
            "U_PENDING_1",
            "#regis\nสมชาย ใจดี\nชาย\n0800000000\nexample@gmail.com",
        )
        messages.handle_text_message(event)
        mock_req_regis.assert_not_called()
        mock_api.push_message.assert_not_called()
        self.assertEqual(
            mock_api.reply_message.call_args[0][1].text,
            OnboardingMsg.REGIS_ALREADY_PENDING,
        )

    @patch("app.modules.handlers.messages.request_registration")
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_regis_ignored_in_group_chat(self, mock_api, mock_req_regis):
        event = _make_text_event(
            "U_1",
            "#regis\nสมชาย ใจดี\nชาย\n0800000000\nexample@gmail.com",
            source_type="group",
        )
        messages.handle_text_message(event)
        mock_req_regis.assert_not_called()
        mock_api.reply_message.assert_not_called()

    @patch("app.modules.rich_menu.link_member_menu")
    @patch("app.modules.handlers.messages.register_user")
    @patch("app.modules.handlers.messages.check_nickname_available", return_value=True)
    @patch("app.modules.handlers.messages.get_registration_status", return_value="approved")
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_existing_approved_member_can_update_profile(
        self, mock_api, mock_reg_status, mock_nick_ok, mock_reg_user, mock_link_member
    ):
        event = _make_text_event(
            "U_LEGACY_1",
            "#regis\nสมชาย ใจดี\nชาย\n0800000000\nexample@gmail.com",
        )
        messages.handle_text_message(event)
        mock_reg_user.assert_called_once()
        mock_link_member.assert_called_once_with("U_LEGACY_1")
        self.assertIn("อัปเดตข้อมูลสมาชิก", mock_api.reply_message.call_args[0][1].text)

    @patch("app.modules.handlers.messages.get_registration_status", return_value="unregistered")
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_registration_rejects_invalid_phone_and_email(self, mock_api, mock_reg_status):
        bad_phone_event = _make_text_event(
            "U_1", "#regis\nสมชาย ใจดี\nชาย\nnot_a_phone\na@b.com"
        )
        messages.handle_text_message(bad_phone_event)
        self.assertIn(
            ValidationMsg.REGIS_INVALID_PHONE,
            mock_api.reply_message.call_args[0][1].text,
        )

        mock_api.reset_mock()
        request_guard.reset()
        bad_email_event = _make_text_event(
            "U_1", "#regis\nสมชาย ใจดี\nชาย\n0800000000\ninvalid_email"
        )
        messages.handle_text_message(bad_email_event)
        self.assertIn(
            ValidationMsg.REGIS_INVALID_EMAIL,
            mock_api.reply_message.call_args[0][1].text,
        )


class TestUnregisteredAndPostbackFlows(_ResetGuardMixin, unittest.TestCase):
    @patch("app.modules.handlers.postbacks.get_registration_status", return_value="unregistered")
    @patch("app.modules.handlers.postbacks.check_is_registered", return_value=False)
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_unregistered_taps_start_registration(self, mock_api, mock_reg, mock_reg_status):
        event = _make_postback_event("U_NEW", "action=start_registration")
        postbacks.handle_postback(event)
        reply_msg = mock_api.reply_message.call_args[0][1]
        self.assertIsInstance(reply_msg, FlexSendMessage)
        self.assertEqual(reply_msg.contents.styles.body.background_color, "#FFFFFF")

    @patch("app.modules.handlers.postbacks.get_registration_status", return_value="pending")
    @patch("app.modules.handlers.postbacks.check_is_registered", return_value=False)
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_pending_user_tapping_default_menu_gets_pending_notice(
        self, mock_api, mock_reg, mock_reg_status
    ):
        event = _make_postback_event("U_PEND", "action=start_registration")
        postbacks.handle_postback(event)
        self.assertEqual(
            mock_api.reply_message.call_args[0][1].text,
            OnboardingMsg.REGIS_ALREADY_PENDING,
        )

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
            OnboardingMsg.ALREADY_REGISTERED,
        )


class TestPaymentAndAdminFlows(_ResetGuardMixin, unittest.TestCase):
    @patch("app.modules.handlers.messages.has_pending_transaction", return_value=True)
    @patch("app.modules.handlers.messages.get_user", return_value={"user_id": "U_1", "nickname": "ชาย"})
    @patch("app.modules.handlers.messages.check_is_registered", return_value=True)
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_duplicate_pending_transfer_blocked(
        self, mock_api, mock_reg, mock_get_user, mock_pending
    ):
        event = _make_text_event("U_1", "#โอน\nชาย\n41.5\n1\nม.ค. 68")
        messages.handle_text_message(event)
        self.assertEqual(
            mock_api.reply_message.call_args[0][1].text,
            ValidationMsg.SLIP_PENDING_EXISTS,
        )

    @patch("app.modules.handlers.messages.users_col")
    @patch("app.modules.handlers.messages.create_transaction")
    @patch("app.modules.handlers.messages.has_pending_transaction", return_value=False)
    @patch(
        "app.modules.handlers.messages.get_user",
        return_value={
            "user_id": "U_1",
            "nickname": "ชาย",
            "first_name": "สมชาย",
            "last_name": "ใจดี",
            "tel_number": "0800000000",
            "email": "a@b.com",
            "temp_slip_id": "507f1f77bcf86cd799439011",
        },
    )
    @patch("app.modules.handlers.messages.check_is_registered", return_value=True)
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_transfer_submission_success(
        self, mock_api, mock_reg, mock_get_user, mock_pending, mock_create_tx, mock_users_col
    ):
        event = _make_text_event("U_1", "#โอน\nชาย\n41.5\n1\nม.ค. 68")
        messages.handle_text_message(event)
        mock_create_tx.assert_called_once()
        mock_api.push_message.assert_called_once()
        mock_users_col.update_one.assert_called_once()
        self.assertEqual(mock_api.reply_message.call_args[0][1].text, MemberMsg.PAY_SUBMISSION_SUCCESS)

    @patch("app.modules.payment_service.complete_transaction")
    @patch("app.modules.payment_service.update_user_payment")
    @patch(
        "app.modules.handlers.postbacks.get_transaction",
        return_value={"_id": "tx1", "uid": "U_1", "cnt_month": 1, "billing": "ม.ค. 68", "status": "pending"},
    )
    @patch("app.modules.payment_service.line_bot_api")
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_approve_still_replies_admin_if_push_fails(
        self, mock_postback_api, mock_service_api, mock_get_tx, mock_update_pay, mock_complete
    ):
        mock_service_api.push_message.side_effect = RuntimeError("User blocked bot")
        event = _make_postback_event("U_ADMIN", "action=approve&txid=tx1")
        postbacks.handle_postback(event)
        mock_update_pay.assert_called_once()
        mock_complete.assert_called_once_with("tx1")
        mock_postback_api.reply_message.assert_called_once()
        self.assertIn("13 ก.พ. 68", mock_postback_api.reply_message.call_args[0][1].text)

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
    @patch("app.modules.scheduler.Config.LINE_BOT_BASIC_ID", None)
    @patch("app.modules.scheduler.line_bot_api")
    def test_monthly_reminder_uses_central_message(self, mock_api):
        scheduler.monthly_reminder()
        mock_api.push_message.assert_called_once()
        self.assertEqual(mock_api.push_message.call_args[0][1].text, SchedulerMsg.MONTHLY_REMINDER)

    @patch("app.modules.scheduler.Config.LINE_BOT_BASIC_ID", "@test_bot")
    @patch("app.modules.scheduler.line_bot_api")
    def test_monthly_reminder_sends_flex_with_dm_button_when_basic_id_set(self, mock_api):
        scheduler.monthly_reminder()
        msg = mock_api.push_message.call_args[0][1]
        self.assertIsInstance(msg, FlexSendMessage)
        self.assertEqual(msg.contents.footer.contents[0].action.uri, "https://line.me/R/ti/p/@test_bot")

    @patch("app.modules.scheduler.get_all_registered_users", return_value=[{"nickname": "ชาย", "next_due_date": datetime(2020, 1, 13)}])
    @patch("app.modules.scheduler.Config.LINE_BOT_BASIC_ID", "@test_bot")
    @patch("app.modules.scheduler.line_bot_api")
    def test_month_end_check_sends_overdue_flex_with_dm_button(self, mock_api, mock_users):
        scheduler.month_end_check()
        msg = mock_api.push_message.call_args[0][1]
        self.assertIsInstance(msg, FlexSendMessage)
        self.assertEqual(msg.contents.footer.contents[0].action.uri, "https://line.me/R/ti/p/@test_bot")


class TestFlexAndAdminTwoButtonFlows(_ResetGuardMixin, unittest.TestCase):
    def test_admin_rich_menu_has_two_postback_buttons(self):
        self.assertEqual(rich_menu.RICH_MENU_VERSION, "19-white-purple")
        self.assertEqual(rich_menu.ADMIN_RICH_MENU["size"], {"width": 2500, "height": 843})
        self.assertEqual(len(rich_menu.ADMIN_RICH_MENU["areas"]), 2)
        self.assertEqual(
            rich_menu.ADMIN_RICH_MENU["areas"][0]["action"]["data"],
            "action=admin_all_status",
        )
        self.assertEqual(
            rich_menu.ADMIN_RICH_MENU["areas"][1]["action"]["data"],
            "action=admin_slip_center",
        )

    def test_admin_members_flex_carousel_and_member_detail(self):
        sample_members = [
            {
                "user_id": f"U_{i}",
                "first_name": f"User{i}",
                "last_name": "Test",
                "nickname": f"Nick{i}",
                "tel_number": "0800000000",
                "email": f"u{i}@example.com",
                "next_due_date": datetime(2026, 12, 13, 23, 59, 59),
                "next_amount": 41.5,
                "last_paid_date": datetime(2026, 11, 13),
                "is_overdue": i == 0,
                "has_pending": i == 1,
                "billing": "พ.ย. 69",
                "latest_tx": {"_id": f"tx_{i}", "amount": 41.5, "cnt_month": 1, "billing": "พ.ย. 69", "status": "pending" if i == 1 else "completed", "slip_id": f"slip_{i}"},
                "latest_slip_id": f"slip_{i}",
            }
            for i in range(9)
        ]
        members_flex = flex_messages.create_admin_members_flex(sample_members)
        self.assertEqual(members_flex["type"], "carousel")
        self.assertEqual(len(members_flex["contents"]), 2)

        detail_flex = flex_messages.create_admin_member_detail_flex(sample_members[1])
        self.assertEqual(detail_flex["type"], "bubble")
        self.assertEqual(detail_flex["styles"]["body"]["backgroundColor"], "#FFFFFF")
        footer_json = str(detail_flex["footer"])
        self.assertIn("action=admin_view_latest_slip&uid=U_1", footer_json)
        self.assertIn("action=admin_prompt_delete&uid=U_1", footer_json)
        self.assertIn("action=approve&txid=tx_1", footer_json)

    @patch("app.modules.handlers.postbacks.get_all_member_statuses")
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_admin_clicks_member_name_returns_detail_flex(self, mock_api, mock_statuses):
        mock_statuses.return_value = [
            {
                "user_id": "U_1",
                "first_name": "สมชาย",
                "last_name": "ใจดี",
                "nickname": "ชาย",
                "tel_number": "0800000000",
                "email": "example@gmail.com",
                "next_due_date": datetime(2026, 12, 13, 23, 59, 59),
                "next_amount": 41.5,
                "last_paid_date": datetime(2026, 11, 13),
                "is_overdue": True,
                "has_pending": False,
                "billing": "พ.ย. 69",
                "latest_tx": {"_id": "tx1", "amount": 41.5, "cnt_month": 1, "billing": "พ.ย. 69", "status": "completed", "slip_id": "slip1"},
                "latest_slip_id": "slip1",
            }
        ]
        event = _make_postback_event("U_ADMIN", "action=admin_member_detail&uid=U_1")
        postbacks.handle_postback(event)
        reply_msg = mock_api.reply_message.call_args[0][1]
        self.assertIsInstance(reply_msg, FlexSendMessage)
        self.assertIn("ข้อมูลสมาชิก", reply_msg.alt_text)

    @patch(
        "app.modules.handlers.postbacks.get_user_transactions",
        return_value=[{"_id": "tx1", "amount": 41.5, "cnt_month": 1, "billing": "พ.ย. 69", "status": "completed", "slip_id": "slip1"}],
    )
    @patch("app.modules.handlers.postbacks.get_user", return_value={"user_id": "U_1", "nickname": "ชาย"})
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_admin_view_latest_slip_sends_image_and_flex(self, mock_api, mock_user, mock_txs):
        event = _make_postback_event("U_ADMIN", "action=admin_view_latest_slip&uid=U_1")
        postbacks.handle_postback(event)
        msgs = mock_api.reply_message.call_args[0][1]
        self.assertIsInstance(msgs, list)
        self.assertIsInstance(msgs[0], ImageSendMessage)
        self.assertIsInstance(msgs[1], FlexSendMessage)

    @patch("app.modules.handlers.postbacks.get_all_member_statuses", return_value=[])
    @patch("app.modules.handlers.postbacks.get_slips_archive", return_value=[])
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_admin_slip_center_returns_flex(self, mock_api, mock_archive, mock_statuses):
        event = _make_postback_event("U_ADMIN", "action=admin_slip_center")
        postbacks.handle_postback(event)
        reply_msg = mock_api.reply_message.call_args[0][1]
        self.assertIsInstance(reply_msg, FlexSendMessage)

    @patch("app.modules.handlers.postbacks.has_pending_transaction", return_value=False)
    @patch("app.modules.handlers.postbacks.get_user_transactions", return_value=[])
    @patch("app.modules.handlers.postbacks.get_user", return_value={"user_id": "U_1", "nickname": "ชาย", "next_due_date": datetime(2027, 1, 13)})
    @patch("app.modules.handlers.postbacks.check_is_registered", return_value=True)
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_member_my_transactions_returns_white_purple_flex(
        self, mock_api, mock_reg, mock_user, mock_txs, mock_pending
    ):
        event = _make_postback_event("U_1", "action=my_transactions")
        postbacks.handle_postback(event)
        reply_msg = mock_api.reply_message.call_args[0][1]
        self.assertIsInstance(reply_msg, FlexSendMessage)
        self.assertEqual(reply_msg.contents.styles.body.background_color, "#FFFFFF")


class TestPerfLoadingAndRequestGuard(_ResetGuardMixin, unittest.TestCase):
    def test_cooldown_silently_drops_rapid_duplicate_taps(self):
        guard = RequestGuard(default_cooldown=2.5)
        ran = []
        with guard.guard("U_1", "pb:admin_all_status:") as allowed1:
            if allowed1:
                ran.append("first")
        with guard.guard("U_1", "pb:admin_all_status:") as allowed2:
            if allowed2:
                ran.append("second")
        # Different action for same user after first completed should still run immediately
        with guard.guard("U_1", "pb:admin_member_detail:U_2") as allowed3:
            if allowed3:
                ran.append("other_action")
        self.assertEqual(ran, ["first", "other_action"])

    def test_in_flight_lock_drops_concurrent_same_user(self):
        guard = RequestGuard(default_cooldown=0.0)
        results = []
        with guard.guard("U_1", "pb:a:") as outer:
            results.append(outer)
            with guard.guard("U_1", "pb:b:") as inner_same_user:
                results.append(inner_same_user)
            with guard.guard("U_2", "pb:b:") as inner_other_user:
                results.append(inner_other_user)
        self.assertEqual(results, [True, False, True])

    @patch("app.modules.handlers.postbacks.get_pending_registrations", return_value=[])
    @patch("app.modules.handlers.postbacks.get_all_member_statuses", return_value=[])
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_postback_spam_only_executes_once_and_calls_loading(
        self, mock_api, mock_statuses, mock_pending_regs
    ):
        called_loading = []
        with patch.object(postbacks, "start_chat_loading", side_effect=lambda uid: called_loading.append(uid)):
            event = _make_postback_event("U_ADMIN", "action=admin_all_status")
            postbacks.handle_postback(event)
            postbacks.handle_postback(event)
            postbacks.handle_postback(event)

        self.assertEqual(mock_api.reply_message.call_count, 1)
        self.assertEqual(called_loading, ["U_ADMIN"])

    @patch("app.modules.line_api.requests.post")
    def test_start_chat_loading_posts_correct_payload(self, mock_post):
        line_api.start_chat_loading("U_TEST", loading_seconds=12)
        mock_post.assert_called_once()
        kwargs = mock_post.call_args.kwargs
        self.assertEqual(kwargs["json"], {"chatId": "U_TEST", "loadingSeconds": 12})

    @patch("app.modules.payment_service.line_bot_api")
    @patch("app.modules.payment_service.update_user_payment")
    @patch("app.modules.payment_service.complete_transaction", return_value=False)
    def test_approve_aborts_cleanly_when_atomic_claim_fails(
        self, mock_complete, mock_update_pay, mock_api
    ):
        res = payment_service.approve_payment_transaction(
            {"uid": "U_1", "cnt_month": 1, "billing": "ม.ค. 70"}, "tx_dup"
        )
        self.assertIsNone(res)
        mock_update_pay.assert_not_called()
        mock_api.push_message.assert_not_called()

    @patch("app.setup.database.transactions_col")
    @patch("app.setup.database.users_col")
    def test_get_all_member_statuses_batches_without_n_plus_1(self, mock_users, mock_txs):
        mock_users.find.return_value = [
            {"user_id": "U_1", "nickname": "เอ", "first_name": "เอ"},
            {"user_id": "U_2", "nickname": "บี", "first_name": "บี"},
        ]
        mock_txs.find.return_value = [
            {"_id": "t2", "uid": "U_1", "status": "pending", "slip_id": "s2", "created_at": datetime(2026, 12, 2)},
            {"_id": "t1", "uid": "U_1", "status": "completed", "billing": "พ.ย. 69", "approved_at": datetime(2026, 11, 10), "slip_id": "s1", "created_at": datetime(2026, 11, 10)},
        ]
        statuses = database.get_all_member_statuses()
        self.assertEqual(mock_users.find.call_count, 1)
        self.assertEqual(mock_txs.find.call_count, 1)
        self.assertEqual(mock_txs.find_one.call_count, 0)
        self.assertEqual(len(statuses), 2)
        self.assertTrue(statuses[0]["has_pending"])
        self.assertEqual(statuses[0]["latest_slip_id"], "s2")
        self.assertEqual(statuses[0]["billing"], "พ.ย. 69")

    @patch("app.modules.handlers.postbacks.hard_delete_transactions")
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_delete_confirm_rejects_expired_card(self, mock_api, mock_hard_del):
        event = _make_postback_event("U_ADMIN", "action=confirm_hard_delete&target_uid=U_1&exp=1000&cid=cid1")
        postbacks.handle_postback(event)
        mock_hard_del.assert_not_called()
        self.assertEqual(mock_api.reply_message.call_args[0][1].text, AdminMsg.DELETE_EXPIRED_REPLY)

    @patch("app.modules.handlers.postbacks.hard_delete_transactions")
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_delete_confirm_single_use_invalidated_after_cancel(self, mock_api, mock_hard_del):
        cancel_event = _make_postback_event("U_ADMIN", "action=cancel_delete&cid=cid_once")
        postbacks.handle_postback(cancel_event)
        self.assertEqual(mock_api.reply_message.call_args[0][1].text, AdminMsg.CANCEL_DELETE_REPLY)

        mock_api.reset_mock()
        # Simulate pressing Hard Delete on the SAME already-canceled confirmation card
        import time
        future_exp = int(time.time()) + 500
        hard_event = _make_postback_event(
            "U_ADMIN",
            f"action=confirm_hard_delete&target_uid=U_1&exp={future_exp}&cid=cid_once",
        )
        postbacks.handle_postback(hard_event)
        mock_hard_del.assert_not_called()
        self.assertEqual(mock_api.reply_message.call_args[0][1].text, AdminMsg.DELETE_ALREADY_CONSUMED_REPLY)

    def test_summary_box_colors_change_only_when_nonzero(self):
        zero_flex = flex_messages.create_admin_members_flex([
            {"user_id": "U_1", "first_name": "เอ", "nickname": "เอ", "is_overdue": False, "has_pending": False, "next_due_date": datetime(2027, 2, 13)}
        ])
        stat_boxes_zero = zero_flex["body"]["contents"][1]["contents"]
        self.assertEqual(stat_boxes_zero[1]["backgroundColor"], flex_messages.SOFT_BG)
        self.assertEqual(stat_boxes_zero[2]["backgroundColor"], flex_messages.SOFT_BG)

        alert_flex = flex_messages.create_admin_members_flex([
            {"user_id": "U_1", "first_name": "เอ", "nickname": "เอ", "is_overdue": True, "has_pending": True, "next_due_date": datetime(2026, 12, 13)}
        ])
        stat_boxes_alert = alert_flex["body"]["contents"][1]["contents"]
        self.assertEqual(stat_boxes_alert[1]["backgroundColor"], flex_messages.RED_SOFT_BG)
        self.assertEqual(stat_boxes_alert[2]["backgroundColor"], flex_messages.AMBER_SOFT_BG)

    def test_member_detail_splits_contact_lines_without_dot_clutter(self):
        detail = flex_messages.create_admin_member_detail_flex({
            "user_id": "U_1",
            "first_name": "สมชาย",
            "last_name": "ใจดี",
            "nickname": "ชาย",
            "tel_number": "0800000000",
            "email": "long.email@example.com",
            "next_due_date": datetime(2026, 12, 13),
            "next_amount": 41.5,
            "is_overdue": False,
            "has_pending": False,
            "latest_tx": {"_id": "tx1", "amount": 83.0, "cnt_month": 2, "billing": "ธ.ค. 69 - ม.ค. 70", "status": "completed"},
            "latest_slip_id": "s1",
        })
        contact_box = detail["body"]["contents"][2]
        self.assertEqual(contact_box["contents"][0]["text"], "📞 0800000000")
        self.assertEqual(contact_box["contents"][1]["text"], "📧 long.email@example.com")

    @patch("app.modules.handlers.messages.line_bot_api")
    def test_summon_nfoii_anywhere_in_group_replies_group_flex(self, mock_api):
        event = _make_text_event("U_ANY", "เรียกน้องฝอยหน่อยจ้า", source_type="group")
        messages.handle_text_message(event)
        reply_msg = mock_api.reply_message.call_args[0][1]
        self.assertIsInstance(reply_msg, FlexSendMessage)
        self.assertEqual(reply_msg.alt_text, OnboardingMsg.SUMMON_ALT_TEXT)

    @patch("app.modules.handlers.messages.check_is_registered", return_value=True)
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_summon_nfoii_in_dm_registered_replies_member_help(self, mock_api, mock_reg):
        event = _make_text_event("U_1", "น้องฝอย", source_type="user")
        messages.handle_text_message(event)
        reply_msg = mock_api.reply_message.call_args[0][1]
        self.assertIsInstance(reply_msg, FlexSendMessage)
        self.assertEqual(reply_msg.alt_text, MemberMsg.HELP_ALT_TEXT)

    @patch("app.modules.handlers.messages.monthly_reminder")
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_test13_blocked_for_non_admin(self, mock_api, mock_reminder):
        event = _make_text_event("U_NOT_ADMIN", "#test13")
        messages.handle_text_message(event)
        mock_reminder.assert_not_called()
        mock_api.reply_message.assert_not_called()

    @patch("app.modules.handlers.messages.monthly_reminder", return_value=True)
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_test13_admin_triggers_monthly_reminder(self, mock_api, mock_reminder):
        with patch.object(messages.Config, "GROUP_ID_TO_ALERT", "G_ALERT"):
            event = _make_text_event("U_ADMIN", "#test13")
            messages.handle_text_message(event)
        mock_reminder.assert_called_once()
        self.assertEqual(mock_api.reply_message.call_args[0][1].text, AdminMsg.TEST13_SENT)

    @patch("app.modules.handlers.messages.monthly_reminder")
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_test13_requires_group_id_env(self, mock_api, mock_reminder):
        with patch.object(messages.Config, "GROUP_ID_TO_ALERT", ""):
            event = _make_text_event("U_ADMIN", "#test13")
            messages.handle_text_message(event)
        mock_reminder.assert_not_called()
        self.assertEqual(mock_api.reply_message.call_args[0][1].text, AdminMsg.TEST_NO_GROUP_ID)

    @patch("app.modules.handlers.messages.send_group_overdue_alert", return_value=True)
    @patch("app.modules.handlers.messages.month_end_check", return_value=False)
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_test28_falls_back_to_sample_when_no_overdue_users(self, mock_api, mock_check, mock_sample):
        with patch.object(messages.Config, "GROUP_ID_TO_ALERT", "G_ALERT"):
            event = _make_text_event("U_ADMIN", "#test28")
            messages.handle_text_message(event)
        mock_check.assert_called_once()
        mock_sample.assert_called_once_with(AdminMsg.TEST28_SAMPLE_USERS)
        self.assertEqual(mock_api.reply_message.call_args[0][1].text, AdminMsg.TEST28_SENT_SAMPLE)

    @patch("app.modules.handlers.messages.send_group_overdue_alert")
    @patch("app.modules.handlers.messages.month_end_check", return_value=True)
    @patch("app.modules.handlers.messages.line_bot_api")
    def test_test28_uses_real_overdue_when_present(self, mock_api, mock_check, mock_sample):
        with patch.object(messages.Config, "GROUP_ID_TO_ALERT", "G_ALERT"):
            event = _make_text_event("U_ADMIN", "#test28")
            messages.handle_text_message(event)
        mock_check.assert_called_once()
        mock_sample.assert_not_called()
        self.assertEqual(mock_api.reply_message.call_args[0][1].text, AdminMsg.TEST28_SENT_REAL)


class TestSecurityAndRegistrationApproval(_ResetGuardMixin, unittest.TestCase):
    def test_legacy_registered_user_without_status_field_is_approved(self):
        legacy_doc = {"user_id": "U_LEGACY", "is_registered": True, "nickname": "เก่า"}
        pending_doc = {"user_id": "U_PEND", "is_registered": False, "registration_status": "pending"}
        rejected_doc = {"user_id": "U_REJ", "is_registered": False, "registration_status": "rejected"}

        self.assertTrue(database.is_user_approved(legacy_doc))
        self.assertFalse(database.is_user_approved(pending_doc))
        self.assertFalse(database.is_user_approved(rejected_doc))
        self.assertFalse(database.is_user_approved(None))

    @patch("app.modules.payment_service.complete_transaction")
    @patch("app.modules.handlers.postbacks.get_transaction")
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_non_admin_cannot_self_approve_or_reject_payment(
        self, mock_api, mock_get_tx, mock_complete
    ):
        event = _make_postback_event("U_ATTACKER", "action=approve&txid=tx1")
        postbacks.handle_postback(event)
        mock_get_tx.assert_not_called()
        mock_complete.assert_not_called()
        self.assertEqual(mock_api.reply_message.call_args[0][1].text, AdminMsg.ONLY_ADMIN)

    @patch("app.modules.handlers.postbacks.approve_registration")
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_non_admin_cannot_approve_registration(self, mock_api, mock_approve_reg):
        event = _make_postback_event("U_ATTACKER", "action=approve_regis&uid=U_ATTACKER")
        postbacks.handle_postback(event)
        mock_approve_reg.assert_not_called()
        self.assertEqual(mock_api.reply_message.call_args[0][1].text, AdminMsg.ONLY_ADMIN)

    @patch("app.modules.rich_menu.link_member_menu")
    @patch("app.modules.handlers.postbacks.approve_registration", return_value=True)
    @patch(
        "app.modules.handlers.postbacks.get_user",
        return_value={"user_id": "U_NEW", "nickname": "ใหม่", "is_registered": False, "registration_status": "pending"},
    )
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_admin_approves_registration_links_menu_and_notifies_user(
        self, mock_api, mock_get_user, mock_approve, mock_link_menu
    ):
        event = _make_postback_event("U_ADMIN", "action=approve_regis&uid=U_NEW")
        postbacks.handle_postback(event)
        mock_approve.assert_called_once_with("U_NEW")
        mock_link_menu.assert_called_once_with("U_NEW")
        mock_api.push_message.assert_called_once()
        self.assertEqual(mock_api.push_message.call_args[0][0], "U_NEW")
        self.assertIn("อนุมัติสมาชิก", mock_api.reply_message.call_args[0][1].text)

    @patch("app.modules.rich_menu.link_member_menu")
    @patch("app.modules.handlers.postbacks.reject_registration", return_value=True)
    @patch(
        "app.modules.handlers.postbacks.get_user",
        return_value={"user_id": "U_NEW", "nickname": "ใหม่", "is_registered": False, "registration_status": "pending"},
    )
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_admin_rejects_registration_notifies_user_without_member_menu(
        self, mock_api, mock_get_user, mock_reject, mock_link_menu
    ):
        event = _make_postback_event("U_ADMIN", "action=reject_regis&uid=U_NEW")
        postbacks.handle_postback(event)
        mock_reject.assert_called_once_with("U_NEW")
        mock_link_menu.assert_not_called()
        mock_api.push_message.assert_called_once()
        self.assertEqual(
            mock_api.push_message.call_args[0][1].text,
            OnboardingMsg.REGISTRATION_REJECTED_PUSH,
        )

    @patch("app.modules.handlers.postbacks.approve_registration")
    @patch(
        "app.modules.handlers.postbacks.get_user",
        return_value={"user_id": "U_LEGACY", "nickname": "เก่า", "is_registered": True},
    )
    @patch("app.modules.handlers.postbacks.line_bot_api")
    def test_admin_approve_regis_blocks_already_approved_or_legacy_user(
        self, mock_api, mock_get_user, mock_approve
    ):
        event = _make_postback_event("U_ADMIN", "action=approve_regis&uid=U_LEGACY")
        postbacks.handle_postback(event)
        mock_approve.assert_not_called()
        self.assertIn("อนุมัติ", mock_api.reply_message.call_args[0][1].text)

    @patch("app.routes.get_slip_image", return_value={"filename": "slip.jpg", "data": b"fakejpeg"})
    def test_slip_route_requires_valid_hmac_token(self, mock_get_slip):
        client = TestClient(app)
        valid_id = "507f1f77bcf86cd799439011"

        res_no_token = client.get(f"/slip/{valid_id}")
        self.assertEqual(res_no_token.status_code, 403)
        mock_get_slip.assert_not_called()

        res_bad_token = client.get(f"/slip/{valid_id}?token=deadbeef")
        self.assertEqual(res_bad_token.status_code, 403)
        mock_get_slip.assert_not_called()

        signed_url = build_slip_url("http://testserver", valid_id)
        path_with_query = signed_url.replace("http://testserver", "")
        res_ok = client.get(path_with_query)
        self.assertEqual(res_ok.status_code, 200)
        self.assertEqual(res_ok.content, b"fakejpeg")
        self.assertEqual(res_ok.headers.get("x-content-type-options"), "nosniff")

    def test_callback_without_signature_returns_400(self):
        client = TestClient(app)
        res = client.post("/callback", content="{}")
        self.assertEqual(res.status_code, 400)

    def test_slip_token_verification(self):
        fid = "507f1f77bcf86cd799439011"
        url = build_slip_url("https://example.com/", fid)
        token = url.split("token=")[-1]
        self.assertTrue(verify_slip_token(fid, token))
        self.assertFalse(verify_slip_token("507f1f77bcf86cd799439012", token))


if __name__ == "__main__":
    unittest.main()
