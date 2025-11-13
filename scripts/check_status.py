#!/usr/bin/env python3
import sys
sys.path.insert(0, '/var/www/ie_logs')
import os
os.chdir('/var/www/ie_logs')

from app import get_db_connection

try:
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get all users
    cursor.execute("SELECT UserID, DomainUsername, FullName FROM Users ORDER BY UserID")
    users = cursor.fetchall()
    print(f"All users in database ({len(users)} total):")
    for user_id, username, fullname in users:
        print(f"  ID: {user_id}, Username: {username}, Name: {fullname}")
    
    # Check all logs
    print(f"\nAll logs CreatedBy:")
    cursor.execute("SELECT DISTINCT CreatedBy, COUNT(*) as count FROM ProjectLogs WHERE IsDeleted = 0 GROUP BY CreatedBy")
    logs = cursor.fetchall()
    for user_id, count in logs:
        print(f"  CreatedBy {user_id}: {count} logs")
    
    # Check ProjectStatus values
    print(f"\nProjectStatus lookup table:")
    cursor.execute("SELECT StatusID, StatusName FROM ProjectStatus")
    statuses = cursor.fetchall()
    for status_id, status_name in statuses:
        print(f"  {status_id} = {status_name}")
    
    # Check sample ProjectStatusID values in logs
    print(f"\nProjectStatusID values used in logs:")
    cursor.execute("SELECT DISTINCT ProjectStatusID FROM ProjectLogs WHERE IsDeleted = 0 ORDER BY ProjectStatusID")
    status_ids = cursor.fetchall()
    for (status_id,) in status_ids:
        print(f"  {status_id}")
    
    conn.close()
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
