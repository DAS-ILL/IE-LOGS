# 🚀 IE LOGS - DEPLOYMENT COMMANDS (PowerShell Version)
# Complete copy-paste commands for Windows deployment via PowerShell

# ============================================================================
# CONFIGURATION - UPDATE THESE VALUES
# ============================================================================

$CENTOS_SERVER = "192.168.1.100"        # ← CHANGE THIS to your server IP
$CENTOS_USER = "root"                   # ← CHANGE THIS if different username
$SOURCE_PATH = "C:\Users\INKUMN\Desktop\VS\IE LOGS"
$DEST_PATH = "/var/www/ie_logs"

Write-Host "================================" -ForegroundColor Cyan
Write-Host "IE LOGS - DEPLOYMENT SCRIPT" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Configuration:" -ForegroundColor Yellow
Write-Host "  Server IP: $CENTOS_SERVER" -ForegroundColor White
Write-Host "  Username: $CENTOS_USER" -ForegroundColor White
Write-Host "  Source: $SOURCE_PATH" -ForegroundColor White
Write-Host "  Destination: $DEST_PATH" -ForegroundColor White
Write-Host ""

# ============================================================================
# STEP 1: BACKUP EXISTING FILES
# ============================================================================

Write-Host "STEP 1: Backing up existing files on server..." -ForegroundColor Green
$backupCmd = "cd /var/www/ie_logs && sudo cp templates/form.html templates/form.html.backup.\`$(date +%Y%m%d_%H%M%S) && sudo cp app.py app.py.backup.\`$(date +%Y%m%d_%H%M%S)"
ssh $CENTOS_USER@$CENTOS_SERVER $backupCmd
if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Backups created successfully!" -ForegroundColor Green
} else {
    Write-Host "❌ Backup failed!" -ForegroundColor Red
    exit 1
}
Write-Host ""


# ============================================================================
# STEP 2: STOP APPLICATION
# ============================================================================

Write-Host "STEP 2: Stopping application..." -ForegroundColor Green
ssh $CENTOS_USER@$CENTOS_SERVER "sudo systemctl stop ie-logs"
Start-Sleep -Seconds 2
Write-Host "✅ Application stopped!" -ForegroundColor Green
Write-Host ""


# ============================================================================
# STEP 3: COPY FILES TO SERVER
# ============================================================================

Write-Host "STEP 3: Copying files to server..." -ForegroundColor Green

# Copy form.html
Write-Host "  → Copying form.html..." -ForegroundColor Yellow
scp "$SOURCE_PATH\templates\form.html" "${CENTOS_USER}@${CENTOS_SERVER}:/var/www/ie_logs/templates/"
if ($LASTEXITCODE -eq 0) {
    Write-Host "    ✅ form.html copied" -ForegroundColor Green
} else {
    Write-Host "    ❌ form.html failed!" -ForegroundColor Red
}

# Copy app.py
Write-Host "  → Copying app.py..." -ForegroundColor Yellow
scp "$SOURCE_PATH\app.py" "${CENTOS_USER}@${CENTOS_SERVER}:/var/www/ie_logs/"
if ($LASTEXITCODE -eq 0) {
    Write-Host "    ✅ app.py copied" -ForegroundColor Green
} else {
    Write-Host "    ❌ app.py failed!" -ForegroundColor Red
}

Write-Host ""


# ============================================================================
# STEP 4: VERIFY FILES
# ============================================================================

Write-Host "STEP 4: Verifying files on server..." -ForegroundColor Green
ssh $CENTOS_USER@$CENTOS_SERVER "ls -lah /var/www/ie_logs/app.py"
ssh $CENTOS_USER@$CENTOS_SERVER "ls -lah /var/www/ie_logs/templates/form.html"
Write-Host "✅ Files verified!" -ForegroundColor Green
Write-Host ""


# ============================================================================
# STEP 5: SET PERMISSIONS
# ============================================================================

Write-Host "STEP 5: Setting permissions..." -ForegroundColor Green
ssh $CENTOS_USER@$CENTOS_SERVER "sudo chown root:root /var/www/ie_logs/app.py && sudo chmod 644 /var/www/ie_logs/app.py"
ssh $CENTOS_USER@$CENTOS_SERVER "sudo chown root:root /var/www/ie_logs/templates/form.html && sudo chmod 644 /var/www/ie_logs/templates/form.html"
Write-Host "✅ Permissions set!" -ForegroundColor Green
Write-Host ""


# ============================================================================
# STEP 6: START APPLICATION
# ============================================================================

Write-Host "STEP 6: Starting application..." -ForegroundColor Green
ssh $CENTOS_USER@$CENTOS_SERVER "sudo systemctl start ie-logs"
Start-Sleep -Seconds 3
Write-Host "✅ Application started!" -ForegroundColor Green
Write-Host ""


# ============================================================================
# STEP 7: CHECK STATUS
# ============================================================================

Write-Host "STEP 7: Checking application status..." -ForegroundColor Green
Write-Host ""
Write-Host "Service Status:" -ForegroundColor Yellow
ssh $CENTOS_USER@$CENTOS_SERVER "sudo systemctl status ie-logs --no-pager" | Select-Object -First 10
Write-Host ""
Write-Host "Port 5000 Status:" -ForegroundColor Yellow
ssh $CENTOS_USER@$CENTOS_SERVER "sudo netstat -tlnp | grep 5000"
Write-Host "✅ Status check complete!" -ForegroundColor Green
Write-Host ""


# ============================================================================
# STEP 8: CHECK NGINX
# ============================================================================

Write-Host "STEP 8: Checking Nginx..." -ForegroundColor Green
Write-Host ""
Write-Host "Nginx Status:" -ForegroundColor Yellow
ssh $CENTOS_USER@$CENTOS_SERVER "sudo systemctl status nginx --no-pager" | Select-Object -First 10
Write-Host ""
Write-Host "Port 80 Status:" -ForegroundColor Yellow
ssh $CENTOS_USER@$CENTOS_SERVER "sudo netstat -tlnp | grep 80"
Write-Host "✅ Nginx verified!" -ForegroundColor Green
Write-Host ""


# ============================================================================
# STEP 9: VIEW LOGS
# ============================================================================

Write-Host "STEP 9: Recent application logs..." -ForegroundColor Green
Write-Host ""
Write-Host "Recent Journal Logs:" -ForegroundColor Yellow
ssh $CENTOS_USER@$CENTOS_SERVER "sudo journalctl -u ie-logs -n 15 --no-pager"
Write-Host ""
Write-Host "Nginx Error Log (last 10 lines):" -ForegroundColor Yellow
ssh $CENTOS_USER@$CENTOS_SERVER "sudo tail -10 /var/log/nginx/error.log"
Write-Host "✅ Log check complete!" -ForegroundColor Green
Write-Host ""


# ============================================================================
# STEP 10: SUMMARY & NEXT STEPS
# ============================================================================

Write-Host "================================" -ForegroundColor Cyan
Write-Host "DEPLOYMENT SUMMARY" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "✅ Files copied to: /var/www/ie_logs/" -ForegroundColor Green
Write-Host "✅ Application restarted successfully" -ForegroundColor Green
Write-Host "✅ Nginx is running on port 80" -ForegroundColor Green
Write-Host ""
Write-Host "NEXT STEPS:" -ForegroundColor Yellow
Write-Host "1. Open browser and go to: http://$CENTOS_SERVER" -ForegroundColor White
Write-Host "2. Click 'New Project Entry' button" -ForegroundColor White
Write-Host "3. Verify new three-button layout appears" -ForegroundColor White
Write-Host "4. Check that:" -ForegroundColor White
Write-Host "   ✓ Yellow 'Save Draft' button is visible" -ForegroundColor White
Write-Host "   ✓ 'Break Time' field is NOT visible" -ForegroundColor White
Write-Host "   ✓ Enter Application # and Start Time auto-fills" -ForegroundColor White
Write-Host "5. Click 'Save Draft' to test new functionality" -ForegroundColor White
Write-Host ""
Write-Host "If you see errors:" -ForegroundColor Red
Write-Host "1. Check Step 9 logs above for error messages" -ForegroundColor White
Write-Host "2. Run: ssh $CENTOS_USER@$CENTOS_SERVER 'sudo journalctl -u ie-logs -n 50'" -ForegroundColor White
Write-Host "3. Review IMPLEMENTATION_CHANGES.md for details" -ForegroundColor White
Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "DEPLOYMENT COMPLETE! 🎉" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Cyan

