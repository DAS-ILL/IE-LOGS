#!/usr/bin/env python3
import pyodbc

try:
    conn = pyodbc.connect('Driver={ODBC Driver 17 for SQL Server};Server=192.168.0.223;UID=sa;PWD=Inkumn@123;Database=IELogs')
    cursor = conn.cursor()
    
    cursor.execute("""
    SELECT TOP 1 LogID, ApplicationNumber, StartTime, EndTime, CreatedDate 
    FROM Logs 
    WHERE ApplicationNumber='APP-555' 
    ORDER BY CreatedDate DESC
    """)
    
    row = cursor.fetchone()
    if row:
        print(f"LogID: {row[0]}")
        print(f"Application: {row[1]}")
        print(f"StartTime (stored in DB): {row[2]}")
        print(f"EndTime (stored in DB): {row[3]}")
        print(f"CreatedDate: {row[4]}")
        print()
        print(f"Time difference: {(row[3] - row[2]).total_seconds() / 60} minutes")
    else:
        print("APP-555 not found in database")
    
    cursor.close()
    conn.close()
except Exception as e:
    print(f"Error: {e}")
