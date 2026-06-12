# Deploy C358 Online lên VPS

## Chuẩn bị VPS

```bash
sudo apt update
sudo apt install docker.io docker-compose-plugin nginx certbot python3-certbot-nginx
sudo ufw allow 80
sudo ufw allow 443
```

## Chạy bằng Docker Compose

Tạo `.env` từ `.env.example`, đặt các biến thật:

```bash
cp .env.example .env
```

Chạy:

```bash
docker compose -f docker-compose.prod.yml up -d --build
```

Backend nội bộ chạy port `8000`, frontend port `8080`. Dùng Nginx reverse proxy:

```nginx
server {
  server_name your-domain.com;
  location / { proxy_pass http://127.0.0.1:8080; }
  location /api/ { proxy_pass http://127.0.0.1:8000/api/; }
}
```

Cấp HTTPS:

```bash
sudo certbot --nginx -d your-domain.com
```

Đăng nhập `DTYNS / 040820044@`, đổi mật khẩu ngay.
