# VIBE-FASHION

Python 3.15와 Flask로 만든 패션 쇼핑몰 데모입니다. 앱 팩토리(`create_app`)와 블루프린트를 사용하며, HTML과 CSS를 별도 폴더에 분리했습니다.

## Windows에서 실행하기

Python 3.15를 설치한 뒤 프로젝트 폴더에서 PowerShell을 열고 실행하세요.

```powershell
py -3.15 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

`.env` 파일의 `SECRET_KEY`에 아래 명령으로 생성한 값을 입력하세요.

```powershell
.\.venv\Scripts\python -c "import secrets; print(secrets.token_hex(32))"
.\.venv\Scripts\python app.py
```

브라우저에서 [http://127.0.0.1:8000](http://127.0.0.1:8000)을 여세요. `SECRET_KEY`가 없으면 실행할 때마다 임시 키가 만들어져 기존 장바구니가 초기화됩니다. `.env`는 Git에 올리지 마세요.

## 기능과 제한

- Bootstrap 5.3과 picsum.photos를 사용하는 반응형 화면과 더미 상품 4개
- 상품 검색 및 카테고리 필터, 장바구니 수량 변경과 삭제
- 입력 정보를 받는 데모 주문 화면

상품 이미지는 실제 상품과 무관하며, Bootstrap과 이미지 표시에 인터넷 연결이 필요합니다. 주문 정보는 저장되지 않고 실제 결제·배송도 이루어지지 않습니다. 장바구니는 서명된 브라우저 세션 쿠키에 보관됩니다.

`supabase` 패키지와 `.env`의 Supabase 설정은 향후 연동을 위한 자리이며 현재 사용하지 않습니다. Gunicorn은 Windows에서 동작하지 않으므로 Windows 설치에서는 제외됩니다. Linux 배포 시 동일한 `SECRET_KEY`를 모든 워커에서 사용하고 `gunicorn "app:create_app()"`으로 실행할 수 있습니다. Flask 내장 서버와 이 데모는 실제 상점 운영에 적합하지 않습니다.

## 테스트

```powershell
.\.venv\Scripts\python -m unittest discover -s tests -v
```
