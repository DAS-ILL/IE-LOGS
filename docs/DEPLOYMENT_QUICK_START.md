# 📋 DEPLOYMENT QUICK START - Step by Step

## 🎯 What You'll Do

Copy and paste simple commands into your terminal to deploy the new form to your CentOS server.

---

## 📍 PREREQUISITES

Before starting, you need:
- [ ] Windows machine with PowerShell (or Git Bash/SSH client)
- [ ] CentOS server IP address (e.g., 192.168.1.100)
- [ ] SSH access to your server (username: root or other)
- [ ] Modified files ready to deploy (app.py and form.html)

---

## 🚀 DEPLOYMENT STEPS

### STEP 1: Open PowerShell Terminal

1. Press `Windows Key + R`
2. Type: `powershell`
3. Press Enter

PowerShell window opens.

---

### STEP 2: Navigate to Project Directory

Copy and paste this command:

```powershell
cd "C:\Users\INKUMN\Desktop\VS\IE LOGS"
```

Press Enter.

Expected output:
```
C:\Users\INKUMN\Desktop\VS\IE LOGS>
```

---

### STEP 3: EDIT THE DEPLOYMENT SCRIPT

Before running, you need to set your server details:

```powershell
notepad DEPLOYMENT_COMMANDS.ps1
```

This opens Notepad. Find these lines at the top:

```powershell
$CENTOS_SERVER = "192.168.1.100"        # ← CHANGE THIS
$CENTOS_USER = "root"                   # ← CHANGE IF NEEDED
```

**Change** `192.168.1.100` to your actual server IP.

If your username is different from "root", change that too.

Save the file (Ctrl+S) and close Notepad.

---

### STEP 4: Run the Deployment Script

Copy and paste this command:

```powershell
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope CurrentUser -Force
.\DEPLOYMENT_COMMANDS.ps1
```

Press Enter.

---

### STEP 5: Watch the Magic Happen! 🎉

The script will:

1. ✅ Backup your old files
2. ✅ Stop the application  
3. ✅ Copy new files to server
4. ✅ Verify files arrived
5. ✅ Set permissions
6. ✅ Start the application
7. ✅ Check status
8. ✅ Show you the logs

**Each step will show GREEN ✅ if successful.**

---

### STEP 6: Test in Browser

Once the script finishes, open your browser:

```
http://192.168.1.100
```

(Replace IP with your actual server IP)

Then:
1. Click "New Project Entry"
2. Look for the NEW three buttons:
   - 🟡 **Save Draft** (yellow)
   - ⚪ **Clear Form** (gray)
   - 🔵 **Submit Entry** (blue)

3. Verify "Break Time" field is GONE
4. Enter Application # and watch Start Time AUTO-FILL
5. Try clicking "Save Draft" - should show success message

---

## ✅ SUCCESS INDICATORS

You should see:
- ✅ Three buttons (yellow, gray, blue)
- ✅ No Break Time field
- ✅ Start Time auto-fills when App# entered
- ✅ Save Draft button works
- ✅ No errors in browser console (Press F12 to check)
- ✅ Dashboard shows new "In Progress" projects

---

## ❌ TROUBLESHOOTING

### Problem: PowerShell won't run script

**Solution:** Run this first:
```powershell
Set-ExecutionPolicy -ExecutionPolicy Bypass -Scope CurrentUser -Force
```

Then try again.

---

### Problem: SSH connection denied

**Solution:** Check your credentials:
1. Can you ping the server? `ping 192.168.1.100`
2. Is SSH running? Ask your server admin
3. Wrong password? Try again - you'll be prompted

---

### Problem: Files say "Permission denied"

**Solution:** The script handles this automatically, but if it fails:
```powershell
ssh root@192.168.1.100 "sudo chown root:root /var/www/ie_logs/app.py"
```

---

### Problem: Application won't start

**Solution:** Check the logs:
```powershell
ssh root@192.168.1.100 "sudo journalctl -u ie-logs -n 50"
```

Look for red error messages.

---

### Problem: Still getting errors?

**Solution:** Run manual verification:
```powershell
# Check if files are there
ssh root@192.168.1.100 "ls -la /var/www/ie_logs/app.py"

# Check if service is running
ssh root@192.168.1.100 "sudo systemctl status ie-logs"

# Check the logs
ssh root@192.168.1.100 "sudo journalctl -u ie-logs -n 20"
```

---

## 📝 ALTERNATIVE: Manual Steps (If Script Doesn't Work)

If the PowerShell script has issues, copy these commands one at a time:

### Backup Files
```powershell
ssh root@192.168.1.100 "cd /var/www/ie_logs && sudo cp templates/form.html templates/form.html.backup && sudo cp app.py app.py.backup"
```

### Stop Application
```powershell
ssh root@192.168.1.100 "sudo systemctl stop ie-logs"
```

### Copy Files
```powershell
scp "C:\Users\INKUMN\Desktop\VS\IE LOGS\templates\form.html" root@192.168.1.100:/var/www/ie_logs/templates/
scp "C:\Users\INKUMN\Desktop\VS\IE LOGS\app.py" root@192.168.1.100:/var/www/ie_logs/
```

### Set Permissions
```powershell
ssh root@192.168.1.100 "sudo chown root:root /var/www/ie_logs/app.py && sudo chmod 644 /var/www/ie_logs/app.py"
ssh root@192.168.1.100 "sudo chown root:root /var/www/ie_logs/templates/form.html && sudo chmod 644 /var/www/ie_logs/templates/form.html"
```

### Start Application
```powershell
ssh root@192.168.1.100 "sudo systemctl start ie-logs"
```

### Check Status
```powershell
ssh root@192.168.1.100 "sudo systemctl status ie-logs"
```

---

## 🎯 QUICK COMMAND CHEAT SHEET

Keep these handy for future reference:

```powershell
# Navigate to project folder
cd "C:\Users\INKUMN\Desktop\VS\IE LOGS"

# Edit deployment script (set your IP first!)
notepad DEPLOYMENT_COMMANDS.ps1

# Run deployment
.\DEPLOYMENT_COMMANDS.ps1

# SSH into server
ssh root@192.168.1.100

# Check application status
ssh root@192.168.1.100 "sudo systemctl status ie-logs"

# View application logs
ssh root@192.168.1.100 "sudo journalctl -u ie-logs -n 50"

# Restart application (if needed)
ssh root@192.168.1.100 "sudo systemctl restart ie-logs"

# Rollback to backup (if needed)
ssh root@192.168.1.100 "cd /var/www/ie_logs && sudo cp app.py.backup app.py && sudo cp templates/form.html.backup templates/form.html && sudo systemctl restart ie-logs"
```

---

## ✨ DEPLOYMENT COMPLETE CHECKLIST

- [ ] PowerShell script edited with correct IP
- [ ] Deployment script executed successfully
- [ ] All steps showed GREEN ✅
- [ ] Browser shows new three buttons
- [ ] Break Time field is gone
- [ ] Start Time auto-fills
- [ ] Save Draft button works
- [ ] No browser console errors
- [ ] Can see new projects in dashboard

---

## 🎉 SUCCESS!

If you checked all boxes above, your deployment is complete!

Users can now:
- ✅ Save projects as drafts
- ✅ Edit drafts later
- ✅ Enjoy simpler form without Break Time
- ✅ Benefit from auto-start time

---

## 📞 SUPPORT

If you get stuck:
1. Check the TROUBLESHOOTING section above
2. Review IMPLEMENTATION_CHANGES.md for technical details
3. Check server logs: `sudo journalctl -u ie-logs -n 50`
4. Contact your IT administrator

---

**Good luck with your deployment! 🚀**

*Last Updated: November 2025*

