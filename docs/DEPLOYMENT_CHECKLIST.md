# IE LOGS - Installation & Deployment Checklist

## 📋 Pre-Deployment Checklist

### Prerequisites Verification
- [ ] SQL Server 2019+ installed at 192.168.1.201
- [ ] SQL Server credentials available (kumaran / kumaran@123)
- [ ] CentOS 7/8 server prepared
- [ ] SSH access to CentOS server
- [ ] Internet connectivity on CentOS (for package downloads)
- [ ] Sufficient disk space (minimum 5GB)
- [ ] Network connectivity between CentOS and SQL Server
- [ ] Firewall allows port 80 and 1433

---

## 🗄️ PHASE 1: DATABASE SETUP (Windows SQL Server)

### Step 1: Connect to SQL Server
- [ ] Open SQL Server Management Studio
- [ ] Connect to: 192.168.1.201
- [ ] Use credentials: kumaran / kumaran@123
- [ ] Connection status: Connected ✓

### Step 2: Create Database
- [ ] Create new database: IE_LOGS_DB
- [ ] Select default settings
- [ ] Database created successfully ✓

### Step 3: Execute Setup Script
- [ ] Open file: 01_DATABASE_SETUP.sql
- [ ] Copy entire content
- [ ] Paste into SQL Server Management Studio
- [ ] Execute script (F5)
- [ ] Verify: 0 errors, execution completed ✓

### Step 4: Verify Database Objects
- [ ] Query: SELECT COUNT(*) FROM sys.tables
- [ ] Expected: 7 tables created
- [ ] Query: SELECT COUNT(*) FROM ProjectCourt
- [ ] Expected: 3 records (New, Rereview-QSS, Rereview-Illuminei)
- [ ] Query: SELECT COUNT(*) FROM Reviewers
- [ ] Expected: 16 records
- [ ] Query: SELECT COUNT(*) FROM ProjectStatus
- [ ] Expected: 3 records (Approve, Reject, Review)

### Step 5: Test Connection
- [ ] Execute: SELECT @@VERSION
- [ ] Result: SQL Server version displayed ✓

**Phase 1 Status**: ✅ COMPLETE

---

## 🐧 PHASE 2: CENTOS SERVER PREPARATION

### Step 1: System Updates
```bash
sudo yum update -y
```
- [ ] Command executed
- [ ] No errors

```bash
sudo yum groupinstall "Development Tools" -y
```
- [ ] Command executed
- [ ] Installation complete

### Step 2: Install Python 3.8+
```bash
sudo yum install python38 python38-pip python38-devel -y
```
- [ ] Command executed
- [ ] Installation complete

```bash
python38 --version
```
- [ ] Output shows: Python 3.8.x
- [ ] Version verified ✓

### Step 3: Install ODBC Driver
```bash
sudo yum install msodbcsql17 mssql-tools -y
```
- [ ] Command executed
- [ ] Installation complete

```bash
odbcinst -q -d -n "ODBC Driver 17 for SQL Server"
```
- [ ] Output shows driver installed ✓

### Step 4: Install Nginx
```bash
sudo yum install nginx -y
sudo systemctl start nginx
sudo systemctl enable nginx
```
- [ ] Command executed
- [ ] Nginx started
- [ ] Nginx enabled on boot
- [ ] Status verified ✓

### Step 5: Verify All Installations
```bash
python38 --version && pip38 --version && nginx -v
```
- [ ] All versions displayed
- [ ] All tools verified ✓

**Phase 2 Status**: ✅ COMPLETE

---

## 📦 PHASE 3: APPLICATION DEPLOYMENT

### Step 1: Create Directory Structure
```bash
sudo mkdir -p /var/www/ie_logs/{logs,exports,uploads}
cd /var/www/ie_logs
sudo chown -R $(whoami):$(whoami) .
chmod -R 755 .
```
- [ ] Directories created
- [ ] Permissions set
- [ ] Working directory verified ✓

### Step 2: Copy Application Files
From your Windows machine, copy these files to `/var/www/ie_logs/`:

Files to copy:
- [ ] app.py
- [ ] requirements.txt
- [ ] templates/ (entire directory)

Verification:
```bash
ls -la /var/www/ie_logs/
```
- [ ] app.py present
- [ ] requirements.txt present
- [ ] templates/ directory present
- [ ] Files copied successfully ✓

### Step 3: Setup Configuration
```bash
cp .env.example /var/www/ie_logs/.env
nano /var/www/ie_logs/.env
```

Update these fields in .env:
- [ ] DB_SERVER=192.168.1.201
- [ ] DB_NAME=IE_LOGS_DB
- [ ] DB_USER=kumaran
- [ ] DB_PASSWORD=kumaran@123
- [ ] FLASK_PORT=5000
- [ ] SECRET_KEY=<change-to-random-key>
- [ ] FLASK_ENV=production

Save and exit:
- [ ] File saved successfully ✓

### Step 4: Create Python Virtual Environment
```bash
cd /var/www/ie_logs
python38 -m venv venv
source venv/bin/activate
```
- [ ] Virtual environment created
- [ ] Activated successfully ✓

### Step 5: Install Python Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```
- [ ] Pip upgraded
- [ ] Requirements installed
- [ ] No errors during installation ✓

Verify installations:
```bash
pip list | grep -E "Flask|pyodbc|requests"
```
- [ ] Flask installed
- [ ] pyodbc installed
- [ ] requests installed
- [ ] Packages verified ✓

### Step 6: Test Application Locally
```bash
python app.py
```

Expected output:
- [ ] "Database connection successful"
- [ ] "Running on http://0.0.0.0:5000"
- [ ] No error messages

Test completion:
- [ ] Press Ctrl+C to stop
- [ ] Application tested successfully ✓

**Phase 3 Status**: ✅ COMPLETE

---

## ⚙️ PHASE 4: GUNICORN & SYSTEMD SETUP

### Step 1: Create WSGI Entry Point
```bash
cat > /var/www/ie_logs/wsgi.py << 'EOF'
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from app import app

if __name__ == "__main__":
    app.run()
EOF
```
- [ ] wsgi.py created
- [ ] File saved successfully ✓

### Step 2: Create Systemd Service File
```bash
sudo cat > /etc/systemd/system/ie-logs.service << 'EOF'
[Unit]
Description=IE LOGS Flask Application
After=network.target

[Service]
User=root
WorkingDirectory=/var/www/ie_logs
Environment="PATH=/var/www/ie_logs/venv/bin"
ExecStart=/var/www/ie_logs/venv/bin/gunicorn --workers 4 --bind 0.0.0.0:5000 wsgi:app
Restart=always

[Install]
WantedBy=multi-user.target
EOF
```
- [ ] Service file created
- [ ] Content verified ✓

### Step 3: Start Service
```bash
sudo systemctl daemon-reload
sudo systemctl start ie-logs
sudo systemctl enable ie-logs
```
- [ ] Daemon reloaded
- [ ] Service started
- [ ] Service enabled on boot ✓

### Step 4: Verify Service
```bash
sudo systemctl status ie-logs
```
- [ ] Status: Active (running) ✓

```bash
sudo netstat -tlnp | grep 5000
```
- [ ] Port 5000 listening ✓

**Phase 4 Status**: ✅ COMPLETE

---

## 🌐 PHASE 5: NGINX REVERSE PROXY

### Step 1: Create Nginx Configuration
```bash
sudo cat > /etc/nginx/conf.d/ie-logs.conf << 'EOF'
upstream ie_logs_app {
    server 127.0.0.1:5000;
}

server {
    listen 80;
    server_name _;
    
    location / {
        proxy_pass http://ie_logs_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
EOF
```
- [ ] Configuration created
- [ ] File saved successfully ✓

### Step 2: Test Nginx Configuration
```bash
sudo nginx -t
```
- [ ] Output: "syntax is ok"
- [ ] Output: "test is successful"
- [ ] Configuration valid ✓

### Step 3: Restart Nginx
```bash
sudo systemctl restart nginx
```
- [ ] Nginx restarted
- [ ] No errors ✓

### Step 4: Verify Nginx Status
```bash
sudo systemctl status nginx
```
- [ ] Status: Active (running) ✓

```bash
sudo netstat -tlnp | grep 80
```
- [ ] Port 80 listening ✓

**Phase 5 Status**: ✅ COMPLETE

---

## 🔥 PHASE 6: FIREWALL CONFIGURATION

### Step 1: Open HTTP Port
```bash
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload
```
- [ ] HTTP added
- [ ] HTTPS added
- [ ] Firewall reloaded ✓

### Step 2: Verify Rules
```bash
sudo firewall-cmd --list-all
```
- [ ] http service listed
- [ ] https service listed
- [ ] Firewall rules verified ✓

**Phase 6 Status**: ✅ COMPLETE

---

## ✅ PHASE 7: VERIFICATION & TESTING

### Step 1: Check All Services
```bash
sudo systemctl status ie-logs
sudo systemctl status nginx
sudo netstat -tlnp | grep -E '5000|80'
```
- [ ] ie-logs: Active (running)
- [ ] nginx: Active (running)
- [ ] Ports 5000 and 80: Listening
- [ ] All services verified ✓

### Step 2: Test Database Connection
```bash
cd /var/www/ie_logs
source venv/bin/activate
python3 << 'EOF'
import pyodbc
conn = pyodbc.connect('Driver={ODBC Driver 17 for SQL Server};Server=192.168.1.201;Database=IE_LOGS_DB;UID=kumaran;PWD=kumaran@123;')
print("✓ Database connection successful!")
EOF
```
- [ ] Output: "✓ Database connection successful!"
- [ ] Database connection verified ✓

### Step 3: Test Web Application
From your browser:
```
http://<centos-server-ip>
```
- [ ] Page loads without errors
- [ ] Login page appears
- [ ] Styling is correct (colors, layout)
- [ ] Web application verified ✓

### Step 4: Test Login
```
Username: admin
Password: (from database)
```
- [ ] Login successful
- [ ] Redirects to dashboard
- [ ] Dashboard appears
- [ ] Login verified ✓

### Step 5: Test Form Submission
- [ ] Navigate to "New Entry"
- [ ] Fill out all fields
- [ ] Submit form
- [ ] Success message appears
- [ ] Redirects to dashboard
- [ ] New entry visible in table
- [ ] Form submission verified ✓

### Step 6: Verify Database
```sql
-- Run on SQL Server
SELECT COUNT(*) FROM ProjectLogs
```
- [ ] Count increased by 1
- [ ] Data in database verified ✓

**Phase 7 Status**: ✅ COMPLETE

---

## 🚀 PHASE 8: MONITORING & LOGS

### Step 1: Check Application Logs
```bash
tail -50 /var/www/ie_logs/logs/error.log
```
- [ ] No critical errors
- [ ] Logs accessible ✓

### Step 2: Check System Logs
```bash
sudo journalctl -u ie-logs -n 20
```
- [ ] Service logs visible
- [ ] No startup errors
- [ ] Logs verified ✓

### Step 3: Check Nginx Logs
```bash
sudo tail -20 /var/log/nginx/ie-logs_access.log
sudo tail -20 /var/log/nginx/ie-logs_error.log
```
- [ ] Access logs available
- [ ] Error logs available
- [ ] Nginx logs verified ✓

**Phase 8 Status**: ✅ COMPLETE

---

## 📊 FINAL VERIFICATION CHECKLIST

### System Status
- [ ] CentOS server running
- [ ] SQL Server accessible at 192.168.1.201
- [ ] Network connectivity between servers verified
- [ ] Firewall configured correctly

### Services Running
- [ ] Python/Flask application (Gunicorn) running on port 5000
- [ ] Nginx running on port 80
- [ ] SQL Server accepting connections on port 1433

### Application Status
- [ ] Web application accessible at http://<server-ip>
- [ ] Login page displays correctly
- [ ] All form fields visible
- [ ] Dropdown options loaded
- [ ] Form validation working
- [ ] Data saves to database

### Documentation Status
- [ ] CENTOS_DEPLOYMENT_GUIDE.md available
- [ ] IMPLEMENTATION_GUIDE.md available
- [ ] USER_GUIDE.md available
- [ ] PROJECT_SUMMARY.md available

---

## 🎯 GO-LIVE READINESS

### Technical Readiness
- [ ] All systems deployed and tested
- [ ] Database backup strategy in place
- [ ] Monitoring configured
- [ ] Error logging enabled
- [ ] Performance acceptable

### Operational Readiness
- [ ] Users trained on application
- [ ] Support process documented
- [ ] Escalation path defined
- [ ] Emergency contacts available
- [ ] Maintenance schedule established

### Documentation Readiness
- [ ] All guides available to users
- [ ] Admin guide created
- [ ] Troubleshooting guide available
- [ ] API documentation available
- [ ] FAQ prepared

---

## ✨ PRE-LAUNCH SIGN-OFF

**System Administrator**: _________________ Date: _______

**Database Administrator**: _________________ Date: _______

**Project Manager**: _________________ Date: _______

---

## 📞 Support Contacts

**Technical Issues**: ___________________________
**Database Issues**: ___________________________
**Application Issues**: ___________________________
**Emergency Contact**: ___________________________

---

## 🎉 DEPLOYMENT COMPLETE!

**Deployment Date**: ___________________________
**System Status**: ✅ READY FOR PRODUCTION
**User Access**: ✅ ENABLED
**Data Backup**: ✅ CONFIGURED

### First Day Checklist
- [ ] Users can login successfully
- [ ] Users can submit entries
- [ ] No error messages
- [ ] Data appears in database
- [ ] Backups running smoothly
- [ ] System performance acceptable

---

**Deployment Status: APPROVED FOR GO-LIVE** ✅

---

*Document Version: 1.0*
*Last Updated: November 2025*
*Next Review: 1 month after deployment*
