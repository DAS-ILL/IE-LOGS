#!/usr/bin/env python3
"""Debug script to check database values"""
import pyodbc
from datetime import datetime
import pytz

# SQL Server Connection
conn_str = 'Driver={ODBC Driver 17 for SQL Server};Server=192.168.1.201;Database=IE_LOGS_DB;UID=kumaran;PWD=kumaran@123'
conn = pyodbc.connect(conn_str)
cursor = conn.cursor()

print("="*80)
print("RECENT LOG ENTRIES FROM DATABASE")
print("="*80)

cursor.execute("""
SELECT TOP 5 LogID, CompletedDate, StartTime, EndTime, TotalTime 
FROM ProjectLogs 
WHERE IsDeleted = 0 
ORDER BY CreatedDate DESC
""")

rows = cursor.fetchall()
for row in rows:
    log_id, completed_date, start_time, end_time, total_time = row
    print(f"\nLogID: {log_id}")
    print(f"  CompletedDate: {completed_date} (type: {type(completed_date).__name__})")
    print(f"  StartTime: {start_time} (type: {type(start_time).__name__})")
    print(f"  EndTime: {end_time} (type: {type(end_time).__name__})")
    print(f"  TotalTime: {total_time} (type: {type(total_time).__name__})")
    
    # Test conversion function
    IST = pytz.timezone('Asia/Kolkata')
    PST = pytz.timezone('America/Los_Angeles')
    
    if completed_date:
        db_date_str = str(completed_date).split(' ')[0]
        dt = datetime.strptime(db_date_str, '%Y-%m-%d')
        dt_ist = IST.localize(dt.replace(hour=0, minute=0, second=0))
        dt_pst = dt_ist.astimezone(PST)
        result = dt_pst.strftime('%Y-%m-%d')
        print(f"  IST Date: {db_date_str}")
        print(f"  Converted to PST: {result}")
        print(f"  IST DateTime: {dt_ist}")
        print(f"  PST DateTime: {dt_pst}")

conn.close()
print("\n" + "="*80)
