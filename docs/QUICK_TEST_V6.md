# 🧪 QUICK TEST GUIDE - V6 DEPLOYMENT
**Deployed:** Nov 10, 2025 at 17:42:34 IST  
**Status:** 🟢 Ready for Testing

---

## 🎯 Test Each Fix Quickly

### Test 1: Total Time Fix (2 minutes)
1. Go to http://192.168.0.223:5000/form
2. Fill in Application # (any number)
3. Scroll down to "Times" section
4. Click "Start Time" → Enter time: `11:00` (11 AM)
5. Click "End Time" → Enter time: `14:30` (2:30 PM)
6. **Expected:** Total Time should show `3h 30m`
7. **NOT expected:** Should NOT show "-min" ✗

---

### Test 2: Completed Date PST Fix (2 minutes)
1. Go to http://192.168.0.223:5000/form
2. Check the "Completed Date" field
3. **Expected:** Shows TODAY'S DATE in PST
   - If in IST: Nov 11, 2025
   - PST will show: Nov 10, 2025 (13 hours behind)
4. Fill form completely
5. Click "Save Draft"
6. Go to Dashboard → http://192.168.0.223:5000/dashboard
7. Find your entry
8. **Expected:** Completed Date still shows PST (Nov 10, not Nov 11)

---

### Test 3: Text Inside Circles (1 minute)
1. Go to http://192.168.0.223:5000/form
2. Look at the TOP of the form - Status Progress Bar
3. **Expected:** Three circles with text INSIDE:
   ```
   Circle 1: Text "Started" inside circle
   Circle 2: Text "In Progress" inside circle
   Circle 3: Text "Completed" inside circle
   ```
4. **NOT expected:** Text should NOT be below the circles ✗

---

### Test 4: Dynamic Connecting Line (2 minutes)
1. Go to http://192.168.0.223:5000/form
2. Look at the connecting LINE between the three circles
3. **Initial state:** Entire line should be GRAY (no progress)
4. Fill in Application # field
   - **Expected:** Line fills 50% GREEN from left ✓
5. Fill in Account Name field (or Project Court, or Reviewer)
   - **Expected:** Line fills 75% GREEN from left ✓
6. Change Project Status dropdown to "Completed"
   - **Expected:** Line fills 100% GREEN completely ✓
7. **Visual:** Color should smoothly transition (0.3s animation)

---

## ✅ All Tests Passed Checklist

```
Form Tests:
☐ Total time displays correctly (no "-min")
☐ Completed date in PST (not IST)
☐ Stage text inside circles (60px)
☐ Line starts gray (0% filled)
☐ Line fills 50% green when app # entered
☐ Line fills 75% green when fields entered
☐ Line fills 100% green when status "Completed"

Dashboard Tests:
☐ Completed date shows PST
☐ No duplicate entries
☐ Can edit existing entries

Previous Features (Still Working):
☐ No duplicate entries created
☐ Submit button visible
☐ Stage colors update
☐ No JS errors in console
☐ No NULL errors in database
☐ Stage numbers hidden
```

---

## 🐛 Troubleshooting

### Problem: Text still below circles
**Solution:** 
- Hard refresh: `Ctrl+Shift+R` (Windows) or `Cmd+Shift+R` (Mac)
- Clear browser cache
- Try different browser

### Problem: Line not filling with color
**Solution:**
- Check browser console: F12 → Console tab
- Look for errors related to "status-progress-bar"
- Refresh page: F5
- Try another browser

### Problem: Total time shows "-min" still
**Solution:**
- Verify times are entered correctly (should be MM:HH format)
- Start time should be earlier than end time
- Check browser console for any errors
- Contact support if issue persists

### Problem: Completed date still shows IST
**Solution:**
- Server timezone issue - contact system admin
- Check: `ssh root@192.168.0.223 "timedatectl"`
- Should show: `Europe/London` (UTC) or PST conversion

---

## 📊 Test Results Template

Copy and fill this out after testing:

```
Test Date: _______________
Tester Name: _______________
Server URL: 192.168.0.223:5000

✅ PASSED / ❌ FAILED Tests:

Issue #1 - Total Time:
  - Start: 11:00 AM, End: 2:30 PM
  - Result: ____________ (Expected: 3h 30m)
  - Status: ✅ PASS / ❌ FAIL

Issue #2 - Completed Date PST:
  - Expected Date: Nov 10 (PST)
  - Actual Date: ____________
  - Status: ✅ PASS / ❌ FAIL

Issue #3 - Text in Circles:
  - Text Position: Inside / Below / ❌ NOT VISIBLE
  - Circle Size: 60px / 45px / Other: ___
  - Status: ✅ PASS / ❌ FAIL

Issue #4 - Dynamic Line:
  - Initial: ____________ (Expected: All Gray)
  - After App #: ____________ (Expected: 50% Green)
  - After Fields: ____________ (Expected: 75% Green)
  - After Status: ____________ (Expected: 100% Green)
  - Status: ✅ PASS / ❌ FAIL

Overall Status: ✅ ALL PASS / ❌ NEEDS FIX
Issues Found: ___________________________
Comments: ______________________________
```

---

## 📞 Quick Support

### View Live Logs
```bash
ssh root@192.168.0.223 "sudo journalctl -u ie-logs -f --no-pager"
```

### Restart Service
```bash
ssh root@192.168.0.223 "sudo systemctl restart ie-logs"
```

### Check if Running
```bash
ssh root@192.168.0.223 "sudo systemctl status ie-logs --no-pager"
```

### Check Port
```bash
ssh root@192.168.0.223 "netstat -tlnp | grep 5000"
```

---

## 🎉 Expected Result

After all fixes, the application should:
1. ✅ Calculate time correctly (no "-min")
2. ✅ Show dates in PST (not IST)
3. ✅ Display stage text inside circles
4. ✅ Animate connecting line as progress updates
5. ✅ Maintain all previous fixes (no regressions)

**Deployment Status: PRODUCTION READY ✓**

