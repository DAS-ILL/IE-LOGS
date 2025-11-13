# IE LOGS - Deployment Guide for CentOS

## Overview
This guide provides step-by-step instructions to deploy the IE LOGS project tracking application on CentOS.

## Architecture
- **OS**: CentOS 7/8
- **Backend**: Python 3.8+ with Flask
- **Database**: Microsoft SQL Server 2019+ (separate Windows server at 192.168.1.201)
- **Web Server**: Gunicorn + Nginx
- **Authentication**: SQL Server Authentication (can be extended to Domain)

---

## PART 1: SQL SERVER DATABASE SETUP (Windows Server)

### Step 1: Run Database Setup Script on Windows
1. Open **SQL Server Management Studio**
2. Connect to your SQL Server: `192.168.1.201`
3. Open the file: `01_DATABASE_SETUP.sql`
4. Execute the entire script
5. Verify tables, stored procedures, and data were created:
   ```sql
   SELECT name FROM sys.tables WHERE name IN ('Users', 'ProjectLogs', 'ProjectCourt', 'Reviewers', 'ProjectStatus')
   ```

### Step 2: Verify Database Connection Settings
```
Server: 192.168.1.201
Database: IE_LOGS_DB
Username: kumaran
Password: kumaran@123
Authentication: SQL Server Authentication
```

### Step 3: Create Initial Admin User (Optional)
```sql
INSERT INTO Users (DomainUsername, FullName, Email, IsActive)
VALUES ('your_domain_user', 'Your Name', 'your_email@domain.com', 1)
```

---

## PART 2: CENTOS SERVER SETUP

### Prerequisites Installation

**Step 1: Update System**
```bash
sudo yum update -y
sudo yum groupinstall "Development Tools" -y
```

**Step 2: Install Python and Dependencies**
```bash
sudo yum install python3 python3-pip python3-devel -y
sudo yum install gcc openssl-devel libffi-devel -y
```

**Step 3: Install ODBC Driver for SQL Server**
```bash
# For CentOS 8/Stream 9, use RHEL 8 repository
sudo yum install -y https://packages.microsoft.com/config/rhel/8/packages-microsoft-prod.rpm

# For CentOS Stream 10, use RHEL 9 repository instead
sudo yum install -y https://packages.microsoft.com/config/rhel/9/packages-microsoft-prod.rpm

# Install ODBC Driver (use --nogpgcheck to skip GPG signature verification on Stream 10)
sudo yum install -y --nogpgcheck msodbcsql17 mssql-tools

# Verify installation
odbcinst -q -d -n "ODBC Driver 17 for SQL Server"
# Expected output: [ODBC Driver 17 for SQL Server]
```

**Step 4: Install Nginx**
```bash
sudo yum install nginx -y
sudo systemctl start nginx
sudo systemctl enable nginx
```

### Create Application Directory

**Step 5: Create Project Structure**
```bash
sudo mkdir -p /var/www/ie_logs
sudo mkdir -p /var/www/ie_logs/logs
sudo mkdir -p /var/www/ie_logs/exports
sudo mkdir -p /var/www/ie_logs/uploads
cd /var/www/ie_logs
```

**Step 6: Set Permissions**
```bash
sudo chown -R $(whoami):$(whoami) /var/www/ie_logs
chmod -R 755 /var/www/ie_logs
```

### Deploy Application Files

**Step 7: Copy Application Files**
```bash
# Copy your Flask application files to /var/www/ie_logs
# Files needed:
# - app.py (main Flask application)
# - requirements.txt (Python dependencies)
# - templates/ (HTML templates)
# - .env (configuration file - from .env.example)

cp app.py /var/www/ie_logs/
cp requirements.txt /var/www/ie_logs/
cp -r templates /var/www/ie_logs/
cp .env.example /var/www/ie_logs/.env
```

**Step 8: Edit Configuration**
```bash
nano /var/www/ie_logs/.env
```
Update with your actual values:
```
DB_SERVER=192.168.1.201
DB_NAME=IE_LOGS_DB
DB_USER=kumaran
DB_PASSWORD=kumaran@123
SECRET_KEY=your-secure-random-key
FLASK_PORT=5000
```

### Install Python Dependencies

**Step 9: Create Virtual Environment**
```bash
cd /var/www/ie_logs
python3 -m venv venv
source venv/bin/activate
```

**Step 10: Install Requirements**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Step 11: Test Application Locally**
```bash
python app.py
# You should see: "Database connection successful"
# App running on: http://0.0.0.0:5000
# Press Ctrl+C to stop
```

---

## PART 3: CONFIGURE GUNICORN

**Step 12: Create Gunicorn Config**
```bash
cat > /var/www/ie_logs/wsgi.py << 'EOF'
import os
import sys

# Add the application directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app

if __name__ == "__main__":
    app.run()
EOF
```

**Step 13: Create Systemd Service File**
```bash
sudo cat > /etc/systemd/system/ie-logs.service << 'EOF'
[Unit]
Description=IE LOGS Flask Application
After=network.target

[Service]
User=root
WorkingDirectory=/var/www/ie_logs
Environment="PATH=/var/www/ie_logs/venv/bin"
ExecStart=/var/www/ie_logs/venv/bin/gunicorn \
    --workers 4 \
    --bind 0.0.0.0:5000 \
    --timeout 120 \
    --access-logfile /var/www/ie_logs/logs/access.log \
    --error-logfile /var/www/ie_logs/logs/error.log \
    wsgi:app

Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
```

**Step 14: Start Gunicorn Service**
```bash
sudo systemctl daemon-reload
sudo systemctl start ie-logs
sudo systemctl enable ie-logs
sudo systemctl status ie-logs
```

---

## PART 4: CONFIGURE NGINX REVERSE PROXY

**Step 15: Create Nginx Configuration**
```bash
sudo cat > /etc/nginx/conf.d/ie-logs.conf << 'EOF'
upstream ie_logs_app {
    server 127.0.0.1:5000;
}

server {
    listen 80;
    server_name _;
    client_max_body_size 10M;

    access_log /var/log/nginx/ie_logs_access.log;
    error_log /var/log/nginx/ie_logs_error.log;

    location / {
        proxy_pass http://ie_logs_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    location /static/ {
        alias /var/www/ie_logs/static/;
        expires 30d;
    }
}
EOF
```

**Step 16: Test and Start Nginx**
```bash
sudo nginx -t  # Test configuration
sudo systemctl restart nginx
sudo systemctl enable nginx
```

---

## PART 5: FIREWALL & NETWORK CONFIGURATION

**Step 17: Configure Firewall**
```bash
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --permanent --add-port=5000/tcp
sudo firewall-cmd --reload
```

**Step 18: Verify Services Running**
```bash
sudo systemctl status ie-logs
sudo systemctl status nginx
sudo netstat -tlnp | grep -E '5000|80'
```

---

## PART 6: VERIFY DEPLOYMENT

**Step 19: Test Application**
```bash
curl http://localhost
# Or open browser: http://<centos-ip>
```

**Step 20: Check Logs**
```bash
# Application logs
tail -f /var/www/ie_logs/logs/error.log

# Nginx logs
sudo tail -f /var/log/nginx/ie_logs_error.log
sudo tail -f /var/log/nginx/ie_logs_access.log

# Systemd logs
sudo journalctl -u ie-logs -f
```

---

## PART 7: DATABASE CONNECTIVITY

**Step 21: Test SQL Server Connection**
```bash
# From CentOS, test connection
cd /var/www/ie_logs
source venv/bin/activate
python3 << 'EOF'
import pyodbc
try:
    conn = pyodbc.connect(
        'Driver={ODBC Driver 17 for SQL Server};'
        'Server=192.168.1.201;'
        'Database=IE_LOGS_DB;'
        'UID=kumaran;'
        'PWD=kumaran@123;'
    )
    print("✓ Database connection successful!")
    conn.close()
except Exception as e:
    print(f"✗ Connection failed: {e}")
EOF
```

---

## PART 8: API INTEGRATION ENDPOINTS

Once deployed, you can use these API endpoints:

### 1. **Lookup Data**
```
GET /api/lookup-data
Returns: Courts, Reviewers, Project Status options
```

### 2. **Submit Project Log**
```
POST /api/submit-log
Body: {
    "completed_date": "2025-11-06",
    "application_number": "APP-001",
    "account_name": "Account Name",
    "project_court_id": 1,
    "reviewer_id": 1,
    "project_status_id": 2,
    "start_time": "2025-11-06T09:00",
    "break_time": 30,
    "end_time": "2025-11-06T17:00",
    "comments": "Notes here",
    "is_new_learning": false
}
```

### 3. **Get Project Logs**
```
GET /api/get-logs?start_date=2025-01-01&end_date=2025-12-31
Returns: List of project logs
```

### 4. **Export to Excel**
```
POST /api/export-excel
Body: {"log_ids": [1, 2, 3]}
Returns: CSV data ready for Excel
```

### 5. **Push to CRM** (when configured)
```
POST /api/push-to-crm
Body: {"log_id": 1}
Requires: CRM_ENDPOINT and CRM_API_KEY in .env
```

---

## PART 9: MONITORING & MAINTENANCE

### Check Application Health
```bash
# Check if service is running
sudo systemctl status ie-logs

# Check if port is listening
sudo netstat -tlnp | grep 5000

# Check recent logs
sudo journalctl -u ie-logs -n 50
```

### Restart Services
```bash
# Restart application
sudo systemctl restart ie-logs

# Restart Nginx
sudo systemctl restart nginx

# Full restart
sudo systemctl restart nginx ie-logs
```

### View Application Logs
```bash
tail -100f /var/www/ie_logs/logs/error.log
tail -100f /var/www/ie_logs/logs/access.log
```

---

## PART 10: ACCESSING THE APPLICATION

**From Your Computer:**
```
URL: http://<centos-server-ip>
or
URL: http://<centos-server-hostname>
```

**Default Credentials:**
- Username: admin
- Password: (configure in database or use domain auth)

---

## TROUBLESHOOTING

### Issue: Cannot Connect to Database
**Solution:**
```bash
# Verify SQL Server is accessible
telnet 192.168.1.201 1433

# Check if ODBC driver is installed
odbcinst -q -d -n "ODBC Driver 17 for SQL Server"

# Check environment variables
cat /var/www/ie_logs/.env
```

### Issue: Nginx 502 Bad Gateway
**Solution:**
```bash
# Restart Gunicorn
sudo systemctl restart ie-logs

# Check Gunicorn logs
sudo journalctl -u ie-logs -f

# Verify Gunicorn is listening
sudo netstat -tlnp | grep gunicorn
```

### Issue: Port 5000 Already in Use
**Solution:**
```bash
# Find process using port 5000
sudo lsof -i :5000

# Kill process if needed
sudo kill -9 <PID>
```

---

## SCALING & OPTIMIZATION

### Increase Gunicorn Workers
Edit `/etc/systemd/system/ie-logs.service`:
```
--workers 8  (increase from 4 for more users)
```

### Enable HTTPS (Recommended for Production)
```bash
# Install Certbot
sudo yum install certbot python-certbot-nginx -y

# Generate SSL Certificate
sudo certbot --nginx -d yourdomain.com

# Auto-renew
sudo systemctl enable certbot-renew.timer
```

---

## NEXT STEPS

1. **Test Login**: Login with your domain credentials
2. **Create Test Entry**: Submit a sample project entry
3. **Verify Database**: Check if data is saved in SQL Server
4. **Configure CRM**: When you decide on CRM, update .env with API details
5. **Set up Backups**: Regular database backups from SQL Server

---

## Support & Maintenance

For issues or updates:
1. Check application logs: `/var/www/ie_logs/logs/`
2. Check system logs: `journalctl -u ie-logs`
3. Verify database connectivity
4. Check Nginx reverse proxy logs: `/var/log/nginx/`

---

**Deployment Date**: [Current Date]
**System**: CentOS 7/8
**Application Version**: 1.0
**Last Updated**: November 2025
