#!/usr/bin/env bash
# ==============================================================================
# Simple Planner - Automated VPS Deployment & Setup Script
# Target OS: Ubuntu 22.04 LTS
# ==============================================================================

set -euo pipefail

# Configuration Defaults (Override via environment variables if desired)
APP_DIR="/var/www/simpleplanner"
DOMAIN="simpleplanner.blottogbar.no"
DB_NAME="simple_planner"
DB_USER="simpleplanner_user"
DB_PASS="${DB_PASSWORD:-$(openssl rand -base64 16 | tr -dc 'a-zA-Z0-9' | head -c 16)}"
SSL_EMAIL="${SSL_EMAIL:-admin@${DOMAIN}}"

echo "========================================================="
echo "   🚀 Starting Simple Planner VPS Automated Deployment"
echo "========================================================="

# 1. Require root / sudo
if [ "$EUID" -ne 0 ]; then
  echo "[-] Please run this script with sudo or as root: sudo bash deploy.sh"
  exit 1
fi

echo "[1/8] Updating system packages & installing prerequisites..."
apt update -y
apt install -y python3-venv python3-pip python3-dev libpq-dev postgresql postgresql-contrib nginx certbot python3-certbot-nginx git ufw

# 2. Cleanup conflicting web services (e.g. Apache)
echo "[2/8] Cleaning up conflicting web services..."
systemctl stop apache2 2>/dev/null || true
systemctl disable apache2 2>/dev/null || true
rm -f /etc/nginx/sites-enabled/default

# 3. Configure PostgreSQL
echo "[3/8] Configuring PostgreSQL database and user..."
systemctl start postgresql
systemctl enable postgresql

# Create user if not exists
sudo -u postgres psql -tAc "SELECT 1 FROM pg_roles WHERE rolname='${DB_USER}'" | grep -q 1 || \
sudo -u postgres psql -c "CREATE USER ${DB_USER} WITH PASSWORD '${DB_PASS}';"

# Create database if not exists
sudo -u postgres psql -tAc "SELECT 1 FROM pg_database WHERE datname='${DB_NAME}'" | grep -q 1 || \
sudo -u postgres psql -c "CREATE DATABASE ${DB_NAME} OWNER ${DB_USER};"

sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE ${DB_NAME} TO ${DB_USER};"

# 4. Setup Project Directory & Permissions
echo "[4/8] Setting up application directory..."
mkdir -p "${APP_DIR}"
if [ "$(pwd)" != "${APP_DIR}" ]; then
  cp -r . "${APP_DIR}/"
fi
cd "${APP_DIR}"

# 5. Virtual Environment & Dependencies
echo "[5/8] Setting up Python virtual environment..."
if [ ! -d "${APP_DIR}/venv" ]; then
  python3 -m venv "${APP_DIR}/venv"
fi
"${APP_DIR}/venv/bin/pip" install --upgrade pip
"${APP_DIR}/venv/bin/pip" install -r "${APP_DIR}/requirements.txt"

# 6. Generate .env if missing
if [ ! -f "${APP_DIR}/.env" ]; then
  echo "[*] Generating production .env configuration..."
  SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(50))")
  cat << EOF > "${APP_DIR}/.env"
DEBUG=False
SECRET_KEY=${SECRET_KEY}
ALLOWED_HOSTS=${DOMAIN},127.0.0.1,localhost
CSRF_TRUSTED_ORIGINS=https://${DOMAIN}
DB_NAME=${DB_NAME}
DB_USER=${DB_USER}
DB_PASSWORD=${DB_PASS}
DB_HOST=127.0.0.1
DB_PORT=5432
EOF
  chmod 600 "${APP_DIR}/.env"
fi

# Run Django Migrations & Collect Static
echo "[6/8] Running database migrations & collecting static assets..."
"${APP_DIR}/venv/bin/python" "${APP_DIR}/manage.py" migrate --noinput
"${APP_DIR}/venv/bin/python" "${APP_DIR}/manage.py" collectstatic --noinput

# Fix Ownership
chown -R www-data:www-data "${APP_DIR}"
chmod -R 755 "${APP_DIR}/static"

# 7. Configure Gunicorn Systemd Service
echo "[7/8] Configuring Gunicorn systemd service..."
cat << EOF > /etc/systemd/system/gunicorn_simpleplanner.service
[Unit]
Description=Gunicorn daemon for Simple Planner
After=network.target postgresql.service

[Service]
User=www-data
Group=www-data
WorkingDirectory=${APP_DIR}
EnvironmentFile=${APP_DIR}/.env
ExecStart=${APP_DIR}/venv/bin/gunicorn \\
          --workers 3 \\
          --bind unix:/run/gunicorn_simpleplanner.sock \\
          --access-logfile - \\
          --error-logfile - \\
          kanban_project.wsgi:application

Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl restart gunicorn_simpleplanner
systemctl enable gunicorn_simpleplanner

# 8. Configure Nginx
echo "[8/8] Configuring Nginx reverse proxy..."
cat << EOF > /etc/nginx/sites-available/${DOMAIN}
server {
    listen 80;
    listen [::]:80;
    server_name ${DOMAIN};

    client_max_body_size 10M;

    location /static/ {
        alias ${APP_DIR}/static/;
        expires 30d;
        access_log off;
        add_header Cache-Control "public, max-age=2592000";
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/run/gunicorn_simpleplanner.sock;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF

ln -sf /etc/nginx/sites-available/${DOMAIN} /etc/nginx/sites-enabled/
nginx -t
systemctl reload nginx

# 9. Configure UFW Firewall
if command -v ufw >/dev/null 2>&1; then
  ufw allow OpenSSH >/dev/null 2>&1 || true
  ufw allow 'Nginx Full' >/dev/null 2>&1 || true
  ufw --force enable >/dev/null 2>&1 || true
fi

echo "========================================================="
echo "   ✅ Simple Planner Deployed Successfully!"
echo "========================================================="
echo ""
echo "👉 Web URL (HTTP): http://${DOMAIN}"
echo ""
echo "🔒 To enable HTTPS with SSL certificate, run:"
echo "   sudo certbot --nginx -d ${DOMAIN} --non-interactive --agree-tos -m ${SSL_EMAIL} --redirect"
echo ""
echo "🛠️ Useful management commands:"
echo "   • Gunicorn Status: sudo systemctl status gunicorn_simpleplanner"
echo "   • App Logs:        sudo journalctl -u gunicorn_simpleplanner -f"
echo "   • Create Admin:    cd ${APP_DIR} && sudo -u www-data venv/bin/python manage.py createsuperuser"
echo ""
