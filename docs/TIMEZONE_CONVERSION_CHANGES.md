# Timezone Conversion Changes - MST (Phoenix, Arizona)

## Overview
Successfully converted the application from PST to **MST (Mountain Standard Time)** for Phoenix, Arizona, USA.

**Timezone Details:**
- **MST (Phoenix)**: UTC-7 (no DST in Arizona)
- **IST (India)**: UTC+5:30
- **Difference**: IST is 12 hours 30 minutes ahead of MST

## Changes Made

### 1. **Timezone Configuration (Lines 33-42)**
- ✅ Changed `PST = pytz.timezone('America/Los_Angeles')` to `MST = pytz.timezone('America/Phoenix')`
- ✅ Added comment: `# Phoenix, Arizona uses MST (Mountain Standard Time) - UTC-7`
- ✅ Renamed `convert_to_pst()` to `convert_to_mst()`
- ✅ Updated `get_pst_now()` to `get_mst_now()`

### 2. **Date Conversion Functions (Lines 59-91)**
- ✅ Renamed `convert_ist_date_to_pst_string()` → `convert_ist_date_to_mst_string()`
- ✅ Updated to convert dates from IST to MST format
- ✅ All logging messages now reference MST instead of PST

### 3. **Time Conversion Function (Lines 93-130)**
- ✅ Renamed `convert_ist_to_pst()` → `convert_ist_to_mst()`
- ✅ Updated logic: **IST time - 12:30 hours = MST time**
- ✅ Added example: "IST 18:30 - 12:30 = MST 06:00"
- ✅ Proper documentation in function docstring

## Conversion Logic

### Display (IST → MST): SUBTRACT 12.5 hours
```python
Database stores: IST (e.g., 2024-11-12 18:30:00 IST)
User sees: MST (e.g., 2024-11-12 06:00:00 MST)
Conversion: IST - 12:30 = MST
```

### Storage (MST → IST): ADD 12.5 hours
```python
User enters: MST (e.g., 2024-11-12 06:00:00 MST)
Database stores: IST (e.g., 2024-11-12 18:30:00 IST)
Conversion: MST + 12:30 = IST
```

## Updated Functions Throughout Application

### Dashboard Display (Line 345-355)
- ✅ Uses `convert_ist_to_mst()` for StartTime, EndTime, CreatedDate
- ✅ All times displayed in user's local MST timezone

### API Endpoints Updated
1. **`/api/get-logs` (Lines 927-933)**
   - Uses `convert_ist_date_to_mst_string()` for dates
   
2. **`/api/get-log/<log_id>` (Lines 1038-1054)**
   - Uses `convert_ist_to_mst()` for all time fields
   - Start time, End time, Created date all converted to MST

3. **`/api/get-team-projects` (Lines 1104-1121)**
   - Uses `convert_ist_date_to_mst_string()` for dates
   - Uses `convert_ist_to_mst()` for times

4. **`/api/export-data` (Lines 1625-1635)**
   - Converts all datetime fields to MST before export
   - Handles multiple column name variations

### Form Submission Functions Updated

#### `save_log` Endpoint (Lines 591-608)
When user saves a draft:
```
✅ Logging: "DRAFT START TIME: User entered '{start_time_str}' (MST) -> Stored as '{start_time}' (IST) [+12.5hrs]"
✅ Logging: "DRAFT END TIME: User entered '{end_time_str}' (MST) -> Stored as '{end_time}' (IST) [+12.5hrs]"
```
- MST input from user form → Add 12.5 hours → Store as IST in database

#### `submit_log` Endpoint - Update Case (Lines 477-507)
When user submits an existing draft:
```
✅ Logging: "START TIME CONVERSION: User entered '{start_time_str}' (MST) -> Stored as '{start_time}' (IST) [+12.5hrs]"
✅ Logging: "END TIME CONVERSION: User entered '{end_time_str}' (MST) -> Stored as '{end_time}' (IST) [+12.5hrs]"
```
- MST input from user → Add 12.5 hours → Store as IST

#### `submit_log` Endpoint - New Case (Lines 571-585)
When user submits a new log:
```
✅ Logging: "START TIME: User entered '{start_time_str}' (MST) -> Stored as '{start_time}' (IST) [+12.5hrs]"
✅ Logging: "END TIME: User entered '{end_time_str}' (MST) -> Stored as '{end_time}' (IST) [+12.5hrs]"
```
- Same MST → IST conversion applied

#### `update_log` Endpoint (Lines 1479-1525)
Admin users can update times:
```
✅ Logging: "StartTime parsed: MST {start_time_str} → IST {start_time}"
✅ Logging: "EndTime parsed: MST {end_time_str} → IST {end_time}"
```
- Admin enters MST times → Add 12.5 hours → Store as IST

## Key Points for Users

### When Entering an Application Number:
1. ✅ The **START TIME is automatically captured** in the user's **local MST timezone**
2. ✅ User will **NOT be confused** - they see their local time on the form
3. ✅ Behind the scenes, we add 12.5 hours and store in IST database format
4. ✅ When viewing the log, we subtract 12.5 hours and show MST time

### Example Workflow:
```
User in Phoenix, Arizona enters application number at 6:00 AM (MST)
  ↓
Form captures: 2024-11-12 06:00:00 (MST - user sees this)
  ↓
System adds 12.5 hours for storage
  ↓
Database stores: 2024-11-12 18:30:00 (IST)
  ↓
When viewing log, system subtracts 12.5 hours
  ↓
User sees: 2024-11-12 06:00:00 (MST) - No confusion! ✓
```

## Logging Output Examples

### Draft Save
```
⏰ DRAFT START TIME: User entered '2024-11-12 06:00:00' (MST) -> Stored as '2024-11-12 18:30:00' (IST) [+12.5hrs]
⏰ DRAFT END TIME: User entered '2024-11-12 07:30:00' (MST) -> Stored as '2024-11-12 20:00:00' (IST) [+12.5hrs]
```

### Log Display (Dashboard)
```
🔄 DISPLAY CONVERSION: IST '2024-11-12 18:30:00' -> MST '2024-11-12 06:00:00' [-12.5hrs]
```

## Summary of Changes

| Item | Before | After | Status |
|------|--------|-------|--------|
| Timezone | PST (UTC-8/7) | MST (UTC-7) | ✅ |
| Function Names | convert_ist_to_pst | convert_ist_to_mst | ✅ |
| Function Names | convert_ist_date_to_pst_string | convert_ist_date_to_mst_string | ✅ |
| Display Conversion | All endpoints | All endpoints using convert_ist_to_mst | ✅ |
| Storage Conversion | All form submissions | All form submissions using +12.5hrs | ✅ |
| User Confusion | Possible with PST | Eliminated with MST | ✅ |

## Testing Recommendations

1. **Test Draft Save**: Enter time at 6:00 AM MST, verify database stores 18:30 IST
2. **Test Dashboard View**: Verify times display in MST (6:00 AM) not IST (18:30)
3. **Test Export**: Verify exported Excel/CSV shows MST times
4. **Test Admin Update**: Admin updates time to 7:00 AM MST, verify stored as 19:30 IST
5. **Test Date Conversion**: Verify date conversions work correctly across midnight boundary

## No Changes To:
- ✅ Database table structures
- ✅ Field names in database
- ✅ API response structures
- ✅ User authentication logic
- ✅ Any other business logic
- ✅ Total time calculations (time difference remains the same)

---

**All timezone conversions are now properly configured for Phoenix, Arizona (MST) format.**
**User will not experience confusion as times are displayed in their local timezone.**
