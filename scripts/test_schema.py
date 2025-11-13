import pyodbc

try:
    conn = pyodbc.connect('Driver={ODBC Driver 17 for SQL Server};Server=192.168.0.223;Database=LogDatabase;UID=sa;PWD=YourPassword123!')
    cursor = conn.cursor()
    
    # Get column info from ProjectLogs table
    cursor.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='ProjectLogs' ORDER BY ORDINAL_POSITION")
    columns = cursor.fetchall()
    print('ProjectLogs columns:')
    for col in columns:
        print(f'  - {col[0]}')
    
    # Test the actual query
    print('\nTesting dashboard query...')
    cursor.execute("""
        SELECT TOP 1
            pl.LogID,
            pl.CompletedDate,
            pl.ApplicationNumber,
            pl.AccountName,
            pc.CourtName,
            r.ReviewerName,
            ps.StatusName,
            CASE 
                WHEN pl.ProjectStatusID = 1 THEN 'Not Started'
                WHEN pl.ProjectStatusID = 2 THEN 'In Progress'
                WHEN pl.ProjectStatusID = 3 THEN 'Completed'
                ELSE 'Unknown'
            END as StageName,
            pl.TotalTime,
            pl.CreatedDate,
            u.FullName as CreatedByName
        FROM ProjectLogs pl
        LEFT JOIN ProjectCourt pc ON pl.ProjectCourtID = pc.ProjectCourtID
        LEFT JOIN Reviewers r ON pl.ReviewerID = r.ReviewerID
        LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID
        LEFT JOIN Users u ON pl.CreatedBy = u.UserID
        WHERE pl.IsDeleted = 0
        ORDER BY pl.CreatedDate DESC
    """)
    row = cursor.fetchone()
    if row:
        print(f'Query executed successfully. Row has {len(row)} columns')
        for i, val in enumerate(row):
            print(f'  [{i}] = {val}')
    else:
        print('No rows returned')
    
    conn.close()
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()
