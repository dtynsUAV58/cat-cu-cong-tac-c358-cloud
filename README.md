# Cắt cử công tác C358 Online

Đây là bản online/PWA của app cắt cử công tác Đại đội 358. App chạy qua link HTTPS công khai nên điện thoại, laptop hoặc máy tính khác có Internet đều truy cập được, không cần chung Wi-Fi và không cần mở VS Code.

## Kiến trúc

- Backend: FastAPI, SQLAlchemy, JWT, phân quyền `admin`, `manager`, `viewer`.
- Database online: PostgreSQL qua biến môi trường `DATABASE_URL`.
- Frontend: React + Vite, responsive, PWA có manifest và service worker.
- Deploy: chuẩn bị sẵn Render, Railway và VPS Docker.

## Chạy local để test

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Frontend:

```bash
cd frontend
npm install
cp .env.example .env
npm run dev -- --host 0.0.0.0
```

## Đăng nhập admin mặc định

- Username: `DTYNS`
- Password: `040820044@`

Sau khi đăng nhập, app cảnh báo đổi mật khẩu. Vào **Cài đặt** để đổi.

## Import danh sách

Admin vào tab **Danh sách**, chọn **Import Word**, tải file `data/danh sách các lớp c358.docx`.

Hoặc chạy:

```bash
cd backend
python scripts/import_word.py "../../data/danh sách các lớp c358.docx"
```

## Cắt cử công tác

Manager hoặc admin vào tab **Cắt cử**, nhập nhiệm vụ, số người, tick cộng, lớp và bấm **Tự động chọn**. Preview không đổi dữ liệu. Chỉ khi bấm **Xác nhận công tác**, tick mới tăng và lịch sử mới được ghi.

## Dùng trên điện thoại và máy tính

Mở link frontend public bằng Chrome/Safari/Edge, đăng nhập tài khoản được cấp. Dữ liệu nằm trong PostgreSQL online nên đồng bộ giữa các thiết bị.

## Cài ra màn hình chính

Xem [README_INSTALL_APP.md](README_INSTALL_APP.md).

## Deploy

- Render: xem [README_DEPLOY_RENDER.md](README_DEPLOY_RENDER.md)
- Railway: xem [README_DEPLOY_RAILWAY.md](README_DEPLOY_RAILWAY.md)
- VPS: xem [README_DEPLOY_VPS.md](README_DEPLOY_VPS.md)

## Sao lưu và khôi phục

Với PostgreSQL online, ưu tiên backup managed của nhà cung cấp. Với VPS có thể dùng:

```bash
cd backend
DATABASE_URL=postgresql://... python scripts/backup_database.py
```

Khôi phục bằng `psql` hoặc công cụ restore của nhà cung cấp.

## Migrate từ app cũ

```bash
cd backend
python scripts/migrate_from_old_sqlite.py ../../cong_tac_c358.db
```

Script chuyển `people` và lịch sử nếu có, không ghi trùng theo `name + class_name`.
