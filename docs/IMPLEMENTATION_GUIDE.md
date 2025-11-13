# IE LOGS - Complete Implementation Guide

## Project Overview

**IE LOGS** is a web-based project time tracking application designed for managing project timelines, resources, and automated data synchronization.

**Key Features:**
- Automated server-side timestamp capture (prevents manual entry manipulation)
- Real-time project data entry with form validation
- Multi-reviewer support with role-based access
- CRM integration endpoints (Salesforce, custom APIs)
- Excel export functionality
- Database-driven lookups (no hardcoded values)
- SQL Server integration
- Local deployment on CentOS

---

## What You're Getting

### 📁 Files Provided

1. **Database Scripts**
   - `01_DATABASE_SETUP.sql` - Complete SQL Server database schema

2. **Python Application**
   - `app.py` - Flask backend with all routes and API endpoints
   - `requirements.txt` - Python dependencies

3. **HTML Templates**
   - `templates/login.html` - User authentication
   - `templates/dashboard.html` - Main dashboard
   - `templates/form.html` - Project entry form
   - `templates/error.html` - Error page

4. **Configuration**
   - `.env.example` - Environment variables template
   - `requirements.txt` - Python package requirements

5. **Documentation**
   - `CENTOS_DEPLOYMENT_GUIDE.md` - Complete deployment instructions
   - `IMPLEMENTATION_GUIDE.md` - This file

---

## Step-by-Step Implementation

### STEP 1: Database Setup (SQL Server - Windows)

**Duration:** 15 minutes

#### 1.1 Connect to SQL Server Management Studio
```
Server: 192.168.1.201
Username: kumaran
Password: kumaran@123
Authentication: SQL Server Authentication
```

#### 1.2 Create Database
- Open SQL Server Management Studio
- Right-click Databases → New Database
- Name: `IE_LOGS_DB`
- Click OK

#### 1.3 Run Setup Script
- Open file: `01_DATABASE_SETUP.sql`
- Copy entire content
- Paste into SQL Server Management Studio
- Press F5 to execute
- Verify tables created:
  ```sql
  SELECT name FROM sys.tables ORDER BY name
  ```
  Should show: Users, ProjectCourt, Reviewers, ProjectStatus, ProjectLogs, APIIntegrationLogs, AuditLog

#### 1.4 Verify Sample Data
```sql
-- Verify Project Courts
SELECT * FROM ProjectCourt

-- Verify Reviewers
SELECT COUNT(*) FROM Reviewers  -- Should be 16

-- Verify Status
SELECT * FROM ProjectStatus
```

### STEP 2: CentOS Server Preparation

**Duration:** 30 minutes

#### 2.1 SSH into CentOS Server
```bash
ssh user@your-centos-server
```

#### 2.2 System Updates
```bash
sudo yum update -y
sudo yum groupinstall "Development Tools" -y
```

#### 2.3 Install Python 3.8+
```bash
sudo yum install python38 python38-pip python38-devel -y
python38 --version  # Verify
```

#### 2.4 Install SQL Server ODBC Driver
```bash
sudo yum install -y https://packages.microsoft.com/config/rhel/7/packages-microsoft-prod.rpm
sudo yum install msodbcsql17 mssql-tools -y
```

#### 2.5 Install Web Server
```bash
sudo yum install nginx -y
sudo systemctl start nginx
sudo systemctl enable nginx
```

### STEP 3: Deploy Application

**Duration:** 20 minutes

#### 3.1 Create Directory Structure
```bash
sudo mkdir -p /var/www/ie_logs/{logs,exports,uploads}
cd /var/www/ie_logs
sudo chown -R $(whoami):$(whoami) .
chmod -R 755 .
```

#### 3.2 Copy Application Files
```bash
# Copy these files to /var/www/ie_logs:
- app.py
- requirements.txt
- templates/ (entire directory)
```

#### 3.3 Setup Configuration
```bash
cp .env.example .env
nano .env
```

Update `.env` file:
```
FLASK_ENV=production
FLASK_DEBUG=False
FLASK_PORT=5000
SECRET_KEY=your-secret-key-here-change-this
DB_SERVER=192.168.1.201
DB_NAME=IE_LOGS_DB
DB_USER=kumaran
DB_PASSWORD=kumaran@123
```

#### 3.4 Install Python Dependencies
```bash
cd /var/www/ie_logs
python38 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

#### 3.5 Test Application
```bash
python app.py
# Should output: "Database connection successful"
# Press Ctrl+C to stop
```

### STEP 4: Configure Gunicorn & Nginx

**Duration:** 15 minutes

#### 4.1 Create Gunicorn Configuration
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

#### 4.2 Create Systemd Service
```bash
sudo cat > /etc/systemd/system/ie-logs.service << 'EOF'
[Unit]
Description=IE LOGS Application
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

sudo systemctl daemon-reload
sudo systemctl start ie-logs
sudo systemctl enable ie-logs
```

#### 4.3 Configure Nginx Reverse Proxy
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

sudo nginx -t
sudo systemctl restart nginx
```

### STEP 5: Verify Deployment

**Duration:** 10 minutes

#### 5.1 Check Services
```bash
sudo systemctl status ie-logs
sudo systemctl status nginx
sudo netstat -tlnp | grep -E '5000|80'
```

#### 5.2 Test Database Connection
```bash
cd /var/www/ie_logs
source venv/bin/activate
python3 << 'EOF'
import pyodbc
conn = pyodbc.connect('Driver={ODBC Driver 17 for SQL Server};Server=192.168.1.201;Database=IE_LOGS_DB;UID=kumaran;PWD=kumaran@123;')
print("✓ Database connected successfully!")
EOF
```

#### 5.3 Access Application
```
Open browser: http://<centos-ip>
```

---

## API Endpoints Reference

### 1. Login (POST)
```
POST /login
Form Data:
  - username: string
  - password: string
Response: Redirects to dashboard or returns error
```

### 2. Get Lookup Data (GET)
```
GET /api/lookup-data
Authentication: Required
Response:
{
  "success": true,
  "data": {
    "courts": [{"id": 1, "name": "New"}, ...],
    "reviewers": [{"id": 1, "name": "Oliver T"}, ...],
    "statuses": [{"id": 1, "name": "Approve"}, ...]
  }
}
```

### 3. Submit Project Log (POST)
```
POST /api/submit-log
Authentication: Required
Body:
{
  "completed_date": "2025-11-06",
  "application_number": "APP-001",
  "account_name": "Customer Name",
  "project_court_id": 1,
  "reviewer_id": 1,
  "project_status_id": 2,
  "start_time": "2025-11-06T09:00",
  "break_time": 30,
  "end_time": "2025-11-06T17:00",
  "partner_installer_account": "Partner Name",
  "third_party_salesforce": "YES|NO",
  "comments": "Any comments",
  "is_new_learning": true,
  "content": "Description of work"
}
Response:
{
  "success": true,
  "message": "Project log submitted successfully",
  "log_id": 123,
  "total_time_minutes": 450
}
```

### 4. Get Project Logs (GET)
```
GET /api/get-logs?start_date=2025-01-01&end_date=2025-12-31
Authentication: Required
Response:
{
  "success": true,
  "data": [
    {
      "id": 1,
      "completed_date": "2025-11-06",
      "application_number": "APP-001",
      "account_name": "Customer",
      "project_court": "New",
      "reviewer": "Oliver T",
      "status": "Approve",
      "start_time": "...",
      "end_time": "...",
      "total_time": 450,
      "comments": "...",
      "is_new_learning": false
    }
  ]
}
```

### 5. Export to Excel (POST)
```
POST /api/export-excel
Authentication: Required
Body:
{
  "log_ids": [1, 2, 3]
}
Response:
{
  "success": true,
  "headers": ["LogID", "ApplicationNumber", ...],
  "data": [["1", "APP-001", ...], ...]
}
```

### 6. Push to CRM (POST)
```
POST /api/push-to-crm
Authentication: Required
Body:
{
  "log_id": 1
}
Response:
{
  "success": true,
  "message": "Pushed to CRM",
  "crm_response": {...}
}
Note: Requires CRM_ENDPOINT and CRM_API_KEY in .env
```

---

## Database Schema

### Tables

**Users**
- UserID (PK)
- DomainUsername (unique)
- FullName
- Email
- IsActive
- CreatedDate, LastModifiedDate

**ProjectLogs** (Main table)
- LogID (PK)
- CompletedDate
- ApplicationNumber
- AccountName
- ProjectCourtID (FK)
- ReviewerID (FK)
- ProjectStatusID (FK)
- StartTime, EndTime, BreakTime, TotalTime
- PartnerInstallerAccount
- ThirdPartySalesforce (YES/NO)
- Comments, Content
- IsNewLearning
- CreatedBy (FK)
- IsDeleted (soft delete)

**ProjectCourt**
- ProjectCourtID (PK)
- CourtName (New, Rereview-QSS, Rereview-Illuminei)
- IsActive

**Reviewers**
- ReviewerID (PK)
- ReviewerName (16 reviewers)
- IsActive

**ProjectStatus**
- StatusID (PK)
- StatusName (Reject, Approve, Review)
- IsActive

**APIIntegrationLogs**
- IntegrationLogID (PK)
- ProjectLogID (FK)
- IntegrationName (CRM, EXCEL, etc.)
- RequestData, ResponseData
- HttpStatusCode, ErrorMessage

---

## Monitoring & Maintenance

### Daily Checks
```bash
# Check application status
sudo systemctl status ie-logs

# Check logs for errors
tail -50 /var/www/ie_logs/logs/error.log
```

### Weekly Tasks
```bash
# Database backup (run on SQL Server)
BACKUP DATABASE IE_LOGS_DB TO DISK='C:\Backups\IE_LOGS_DB.bak'

# Check disk space
df -h /var/www/ie_logs
```

### Monthly Tasks
- Review error logs
- Update Python packages (if needed)
- Verify backups are working
- Performance analysis

---

## Troubleshooting

### Issue: "Cannot connect to database"
**Solution:**
- Verify SQL Server is running on 192.168.1.201
- Check credentials in .env
- Test connectivity: `telnet 192.168.1.201 1433`

### Issue: "502 Bad Gateway"
**Solution:**
- Restart application: `sudo systemctl restart ie-logs`
- Check application logs: `tail -f /var/www/ie_logs/logs/error.log`
- Verify Gunicorn is running: `sudo systemctl status ie-logs`

### Issue: "Port 5000 already in use"
**Solution:**
- Find process: `sudo lsof -i :5000`
- Kill process: `sudo kill -9 <PID>`

### Issue: "ODBC driver not found"
**Solution:**
```bash
# Reinstall ODBC driver
sudo yum remove msodbcsql17
sudo yum install msodbcsql17 -y

# List installed drivers
odbcinst -q -d
```

---

## Future Enhancements

### Phase 2: CRM Integration
- [ ] Salesforce API integration
- [ ] Dynamics 365 integration
- [ ] Custom CRM connector

### Phase 3: Advanced Features
- [ ] Email notifications
- [ ] Advanced reporting
- [ ] Dashboard analytics
- [ ] Mobile app
- [ ] SSO/LDAP integration
- [ ] Two-factor authentication

### Phase 4: Scalability
- [ ] Load balancing
- [ ] Database replication
- [ ] Cache layer (Redis)
- [ ] CDN for static files

---

## Support & Documentation

**For Issues:**
1. Check application logs: `/var/www/ie_logs/logs/error.log`
2. Check system logs: `sudo journalctl -u ie-logs -f`
3. Review database logs (SQL Server side)

**For API Integration:**
- Use `/api/export-excel` to get data in Excel format
- Use `/api/push-to-crm` with configured CRM endpoint
- All responses follow JSON format

**Default Ports:**
- Web Application: 80 (Nginx)
- Application Backend: 5000 (Gunicorn)
- Database: 1433 (SQL Server remote)

---

## Quick Start Checklist

- [ ] Database created and configured in SQL Server
- [ ] CentOS server prepared with Python & dependencies
- [ ] Application files deployed to `/var/www/ie_logs`
- [ ] Configuration file (.env) updated with correct credentials
- [ ] Python virtual environment created
- [ ] Dependencies installed from requirements.txt
- [ ] Application tested locally
- [ ] Gunicorn service created and running
- [ ] Nginx configured and running
- [ ] Firewall configured to allow port 80
- [ ] Application accessible from browser
- [ ] Database connection verified
- [ ] Users can login and submit entries
- [ ] Data appears in SQL Server database

---

**Document Version:** 1.0
**Last Updated:** November 2025
**Maintained By:** [Your Organization]
