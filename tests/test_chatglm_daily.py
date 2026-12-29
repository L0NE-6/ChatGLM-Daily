import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("chatglm_daily", ROOT / "chatglm_daily.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def make_center():
    return {
        "categories": [
            {"code": "daily", "tasks": [{"task_id": "d1", "status": 0, "title": "签到"}], "progress": {"done": 0, "total": 1}},
            {"code": "weekly", "tasks": [{"task_id": "w1", "status": 0, "title": "周任务"}], "progress": {"done": 0, "total": 1}},
            {"code": "newbie", "tasks": [{"task_id": "n1", "status": 0, "title": "新手"}], "progress": {"done": 0, "total": 1}},
        ]
    }


class FakeClient:
    is_guest = False
    key = "uid-1"

    def __init__(self):
        self.state = {"onboarding": {}}
        self.settled = []
        self.calls = []

    def claim_login(self):
        self.calls.append("login")
        return True, "每日登录积分 +1.0"

    def claim_bonus(self):
        self.calls.append("bonus")
        return False, "积分活动无可领取"

    def task_center(self):
        self.calls.append("center")
        return make_center()

    def settle_all_tasks(self, center, skip_newbie=False):
        self.calls.append("settle_all")
        return 2, 10, ["每日任务：完成 1 个，+5 积分", "每周任务：完成 1 个，+5 积分"]

    def query_balance(self):
        return 10.0, {}


class ChatGLMTaskCenterTests(unittest.TestCase):
    def test_settle_all_tasks_iterates_every_category(self):
        client = object.__new__(MODULE.ChatGLMClient)
        client.key = "uid-1"
        client.state = {"onboarding": {}}
        seen = []

        def fake_settle(category, label):
            seen.append((category["code"], label))
            return 1, 5, "%s：完成 1 个，+5 积分" % label

        client.task_center = lambda: make_center()
        client.settle_tasks = fake_settle
        claimed, points, messages = client.settle_all_tasks(make_center())
        self.assertEqual(claimed, 3)
        self.assertEqual(points, 15)
        self.assertEqual([item[0] for item in seen], ["daily", "weekly", "newbie"])
        self.assertEqual(len(messages), 3)
        self.assertIn("每周任务", messages[1])

    def test_settle_all_tasks_skips_newbie_when_requested(self):
        client = object.__new__(MODULE.ChatGLMClient)
        client.key = "uid-2"
        client.state = {"onboarding": {}}
        seen = []

        def fake_settle(category, label):
            seen.append(category["code"])
            return 1, 5, "%s：完成 1 个，+5 积分" % label

        client.task_center = lambda: make_center()
        client.settle_tasks = fake_settle
        _, _, messages = client.settle_all_tasks(make_center(), skip_newbie=True)
        self.assertEqual(seen, ["daily", "weekly"])
        self.assertTrue(any("跳过" in message for message in messages))

    def test_run_account_uses_all_task_categories(self):
        client = FakeClient()
        ok, message = MODULE.run_account(client, query_only=False)
        self.assertTrue(ok)
        self.assertIn("settle_all", client.calls)
        self.assertIn("每日任务", message)
        self.assertIn("每周任务", message)
        self.assertIn("当前积分 10", message)


class ChatGLMHeaderFingerprintTests(unittest.TestCase):
    def test_headers_carry_consistent_edge_fingerprint(self):
        headers = MODULE.build_headers("tok", "device-1")
        self.assertIn("Edg/143.0.0.0", headers["User-Agent"])
        self.assertIn('v="143"', headers["Sec-Ch-Ua"])
        self.assertEqual('"Windows"', headers["Sec-Ch-Ua-Platform"])
        self.assertEqual("?0", headers["Sec-Ch-Ua-Mobile"])
        self.assertEqual("same-origin", headers["Sec-Fetch-Site"])
        self.assertEqual("browser_extension", headers["X-App-Fr"])
        self.assertEqual("zh", headers["X-Lang"])
        self.assertEqual("device-1", headers["X-Device-Id"])
        self.assertEqual("2.0.7", headers["X-App-Version"])
        self.assertEqual(32, len(headers["X-Request-Id"]))
        self.assertEqual("Bearer tok", headers["Authorization"])
        # 每个请求的 X-Request-Id 都不同
        other = MODULE.build_headers("tok", "device-1")
        self.assertNotEqual(headers["X-Request-Id"], other["X-Request-Id"])


if __name__ == "__main__":
    unittest.main()
