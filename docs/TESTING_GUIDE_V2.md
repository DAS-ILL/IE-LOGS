# TESTING GUIDE - 7 Issues Ready for Verification

**Application**: http://192.168.0.223:5000  
**Status**: ✅ Live and Running  
**Last Deployment**: November 10, 2025 - 15:53 IST  

---

## Quick Start

1. **Login** to application
2. **Go to New Project Entry** form
3. **Follow test steps** below

---

## Issue Tests

### ✅ TEST #1: Save Draft - No Auto-Redirect
**Steps**:
1. Fill form: Application Number (required), any status
2. Click **"Save Draft"** button
3. **Expected**: ✅ Page stays on form
4. **Check**: Success message appears at top
5. **Check**: Can edit and save again

**Pass/Fail**: ___________

---

### ✅ TEST #2: Submit Entry from Dashboard
**Steps**:
1. Go to **Dashboard**
2. Find a **draft project** (should be recent)
3. Click project to open modal
4. **Look for**: Green "Submit Entry" button
5. Click **Submit Entry**
6. **Check**: Confirmation dialog appears
7. Click **OK**
8. **Expected**: Modal closes, dashboard refreshes, project marked complete

**Pass/Fail**: ___________

---

### ✅ TEST #3: Project Status Visible
**Steps**:
1. Go to **New Project Entry** form
2. **Look for**: Status progress bar at TOP
3. **Check**: Shows 3 stages: Started | In Progress | Completed
4. **Check**: Status dropdown field visible
5. **Check**: Can select different statuses

**Pass/Fail**: ___________

---

### ✅ TEST #4: Visual Progress Bar
**Steps**:
1. Form loads
2. **Look for**: Progress bar with 3 circles/boxes
3. **Check**: Numbers 1, 2, 3 visible
4. **Check**: Labels: "Started", "In Progress", "Completed"
5. **Check**: Connecting line between stages
6. **Visual Quality**: Professional looking, not broken

**Pass/Fail**: ___________

---

### ✅ TEST #5: Color Highlighting - Status Updates
**Steps**:
1. Progress bar visible on form
2. **Current state**: Started should be YELLOW (active)
3. Change **Status dropdown** to "In Progress"
4. **Check**: Middle stage (2) becomes YELLOW
5. Change **Status dropdown** to "Completed"
6. **Check**: All stages turn GREEN, with checkmark on #3
7. **Check**: Visual effects smooth (glow/shadow effects)

**Colors Expected**:
- Gray/Blue = Not started (pending)
- Yellow = Current stage (active)
- Green = Completed stage

**Pass/Fail**: ___________

---

### ✅ TEST #6: Total Time Calculation - Debug Check
**Steps**:
1. Open form
2. **Open DevTools**: Press **F12** key
3. Go to **Console** tab
4. Set **Start Time**: 2:00 PM
5. Set **End Time**: 5:30 PM
6. **Watch console**: Should see debug output
7. **Check Total Time field**: Should show "3h 30m"
8. **Check console output**: Should show:
   - Input values
   - Parsed dates
   - Calculated minutes (should be 210)
9. Try **different times** to verify calculation

**Example Console Output**:
```
DEBUG calculateTotalTime: startTime= 2025-11-10T14:30 endTime= 2025-11-10T17:00
DEBUG: Calculated minutes: 150
DEBUG: Set total time to: 2h 30m
```

**Pass/Fail**: ___________

---

### ✅ TEST #7: Completed Date Shows PST (Not IST)
**Steps**:
1. Form loads
2. **Check**: "Completed Date" field has today's date
3. **Important**: Date should be **PST**, not IST
4. **Example**:
   - If IST today is Nov 10
   - PST should show Nov 9 (12 hours behind)
5. To verify: Open browser console and run:
   ```javascript
   new Date().toLocaleString('en-US', { timeZone: 'America/Los_Angeles' })
   ```
6. Compare dates - should be 12-13 hours behind IST

**Pass/Fail**: ___________

---

## Summary Checklist

| Issue | Test | Result | Notes |
|-------|------|--------|-------|
| #1 | Save Draft No Redirect | ✅/❌ | |
| #2 | Submit from Dashboard | ✅/❌ | |
| #3 | Status Visible | ✅/❌ | |
| #4 | Progress Bar Shows | ✅/❌ | |
| #5 | Color Highlighting | ✅/❌ | |
| #6 | Total Time Calculates | ✅/❌ | |
| #7 | Date Shows PST | ✅/❌ | |

---

## Troubleshooting

### If Total Time Shows Error in Test #6
1. Open DevTools Console (F12)
2. Look for red error messages
3. Check if times are properly formatted
4. Note exact error message for debugging

### If Progress Bar Not Visible in Test #4
1. Refresh page (Ctrl+F5 - hard refresh)
2. Check browser console for JavaScript errors (F12)
3. Try different browser if available
4. Check if CSS/styling loaded (Inspect element)

### If Submit Button Missing in Test #2
1. Make sure project is a **draft** (no end time)
2. Open browser console to check for errors
3. Try refreshing dashboard
4. Check if modal footer has buttons (inspect element)

### If Date Wrong in Test #7
1. Note current IST and PST times
2. Check browser's timezone setting
3. Verify system date on server vs local
4. Compare with online PST time

---

## Contact for Issues

If any test **fails**:
1. **Screenshot** the error/issue
2. **Copy console errors** (if any)
3. **Note the issue #** that failed
4. **Describe** what happened vs expected
5. Report for debugging and fix

---

## Success Criteria

✅ **All 7 tests pass** = System ready for production  
⚠️ **1-2 tests fail** = Minor fixes needed  
❌ **3+ tests fail** = Requires investigation  

---

**Testing Version**: 2.0  
**Last Updated**: November 10, 2025  
**Application Version**: 1.2.0  

