# Deploy C358 Online lên Railway

1. Push project lên GitHub.
2. Railway: **New Project** -> **Deploy from GitHub repo**.
3. Tạo PostgreSQL service.
4. Deploy backend bằng Dockerfile trong `backend/`.
5. Set biến môi trường backend:
   - `SECRET_KEY`
   - `DATABASE_URL`
   - `ACCESS_TOKEN_EXPIRE_MINUTES=1440`
   - `CORS_ORIGINS=https://your-frontend-domain`
   - `ADMIN_DEFAULT_USERNAME=DTYNS`
   - `ADMIN_DEFAULT_PASSWORD=040820044@`
6. Deploy frontend như static/Vite service.
7. Set frontend env:

```text
VITE_API_BASE_URL=https://your-backend-domain/api
```

8. Cấu hình domain public cho frontend và backend.
9. Đăng nhập admin mặc định rồi đổi mật khẩu.
