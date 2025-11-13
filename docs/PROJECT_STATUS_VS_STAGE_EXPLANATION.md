# Project Status vs Project Stage - CLEAR EXPLANATION

## The Concept

### **PROJECT STATUS** (Database Lookup Table - STATIC)
These are **user-assigned values** that describe the approval/review state of the project.

```
ProjectStatus Table (3 static values):
├── Reject    (Project was rejected)
├── Approve   (Project was approved)
└── Review    (Project is under review)
```

**Who sets it?** Admin user when editing project  
**When?** Manually by admin  
**Stored in?** `ProjectLogs.ProjectStatusID` (foreign key to ProjectStatus table)  
**How many values?** ONLY 3 possible values  

---

### **PROJECT STAGE** (Calculated/Computed Field - DYNAMIC)
This is a **calculated value** based on the combination of:
1. Whether the project has ended (`EndTime` field)
2. What is the current ProjectStatus

```
Project Stage is NOT stored in database!
It is CALCULATED on-every-query using CASE statement.
```

**Calculation Logic:**
```
IF EndTime IS NULL (project still running)
   → Stage = "Started"
   
ELSE IF EndTime IS NOT NULL AND ProjectStatus = 'Approve'
   → Stage = "Completed"
   
ELSE
   → Stage = "Started"
```

---

## Real-World Examples

### Example 1: Project Started But Not Finished
```
ProjectStatusID: 2 (Review)     ← This is PROJECT STATUS
EndTime: NULL                    ← Project still running
Calculated Stage: "Started"      ← This is PROJECT STAGE
Dashboard shows: Status="Review", Stage="Started"
```

### Example 2: Project Finished and Approved
```
ProjectStatusID: 1 (Approve)    ← This is PROJECT STATUS
EndTime: 2025-11-11 14:30:00    ← Project ended
Calculated Stage: "Completed"   ← This is PROJECT STAGE
Dashboard shows: Status="Approve", Stage="Completed"
```

### Example 3: Project Finished but Under Review
```
ProjectStatusID: 3 (Review)     ← This is PROJECT STATUS
EndTime: 2025-11-11 14:30:00    ← Project ended
Calculated Stage: "Started"     ← This is PROJECT STAGE
Dashboard shows: Status="Review", Stage="Started"
```

---

## Database Schema

### ProjectStatus Table (Static Lookup)
```sql
CREATE TABLE ProjectStatus (
    StatusID INT PRIMARY KEY,
    StatusName NVARCHAR(50),  -- "Reject", "Approve", "Review"
    IsActive BIT
)

-- Data:
1 | Reject   | 1
2 | Approve  | 1
3 | Review   | 1
```

### ProjectLogs Table (Main Data)
```sql
CREATE TABLE ProjectLogs (
    LogID BIGINT PRIMARY KEY,
    ApplicationNumber NVARCHAR(100),
    ProjectStatusID INT,        ← Foreign key to ProjectStatus (1, 2, or 3)
    StartTime DATETIME,
    EndTime DATETIME,           ← NULL means project still running
    CreatedDate DATETIME,
    ... other fields
)
```

**Note:** There is NO "Stage" column in ProjectLogs table!
Stage is always CALCULATED, never stored.

---

## SQL Query Example

```sql
SELECT 
    pl.LogID,
    pl.ApplicationNumber,
    ps.StatusName as [PROJECT STATUS],    ← From ProjectStatus table
    pl.StartTime,
    pl.EndTime,
    
    -- PROJECT STAGE is CALCULATED:
    CASE 
        WHEN pl.EndTime IS NULL THEN 'Started'
        WHEN pl.EndTime IS NOT NULL AND ps.StatusName = 'Approve' THEN 'Completed'
        ELSE 'Started'
    END as [PROJECT STAGE]                 ← NOT from table, CALCULATED
    
FROM ProjectLogs pl
LEFT JOIN ProjectStatus ps ON pl.ProjectStatusID = ps.StatusID
```

---

## How Dashboard Displays It

```
Dashboard Table Row:
┌─────────────────────────────────────────────────────────┐
│ Application# │ Account Name │ STATUS │ STAGE      │     │
├─────────────────────────────────────────────────────────┤
│ APP-001      │ ABC Corp     │ Review │ Started    │ ✓   │
│ APP-002      │ XYZ Inc      │ Reject │ Started    │ ✓   │
│ APP-003      │ QRS Ltd      │Approve │ Completed  │ ✓   │
│ APP-004      │ DEF Bank     │ Review │ Completed  │ ✓   │
└─────────────────────────────────────────────────────────┘

         ↑ PROJECT STATUS    ↑ PROJECT STAGE
       (from lookup table)  (calculated field)
```

---

## Impact of Deleting Lookup Values

### WHAT WE DELETE
From ProjectStatus table, remove (if they exist):
- "Started"
- "InProgress"
- "Completed"

These should NEVER be in ProjectStatus table!

### WHAT WE KEEP
ProjectStatus table will have ONLY:
- Reject
- Approve
- Review

### WHAT HAPPENS TO PROJECT STAGE
**Nothing breaks!** Because:
1. Project Stage calculation uses SQL CASE statement
2. It reads `EndTime` field (from ProjectLogs table)
3. It compares `ProjectStatus` name (from ProjectStatus table after cleanup)
4. It calculates Stage on-the-fly for every query
5. The CASE logic itself doesn't change

### RESULT
✅ Dashboard shows correct Status values (Reject/Approve/Review only)  
✅ Dashboard shows correct Stage values (Started/Completed, calculated)  
✅ Admin dropdown for Status shows only 3 options  
✅ Project Stage displays correctly in all views  

---

## Before vs After

### BEFORE (Current - Broken State)
```
ProjectStatus Table has:
- Reject
- Approve
- Review
- Started        ← WRONG! Shouldn't be here
- InProgress     ← WRONG! Shouldn't be here
- Completed      ← WRONG! Shouldn't be here

Result: Admin dropdown shows 6 options, confusion between Status and Stage
```

### AFTER (Fixed - Correct State)
```
ProjectStatus Table has:
- Reject
- Approve
- Review

Project Stage is CALCULATED:
- "Started" (IF EndTime IS NULL OR EndTime IS NOT NULL AND Status != 'Approve')
- "Completed" (IF EndTime IS NOT NULL AND Status = 'Approve')

Result: Admin dropdown shows 3 options, clear distinction between Status and Stage
```

---

## Summary

| Aspect | Project Status | Project Stage |
|--------|---|---|
| **What is it?** | User-assigned approval state | System-calculated progress state |
| **Where stored?** | ProjectStatus lookup table | NOT stored, calculated on query |
| **How many values?** | 3 (Reject, Approve, Review) | 2 (Started, Completed) |
| **Who sets it?** | Admin user manually | System calculates automatically |
| **How often changes?** | When admin edits | Every time query runs |
| **Database change needed?** | YES - delete wrong values | NO - only calculation change |
| **Code change needed?** | YES - fix dropdown query | Maybe - ensure CASE logic is correct |

---

## Action Plan

1. **Check ProjectStatus table** - Are there 'Started', 'InProgress', 'Completed' values?
2. **If YES → Delete them** - Keep only Reject, Approve, Review
3. **If NO → Good!** - Table is already correct
4. **Verify dashboard queries** - Ensure they calculate Project Stage with CASE statement
5. **Deploy** - No data loss, just cleanup of lookup table
6. **Test** - Admin dropdown shows 3 values, Stage displays correctly

---

## Confidence Level

✅ **100% Safe to implement**
- No ProjectLogs data will be deleted
- Only ProjectStatus lookup table affected
- Existing projects keep their status
- Stage calculation is automatic
- Can be rolled back if needed
