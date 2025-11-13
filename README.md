# IE LOGS - Project Time Tracking Dashboard

A Flask-based web application for tracking and managing project logs with advanced filtering, bulk operations, and comprehensive dashboard analytics.

## 📁 Project Structure

```
IE-LOGS/
├── src/                          # Application source code
│   ├── app.py                   # Main Flask application
│   ├── requirements.txt          # Python dependencies
│   ├── templates/               # HTML templates
│   │   └── dashboard.html       # Main dashboard UI
│   ├── app.py.backup            # Backup of application
│   └── static/                  # Static assets (CSS, JS)
├── config/                       # Configuration files
│   ├── .env                     # Environment variables
│   ├── ie-logs.conf             # Application configuration
│   └── ie-logs.service          # Systemd service file
├── database/                     # Database-related files
│   └── 01_DATABASE_SETUP.sql   # SQL schema and setup
├── deployment/                   # Deployment scripts
│   ├── deploy.ps1              # PowerShell deployment
│   ├── deploy.sh               # Shell deployment script
│   └── DEPLOY_*.ps1            # Additional deployment scripts
├── scripts/                      # Utility scripts
│   ├── debug_db.py             # Database debugging
│   ├── check_status.py         # Health checks
│   ├── check_app555.py         # Application verification
│   └── test_schema.py          # Schema testing
├── docs/                         # Documentation
│   ├── *.md                    # Implementation guides
│   ├── *.txt                   # Reference files
│   └── M2_TIME_STAMP.xlsx      # Time tracking data
├── .gitignore                    # Git ignore rules
├── README.md                     # This file
└── LICENSE                       # Project license
```

## 🚀 Features

### Dashboard
- **Admin Dashboard**: Full project overview with advanced filtering and bulk operations
- **Team Projects**: Shared project visibility across team members
- **My Projects**: Personal project management and tracking

### Filtering System
- **Quick Search**: Real-time filtering across multiple columns
- **Advanced Filters**: Detailed filtering by Application #, Account, Court, Reviewer, Status, Stage, Date
- **Exact Matching**: Precise "Created By" user filtering to prevent partial matches

### Bulk Operations
- Multi-select checkboxes for projects
- Bulk delete functionality with soft-delete (data preservation)
- Select All / Clear All options

### Data Management
- Project creation and tracking
- Status and stage management
- Time tracking (total time, break time)
- Court and reviewer assignment
- Comprehensive project history

## 🛠️ Technology Stack

- **Backend**: Flask (Python 3.x)
- **Database**: SQL Server
- **Frontend**: Bootstrap 5.3, Vanilla JavaScript
- **Server**: Gunicorn
- **Service Management**: Systemd

## 📋 Prerequisites

- Python 3.8+
- SQL Server (with ODBC driver)
- Linux server (CentOS/RHEL) for deployment
- Systemd for service management

## ⚙️ Installation

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd IE-LOGS
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r src/requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp config/.env.example config/.env
   # Edit .env with your database credentials
   ```

5. **Setup database**
   ```bash
   # Execute the SQL setup script on your SQL Server
   sqlcmd -S <server> -U <user> -P <password> < database/01_DATABASE_SETUP.sql
   ```

6. **Run the application**
   ```bash
   cd src
   python app.py
   ```

### Server Deployment

1. **Copy files to server**
   ```bash
   scp -r . user@server:/var/www/ie_logs/
   ```

2. **Install and activate service**
   ```bash
   sudo cp config/ie-logs.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable ie-logs
   sudo systemctl start ie-logs
   ```

3. **Verify deployment**
   ```bash
   sudo systemctl status ie-logs
   curl http://localhost:5000
   ```

## 🔌 API Endpoints

### Filter Operations
- `GET /api/filter-options` - Get filter values for user's own projects
- `GET /api/team-filter-options` - Get filter values for all team projects

### Project Management
- `GET /api/get-logs` - Retrieve user's projects
- `GET /api/get-team-projects` - Retrieve team projects
- `POST /api/add-log` - Create new project log
- `DELETE /api/delete-log/<id>` - Delete single project
- `POST /api/bulk-delete` - Delete multiple projects

### Data Export
- `POST /api/export-excel` - Export to Excel format
- `POST /api/export-csv` - Export to CSV format

## 📊 Database Schema

**ProjectLogs Table**
- LogID (Primary Key)
- ApplicationNumber
- AccountName
- ProjectCourt (FK)
- ReviewerID (FK)
- Status (FK)
- StartTime, EndTime, BreakTime, TotalTime
- CreatedDate, CreatedBy (FK)
- IsDeleted (Soft delete flag)

## 🔒 Security Features

- Session-based authentication
- Admin role validation
- Soft delete pattern (data preservation)
- Parameterized SQL queries (SQL injection prevention)
- User-role based filtering

## 🧪 Testing

Run utility scripts for verification:
```bash
python scripts/check_status.py          # Health check
python scripts/debug_db.py              # Database verification
python scripts/test_schema.py           # Schema validation
```

## 📝 Documentation

See the `docs/` folder for detailed documentation:
- `README_DEPLOYMENT.md` - Deployment guide
- `USER_GUIDE.md` - User manual
- `TECHNICAL_IMPLEMENTATION_DETAILS.md` - Architecture & API details

## 🚢 Recent Updates (Nov 13, 2025)

### Version Latest
- ✅ Fixed Team Projects exact matching for "Created By" filtering
- ✅ Separated filter endpoints (Team vs My Projects)
- ✅ Added all team members to Team Projects "Created By" dropdown
- ✅ Only showing relevant reviewers in My Projects dropdown
- ✅ Bulk delete functionality for admin users
- ✅ Quick search filters across all dashboard sections

## 📝 License

This project is proprietary and confidential.

## 👥 Contributors

Development team for IE LOGS project

## 📧 Support

For issues or questions, contact the development team.

---

**Last Updated**: November 13, 2025  
**Current Status**: ✅ Production Ready (UAT In Progress)
