# 🧪 QUICK TESTING GUIDE - Verify All 4 Fixes

**Start Time**: [Your test time]  
**Tester**: [Your name/role]  
**Status**: Testing in progress...

---

## ✅ Test Checklist

### Test 1: Team Projects Tab Loads Data
**Step 1**: Open dashboard  
**Step 2**: Click on **"Team Projects"** tab  
**Expected**: Team projects list appears with data  
**Actual**: _______________________________________________  
**Result**: ☐ PASS  ☐ FAIL

**If FAIL**, note errors in console (F12 → Console):  
Error message: _______________________________________________

---

### Test 2: Project Rows Are Clickable
**Step 1**: In Team Projects tab, click on ANY project row  
**Expected**: Details modal opens showing project information  
**Actual**: _______________________________________________  
**Result**: ☐ PASS  ☐ FAIL

**If FAIL**, check:  
- Is row highlighting on hover? ___  
- Does cursor change to pointer? ___  
- Any errors in console (F12)? ___

---

### Test 3: Filter Options Same for All Users
**Step 1**: Open Advanced Filters button  
**Step 2**: Click on "Application #" dropdown  
**Step 3**: Note how many options appear  
**Step 4**: Log out, log in as DIFFERENT USER (admin or user)  
**Step 5**: Open Advanced Filters, check "Application #" again  
**Expected**: Same number of options visible  
**Actual**: 
- Your account: _______ options
- Other account: _______ options  
**Result**: ☐ PASS  ☐ FAIL

---

### Test 4: Search Works in Filters (NEW!)
**Step 1**: Click Advanced Filters button  
**Step 2**: Look for search box under filter categories  
**Step 3**: Click on "Application #" section  
**Expected**: See a search input box  
**Actual**: _______________________________________________  
**Result**: ☐ FOUND  ☐ NOT FOUND

**If FOUND**, test search:

**Sub-Test 4a**: Type to Search
- **Step 1**: In Application # search box, type: `APP`
- **Step 2**: Watch the checkboxes below
- **Expected**: Only items containing "APP" shown (rest hidden)
- **Actual**: _______________________________________________
- **Result**: ☐ PASS  ☐ FAIL

**Sub-Test 4b**: Search is Real-time
- **Step 1**: Clear the search box
- **Step 2**: Type: `2025`
- **Expected**: Checkboxes filter instantly as you type
- **Actual**: _______________________________________________
- **Result**: ☐ PASS  ☐ FAIL

**Sub-Test 4c**: Search in Other Filters
- **Step 1**: Try search in other categories:
  - Court: ☐ WORKS  ☐ MISSING
  - Account: ☐ WORKS  ☐ MISSING
  - Reviewer: ☐ WORKS  ☐ MISSING
  - Stage: ☐ WORKS  ☐ MISSING
  - Created By: ☐ WORKS  ☐ MISSING

---

## Overall Status

| Issue | Status | Notes |
|-------|--------|-------|
| Team Projects visible | ☐ PASS ☐ FAIL | |
| Rows clickable | ☐ PASS ☐ FAIL | |
| Filters unified | ☐ PASS ☐ FAIL | |
| Search works | ☐ PASS ☐ FAIL | |

### Final Result
- **All 4 Tests PASS**: ✅ ALL FIXES WORKING
- **Some Tests FAIL**: 🔴 See notes above, report to admin

---

## Troubleshooting

### If Team Projects tab is empty:
1. Open browser console (F12)
2. Look for errors in Console tab
3. Take screenshot of error
4. Report: Error message + what you were doing

### If rows don't click:
1. Right-click on row → Inspect
2. Check if `onclick` attribute exists
3. Check browser console for JavaScript errors
4. Test in different browser

### If search box not visible:
1. Scroll down in filter modal
2. Check browser zoom (should be 100%)
3. Open console (F12) to check for errors
4. Try refreshing page

### If search doesn't filter:
1. Type slowly and watch what happens
2. Check that you're typing in the SEARCH INPUT, not the checkboxes
3. Clear search box and try again
4. Check console for errors

---

## Testing Environment

**Browser**: _______________________  
**Device**: _______________________  
**User Role**: ☐ Admin  ☐ Regular User  
**Time of Test**: _______________________  

---

## Additional Notes

Any other observations or issues found:

_________________________________________________________________

_________________________________________________________________

_________________________________________________________________

---

## Sign-off

**Tester Name**: _______________________  
**Date**: _______________________  
**Time**: _______________________  
**Overall Status**: ☐ ALL WORKING  ☐ ISSUES FOUND  

**Recommendation**: ☐ READY FOR USE  ☐ NEEDS MORE FIXES
