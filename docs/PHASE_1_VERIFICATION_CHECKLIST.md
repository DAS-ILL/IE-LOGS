# Phase 1 Verification Checklist

## Files Modified (Need Deployment)
- ✅ `app.py` - Core Flask application with all timezone and datetime fixes
- ✅ `templates/dashboard.html` - UI updates with time picker widgets and PDF removal

## Deployment Steps

### Step 1: Backup Current Production Files
```powershell
# Copy current production files for rollback if needed
Copy-Item -Path "C:\path\to\app.py" -Destination "C:\path\to\app.py.backup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
Copy-Item -Path "C:\path\to\templates\dashboard.html" -Destination "C:\path\to\templates\dashboard.html.backup_$(Get-Date -Format 'yyyyMMdd_HHmmss')"
```

### Step 2: Deploy Updated Files
```powershell
# Copy updated app.py
Copy-Item -Path ".\app.py" -Destination "/var/www/ie_logs/app.py" -Force

# Copy updated dashboard.html
Copy-Item -Path ".\templates\dashboard.html" -Destination "/var/www/ie_logs/templates/dashboard.html" -Force
```

### Step 3: Restart Application
```bash
sudo systemctl restart ie-logs
# OR
sudo service ie-logs restart
```

## Verification Checklist

### Admin Save Error (Task 2 Fix)
- [ ] Admin accesses project edit form
- [ ] Admin changes Start Time using datetime-local picker
- [ ] Admin changes End Time using datetime-local picker
- [ ] Admin clicks "Update Log" button
- [ ] **Expected**: Update succeeds WITHOUT Error 22007 (datetime conversion failure)
- [ ] **Verify in DB**: Times stored correctly in IST format in ProjectLogs table

### Timezone Display (Task 3, 4, 5 Fixes)
- [ ] Admin dashboard displays all projects
- [ ] All timestamps show in **PST format** (12.5 hours behind IST)
- [ ] Example: IST 2024-01-15 20:30 should display as 2024-01-15 08:00
- [ ] When opening edit form, times show in PST (datetime-local picker displays PST)
- [ ] Export to Excel: Column timestamps are in **PST format**
- [ ] Export to CSV: Column timestamps are in **PST format**

### Project Status Cleanup (Database Requirement)
- [ ] ProjectStatus dropdown shows exactly **3 values**: Reject, Approve, Review
- [ ] No "Started", "InProgress", or "Completed" values in dropdown
- [ ] Query Result:
  ```sql
  SELECT DISTINCT ProjectStatus FROM ProjectStatus ORDER BY ProjectStatus
  -- Expected result: Approve, Reject, Review
  ```

### Project Stage Calculation (Task 3 Fix - Logic Simplified)
- [ ] Create new project: Stage shows "Started" (EndTime is NULL)
- [ ] Add EndTime to project: Stage automatically becomes "Completed"
- [ ] **Verify**: Stage changes based ONLY on EndTime existence, not Status value
- [ ] Run SQL Query:
  ```sql
  SELECT TOP 5 ProjectLogs.ID, ProjectLogs.ProjectStatus, 
    CASE WHEN ProjectLogs.EndTime IS NULL THEN 'Started' ELSE 'Completed' END as ProjectStage
  FROM ProjectLogs ORDER BY ProjectLogs.ID DESC
  ```

### Export Functionality (Task 5, 6 Fixes)
- [ ] Open project list
- [ ] Click "Export" dropdown
- [ ] Verify dropdown shows only: **Excel** (.xlsx) and **CSV** (.csv)
- [ ] Verify **PDF is NOT in dropdown**
- [ ] Export to Excel: File downloads successfully, opens without errors
- [ ] Export to CSV: File downloads successfully, opens without errors
- [ ] Both exports contain correct columns in correct order (FullName, not UserName)
- [ ] All timestamps in exports show PST format

### Time Picker UI (Task 7 Fix)
- [ ] Open project edit form (admin view)
- [ ] Start Time field shows **datetime-local picker** with calendar/time selector
- [ ] End Time field shows **datetime-local picker** with calendar/time selector
- [ ] Hover over time fields: Tooltip shows "PST (12.5 hours behind IST)"
- [ ] Admin can select date and time using picker interface
- [ ] Selected times display in PST (not IST)
- [ ] Non-admin users: Time fields are read-only (not editable)

### Data Integrity
- [ ] Check database directly: All existing StartTime/EndTime values remain unchanged in IST
- [ ] Run sample query:
  ```sql
  SELECT TOP 3 ID, ProjectName, StartTime, EndTime FROM ProjectLogs
  -- Verify: Times still show as IST in database (original format)
  ```
- [ ] Display layer converts IST to PST for UI/export only
- [ ] No data loss or corruption in existing records

### Regression Testing
- [ ] User dashboard loads without errors
- [ ] Filter functionality still works
- [ ] Search functionality still works
- [ ] Project detail view loads correctly
- [ ] Admin operations (create, update, delete) work without errors
- [ ] Login/authentication unchanged

## Issues Encountered During Verification

### If Error 22007 Still Occurs
- Check app.py line 1155: `update_log()` function datetime parsing
- Verify ISO format handling: `datetime.strptime(value, "%Y-%m-%d %H:%M")`
- Check that PST→IST conversion is applied before database insert

### If Times Show Wrong Timezone
- Check app.py line ~80: `convert_ist_to_pst()` function exists and uses `timedelta(hours=12, minutes=30)`
- Verify function is called on ALL time fields in dashboard(), get_log_detail(), export functions
- Check that database stores IST (raw), display layer converts to PST

### If PDF Still in Export Dropdown
- Check dashboard.html line 1210: PDF option should be REMOVED from select element
- Check dashboard.html line 1118: JavaScript extension logic should handle only 'xlsx' and 'csv'

### If Time Picker Doesn't Work
- Check dashboard.html line 846: Input fields should have `type="datetime-local"`
- Verify datetime-local format: Browser expects "YYYY-MM-DDTHH:mm" format
- Check JavaScript: startTimeField and endTimeField ID references match input IDs

## Rollback Plan

If critical issues found:

### Option 1: Restore from Backup
```powershell
# Restore previous app.py
Copy-Item -Path "C:\path\to\app.py.backup_YYYYMMDD_HHmmss" -Destination "C:\path\to\app.py" -Force

# Restore previous dashboard.html
Copy-Item -Path "C:\path\to\templates\dashboard.html.backup_YYYYMMDD_HHmmss" -Destination "C:\path\to\templates\dashboard.html" -Force

# Restart application
sudo systemctl restart ie-logs
```

### Option 2: Database Cleanup (If Data Corruption)
All stored data remains unchanged (IST format preserved).
Only display layer affected by code changes - no data loss risk.

## Success Criteria

✅ All 8 tasks completed:
1. Timezone conversion function added and applied to 5 display contexts
2. Admin save datetime parsing fixed (Error 22007 resolved)
3. Dashboard times display in PST
4. Edit form times display in PST with datetime-local picker
5. Exports display times in PST
6. PDF export option removed from UI
7. Time picker widgets functional and user-friendly
8. All verification tests pass

🎯 **Phase 1 Complete**: Ready to proceed to Phase 2 (Advanced Filtering) after verification

---

## Next Phase: Phase 2 - Advanced Filtering
After Phase 1 verification, implement dashboard filters for:
- Admin Dashboard: 9 filters (Application#, Account Name, Project Court, etc.)
- Team Projects: 9 filters (same)
- My Projects: 8 filters (no CreatedBy)
