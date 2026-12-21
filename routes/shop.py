import hmac
import secrets

from flask import Blueprint, abort, flash, redirect, render_template, request, session, url_for

shop = Blueprint("shop", __name__)

# 실제 쇼핑몰에서는 상품 정보를 데이터베이스에서 가져옵니다.
PRODUCTS = [
    {
        "id": "jacket",
        "name": "에센셜 오버핏 재킷",
        "category": "아우터",
        "price": 89000,
        "image": "https://picsum.photos/seed/vibe-jacket/600/750",
        "tag": "BEST",
    },
    {
        "id": "shirt",
        "name": "클래식 코튼 셔츠",
        "category": "상의",
        "price": 49000,
        "image": "https://picsum.photos/seed/vibe-shirt/600/750",
        "tag": "NEW",
    },
    {
        "id": "denim",
        "name": "데일리 와이드 데님",
        "category": "하의",
        "price": 59000,
        "image": "https://picsum.photos/seed/vibe-denim/600/750",
        "tag": "BEST",
    },
    {
        "id": "bag",
        "name": "미니멀 숄더백",
        "category": "액세서리",
        "price": 39000,
        "image": "https://picsum.photos/seed/vibe-bag/600/750",
        "tag": "NEW",
    },
]
PRODUCT_BY_ID = {product["id"]: product for product in PRODUCTS}


def csrf_token():
    # 폼을 다른 사이트에서 임의로 제출하지 못하도록 세션별 토큰을 사용합니다.
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_urlsafe(32)
    return session["csrf_token"]


@shop.before_request
def check_csrf():
    if request.method == "POST":
        token = session.get("csrf_token", "")
        submitted = request.form.get("csrf_token", "")
        if not token or not hmac.compare_digest(token.encode(), submitted.encode()):
            abort(403, description="페이지를 새로고침한 뒤 다시 시도해 주세요.")


@shop.get("/")
def index():
    query = request.args.get("q", "").strip()[:100]
    category = request.args.get("category", "")
    categories = [product["category"] for product in PRODUCTS]
    if category not in categories:
        category = ""

    products = [
        product
        for product in PRODUCTS
        if (not category or product["category"] == category)
        and (not query or query.casefold() in product["name"].casefold())
    ]
    cart = session.get("cart", {})
    cart_items = [
        {"product": PRODUCT_BY_ID[product_id], "quantity": quantity}
        for product_id, quantity in cart.items()
        if product_id in PRODUCT_BY_ID
    ]
    total = sum(item["product"]["price"] * item["quantity"] for item in cart_items)
    return render_template(
        "index.html",
        products=products,
        categories=categories,
        category=category,
        query=query,
        cart_items=cart_items,
        cart_count=sum(item["quantity"] for item in cart_items),
        total=total,
        csrf_token=csrf_token(),
    )


@shop.post("/cart/add")
def add_to_cart():
    product_id = request.form.get("product_id", "")
    if product_id not in PRODUCT_BY_ID:
        abort(400, description="상품을 찾을 수 없어요.")

    cart = session.get("cart", {})
    if cart.get(product_id, 0) >= 99:
        flash("상품은 최대 99개까지 담을 수 있어요.", "warning")
    else:
        cart[product_id] = cart.get(product_id, 0) + 1
        session["cart"] = cart
        flash(f"{PRODUCT_BY_ID[product_id]['name']}을(를) 장바구니에 담았어요.", "success")
    return redirect(url_for("shop.index", _anchor="products"))


@shop.post("/cart/update")
def update_cart():
    product_id = request.form.get("product_id", "")
    quantity = request.form.get("quantity", type=int)
    cart = session.get("cart", {})
    if product_id not in cart or quantity is None or not 0 <= quantity <= 99:
        flash("장바구니 상품과 수량을 확인해 주세요.", "warning")
    else:
        if quantity == 0:
            cart.pop(product_id)
        else:
            cart[product_id] = quantity
        session["cart"] = cart
        flash("장바구니를 변경했어요.", "success")
    return redirect(url_for("shop.index", _anchor="cart"))


@shop.post("/checkout")
def checkout():
    name = request.form.get("name", "").strip()
    address = request.form.get("address", "").strip()
    if not session.get("cart"):
        flash("장바구니가 비어 있어요.", "warning")
    elif not name or len(name) > 60 or not address or len(address) > 200:
        flash("받는 분과 배송 주소를 확인해 주세요.", "warning")
    else:
        # 주문 정보는 저장하거나 전송하지 않는 화면 데모입니다.
        session.pop("cart", None)
        flash("데모 주문이 접수되었어요. 실제 결제나 배송은 진행되지 않아요.", "success")
    return redirect(url_for("shop.index", _anchor="cart"))
