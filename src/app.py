"""
IE LOGS - Project Time Tracking Application
Flask Backend Application
Author: Development Team
Description: Web application for project tracking with automatic timestamps
"""

import os
import sys
from datetime import datetime
from functools import wraps
import json
import requests
import pytz

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import pyodbc
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============================================================================
# TIMEZONE CONFIGURATION
# ============================================================================

# Phoenix, Arizona uses MST (Mountain Standard Time) - UTC-7
# IST (Indian Standard Time) is UTC+5:30
# Difference: IST is 12 hours 30 minutes ahead of MST
MST = pytz.timezone('America/Phoenix')  # Phoenix, Arizona - MST (no DST)
IST = pytz.timezone('Asia/Kolkata')

def convert_to_mst(dt):
    """Convert datetime to MST timezone (Phoenix, Arizona)"""
    if dt is None:
        return None
    if isinstance(dt, str):
        dt = datetime.fromisoformat(dt)
    if dt.tzinfo is None:
        # Assume UTC if no timezone
        dt = pytz.utc.localize(dt)
    return dt.astimezone(MST)

def get_current_time_for_storage():
    """Get current time in IST for database storage (with MST offset applied)"""
    # Database stores times with +12.5 hour offset so they display as MST
    return datetime.now(IST).replace(tzinfo=None)

def get_mst_now():
    """Get current time in MST (Phoenix, Arizona) - for reference/debugging"""
    return datetime.now(MST).replace(tzinfo=None)

def convert_ist_date_to_mst_string(db_date_value):
    """Convert a date from database (IST) to MST format string"""
    if not db_date_value:
        return ''
    try:
        # If it's a datetime object from database
        if not isinstance(db_date_value, str):
            # Convert to string first
            db_date_str = str(db_date_value).split(' ')[0]  # Get just the date part
        else:
            db_date_str = db_date_value.split(' ')[0] if ' ' in db_date_value else db_date_value
        
        logger.info(f"🔄 Converting IST date: {db_date_value} -> {db_date_str}")
        
        # Parse the date string
        dt = datetime.strptime(db_date_str, '%Y-%m-%d')
        
        # Create a datetime at midnight IST
        dt_ist = IST.localize(dt.replace(hour=0, minute=0, second=0))
        
        # Convert to MST
        dt_mst = dt_ist.astimezone(MST)
        
        # Return as date string (the conversion will shift the date by up to 1 day)
        result = dt_mst.strftime('%Y-%m-%d')
        logger.info(f"✅ Converted to MST: {result} (IST: {dt_ist} -> MST: {dt_mst})")
        return result
    except Exception as e:
        logger.error(f"❌ Could not convert date {db_date_value}: {str(e)}")
        # Return just the date part if parsing fails
        if isinstance(db_date_value, str):
            return db_date_value.split(' ')[0]
        return str(db_date_value)

def convert_ist_to_mst(dt):
    """Convert IST datetime to MST (12 hours 30 minutes behind)
    
    IST is 12.5 hours ahead of MST, so to convert:
    IST time - 12:30 = MST time
    
    Example: IST 18:30 - 12:30 = MST 06:00 ✓
    """
    if dt is None:
        return None
    
    # If it's a string, parse it
    if isinstance(dt, str):
        try:
            # Try parsing various formats
            for fmt in ["%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"]:
                try:
                    dt = datetime.strptime(dt, fmt)
                    break
                except ValueError:
                    continue
            else:
                # If none of the formats worked, return as-is
                return dt
        except:
            return dt
    
    # Now dt should be a datetime object
    if isinstance(dt, datetime):
        from datetime import timedelta
        # Database stores with +12.5 hour offset, so subtract to get display value in MST
        mst_dt = dt - timedelta(hours=12, minutes=30)
        result = mst_dt.strftime("%Y-%m-%d %H:%M:%S") if hasattr(mst_dt, 'strftime') else str(mst_dt)
        logger.debug(f"🔄 DISPLAY CONVERSION: Stored '{dt}' -> Display '{result}' (MST) [-12.5hrs]")
        return result
    
    return dt

# Flask App Configuration
app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'your-secret-key-change-in-production')
app.config['SESSION_PERMANENT'] = False
app.config['SESSION_TYPE'] = 'filesystem'

# ============================================================================
# DATABASE CONNECTION CONFIGURATION
# ============================================================================

# SQL Server Connection String
DB_CONFIG = {
    'server': os.getenv('DB_SERVER', '192.168.1.201'),
    'database': os.getenv('DB_NAME', 'IE_LOGS_DB'),
    'username': os.getenv('DB_USER', 'kumaran'),
    'password': os.getenv('DB_PASSWORD', 'kumaran@123'),
    'driver': '{ODBC Driver 17 for SQL Server}'  # Make sure this driver is installed
}

def get_db_connection():
    """Create and return database connection"""
    try:
        connection_string = (
            f"Driver={DB_CONFIG['driver']};"
            f"Server={DB_CONFIG['server']};"
            f"Database={DB_CONFIG['database']};"
            f"UID={DB_CONFIG['username']};"
            f"PWD={DB_CONFIG['password']};"
        )
        conn = pyodbc.connect(connection_string)
        return conn
    except Exception as e:
        logger.error(f"Database connection error: {str(e)}")
        raise

# ============================================================================
# AUTHENTICATION & DOMAIN USER VALIDATION
# ============================================================================

def get_current_user_from_domain():
    """Get current Windows domain user"""
    try:
        import getpass
        username = getpass.getuser()
        domain = os.getenv('USERDOMAIN', 'DOMAIN')
        return f"{domain}\\{username}"
    except:
        return None

def login_required(f):
    """Decorator for routes that require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ============================================================================
# ROUTES - AUTHENTICATION
# ============================================================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login route"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if not username or not password:
            return render_template('login.html', error='Username and password required'), 400
        
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # In production, use proper authentication
            # This is a simple example - you should use AD/Domain auth
            cursor.execute(
                "SELECT UserID, FullName, DomainUsername FROM Users WHERE DomainUsername = ?",
                (username,)
            )
            user = cursor.fetchone()
            conn.close()
            
            if user:
                session['user_id'] = user[0]
                session['user_name'] = user[1]
                session['username'] = user[2]
                logger.info(f"User {username} logged in successfully")
                return redirect(url_for('dashboard'))
            else:
                return render_template('login.html', error='Invalid credentials'), 401
                
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            return render_template('login.html', error='Database error'), 500
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    """User logout route"""
    session.clear()
    return redirect(url_for('login'))

@app.route('/api/debug-time')
def debug_time():
    """Debug endpoint to check timezone calculations"""
    from datetime import timedelta
    
    mst_now = datetime.now(MST).replace(tzinfo=None)
    ist_now = datetime.now(IST).replace(tzinfo=None)
    mst_with_offset = mst_now + timedelta(hours=12, minutes=30)
    display_value = mst_with_offset - timedelta(hours=12, minutes=30)
    
    # Test example: if user input is 06:42
    test_mst = datetime(2025, 11, 12, 6, 42, 0)
    test_stored = test_mst + timedelta(hours=12, minutes=30)
    test_display = test_stored - timedelta(hours=12, minutes=30)
    
    return jsonify({
        'current_time': {
            'mst_now': str(mst_now),
            'ist_now': str(ist_now),
            'stored_value': str(mst_with_offset),
            'display_value': str(display_value),
        },
        'test_example_input_06_42': {
            'user_enters': str(test_mst),
            'stored_in_db': str(test_stored),
            'displayed_to_user': str(test_display),
            'should_match_input': str(test_mst) == str(test_display)
        }
    })


# ============================================================================
# ROUTES - DASHBOARD & FORMS
# ============================================================================

@app.route('/')
def index():
    """Redirect to dashboard or login"""
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Determine user role from session: check if username is 'admin'
        # Also handle role from session for compatibility
        username = session.get('username', '')
        user_role_from_session = session.get('role', 'user')
        user_role = 'admin' if username == 'admin' else user_role_from_session
        
        logger.info(f"Dashboard access: user={username}, role={user_role}, user_id={session.get('user_id')}")
        
        # Get logs based on user role
        if user_role == 'admin':
            # Admin sees ALL logs from all users
            cursor.execute("""
                SELECT TOP 100
                    pl.LogID,
                    pl.CompletedDate,
                    pl.ApplicationNumber,
                    pl.AccountName,
                    pc.CourtName,
                    r.ReviewerName,
                    ps.StatusName,
                    CASE 
                        WHEN pl.EndTime IS NULL THEN 'Started'
                        WHEN pl.EndTime IS NOT NULL THEN 'Completed'
                        ELSE 'Started'
                    END as StageName,
                    pl.TotalTime,
                    pl.CreatedDate,
                    u.FullName as CreatedByName,
                    pl.EndTime,
                    pl.StartTime
                FROM ProjectLogs pl
                LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID
                LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID
                LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID
                LEFT JOIN Users u ON pl.CreatedBy = u.UserID
                WHERE pl.IsDeleted = 0
                ORDER BY pl.CreatedDate DESC
            """)
            logger.info(f"Admin dashboard query executed - fetching all logs")
        else:
            # Regular user sees only their own logs
            cursor.execute("""
                SELECT TOP 100
                    pl.LogID,
                    pl.CompletedDate,
                    pl.ApplicationNumber,
                    pl.AccountName,
                    pc.CourtName,
                    r.ReviewerName,
                    ps.StatusName,
                    CASE 
                        WHEN pl.EndTime IS NULL THEN 'Started'
                        WHEN pl.EndTime IS NOT NULL THEN 'Completed'
                        ELSE 'Started'
                    END as StageName,
                    pl.TotalTime,
                    pl.CreatedDate,
                    u.FullName as CreatedByName,
                    pl.EndTime,
                    pl.StartTime
                FROM ProjectLogs pl
                LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID
                LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID
                LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID
                LEFT JOIN Users u ON pl.CreatedBy = u.UserID
                WHERE pl.CreatedBy = ? AND pl.IsDeleted = 0
                ORDER BY pl.CreatedDate DESC
            """, (session['user_id'],))
            logger.info(f"User dashboard query executed for user_id={session['user_id']}")
        
        logs = cursor.fetchall()
        logger.info(f"Fetched {len(logs)} logs from database")
        
        # Get column descriptions BEFORE closing connection
        col_names = [desc[0] for desc in cursor.description]
        conn.close()
        
        # Convert all datetime fields to PST for display
        # Keep as tuples/lists (not dicts) for template compatibility
        logs_converted = []
        for log_tuple in logs:
            log_list = list(log_tuple)  # Convert tuple to list for modification
            try:
                # Find column indices for time fields
                if 'StartTime' in col_names:
                    start_idx = col_names.index('StartTime')
                    if log_list[start_idx]:
                        log_list[start_idx] = convert_ist_to_mst(log_list[start_idx])
                
                if 'EndTime' in col_names:
                    end_idx = col_names.index('EndTime')
                    if log_list[end_idx]:
                        log_list[end_idx] = convert_ist_to_mst(log_list[end_idx])
                
                if 'CreatedDate' in col_names:
                    created_idx = col_names.index('CreatedDate')
                    if log_list[created_idx]:
                        log_list[created_idx] = convert_ist_to_mst(log_list[created_idx])
            except Exception as e:
                logger.error(f"Timezone conversion error for log: {str(e)}")
                # Keep original values if conversion fails
            
            logs_converted.append(log_list)
        
        # Debug: Log the data structure
        logger.info(f"Converted {len(logs_converted)} logs to PST timezone")
        if logs_converted:
            logger.info(f"First log structure: {len(logs_converted[0])} fields: {logs_converted[0]}")
        
        return render_template('dashboard.html', 
                             user_id=session.get('user_id'),
                             user_name=session.get('user_name'),
                             user_role=user_role,
                             logs=logs_converted)
    except Exception as e:
        import traceback
        error_details = str(e) + "\n" + traceback.format_exc()
        logger.error(f"Dashboard error: {error_details}")
        print(f"DASHBOARD ERROR: {error_details}", flush=True)
        return render_template('error.html', error=f'Dashboard error: {str(e)}'), 500

@app.route('/form')
@login_required
def form_page():
    """Project entry form page - optionally load existing project for editing"""
    # Determine user role: admin or user
    user_role = 'admin' if session.get('username') == 'admin' else 'user'
    
    # Check if editing existing project
    log_id = request.args.get('log_id')
    is_edit = False
    
    if log_id:
        # Verify user has permission to edit this project
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT ProjectStatusID, CreatedBy 
                FROM ProjectLogs 
                WHERE LogID = ?
            """, (log_id,))
            result = cursor.fetchone()
            conn.close()
            
            if result:
                project_status_id, created_by = result
                is_edit = True
                
                # Regular users can only edit their own projects
                if user_role != 'admin' and session['user_id'] != created_by:
                    is_edit = False
        except:
            is_edit = False
    
    return render_template('form.html', 
                         user_name=session.get('user_name'), 
                         user_role=user_role,
                         log_id=log_id,
                         is_edit=is_edit)

# ============================================================================
# API ROUTES - DATA ENTRY
# ============================================================================

@app.route('/api/lookup-data', methods=['GET'])
@login_required
def get_lookup_data():
    """Get all lookup data (dropdowns)"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get Project Courts
        cursor.execute("SELECT ProjectCourtID, CourtName FROM ProjectCourt WHERE IsActive = 1 ORDER BY CourtName")
        courts = [{'id': row[0], 'name': row[1]} for row in cursor.fetchall()]
        
        # Get Reviewers
        cursor.execute("SELECT ReviewerID, ReviewerName FROM Reviewers WHERE IsActive = 1 ORDER BY ReviewerName")
        reviewers = [{'id': row[0], 'name': row[1]} for row in cursor.fetchall()]
        
        # Get Project Status - Only show 3 specific statuses
        cursor.execute("""
            SELECT StatusID, StatusName FROM ProjectStatus 
            WHERE IsActive = 1 AND StatusName IN ('Approve', 'Reject', 'Review')
            ORDER BY StatusName
        """)
        statuses = [{'id': row[0], 'name': row[1]} for row in cursor.fetchall()]
        
        conn.close()
        
        return jsonify({
            'success': True,
            'data': {
                'courts': courts,
                'reviewers': reviewers,
                'statuses': statuses
            }
        })
    except Exception as e:
        logger.error(f"Lookup data error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/submit-log', methods=['POST'])
@login_required
def submit_log():
    """Submit project log - this should UPDATE an existing draft, not create a new entry"""
    try:
        data = request.get_json()
        
        # Check if this is an update (log_id provided) or new submission
        log_id = data.get('log_id')
        
        if log_id:
            # UPDATE existing draft entry instead of creating new
            user_id = session.get('user_id')
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Verify ownership
            cursor.execute("SELECT CreatedBy FROM ProjectLogs WHERE LogID = ?", (log_id,))
            result = cursor.fetchone()
            
            if not result:
                return jsonify({'success': False, 'error': 'Log not found'}), 404
            
            log_owner = result[0]
            user_role = 'admin' if session.get('username') == 'admin' else 'user'
            
            # Only owner or admin can submit
            if user_role != 'admin' and user_id != log_owner:
                return jsonify({'success': False, 'error': 'You do not have permission to submit this log'}), 403
            
            # Parse times (received in MST from form, but need IST offset for storage)
            # NOTE: When updating a draft, times come from get_log_detail which converts IST->MST
            # So we need to add 12:30 hours when storing to maintain consistency
            start_time_str = data.get('start_time')
            end_time_str = data.get('end_time')
            
            start_time = None
            end_time = None
            
            try:
                if start_time_str:
                    # Parse the user's local time from datetime-local picker
                    if 'T' in str(start_time_str):
                        user_dt = datetime.fromisoformat(str(start_time_str))
                    else:
                        user_dt = datetime.strptime(str(start_time_str), '%Y-%m-%d %H:%M:%S')
                    # User enters MST (or form sends previously-converted MST)
                    # Add 12:30 offset for SQL Server storage consistency
                    from datetime import timedelta
                    start_time = user_dt + timedelta(hours=12, minutes=30)
                    logger.info(f"⏰ START TIME (UPDATE): User entered '{start_time_str}' (MST) -> Storing as '{start_time}' (IST offset)")
                    
                if end_time_str:
                    # Parse the user's local time from datetime-local picker
                    if 'T' in str(end_time_str):
                        user_dt = datetime.fromisoformat(str(end_time_str))
                    else:
                        user_dt = datetime.strptime(str(end_time_str), '%Y-%m-%d %H:%M:%S')
                    # User enters MST (or form sends previously-converted MST)
                    # Add 12:30 offset for SQL Server storage consistency
                    from datetime import timedelta
                    end_time = user_dt + timedelta(hours=12, minutes=30)
                    logger.info(f"⏰ END TIME (UPDATE): User entered '{end_time_str}' (MST) -> Storing as '{end_time}' (IST offset)")
            except Exception as e:
                logger.warning(f"Could not parse times: {str(e)}")
                end_time = get_current_time_for_storage()  # Fallback to now in IST
            
            # If no end_time, use current time (in IST)
            if not end_time:
                end_time = get_current_time_for_storage()
            
            # Calculate total time
            total_minutes = None
            if start_time and end_time:
                time_diff = (end_time - start_time).total_seconds()
                total_minutes = int(time_diff / 60) if time_diff >= 0 else 0
                logger.info(f"Total time calculation: {time_diff}s = {total_minutes} minutes")
            
            # Parse completed date (ensure IST)
            completed_date = data.get('completed_date')
            if completed_date:
                try:
                    completed_date = datetime.strptime(str(completed_date), '%Y-%m-%d').date()
                except:
                    completed_date = get_current_time_for_storage().date()
            else:
                completed_date = get_current_time_for_storage().date()
            
            # Get current time in IST for ModifiedDate
            modified_date_ist = get_current_time_for_storage()
            
            # UPDATE the existing entry
            cursor.execute("""
                UPDATE ProjectLogs 
                SET 
                    ApplicationNumber = ?,
                    AccountName = ?,
                    ProjectCourtID = ?,
                    ReviewerID = ?,
                    ProjectStatusID = ?,
                    StartTime = ?,
                    EndTime = ?,
                    TotalTime = ?,
                    PartnerInstallerAccount = ?,
                    ThirdPartySalesforce = ?,
                    Comments = ?,
                    Content = ?,
                    IsNewLearning = ?,
                CompletedDate = ?,
                ModifiedDate = ?,
                ModifiedBy = ?
                WHERE LogID = ?
            """, (
                data.get('application_number'),
                data.get('account_name'),
                data.get('project_court_id'),
                data.get('reviewer_id'),
                data.get('project_status_id'),
                start_time,
                end_time,
                total_minutes,  # ADD TOTAL_TIME!
                data.get('partner_installer_account', ''),
                data.get('third_party_salesforce', 'NO'),
                data.get('comments', ''),
                data.get('content', ''),
                1 if data.get('is_new_learning') else 0,
                completed_date,
                modified_date_ist,  # ModifiedDate in IST
                user_id,
                log_id
            ))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Project log {log_id} submitted (updated) by user {user_id}")
            
            return jsonify({
                'success': True,
                'message': 'Project log submitted successfully',
                'log_id': log_id,
                'total_time_minutes': total_minutes
            })
        
        else:
            # NEW submission (called from form.html submit, not from dashboard modal)
            # Validation
            required_fields = ['completed_date', 'application_number', 'account_name', 
                              'project_court_id', 'reviewer_id', 'project_status_id',
                              'start_time']
            
            for field in required_fields:
                if field not in data or not data[field]:
                    return jsonify({'success': False, 'error': f'Missing field: {field}'}), 400
            
            # Parse start time (received as MST from form)
            start_time_str = data.get('start_time')
            try:
                if 'T' in str(start_time_str):
                    start_time = datetime.fromisoformat(str(start_time_str))
                else:
                    start_time = datetime.strptime(str(start_time_str), '%Y-%m-%d %H:%M:%S')
                # User enters MST, add 12.5 hours for SQL Server storage
                from datetime import timedelta
                start_time = start_time + timedelta(hours=12, minutes=30)
                logger.info(f"⏰ START TIME: User entered '{start_time_str}' (MST) -> Storing as '{start_time}' (IST offset)")
            except:
                # Parse failed - auto-capture current MST time
                start_time = datetime.now(MST).replace(tzinfo=None)
                from datetime import timedelta
                start_time = start_time + timedelta(hours=12, minutes=30)
                logger.info(f"⏰ START TIME AUTO-CAPTURE: Current MST -> Storing as '{start_time}' (IST offset)")
            
            # If end_time not provided (admin submitting early), use current time
            end_time_str = data.get('end_time')
            if not end_time_str:
                end_time = get_current_time_for_storage()
            else:
                try:
                    if 'T' in str(end_time_str):
                        end_time = datetime.fromisoformat(str(end_time_str))
                    else:
                        end_time = datetime.strptime(str(end_time_str), '%Y-%m-%d %H:%M:%S')
                    # User enters MST, add 12.5 hours for SQL Server storage
                    from datetime import timedelta
                    end_time = end_time + timedelta(hours=12, minutes=30)
                    logger.info(f"⏰ END TIME: User entered '{end_time_str}' (MST) -> Storing as '{end_time}' (IST offset)")
                except:
                    # Parse failed - auto-capture current MST time
                    end_time = datetime.now(MST).replace(tzinfo=None)
                    from datetime import timedelta
                    end_time = end_time + timedelta(hours=12, minutes=30)
                    logger.info(f"⏰ END TIME AUTO-CAPTURE: Current MST -> Storing as '{end_time}' (IST offset)")
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Parse completed date
            completed_date = data.get('completed_date')
            if completed_date:
                try:
                    completed_date = datetime.strptime(str(completed_date), '%Y-%m-%d').date()
                except:
                    completed_date = None
            
            # Calculate total time (break time removed, always 0)
            total_minutes = int((end_time - start_time).total_seconds() / 60)
            
            # Get current time in IST for CreatedDate
            created_date_ist = get_current_time_for_storage()
            
            # Insert into database using direct INSERT (not stored procedure to avoid result set issues)
            cursor.execute("""
                INSERT INTO ProjectLogs 
                (CompletedDate, ApplicationNumber, AccountName, ProjectCourtID, ReviewerID, 
                 ProjectStatusID, StartTime, BreakTime, EndTime, TotalTime, PartnerInstallerAccount, 
                 ThirdPartySalesforce, Comments, IsNewLearning, Content, CreatedBy, CreatedDate)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                completed_date,
                data['application_number'],
                data['account_name'],
                data['project_court_id'],
                data['reviewer_id'],
                data['project_status_id'],
                start_time,
                0,  # BreakTime is always 0 now (removed from form)
                end_time,
                total_minutes,  # ADD TOTAL_TIME!
                data.get('partner_installer_account', ''),
                data.get('third_party_salesforce', 'NO'),
                data.get('comments', ''),
                1 if data.get('is_new_learning') else 0,
                data.get('content', ''),
                session['user_id'],
                created_date_ist  # CreatedDate in IST
            ))
            
            conn.commit()
            
            # Get the last inserted ID
            cursor.execute("SELECT SCOPE_IDENTITY()")
            result = cursor.fetchone()
            log_id = result[0] if result else None
            conn.close()
            
            logger.info(f"Project log {log_id} created by user {session['user_id']}")
            
            return jsonify({
                'success': True,
                'message': 'Project log submitted successfully',
                'project_id': log_id,
                'log_id': log_id,
                'total_time_minutes': total_minutes
            })
        
    except Exception as e:
        logger.error(f"Submit log error: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/save-log', methods=['POST'])
@login_required
def save_log():
    """Save project log as draft (In Progress stage)"""
    try:
        data = request.get_json()
        logger.info(f"Save log request data: {data}")
        
        # Validation - only Application # is required for draft
        if 'application_number' not in data or not data['application_number']:
            return jsonify({'success': False, 'error': 'Application # is required'}), 400
        
        # Track which defaults are used
        defaults_used = []
        
        # Get database connection for lookups
        conn_temp = get_db_connection()
        cursor_temp = conn_temp.cursor()
        
        # ProjectCourtID is required - get first court if not provided
        project_court_id = data.get('project_court_id')
        if not project_court_id:
            cursor_temp.execute("SELECT TOP 1 ProjectCourtID, CourtName FROM ProjectCourt WHERE IsActive = 1 ORDER BY CourtName")
            result = cursor_temp.fetchone()
            project_court_id = result[0] if result else 1
            court_name = result[1] if result else 'Default Court'
            defaults_used.append(f"Project Court set to '{court_name}'")
            logger.info(f"Using default ProjectCourtID: {project_court_id}")
        
        # ReviewerID is required - get first reviewer if not provided
        reviewer_id = data.get('reviewer_id')
        if not reviewer_id:
            cursor_temp.execute("SELECT TOP 1 ReviewerID, ReviewerName FROM Reviewers WHERE IsActive = 1 ORDER BY ReviewerName")
            result = cursor_temp.fetchone()
            reviewer_id = result[0] if result else 1
            reviewer_name = result[1] if result else 'Default Reviewer'
            defaults_used.append(f"Reviewer set to '{reviewer_name}'")
            logger.info(f"Using default ReviewerID: {reviewer_id}")
        
        # ProjectStatusID is required - get first status if not provided
        project_status_id = data.get('project_status_id')
        if not project_status_id:
            cursor_temp.execute("SELECT TOP 1 StatusID, StatusName FROM ProjectStatus WHERE IsActive = 1 ORDER BY StatusName")
            result = cursor_temp.fetchone()
            project_status_id = result[0] if result else 1
            status_name = result[1] if result else 'Default Status'
            defaults_used.append(f"Project Status set to '{status_name}'")
            logger.info(f"Using default ProjectStatusID: {project_status_id}")
        
        # AccountName is required - use empty string if not provided
        account_name = data.get('account_name', '')
        if not account_name:
            account_name = 'TBD'
            defaults_used.append("Account Name set to 'TBD'")
            logger.info(f"Using default AccountName: {account_name}")
        
        # CompletedDate is required - use today in IST if not provided
        completed_date = data.get('completed_date')
        if completed_date:
            try:
                completed_date = datetime.strptime(str(completed_date), '%Y-%m-%d').date()
            except:
                completed_date = get_current_time_for_storage().date()
                logger.warning("Could not parse completed_date, using today in IST")
        else:
            completed_date = get_current_time_for_storage().date()
            defaults_used.append(f"Completed Date set to today ({completed_date})")
            logger.info(f"Using today as CompletedDate (IST): {completed_date}")
        
        conn_temp.close()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Parse start time - use current time if not provided
        start_time = None
        start_time_str = data.get('start_time')
        if start_time_str:
            try:
                # Handle both ISO format and datetime-local format
                if 'T' in str(start_time_str):
                    start_time = datetime.fromisoformat(str(start_time_str))
                else:
                    start_time = datetime.strptime(str(start_time_str), '%Y-%m-%d %H:%M:%S')
                # User enters MST, but SQL Server will treat naive datetimes as IST (server timezone)
                # So to store MST correctly, we add 12.5 hours so when SQL retrieves it, it's correct
                from datetime import timedelta
                start_time_for_db = start_time + timedelta(hours=12, minutes=30)
                start_time = start_time_for_db
                logger.info(f"⏰ DRAFT START TIME: User entered '{start_time_str}' (MST) -> Storing as '{start_time}' (IST offset for display)")
            except Exception as e:
                logger.warning(f"Could not parse start time '{start_time_str}': {str(e)}, using now()")
                # Parse failed - auto-capture current MST time
                mst_now = datetime.now(MST).replace(tzinfo=None)
                from datetime import timedelta
                start_time = mst_now + timedelta(hours=12, minutes=30)
                logger.info(f"⏰ DRAFT START TIME AUTO-CAPTURE (parse fallback): MST now={mst_now} -> Storing as '{start_time}'")
        else:
            # No start time provided - auto-capture current MST time (user's local time in Phoenix)
            mst_now = datetime.now(MST).replace(tzinfo=None)
            from datetime import timedelta
            start_time = mst_now + timedelta(hours=12, minutes=30)
            logger.error(f"⏰⏰⏰ DRAFT START TIME AUTO-CAPTURE (NO INPUT): MST now={mst_now} -> Storing as '{start_time}'")
            logger.error(f"⏰⏰⏰ This will display as: {mst_now} after subtraction")

        
        # End time is optional for draft
        end_time = None
        end_time_str = data.get('end_time')
        if end_time_str:
            try:
                if 'T' in str(end_time_str):
                    end_time = datetime.fromisoformat(str(end_time_str))
                else:
                    end_time = datetime.strptime(str(end_time_str), '%Y-%m-%d %H:%M:%S')
                # User enters MST, but SQL Server will treat naive datetimes as IST (server timezone)
                # So to store MST correctly, we add 12.5 hours so when SQL retrieves it, it's correct
                from datetime import timedelta
                end_time_for_db = end_time + timedelta(hours=12, minutes=30)
                end_time = end_time_for_db
                logger.info(f"⏰ DRAFT END TIME: User entered '{end_time_str}' (MST) -> Storing as '{end_time}' (IST offset for display)")
            except Exception as e:
                logger.warning(f"Could not parse end time '{end_time_str}': {str(e)}")
                end_time = None
        
        # Calculate total time if both start and end times exist
        total_minutes = None
        if end_time and start_time:
            total_minutes = int((end_time - start_time).total_seconds() / 60)
            logger.info(f"Total time calculation: {total_minutes} minutes")
        
        logger.info(f"Parsed times - start: {start_time}, end: {end_time}, completed_date: {completed_date}")
        
        # Get current time in IST for CreatedDate
        created_date_ist = get_current_time_for_storage()
        
        # Insert into database as draft (BreakTime always 0)
        cursor.execute("""
            INSERT INTO ProjectLogs 
            (CompletedDate, ApplicationNumber, AccountName, ProjectCourtID, ReviewerID, 
             ProjectStatusID, StartTime, BreakTime, EndTime, PartnerInstallerAccount, 
             ThirdPartySalesforce, Comments, IsNewLearning, Content, CreatedBy, CreatedDate)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            completed_date,  # NOW REQUIRED - uses default if not provided
            data['application_number'],
            account_name,  # NOW REQUIRED - uses 'TBD' if not provided
            project_court_id,  # NOW REQUIRED - uses first court if not provided
            reviewer_id,  # NOW REQUIRED - uses first reviewer if not provided
            project_status_id,  # NOW REQUIRED - uses first status if not provided
            start_time,
            0,  # BreakTime always 0
            end_time,
            data.get('partner_installer_account', ''),
            data.get('third_party_salesforce', 'NO'),
            data.get('comments', ''),
            1 if data.get('is_new_learning') else 0,
            data.get('content', ''),
            session['user_id'],
            created_date_ist  # CreatedDate in IST
        ))
        
        conn.commit()
        
        # Get the last inserted ID
        cursor.execute("SELECT SCOPE_IDENTITY()")
        result = cursor.fetchone()
        project_id = result[0] if result else None
        conn.close()
        
        logger.info(f"Project log {project_id} saved as draft by user {session['user_id']}")
        
        return jsonify({
            'success': True,
            'message': 'Draft saved successfully',
            'project_id': project_id,
            'total_time_minutes': total_minutes,
            'defaults_used': defaults_used
        })
        
    except Exception as e:
        logger.error(f"Save log error: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/get-logs', methods=['GET'])
@login_required
def get_logs():
    """Get project logs with filters"""
    try:
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Build query
        query = """
            SELECT 
                pl.LogID,
                pl.CompletedDate,
                pl.ApplicationNumber,
                pl.AccountName,
                pc.CourtName,
                r.ReviewerName,
                ps.StatusName,
                pl.StartTime,
                pl.EndTime,
                pl.TotalTime,
                pl.ThirdPartySalesforce,
                pl.Comments,
                pl.IsNewLearning
            FROM ProjectLogs pl
            LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID
            LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID
            LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID
            WHERE pl.CreatedBy = ? AND pl.IsDeleted = 0
        """
        
        params = [session['user_id']]
        
        if start_date:
            query += " AND pl.CompletedDate >= ?"
            params.append(start_date)
        
        if end_date:
            query += " AND pl.CompletedDate <= ?"
            params.append(end_date)
        
        query += " ORDER BY pl.CreatedDate DESC"
        
        cursor.execute(query, params)
        logs = cursor.fetchall()
        conn.close()
        
        logs_list = []
        for log in logs:
            logs_list.append({
                'id': log[0],
                'completed_date': convert_ist_date_to_mst_string(log[1]),
                'application_number': log[2],
                'account_name': log[3],
                'project_court': log[4],
                'reviewer': log[5],
                'status': log[6],
                'start_time': str(log[7]),
                'end_time': str(log[8]),
                'total_time': log[9],
                'third_party_salesforce': log[10],
                'comments': log[11],
                'is_new_learning': log[12]
            })
        
        return jsonify({'success': True, 'data': logs_list})
        
    except Exception as e:
        logger.error(f"Get logs error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/get-log/<int:log_id>', methods=['GET'])
@login_required
def get_log_detail(log_id):
    """Get detail of a specific log"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Determine user role
        user_role = 'admin' if session.get('username') == 'admin' else 'user'
        
        # Get log details - admin can see all, user can only see their own
        if user_role == 'admin':
            cursor.execute("""
                SELECT 
                    pl.LogID,
                    pl.CompletedDate,
                    pl.ApplicationNumber,
                    pl.AccountName,
                    pc.CourtName,
                    r.ReviewerName,
                    ps.StatusName,
                    pl.StartTime,
                    pl.EndTime,
                    pl.BreakTime,
                    pl.TotalTime,
                    pl.PartnerInstallerAccount,
                    pl.ThirdPartySalesforce,
                    pl.Comments,
                    pl.Content,
                    pl.IsNewLearning,
                    u.FullName as CreatedByName,
                    pl.CreatedDate,
                    pl.CreatedBy,
                    pl.ProjectCourtID,
                    pl.ReviewerID,
                    pl.ProjectStatusID
                FROM ProjectLogs pl
                LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID
                LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID
                LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID
                LEFT JOIN Users u ON pl.CreatedBy = u.UserID
                WHERE pl.LogID = ? AND pl.IsDeleted = 0
            """, (log_id,))
        else:
            cursor.execute("""
                SELECT 
                    pl.LogID,
                    pl.CompletedDate,
                    pl.ApplicationNumber,
                    pl.AccountName,
                    pc.CourtName,
                    r.ReviewerName,
                    ps.StatusName,
                    pl.StartTime,
                    pl.EndTime,
                    pl.BreakTime,
                    pl.TotalTime,
                    pl.PartnerInstallerAccount,
                    pl.ThirdPartySalesforce,
                    pl.Comments,
                    pl.Content,
                    pl.IsNewLearning,
                    u.FullName as CreatedByName,
                    pl.CreatedDate,
                    pl.CreatedBy,
                    pl.ProjectCourtID,
                    pl.ReviewerID,
                    pl.ProjectStatusID
                FROM ProjectLogs pl
                LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID
                LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID
                LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID
                LEFT JOIN Users u ON pl.CreatedBy = u.UserID
                WHERE pl.LogID = ? AND pl.CreatedBy = ? AND pl.IsDeleted = 0
            """, (log_id, session['user_id']))
        
        log = cursor.fetchone()
        conn.close()
        
        if not log:
            return jsonify({'success': False, 'error': 'Log not found or access denied'}), 404
        
        log_detail = {
            'id': log[0],
            'completed_date': convert_ist_date_to_mst_string(log[1]),
            'application_number': log[2],
            'account_name': log[3],
            'project_court': log[4],
            'reviewer': log[5],
            'status': log[6],
            'start_time': convert_ist_to_mst(log[7]) if log[7] else '',
            'end_time': convert_ist_to_mst(log[8]) if log[8] else '',
            'break_time': log[9],
            'total_time': log[10],
            'partner_installer_account': log[11],
            'third_party_salesforce': log[12],
            'comments': log[13],
            'content': log[14],
            'is_new_learning': log[15],
            'created_by_name': log[16],
            'created_date': convert_ist_to_mst(log[17]) if log[17] else '',
            'created_by': log[18],
            'project_court_id': log[19],
            'reviewer_id': log[20],
            'project_status_id': log[21]
        }
        
        return jsonify({'success': True, 'data': log_detail})
        
    except Exception as e:
        logger.error(f"Get log detail error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/get-team-projects', methods=['GET'])
@login_required
def get_team_projects():
    """Get all team projects (for regular users to view all team members' projects)"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get all projects except deleted ones
        cursor.execute("""
            SELECT 
                pl.LogID,
                pl.CompletedDate,
                pl.ApplicationNumber,
                pl.AccountName,
                pc.CourtName,
                r.ReviewerName,
                ps.StatusName,
                CASE 
                    WHEN pl.EndTime IS NULL THEN 'Started'
                    ELSE 'Completed'
                END as StageName,
                pl.TotalTime,
                pl.CreatedDate,
                u.FullName as CreatedByName,
                pl.EndTime,
                pl.StartTime
            FROM ProjectLogs pl
            LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID
            LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID
            LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID
            LEFT JOIN Users u ON pl.CreatedBy = u.UserID
            WHERE pl.IsDeleted = 0
            ORDER BY pl.CreatedDate DESC
        """)
        
        logs = cursor.fetchall()
        conn.close()
        
        team_projects = []
        for log in logs:
            team_projects.append({
                'id': log[0],
                'completed_date': convert_ist_date_to_mst_string(log[1]),
                'application_number': log[2],
                'account_name': log[3],
                'project_court': log[4],
                'reviewer': log[5],
                'status': log[6],
                'stage': log[7],
                'total_time': log[8],
                'created_date': str(log[9]),
                'created_by_name': log[10],
                'end_time': convert_ist_to_mst(log[11]) if len(log) > 11 and log[11] else None,
                'start_time': convert_ist_to_mst(log[12]) if len(log) > 12 and log[12] else None
            })
        
        return jsonify({'success': True, 'data': team_projects})
        
    except Exception as e:
        logger.error(f"Get team projects error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/get-team-project-detail/<int:log_id>', methods=['GET'])
@login_required
def get_team_project_detail(log_id):
    """Get detail of a team project (read-only for regular users)"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get log details - anyone can view team projects
        cursor.execute("""
            SELECT 
                pl.LogID,
                pl.CompletedDate,
                pl.ApplicationNumber,
                pl.AccountName,
                pc.CourtName,
                r.ReviewerName,
                ps.StatusName,
                pl.StartTime,
                pl.EndTime,
                pl.BreakTime,
                pl.TotalTime,
                pl.PartnerInstallerAccount,
                pl.ThirdPartySalesforce,
                pl.Comments,
                pl.Content,
                pl.IsNewLearning,
                u.FullName as CreatedByName,
                pl.CreatedDate,
                pl.ProjectCourtID,
                pl.ReviewerID,
                pl.ProjectStatusID,
                pl.CreatedBy
            FROM ProjectLogs pl
            LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID
            LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID
            LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID
            LEFT JOIN Users u ON pl.CreatedBy = u.UserID
            WHERE pl.LogID = ? AND pl.IsDeleted = 0
        """, (log_id,))
        
        log = cursor.fetchone()
        conn.close()
        
        if not log:
            return jsonify({'success': False, 'error': 'Project not found'}), 404
        
        log_detail = {
            'id': log[0],
            'completed_date': str(log[1]),
            'application_number': log[2],
            'account_name': log[3],
            'project_court': log[4],
            'reviewer': log[5],
            'status': log[6],
            'start_time': str(log[7]),
            'end_time': str(log[8]),
            'break_time': log[9],
            'total_time': log[10],
            'partner_installer_account': log[11],
            'third_party_salesforce': log[12],
            'comments': log[13],
            'content': log[14],
            'is_new_learning': log[15],
            'created_by_name': log[16],
            'created_date': str(log[17]),
            'project_court_id': log[18],
            'reviewer_id': log[19],
            'project_status_id': log[20],
            'created_by': log[21]
        }
        
        return jsonify({'success': True, 'data': log_detail})
        
    except Exception as e:
        logger.error(f"Get team project detail error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/delete-log/<int:log_id>', methods=['DELETE'])
@login_required
def delete_log(log_id):
    """Delete a log (admin only)"""
    try:
        user_role = 'admin' if session.get('username') == 'admin' else 'user'
        
        # Only admin can delete
        if user_role != 'admin':
            return jsonify({'success': False, 'error': 'Only admins can delete logs'}), 403
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Soft delete - set IsDeleted = 1
        cursor.execute("""
            UPDATE ProjectLogs 
            SET IsDeleted = 1, ModifiedDate = GETDATE()
            WHERE LogID = ?
        """, (log_id,))
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Log deleted successfully'})
        
    except Exception as e:
        logger.error(f"Delete log error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/bulk-delete', methods=['POST'])
@login_required
def bulk_delete():
    """Bulk delete multiple logs (admin only)"""
    try:
        user_role = 'admin' if session.get('username') == 'admin' else 'user'
        
        # Only admin can delete
        if user_role != 'admin':
            return jsonify({'success': False, 'error': 'Only admins can delete logs'}), 403
        
        data = request.get_json()
        log_ids = data.get('ids', [])
        
        if not log_ids or len(log_ids) == 0:
            return jsonify({'success': False, 'error': 'No IDs provided'}), 400
        
        # Convert IDs to integers
        try:
            log_ids = [int(id) for id in log_ids]
        except (ValueError, TypeError):
            return jsonify({'success': False, 'error': 'Invalid ID format'}), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Soft delete - set IsDeleted = 1 for all specified IDs
        placeholders = ','.join(['?' for _ in log_ids])
        cursor.execute(f"""
            UPDATE ProjectLogs 
            SET IsDeleted = 1, ModifiedDate = GETDATE()
            WHERE LogID IN ({placeholders})
        """, log_ids)
        
        rows_affected = cursor.rowcount
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': True, 
            'message': f'{rows_affected} log(s) deleted successfully',
            'deleted_count': rows_affected
        })
        
    except Exception as e:
        logger.error(f"Bulk delete error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/update-log/<int:log_id>', methods=['PUT'])
@login_required
def update_log(log_id):
    """Update a log - admin can update any log including time fields, users can update their own except time fields"""
    try:
        user_role = 'admin' if session.get('username') == 'admin' else 'user'
        user_id = session.get('user_id')
        data = request.get_json()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check log ownership
        cursor.execute("SELECT CreatedBy FROM ProjectLogs WHERE LogID = ?", (log_id,))
        result = cursor.fetchone()
        
        if not result:
            return jsonify({'success': False, 'error': 'Log not found'}), 404
        
        log_owner = result[0]
        
        # Only admin or owner can update
        if user_role != 'admin' and user_id != log_owner:
            return jsonify({'success': False, 'error': 'You do not have permission to update this log'}), 403
        
        # Extract updateable fields with proper type conversion
        application_number = data.get('application_number', '')
        account_name = data.get('account_name', '')
        project_court_id = int(data.get('project_court_id', 0)) if data.get('project_court_id') else None
        reviewer_id = int(data.get('reviewer_id', 0)) if data.get('reviewer_id') else None
        project_status_id = int(data.get('project_status_id', 0)) if data.get('project_status_id') else None
        third_party_salesforce = data.get('third_party_salesforce', 'NO')
        partner_installer_account = data.get('partner_installer_account', '')
        is_new_learning = 1 if data.get('is_new_learning') in [True, 'true', 'Yes'] else 0
        comments = data.get('comments', '')
        content = data.get('content', '')
        
        # Admin can update time fields, users cannot
        start_time = None
        end_time = None
        if user_role == 'admin':
            start_time_str = data.get('start_time')
            end_time_str = data.get('end_time')
            
            # Parse and convert start time
            if start_time_str:
                try:
                    # Normalize format: replace space with T for ISO format
                    normalized = start_time_str.replace(' ', 'T') if isinstance(start_time_str, str) else start_time_str
                    
                    # Parse the datetime
                    if isinstance(normalized, str):
                        dt = datetime.fromisoformat(normalized.replace('Z', '+00:00'))
                    else:
                        dt = normalized
                    
                    # User enters MST, add 12.5 hours for SQL Server storage
                    from datetime import timedelta
                    start_time = dt + timedelta(hours=12, minutes=30)
                    logger.info(f"✅ StartTime parsed: MST {start_time_str} → Storing as {start_time}")
                except Exception as e:
                    logger.error(f"❌ Failed to parse StartTime '{start_time_str}': {str(e)}")
                    return jsonify({'success': False, 'error': f'Invalid start time format: {str(e)}'}), 400
            
            # Parse and convert end time
            if end_time_str:
                try:
                    # Normalize format: replace space with T for ISO format
                    normalized = end_time_str.replace(' ', 'T') if isinstance(end_time_str, str) else end_time_str
                    
                    # Parse the datetime
                    if isinstance(normalized, str):
                        dt = datetime.fromisoformat(normalized.replace('Z', '+00:00'))
                    else:
                        dt = normalized
                    
                    # User enters MST, add 12.5 hours for SQL Server storage
                    from datetime import timedelta
                    end_time = dt + timedelta(hours=12, minutes=30)
                    logger.info(f"✅ EndTime parsed: MST {end_time_str} → Storing as {end_time}")
                except Exception as e:
                    logger.error(f"❌ Failed to parse EndTime '{end_time_str}': {str(e)}")
                    return jsonify({'success': False, 'error': f'Invalid end time format: {str(e)}'}), 400
        
        # Build update query - conditionally include time fields
        if end_time:
            update_query = """
                UPDATE ProjectLogs 
                SET 
                    ApplicationNumber = ?,
                    AccountName = ?,
                    ProjectCourtID = ?,
                    ReviewerID = ?,
                    ProjectStatusID = ?,
                    ThirdPartySalesforce = ?,
                    PartnerInstallerAccount = ?,
                    IsNewLearning = ?,
                    Comments = ?,
                    Content = ?,
                    EndTime = ?,
                    ModifiedDate = GETDATE(),
                    ModifiedBy = ?
                WHERE LogID = ?
            """
            params = (
                application_number, account_name, project_court_id, reviewer_id, project_status_id,
                third_party_salesforce, partner_installer_account, is_new_learning, comments, content,
                end_time, user_id, log_id
            )
        elif user_role == 'admin' and start_time:
            update_query = """
                UPDATE ProjectLogs 
                SET 
                    ApplicationNumber = ?,
                    AccountName = ?,
                    ProjectCourtID = ?,
                    ReviewerID = ?,
                    ProjectStatusID = ?,
                    ThirdPartySalesforce = ?,
                    PartnerInstallerAccount = ?,
                    IsNewLearning = ?,
                    Comments = ?,
                    Content = ?,
                    StartTime = ?,
                    ModifiedDate = GETDATE(),
                    ModifiedBy = ?
                WHERE LogID = ?
            """
            params = (
                application_number, account_name, project_court_id, reviewer_id, project_status_id,
                third_party_salesforce, partner_installer_account, is_new_learning, comments, content,
                start_time, user_id, log_id
            )
        else:
            update_query = """
                UPDATE ProjectLogs 
                SET 
                    ApplicationNumber = ?,
                    AccountName = ?,
                    ProjectCourtID = ?,
                    ReviewerID = ?,
                    ProjectStatusID = ?,
                    ThirdPartySalesforce = ?,
                    PartnerInstallerAccount = ?,
                    IsNewLearning = ?,
                    Comments = ?,
                    Content = ?,
                    ModifiedDate = GETDATE(),
                    ModifiedBy = ?
                WHERE LogID = ?
            """
            params = (
                application_number, account_name, project_court_id, reviewer_id, project_status_id,
                third_party_salesforce, partner_installer_account, is_new_learning, comments, content,
                user_id, log_id
            )
        
        cursor.execute(update_query, params)
        
        conn.commit()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Log updated successfully'})
        
    except Exception as e:
        logger.error(f"Update log error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# API ROUTES - FILTER OPTIONS (Dropdowns with available values)
# ============================================================================

@app.route('/api/filter-options', methods=['GET'])
@login_required
def get_filter_options():
    """Get available filter values for each column (for advanced filter dropdowns)
    - Admin: All distinct values from all projects
    - Users: Only values from their own projects (My Projects tab)
    """
    try:
        user_role = 'admin' if session.get('username') == 'admin' else 'user'
        user_id = session.get('user_id')
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        options = {}
        
        # Helper function to safely execute queries
        def get_distinct_values(query, params=None):
            try:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                results = cursor.fetchall()
                values = [str(row[0]) if row[0] else '' for row in results]
                return [v for v in values if v and str(v).strip()]  # Filter out empty strings
            except Exception as query_error:
                logger.error(f"Error in query: {query[:50]}... Error: {str(query_error)}")
                return []
        
        # Fetch filter options with explicit queries to avoid SQL issues
        try:
            # For admin: Use ALL projects, For users: Use only their own projects
            if user_role == 'admin':
                # ADMIN: See all values from all projects
                
                # Application Numbers - ALL projects
                query = "SELECT DISTINCT pl.ApplicationNumber FROM ProjectLogs pl WHERE pl.IsDeleted = 0 ORDER BY pl.ApplicationNumber"
                options['application_numbers'] = get_distinct_values(query)
                
                # Account Names - ALL projects
                query = "SELECT DISTINCT pl.AccountName FROM ProjectLogs pl WHERE pl.IsDeleted = 0 ORDER BY pl.AccountName"
                options['account_names'] = get_distinct_values(query)
                
                # Project Courts - ALL projects
                query = "SELECT DISTINCT pc.CourtName FROM ProjectLogs pl LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID WHERE pl.IsDeleted = 0 ORDER BY pc.CourtName"
                options['project_courts'] = get_distinct_values(query)
                
                # Reviewers - ALL projects
                query = "SELECT DISTINCT r.ReviewerName FROM ProjectLogs pl LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID WHERE pl.IsDeleted = 0 ORDER BY r.ReviewerName"
                options['reviewers'] = get_distinct_values(query)
                
                # Statuses - ALL projects
                query = "SELECT DISTINCT ps.StatusName FROM ProjectLogs pl LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID WHERE pl.IsDeleted = 0 ORDER BY ps.StatusName"
                options['statuses'] = get_distinct_values(query)
                
                # Stages - ALL projects
                query = """
                SELECT DISTINCT 
                    CASE 
                        WHEN pl.EndTime IS NULL THEN 'Started'
                        ELSE 'Completed'
                    END as StageName
                FROM ProjectLogs pl 
                WHERE pl.IsDeleted = 0
                ORDER BY StageName
                """
                options['stages'] = get_distinct_values(query)
                
                # Total Times - ALL projects
                query = "SELECT DISTINCT pl.TotalTime FROM ProjectLogs pl WHERE pl.IsDeleted = 0 AND pl.TotalTime IS NOT NULL ORDER BY pl.TotalTime"
                options['total_times'] = get_distinct_values(query)
                
                # Dates - ALL projects
                query = "SELECT DISTINCT CONVERT(DATE, pl.CompletedDate) FROM ProjectLogs pl WHERE pl.IsDeleted = 0 AND pl.CompletedDate IS NOT NULL ORDER BY CONVERT(DATE, pl.CompletedDate)"
                options['dates'] = get_distinct_values(query)
                
                # Created By - ALL users
                query = "SELECT DISTINCT u.FullName FROM ProjectLogs pl LEFT JOIN Users u ON pl.CreatedBy = u.UserID WHERE pl.IsDeleted = 0 AND u.FullName IS NOT NULL ORDER BY u.FullName"
                options['created_by_names'] = get_distinct_values(query)
                
            else:
                # USERS: See only values from their own projects (My Projects)
                
                # Application Numbers - User's own projects only
                query = "SELECT DISTINCT pl.ApplicationNumber FROM ProjectLogs pl WHERE pl.IsDeleted = 0 AND pl.CreatedBy = ? ORDER BY pl.ApplicationNumber"
                options['application_numbers'] = get_distinct_values(query, (user_id,))
                
                # Account Names - User's own projects only
                query = "SELECT DISTINCT pl.AccountName FROM ProjectLogs pl WHERE pl.IsDeleted = 0 AND pl.CreatedBy = ? ORDER BY pl.AccountName"
                options['account_names'] = get_distinct_values(query, (user_id,))
                
                # Project Courts - User's own projects only
                query = "SELECT DISTINCT pc.CourtName FROM ProjectLogs pl LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID WHERE pl.IsDeleted = 0 AND pl.CreatedBy = ? ORDER BY pc.CourtName"
                options['project_courts'] = get_distinct_values(query, (user_id,))
                
                # Reviewers - Only reviewers for user's own projects
                query = "SELECT DISTINCT r.ReviewerName FROM ProjectLogs pl LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID WHERE pl.IsDeleted = 0 AND pl.CreatedBy = ? ORDER BY r.ReviewerName"
                options['reviewers'] = get_distinct_values(query, (user_id,))
                
                # Statuses - User's own projects only
                query = "SELECT DISTINCT ps.StatusName FROM ProjectLogs pl LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID WHERE pl.IsDeleted = 0 AND pl.CreatedBy = ? ORDER BY ps.StatusName"
                options['statuses'] = get_distinct_values(query, (user_id,))
                
                # Stages - User's own projects only
                query = """
                SELECT DISTINCT 
                    CASE 
                        WHEN pl.EndTime IS NULL THEN 'Started'
                        ELSE 'Completed'
                    END as StageName
                FROM ProjectLogs pl 
                WHERE pl.IsDeleted = 0 AND pl.CreatedBy = ?
                ORDER BY StageName
                """
                options['stages'] = get_distinct_values(query, (user_id,))
                
                # Total Times - User's own projects only
                query = "SELECT DISTINCT pl.TotalTime FROM ProjectLogs pl WHERE pl.IsDeleted = 0 AND pl.CreatedBy = ? AND pl.TotalTime IS NOT NULL ORDER BY pl.TotalTime"
                options['total_times'] = get_distinct_values(query, (user_id,))
                
                # Dates - User's own projects only
                query = "SELECT DISTINCT CONVERT(DATE, pl.CompletedDate) FROM ProjectLogs pl WHERE pl.IsDeleted = 0 AND pl.CreatedBy = ? AND pl.CompletedDate IS NOT NULL ORDER BY CONVERT(DATE, pl.CompletedDate)"
                options['dates'] = get_distinct_values(query, (user_id,))
                
                # Created By - Only user's own name (single value)
                query = "SELECT DISTINCT u.FullName FROM ProjectLogs pl LEFT JOIN Users u ON pl.CreatedBy = u.UserID WHERE pl.IsDeleted = 0 AND pl.CreatedBy = ? AND u.FullName IS NOT NULL ORDER BY u.FullName"
                options['created_by_names'] = get_distinct_values(query, (user_id,))
            
        except Exception as e:
            logger.error(f"Error building filter options: {str(e)}", exc_info=True)
        
        conn.close()
        
        logger.info(f"Filter options generated successfully for {user_role} user (user_id={user_id})")
        
        return jsonify({
            'success': True,
            'data': options
        })
        
    except Exception as e:
        logger.error(f"Error fetching filter options: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/team-filter-options', methods=['GET'])
@login_required
def get_team_filter_options():
    """Get available filter values for Team Projects dashboard
    - Returns all distinct values from ALL non-deleted projects (team projects)
    - Used by both admin and users for Team Projects filtering
    """
    try:
        user_role = 'admin' if session.get('username') == 'admin' else 'user'
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        options = {}
        
        # Helper function to safely execute queries
        def get_distinct_values(query, params=None):
            try:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                results = cursor.fetchall()
                values = [str(row[0]) if row[0] else '' for row in results]
                return [v for v in values if v and str(v).strip()]  # Filter out empty strings
            except Exception as query_error:
                logger.error(f"Error in query: {query[:50]}... Error: {str(query_error)}")
                return []
        
        # Fetch filter options for Team Projects - ALL non-deleted projects
        try:
            # Application Numbers - ALL projects
            query = "SELECT DISTINCT pl.ApplicationNumber FROM ProjectLogs pl WHERE pl.IsDeleted = 0 ORDER BY pl.ApplicationNumber"
            options['application_numbers'] = get_distinct_values(query)
            
            # Account Names - ALL projects
            query = "SELECT DISTINCT pl.AccountName FROM ProjectLogs pl WHERE pl.IsDeleted = 0 ORDER BY pl.AccountName"
            options['account_names'] = get_distinct_values(query)
            
            # Project Courts - ALL projects
            query = "SELECT DISTINCT pc.CourtName FROM ProjectLogs pl LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID WHERE pl.IsDeleted = 0 ORDER BY pc.CourtName"
            options['project_courts'] = get_distinct_values(query)
            
            # Reviewers - ALL projects
            query = "SELECT DISTINCT r.ReviewerName FROM ProjectLogs pl LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID WHERE pl.IsDeleted = 0 ORDER BY r.ReviewerName"
            options['reviewers'] = get_distinct_values(query)
            
            # Statuses - ALL projects
            query = "SELECT DISTINCT ps.StatusName FROM ProjectLogs pl LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID WHERE pl.IsDeleted = 0 ORDER BY ps.StatusName"
            options['statuses'] = get_distinct_values(query)
            
            # Stages - ALL projects
            query = """
            SELECT DISTINCT 
                CASE 
                    WHEN pl.EndTime IS NULL THEN 'Started'
                    ELSE 'Completed'
                END as StageName
            FROM ProjectLogs pl 
            WHERE pl.IsDeleted = 0
            ORDER BY StageName
            """
            options['stages'] = get_distinct_values(query)
            
            # Total Times - ALL projects
            query = "SELECT DISTINCT pl.TotalTime FROM ProjectLogs pl WHERE pl.IsDeleted = 0 AND pl.TotalTime IS NOT NULL ORDER BY pl.TotalTime"
            options['total_times'] = get_distinct_values(query)
            
            # Dates - ALL projects
            query = "SELECT DISTINCT CONVERT(DATE, pl.CompletedDate) FROM ProjectLogs pl WHERE pl.IsDeleted = 0 AND pl.CompletedDate IS NOT NULL ORDER BY CONVERT(DATE, pl.CompletedDate)"
            options['dates'] = get_distinct_values(query)
            
            # Created By - ALL users who have created any team project
            query = "SELECT DISTINCT u.FullName FROM ProjectLogs pl LEFT JOIN Users u ON pl.CreatedBy = u.UserID WHERE pl.IsDeleted = 0 AND u.FullName IS NOT NULL ORDER BY u.FullName"
            options['created_by_names'] = get_distinct_values(query)
            
        except Exception as e:
            logger.error(f"Error building team filter options: {str(e)}", exc_info=True)
        
        conn.close()
        
        logger.info(f"Team filter options generated successfully for {user_role} user")
        
        return jsonify({
            'success': True,
            'data': options
        })
        
    except Exception as e:
        logger.error(f"Error fetching team filter options: {str(e)}", exc_info=True)
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# API ROUTES - INTEGRATIONS (CRM, EXCEL, etc)
# ============================================================================

@app.route('/api/export-excel', methods=['POST'])
@login_required
def export_excel():
    """Export logs to Excel format"""
    try:
        data = request.get_json()
        log_ids = data.get('log_ids', [])
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get logs for export
        placeholders = ','.join('?' * len(log_ids))
        query = f"""
            SELECT 
                pl.LogID,
                pl.CompletedDate,
                pl.ApplicationNumber,
                pl.AccountName,
                pc.CourtName,
                r.ReviewerName,
                ps.StatusName,
                pl.StartTime,
                pl.BreakTime,
                pl.EndTime,
                pl.TotalTime,
                pl.PartnerInstallerAccount,
                pl.ThirdPartySalesforce,
                pl.Comments,
                pl.IsNewLearning,
                pl.Content
            FROM ProjectLogs pl
            LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID
            LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID
            LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID
            WHERE pl.LogID IN ({placeholders}) AND pl.IsDeleted = 0
            ORDER BY pl.CompletedDate DESC
        """
        
        cursor.execute(query, log_ids)
        logs = cursor.fetchall()
        conn.close()
        
        # Format for Excel export (CSV format)
        excel_data = []
        headers = [
            'LogID', 'CompletedDate', 'ApplicationNumber', 'AccountName', 'ProjectCourt',
            'ReviewedBy', 'Status', 'StartTime', 'BreakTime', 'EndTime', 'TotalTime',
            'PartnerInstallerAccount', 'ThirdPartySalesforce', 'Comments', 'IsNewLearning', 'Content'
        ]
        excel_data.append(headers)
        
        for log in logs:
            row = [str(val) if val is not None else '' for val in log]
            excel_data.append(row)
        
        return jsonify({
            'success': True,
            'headers': headers,
            'data': excel_data
        })
        
    except Exception as e:
        logger.error(f"Export Excel error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/push-to-crm', methods=['POST'])
@login_required
def push_to_crm():
    """Push project log to CRM (placeholder for future integration)"""
    try:
        data = request.get_json()
        log_id = data.get('log_id')
        crm_endpoint = os.getenv('CRM_ENDPOINT')
        crm_api_key = os.getenv('CRM_API_KEY')
        
        if not crm_endpoint or not crm_api_key:
            return jsonify({
                'success': False, 
                'error': 'CRM endpoint not configured'
            }), 400
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get log details
        cursor.execute("EXEC SP_GetProjectLogByID @LogID = ?", (log_id,))
        log = cursor.fetchone()
        
        if not log:
            return jsonify({'success': False, 'error': 'Log not found'}), 404
        
        # Prepare CRM payload
        payload = {
            'application_number': log[2],
            'account_name': log[3],
            'project_court': log[4],
            'reviewer': log[5],
            'status': log[6],
            'start_time': str(log[7]),
            'end_time': str(log[8]),
            'total_time': log[9],
            'comments': log[10]
        }
        
        # Send to CRM
        headers = {'Authorization': f'Bearer {crm_api_key}', 'Content-Type': 'application/json'}
        response = requests.post(crm_endpoint, json=payload, headers=headers, timeout=10)
        
        # Log integration attempt
        cursor.execute("""
            INSERT INTO APIIntegrationLogs (ProjectLogID, IntegrationName, RequestData, ResponseData, HttpStatusCode)
            VALUES (?, 'CRM', ?, ?, ?)
        """, (log_id, json.dumps(payload), response.text, response.status_code))
        
        conn.commit()
        conn.close()
        
        return jsonify({
            'success': response.status_code == 200,
            'message': 'Pushed to CRM' if response.status_code == 200 else 'CRM push failed',
            'crm_response': response.json() if response.status_code == 200 else None
        })
        
    except Exception as e:
        logger.error(f"CRM push error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# EXPORT FEATURES (ADMIN ONLY)
# ============================================================================

@app.route('/api/export-data', methods=['POST'])
@login_required
def export_data():
    """Export project logs to Excel, CSV, or PDF format with date range filtering"""
    try:
        # Check if user is admin (username == 'admin')
        username = session.get('username')
        if username != 'admin':
            return jsonify({'success': False, 'error': 'Admin access required'}), 403
        
        # Get database connection
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get request parameters
        data = request.json
        export_format = data.get('format', 'excel')  # excel, csv, pdf
        date_range = data.get('date_range', 'all')  # all, custom, month, last2months, 6months
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        
        # Build WHERE clause based on date range
        where_clause = "1=1"
        params = []
        
        if date_range == 'custom' and start_date and end_date:
            where_clause = "CAST(pl.CreatedDate AS DATE) BETWEEN ? AND ?"
            params = [start_date, end_date]
        elif date_range == 'month':
            where_clause = "MONTH(pl.CreatedDate) = MONTH(GETDATE()) AND YEAR(pl.CreatedDate) = YEAR(GETDATE())"
        elif date_range == 'last2months':
            where_clause = "pl.CreatedDate >= DATEADD(MONTH, -2, GETDATE())"
        elif date_range == '6months':
            where_clause = "pl.CreatedDate >= DATEADD(MONTH, -6, GETDATE())"
        
        # Get data from database with all required columns in specific order
        query = f"""
            SELECT 
                pl.CreatedDate as 'Created Date',
                pl.ApplicationNumber as 'Application#',
                pl.AccountName as 'Account Name',
                pc.CourtName as 'Project Court',
                r.ReviewerName as 'REVIEWED BY',
                ps.StatusName as 'PROJECT STATUS',
                CONVERT(VARCHAR(19), pl.StartTime, 120) as 'START TIME',
                CONVERT(VARCHAR(19), pl.EndTime, 120) as 'END TIME',
                pl.TotalTime as 'TOTAL TIME',
                pl.PartnerInstallerAccount as 'Partner Installer Account',
                pl.ThirdPartySalesforce as 'THIRD PARTY - SALES FORCE',
                pl.Comments as 'COMMENTS',
                pl.IsNewLearning as 'New learnings',
                pl.Content as 'Content',
                cu.FullName as 'Created By',
                CASE 
                    WHEN pl.EndTime IS NULL THEN 'Started'
                    WHEN ps.StatusName IN ('Approve', 'Completed') THEN 'Completed'
                    WHEN ps.StatusName IN ('Review', 'InProgress') THEN 'InProgress'
                    ELSE 'Started'
                END as 'Project Stage'
            FROM ProjectLogs pl
            LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID
            LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID
            LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID
            LEFT JOIN Users cu ON pl.CreatedBy = cu.UserID
            WHERE pl.IsDeleted = 0 AND {where_clause}
            ORDER BY pl.CreatedDate DESC
        """
        
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        
        # Convert to list of dictionaries and apply timezone conversion
        data_list = []
        for row in rows:
            row_dict = dict(zip(columns, row))
            # Convert all datetime fields to MST
            if 'Created Date' in row_dict and row_dict['Created Date']:
                row_dict['Created Date'] = convert_ist_to_mst(row_dict['Created Date'])
            if 'START TIME' in row_dict and row_dict['START TIME']:
                row_dict['START TIME'] = convert_ist_to_mst(row_dict['START TIME'])
            if 'END TIME' in row_dict and row_dict['END TIME']:
                row_dict['END TIME'] = convert_ist_to_mst(row_dict['END TIME'])
            if 'CreatedDate' in row_dict and row_dict['CreatedDate']:
                row_dict['CreatedDate'] = convert_ist_to_mst(row_dict['CreatedDate'])
            if 'StartTime' in row_dict and row_dict['StartTime']:
                row_dict['StartTime'] = convert_ist_to_mst(row_dict['StartTime'])
            if 'EndTime' in row_dict and row_dict['EndTime']:
                row_dict['EndTime'] = convert_ist_to_mst(row_dict['EndTime'])
            data_list.append(row_dict)
        
        conn.close()
        
        # Format data for export
        if export_format == 'excel':
            return export_to_excel(data_list, columns)
        elif export_format == 'csv':
            return export_to_csv(data_list, columns)
        else:
            return jsonify({'success': False, 'error': 'Invalid export format. Only Excel and CSV are supported'}), 400
            
    except Exception as e:
        logger.error(f"Export error: {str(e)}")
        return jsonify({'success': False, 'error': str(e)}), 500

def export_to_excel(data_list, columns):
    """Export data to Excel format"""
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill, Alignment
        from io import BytesIO
        from flask import send_file
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Project Logs"
        
        # Header row with formatting
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        
        for col_idx, col_name in enumerate(columns, 1):
            cell = ws.cell(row=1, column=col_idx, value=col_name)
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center", vertical="center")
        
        # Data rows
        for row_idx, row_data in enumerate(data_list, 2):
            for col_idx, col_name in enumerate(columns, 1):
                value = row_data.get(col_name, '')
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.alignment = Alignment(horizontal="left", vertical="center")
        
        # Auto-adjust column width
        for col_idx, col_name in enumerate(columns, 1):
            ws.column_dimensions[ws.cell(row=1, column=col_idx).column_letter].width = 15
        
        # Save to BytesIO
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f"project_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        )
    except ImportError:
        return jsonify({'success': False, 'error': 'openpyxl library not installed'}), 500

def export_to_csv(data_list, columns):
    """Export data to CSV format"""
    try:
        import csv
        from io import StringIO
        from flask import send_file
        
        output = StringIO()
        writer = csv.DictWriter(output, fieldnames=columns)
        writer.writeheader()
        writer.writerows(data_list)
        
        output.seek(0)
        output_bytes = output.getvalue().encode('utf-8')
        
        from io import BytesIO
        return send_file(
            BytesIO(output_bytes),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f"project_logs_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        )
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', error='Page not found'), 404

@app.errorhandler(500)
def server_error(error):
    logger.error(f"Server error: {str(error)}")
    return render_template('error.html', error='Internal server error'), 500

# ============================================================================
# MAIN ENTRY POINT
# ============================================================================

if __name__ == '__main__':
    # Test database connection
    try:
        conn = get_db_connection()
        conn.close()
        logger.info("Database connection successful")
    except Exception as e:
        logger.error(f"Failed to connect to database: {str(e)}")
        sys.exit(1)
    
    # Run application
    debug_mode = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    app.run(
        host='0.0.0.0',
        port=int(os.getenv('FLASK_PORT', 5000)),
        debug=debug_mode
    )
