# Simple Planner - Production Deployment Guide (Ubuntu 22.04 LTS)

This guide walks you through deploying **Simple Planner** to an **Ubuntu 22.04 LTS** VPS using **PostgreSQL**, **Gunicorn (Systemd)**, **Nginx**, and **Let's Encrypt (Certbot)** for SSL/TLS.

It includes commands to **detect, clean up, and overwrite any pre-existing or conflicting configurations** from previous setups.

---

## Architecture Overview

* **Domain:** `simpleplanner.blottogbar.no`
* **Application Path:** `/var/www/simpleplanner`
* **WSGI Application Server:** Gunicorn (bound to Unix domain socket `/run/gunicorn_simpleplanner.sock`)
* **Reverse Proxy:** Nginx (port 80 → 443 SSL redirect, proxying dynamic traffic to Gunicorn and serving `/static/`)
* **Database:** PostgreSQL (`simple_planner` database)
* **SSL/TLS:** Let's Encrypt automated via Certbot

---

## ⚡ Fast Automated 1-Command Deployment (Recommended)

After cloning the repository onto your VPS, you can run the included automated setup script to handle everything (packages, PostgreSQL, `.env`, virtualenv, migrations, static assets, Gunicorn, and Nginx):

```bash
# 1. Clone repository
sudo mkdir -p /var/www/simpleplanner
sudo chown -R $USER:www-data /var/www/simpleplanner
git clone https://github.com/erlfas/simple-planner.git /var/www/simpleplanner

# 2. Run the automated deployment script
cd /var/www/simpleplanner
sudo bash deploy.sh
```

*(Once complete, follow the prompt to activate SSL with `sudo certbot --nginx -d simpleplanner.blottogbar.no`)*

---

## Step 0: Clean Up Conflicting Services & Old Setups

If your VPS already has an older version of this app, conflicting services, or default web servers running, run these cleanup steps first:

### 1. Stop & Remove Conflicting Web Services (e.g. Apache or Old Gunicorn)
```bash
# Stop and disable Apache if it was installed (prevent port 80/443 conflicts)
sudo systemctl stop apache2 2>/dev/null || true
sudo systemctl disable apache2 2>/dev/null || true

# Stop old Gunicorn service if present and remove stale socket files
sudo systemctl stop gunicorn_simpleplanner 2>/dev/null || true
sudo systemctl disable gunicorn_simpleplanner 2>/dev/null || true
sudo rm -f /run/gunicorn_simpleplanner.sock /run/gunicorn_simpleplanner.pid
```

### 2. Clean Conflicting Nginx Site Configurations
```bash
# Remove default Nginx site if active
sudo rm -f /etc/nginx/sites-enabled/default

# Remove old/stale simpleplanner symlinks
sudo rm -f /etc/nginx/sites-enabled/simpleplanner* /etc/nginx/sites-enabled/kanban*
```

### 3. (Optional) Reset PostgreSQL User & Database (Clean Slate)
> [!CAUTION]
> This wipes any previous `simple_planner` database data on the VPS. Skip if you want to preserve existing data!
```bash
sudo -u postgres psql -c "DROP DATABASE IF EXISTS simple_planner;"
sudo -u postgres psql -c "DROP USER IF EXISTS simpleplanner_user;"
```

### 4. (Optional) Clean Stale Deployment Directory
```bash
# Backup existing directory if needed, then remove to ensure clean clone
sudo rm -rf /var/www/simpleplanner
```

---

## Step 1: System Packages & PostgreSQL Setup

SSH into your VPS and install/verify dependencies:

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

# 4. Create dedicated PostgreSQL user & database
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

# 2. Clone repository
git clone https://github.com/erlfas/simple-planner.git /var/www/simpleplanner

# 3. Create virtual environment & install dependencies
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

# Apply database schema migrations on PostgreSQL
python manage.py migrate

# Collect static assets into /var/www/simpleplanner/static/
python manage.py collectstatic --noinput

# Set web server file ownership & permissions
sudo chown -R www-data:www-data /var/www/simpleplanner
sudo chmod -R 755 /var/www/simpleplanner/static
```

---

## Step 5: Systemd Service for Gunicorn

Overwriting `/etc/systemd/system/gunicorn_simpleplanner.service`:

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
sudo systemctl restart gunicorn_simpleplanner
sudo systemctl enable gunicorn_simpleplanner

# Verify service status
sudo systemctl status gunicorn_simpleplanner
```

---

## Step 6: Configure Nginx & SSL Certificate

1. Overwrite Nginx site config at `/etc/nginx/sites-available/simpleplanner.blottogbar.no`:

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

2. Enable the site configuration and test Nginx syntax:

```bash
sudo ln -sf /etc/nginx/sites-available/simpleplanner.blottogbar.no /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

3. Obtain / Re-issue SSL Certificate with Certbot:

```bash
# Acquire SSL certificate and configure HTTPS redirection
sudo certbot --nginx -d simpleplanner.blottogbar.no --non-interactive --agree-tos --redirect -m your-email@example.com
```

---

## Step 7: Troubleshooting & Verification

* **Check if port 80 / 443 are in conflict:**
  ```bash
  sudo ss -tulpn | grep -E ':(80|443|5432)'
  ```
* **Check Gunicorn socket file exists & permissions:**
  ```bash
  ls -la /run/gunicorn_simpleplanner.sock
  ```
* **View live application logs:**
  ```bash
  sudo journalctl -u gunicorn_simpleplanner -f
  ```
* **View Nginx error logs:**
  ```bash
  sudo tail -f /var/log/nginx/error.log
  ```
* **Create Django Superuser (for `/admin/`):**
  ```bash
  cd /var/www/simpleplanner
  source venv/bin/activate
  python manage.py createsuperuser
  ```
