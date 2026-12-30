import json
import unittest
from http.client import HTTPConnection
from threading import Thread

from backend.server import Academy


class AccessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = Academy(port=0)
        Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def call(self, path="/api/assessments", cookie="", body=None):
        client = HTTPConnection(*self.server.server_address, timeout=3)
        self.addCleanup(client.close)
        headers = {"Cookie": cookie, "Content-Type": "application/json"}
        if body is None:
            client.request("GET", path, headers=headers)
        else:
            client.request("POST", path, json.dumps(body), headers)
        response = client.getresponse()
        return response.status, json.loads(response.read()), response.getheader("Set-Cookie", "").split(";")[0]

    def login(self, user):
        code = next(key for key, uid in self.server.codes.items() if uid == user)
        status, _, cookie = self.call("/api/login", body={"code": code})
        self.assertEqual(status, 200)
        return cookie

    def test_managers_only_see_their_own_completed_records(self):
        design = self.login(1)
        engineering = self.login(2)
        status, data, _ = self.call(cookie=design)
        self.assertEqual(status, 200)
        rows = data["assessments"]
        self.assertEqual(len(rows), 8)
        self.assertTrue(all(row["status"] == "Completed" and row["completedOn"] for row in rows))
        self.assertNotIn("Leo Park", str(data))
        self.assertNotIn("Secure Coding", str(data))
        status, data, _ = self.call(cookie=engineering)
        self.assertEqual(status, 200)
        self.assertEqual([row["employee"] for row in data["assessments"]], ["Leo Park"])

    def test_cannot_override_team(self):
        cookie = self.login(1)
        for query in ("teamId=2", "managerId=2", "employeeId=10"):
            status, data, _ = self.call("/api/assessments?" + query, cookie)
            self.assertEqual(status, 400)
            self.assertEqual(set(data), {"error"})

    def test_authentication_and_role(self):
        self.assertEqual(self.call()[0], 401)
        self.assertEqual(self.call(cookie="academy=fake")[0], 401)
        self.assertEqual(self.call(cookie=self.login(3))[0], 403)
        self.assertEqual(self.call("/api/login", body={"code": "bad"})[0], 401)

    def test_logout_revokes_cookie(self):
        cookie = self.login(1)
        self.assertEqual(self.call("/api/logout", cookie, {})[0], 200)
        self.assertEqual(self.call(cookie=cookie)[0], 401)
