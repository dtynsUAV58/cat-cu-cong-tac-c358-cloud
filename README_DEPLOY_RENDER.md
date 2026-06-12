# Deploy C358 Online lên Render

1. Push thư mục `cat_cu_cong_tac_c358_cloud` lên GitHub.
2. Trên Render, tạo PostgreSQL managed database.
3. Tạo Web Service cho backend từ thư mục `backend`.
4. Có thể dùng `backend/render.yaml` hoặc Dockerfile.
5. Set biến môi trường:
   - `SECRET_KEY`
   - `DATABASE_URL`
   - `ACCESS_TOKEN_EXPIRE_MINUTES=1440`
   - `CORS_ORIGINS=https://your-frontend.onrender.com`
      - `ADMIN_DEFAULT_USERNAME=DTYNS`
      - `ADMIN_DEFAULT_PASSWORD=040820044@`
6. Tạo Static Site cho frontend từ thư mục `frontend`.
7. Build command:

```bash
npm install && npm run build
```

8. Publish directory:

```text
dist
```

9. Set frontend env:

```text
VITE_API_BASE_URL=https://your-backend.onrender.com/api
```

10. Deploy, lấy link HTTPS, đăng nhập `DTYNS / 040820044@`, sau đó đổi mật khẩu.
