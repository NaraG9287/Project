import re
import unittest

from app import create_app


class ShopTests(unittest.TestCase):
    def setUp(self):
        app = create_app({"TESTING": True, "SECRET_KEY": "test-key"})
        self.client = app.test_client()

    def token(self):
        page = self.client.get("/").get_data(as_text=True)
        match = re.search(r'name="csrf_token" value="([^"]+)"', page)
        self.assertIsNotNone(match)
        return match.group(1)

    def test_home_and_search(self):
        home = self.client.get("/").get_data(as_text=True)
        self.assertEqual(home.count('class="product-card"'), 4)
        self.assertIn("VIBE-FASHION", home)
        search = self.client.get("/", query_string={"q": "셔츠"}).get_data(as_text=True)
        self.assertIn("클래식 코튼 셔츠", search)
        self.assertNotIn("데일리 와이드 데님", search)
        category = self.client.get("/", query_string={"category": "하의"}).get_data(as_text=True)
        self.assertIn("데일리 와이드 데님", category)
        self.assertNotIn("클래식 코튼 셔츠", category)

    def test_cart_update_and_checkout(self):
        token = self.token()
        self.client.post("/cart/add", data={"csrf_token": token, "product_id": "shirt"})
        response = self.client.post(
            "/cart/update",
            data={"csrf_token": token, "product_id": "shirt", "quantity": "2"},
            follow_redirects=True,
        )
        self.assertIn("98,000원", response.get_data(as_text=True))
        invalid = self.client.post(
            "/checkout",
            data={"csrf_token": token, "name": "", "address": "서울"},
            follow_redirects=True,
        )
        self.assertIn("받는 분과 배송 주소를 확인", invalid.get_data(as_text=True))
        order = self.client.post(
            "/checkout",
            data={"csrf_token": token, "name": "홍길동", "address": "서울"},
            follow_redirects=True,
        ).get_data(as_text=True)
        self.assertIn("데모 주문이 접수되었어요", order)
        self.assertIn("장바구니가 비어 있어요", order)

    def test_removal_and_csrf(self):
        token = self.token()
        self.assertEqual(self.client.post("/cart/add", data={"product_id": "shirt"}).status_code, 403)
        self.assertEqual(
            self.client.post(
                "/cart/add", data={"csrf_token": "잘못된 토큰", "product_id": "shirt"}
            ).status_code,
            403,
        )
        self.client.post("/cart/add", data={"csrf_token": token, "product_id": "shirt"})
        response = self.client.post(
            "/cart/update",
            data={"csrf_token": token, "product_id": "shirt", "quantity": "0"},
            follow_redirects=True,
        )
        self.assertIn("장바구니가 비어 있어요", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
