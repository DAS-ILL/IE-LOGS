# QUICK DEPLOYMENT REFERENCE
# IE LOGS - Production Deployment
# Target: 192.168.0.223 (root user)

---

## OPTION 1: Use Full Automated PowerShell Script (RECOMMENDED)

```powershell
# Run this in PowerShell (as Administrator recommended)
& "c:\Users\INKUMN\Desktop\VS\IE LOGS\deploy.ps1"
```

**What it does:**
- ✓ Backs up all existing files
- ✓ Deploys app.py and all templates
- ✓ Installs Python dependencies
- ✓ Restarts ie-logs service
- ✓ Verifies deployment
- ✓ Tests application

**Advantage:** One command does everything, with error handling and verification

---

## OPTION 2: Use Bash Script (If on Linux/WSL)

```bash
chmod +x /c/Users/INKUMN/Desktop/VS/IE\ LOGS/deploy.sh
/c/Users/INKUMN/Desktop/VS/IE\ LOGS/deploy.sh
```

---

## OPTION 3: Manual Commands (Step-by-Step)

### Step 1: Backup Existing Files
```powershell
ssh root@192.168.0.223 "mkdir -p /var/www/ie_logs/backups/backup_$(date +%Y%m%d_%H%M%S) && cp /var/www/ie_logs/app.py /var/www/ie_logs/backups/backup_$(date +%Y%m%d_%H%M%S)/ && cp -r /var/www/ie_logs/templates /var/www/ie_logs/backups/backup_$(date +%Y%m%d_%H%M%S)/ && cp /var/www/ie_logs/requirements.txt /var/www/ie_logs/backups/backup_$(date +%Y%m%d_%H%M%S)/"
```

### Step 2: Deploy Application Code
```powershell
scp "c:\Users\INKUMN\Desktop\VS\IE LOGS\app.py" root@192.168.0.223:/var/www/ie_logs/
```

### Step 3: Deploy Requirements
```powershell
scp "c:\Users\INKUMN\Desktop\VS\IE LOGS\requirements.txt" root@192.168.0.223:/var/www/ie_logs/
```

### Step 4: Deploy Templates
```powershell
scp "c:\Users\INKUMN\Desktop\VS\IE LOGS\templates\form.html" root@192.168.0.223:/var/www/ie_logs/templates/
scp "c:\Users\INKUMN\Desktop\VS\IE LOGS\templates\dashboard.html" root@192.168.0.223:/var/www/ie_logs/templates/
scp "c:\Users\INKUMN\Desktop\VS\IE LOGS\templates\login.html" root@192.168.0.223:/var/www/ie_logs/templates/
scp "c:\Users\INKUMN\Desktop\VS\IE LOGS\templates\error.html" root@192.168.0.223:/var/www/ie_logs/templates/
```

### Step 5: Install Dependencies
```powershell
ssh root@192.168.0.223 "cd /var/www/ie_logs && python3 -m pip install --upgrade pip && python3 -m pip install -r requirements.txt"
```

### Step 6: Restart Service (SystemD - CentOS/Ubuntu 16+)
```powershell
ssh root@192.168.0.223 "systemctl stop ie-logs && sleep 2 && systemctl start ie-logs && sleep 3 && systemctl status ie-logs"
```

### Step 7: Verify Service
```powershell
ssh root@192.168.0.223 "systemctl status ie-logs --no-pager && journalctl -u ie-logs -n 20 --no-pager"
```

### Step 8: Test Application
```powershell
curl http://192.168.0.223:5000/login
```

---

## OPTION 4: One-Liner Command (For Copy-Paste)

Run this entire command at once:

```powershell
ssh root@192.168.0.223 "mkdir -p /var/www/ie_logs/backups/backup_$(date +%Y%m%d_%H%M%S) && cp /var/www/ie_logs/app.py /var/www/ie_logs/backups/backup_$(date +%Y%m%d_%H%M%S)/ && cp -r /var/www/ie_logs/templates /var/www/ie_logs/backups/backup_$(date +%Y%m%d_%H%M%S)/ && cp /var/www/ie_logs/requirements.txt /var/www/ie_logs/backups/backup_$(date +%Y%m%d_%H%M%S)/"; scp "c:\Users\INKUMN\Desktop\VS\IE LOGS\app.py" root@192.168.0.223:/var/www/ie_logs/ ; scp "c:\Users\INKUMN\Desktop\VS\IE LOGS\requirements.txt" root@192.168.0.223:/var/www/ie_logs/ ; scp "c:\Users\INKUMN\Desktop\VS\IE LOGS\templates\form.html" root@192.168.0.223:/var/www/ie_logs/templates/ ; scp "c:\Users\INKUMN\Desktop\VS\IE LOGS\templates\dashboard.html" root@192.168.0.223:/var/www/ie_logs/templates/ ; scp "c:\Users\INKUMN\Desktop\VS\IE LOGS\templates\login.html" root@192.168.0.223:/var/www/ie_logs/templates/ ; scp "c:\Users\INKUMN\Desktop\VS\IE LOGS\templates\error.html" root@192.168.0.223:/var/www/ie_logs/templates/ ; ssh root@192.168.0.223 "cd /var/www/ie_logs && python3 -m pip install --upgrade pip && python3 -m pip install -r requirements.txt && systemctl stop ie-logs && sleep 2 && systemctl start ie-logs && sleep 3 && systemctl status ie-logs"
```

---

## DEPLOYMENT VERIFICATION

### After deployment runs, verify with these commands:

```powershell
# Check service status
ssh root@192.168.0.223 "systemctl status ie-logs"

# View logs
ssh root@192.168.0.223 "journalctl -u ie-logs -n 50"

# Check if listening on port 5000
ssh root@192.168.0.223 "netstat -tlnp | grep 5000"

# Test application
curl http://192.168.0.223:5000/login

# Watch logs in real-time (Ctrl+C to stop)
ssh root@192.168.0.223 "journalctl -u ie-logs -f"
```

---

## TROUBLESHOOTING

### Service won't start?
```powershell
# Check logs for errors
ssh root@192.168.0.223 "journalctl -u ie-logs -n 100 --no-pager"

# Try manual start with output
ssh root@192.168.0.223 "cd /var/www/ie_logs && python3 app.py"
```

### File not deployed?
```powershell
# List deployed files
ssh root@192.168.0.223 "ls -lh /var/www/ie_logs/"
ssh root@192.168.0.223 "ls -lh /var/www/ie_logs/templates/"
```

### Python dependency errors?
```powershell
# Reinstall dependencies
ssh root@192.168.0.223 "cd /var/www/ie_logs && python3 -m pip install --force-reinstall -r requirements.txt"
```

---

## ROLLBACK (Undo Recent Deployment)

If something goes wrong and you need to restore the previous version:

```powershell
# Restore from most recent backup
ssh root@192.168.0.223 "BACKUP_DIR=\$(ls -td /var/www/ie_logs/backups/*/ | head -1) && cp \$BACKUP_DIR/* /var/www/ie_logs/ -r && systemctl restart ie-logs"

# Verify rollback
ssh root@192.168.0.223 "systemctl status ie-logs"
```

---

## FILES BEING DEPLOYED

| File | Source | Destination | Purpose |
|------|--------|-------------|---------|
| app.py | c:\Users\INKUMN\Desktop\VS\IE LOGS\app.py | /var/www/ie_logs/ | Main application (CRITICAL FIX) |
| requirements.txt | c:\Users\INKUMN\Desktop\VS\IE LOGS\requirements.txt | /var/www/ie_logs/ | Python dependencies |
| form.html | c:\Users\INKUMN\Desktop\VS\IE LOGS\templates\form.html | /var/www/ie_logs/templates/ | Project entry form |
| dashboard.html | c:\Users\INKUMN\Desktop\VS\IE LOGS\templates\dashboard.html | /var/www/ie_logs/templates/ | Dashboard (ADMIN FEATURES) |
| login.html | c:\Users\INKUMN\Desktop\VS\IE LOGS\templates\login.html | /var/www/ie_logs/templates/ | Login page |
| error.html | c:\Users\INKUMN\Desktop\VS\IE LOGS\templates\error.html | /var/www/ie_logs/templates/ | Error page |

---

## WHAT GETS FIXED

✓ **Timezone Issue** - Times now store in IST, display in PST
✓ **Admin Buttons** - Export and Delete buttons now visible
✓ **My Projects** - Regular users see their projects in dashboard
✓ **End Time** - Working correctly (maintained)
✓ **Project Status** - Display correct (maintained)

---

## NEXT STEPS AFTER DEPLOYMENT

1. **Test Admin Access**: Log in as admin user
   - Check if Export button is visible
   - Check if Delete Selected button is visible
   - Try exporting a project

2. **Test User Access**: Log in as regular user
   - Check if "My Projects" tab shows
   - Check if projects display correctly
   - Verify times show in PST

3. **Test Timezone**: Create new project entry
   - Note the PST time entered
   - Check database to see IST storage
   - Verify display shows original PST time

4. **Monitor Logs**: Watch for errors
   ```powershell
   ssh root@192.168.0.223 "journalctl -u ie-logs -f"
   ```

5. **Monitor for 24 hours**: Ensure stability

---

## KEY INFORMATION

- **Server**: 192.168.0.223
- **User**: root
- **Service**: ie-logs
- **Path**: /var/www/ie_logs
- **Port**: 5000
- **Application**: Python Flask

---

## QUESTIONS?

Refer to:
- `DEPLOYMENT_CHECKLIST_FINAL.md` - Detailed verification steps
- `FIXES_APPLIED_FINAL.md` - Technical details of fixes
- `CHANGES_SUMMARY.md` - Code changes made
- `TIMEZONE_FLOW_DIAGRAM.md` - Timezone flow explanation
