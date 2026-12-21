import os
import secrets
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask


def create_app(test_config=None):
    """쇼핑몰 앱을 만들고 필요한 설정과 라우트를 연결합니다."""
    load_dotenv(Path(__file__).parent / ".env")

    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config is not None:
        app.config.update(test_config)
    elif not os.environ.get("SECRET_KEY"):
        app.logger.warning(
            "SECRET_KEY가 설정되지 않아 임시 키를 사용합니다. "
            "서버 재시작 시 장바구니가 초기화됩니다."
        )

    from routes.shop import shop

    app.register_blueprint(shop)
    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=8000)
