# Simple Planner - Production Deployment Guide (Ubuntu 22.04 LTS)

This guide walks you through deploying **Simple Planner** to an **Ubuntu 22.04 LTS** VPS using **PostgreSQL**, **Gunicorn (Systemd)**, **Nginx**, and **Let's Encrypt (Certbot)** for SSL/TLS.

---

## Architecture Overview

* **Domain:** `simpleplanner.blottogbar.no`
* **Application Path:** `/var/www/simpleplanner`
* **WSGI Application Server:** Gunicorn (bound to Unix domain socket `/run/gunicorn_simpleplanner.sock`)
* **Reverse Proxy:** Nginx (port 80 → 443 SSL redirect, proxying dynamic traffic to Gunicorn and serving `/static/`)
* **Database:** PostgreSQL (`simple_planner` database)
* **SSL/TLS:** Let's Encrypt automated via Certbot

---

## Step 1: System Packages & PostgreSQL Setup

SSH into your VPS and install the required dependencies:

```bash
# 1. Update system packages
sudo apt update && sudo apt upgrade -y

# 2. Install Python, PostgreSQL, Nginx, Certbot, and build tools
sudo apt install -y python3-venv python3-pip python3-dev libpq-dev postgresql postgresql-contrib nginx certbot python3-certbot-nginx git ufw

# 3. Configure Host Firewall (UFW)
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw --force enable

# 4. Create dedicated unprivileged PostgreSQL user & database
sudo -u postgres psql -c "CREATE USER simpleplanner_user WITH PASSWORD 'YOUR_STRONG_DB_PASSWORD';"
sudo -u postgres psql -c "CREATE DATABASE simple_planner OWNER simpleplanner_user;"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE simple_planner TO simpleplanner_user;"
```

---

## Step 2: Clone Code & Virtual Environment

```bash
# 1. Create web directory & set user permissions
sudo mkdir -p /var/www/simpleplanner
sudo chown -R $USER:www-data /var/www/simpleplanner

# 2. Clone the repository
git clone https://github.com/erlfas/simple-planner.git /var/www/simpleplanner

# 3. Create virtual environment & install requirements
cd /var/www/simpleplanner
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## Step 3: Production Environment Variables (`.env`)

Create the environment file `/var/www/simpleplanner/.env`:

```bash
cat << 'EOF' > /var/www/simpleplanner/.env
DEBUG=False
SECRET_KEY=CHANGE_THIS_TO_A_RANDOM_LONG_SECRET_KEY_STRING_1234567890
ALLOWED_HOSTS=simpleplanner.blottogbar.no,127.0.0.1,localhost
CSRF_TRUSTED_ORIGINS=https://simpleplanner.blottogbar.no
DB_NAME=simple_planner
DB_USER=simpleplanner_user
DB_PASSWORD=YOUR_STRONG_DB_PASSWORD
DB_HOST=127.0.0.1
DB_PORT=5432
EOF

# Lock down permissions (readable only by owner/root)
chmod 600 /var/www/simpleplanner/.env
```

---

## Step 4: Run Migrations & Collect Static Assets

```bash
cd /var/www/simpleplanner
source venv/bin/activate

# Apply database migrations on PostgreSQL
python manage.py migrate

# Collect static assets into /var/www/simpleplanner/static/
python manage.py collectstatic --noinput

# Ensure www-data ownership
sudo chown -R www-data:www-data /var/www/simpleplanner
sudo chmod -R 755 /var/www/simpleplanner/static
```

---

## Step 5: Systemd Service for Gunicorn

Create `/etc/systemd/system/gunicorn_simpleplanner.service`:

```bash
sudo tee /etc/systemd/system/gunicorn_simpleplanner.service << 'EOF'
[Unit]
Description=Gunicorn daemon for Simple Planner
After=network.target postgresql.service

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/simpleplanner
EnvironmentFile=/var/www/simpleplanner/.env
ExecStart=/var/www/simpleplanner/venv/bin/gunicorn \
          --workers 3 \
          --bind unix:/run/gunicorn_simpleplanner.sock \
          --access-logfile - \
          --error-logfile - \
          kanban_project.wsgi:application

Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
```

Start and enable Gunicorn:

```bash
sudo systemctl daemon-reload
sudo systemctl start gunicorn_simpleplanner
sudo systemctl enable gunicorn_simpleplanner
```

Verify service status:
```bash
sudo systemctl status gunicorn_simpleplanner
```

---

## Step 6: Configure Nginx & SSL Certificate

1. Create Nginx configuration at `/etc/nginx/sites-available/simpleplanner.blottogbar.no`:

```bash
sudo tee /etc/nginx/sites-available/simpleplanner.blottogbar.no << 'EOF'
server {
    listen 80;
    listen [::]:80;
    server_name simpleplanner.blottogbar.no;

    client_max_body_size 10M;

    # Static Assets served directly by Nginx
    location /static/ {
        alias /var/www/simpleplanner/static/;
        expires 30d;
        access_log off;
        add_header Cache-Control "public, max-age=2592000";
    }

    # Pass dynamic traffic to Gunicorn Unix Socket
    location / {
        include proxy_params;
        proxy_pass http://unix:/run/gunicorn_simpleplanner.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
EOF
```

2. Enable the site configuration:

```bash
sudo ln -sf /etc/nginx/sites-available/simpleplanner.blottogbar.no /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

3. Obtain SSL/TLS certificate via Certbot:

```bash
sudo certbot --nginx -d simpleplanner.blottogbar.no
```
*(Certbot will automatically configure HTTPS redirection and certificates)*

---

## Step 7: Useful Management Commands

* **Check Gunicorn service status:**
  ```bash
  sudo systemctl status gunicorn_simpleplanner
  ```
* **Restart Gunicorn after code updates:**
  ```bash
  sudo systemctl restart gunicorn_simpleplanner
  ```
* **View live application logs:**
  ```bash
  sudo journalctl -u gunicorn_simpleplanner -f
  ```
* **View Nginx error logs:**
  ```bash
  sudo tail -f /var/log/nginx/error.log
  ```
* **Create a Django Superuser (for `/admin/`):**
  ```bash
  cd /var/www/simpleplanner
  source venv/bin/activate
  python manage.py createsuperuser
  ```
