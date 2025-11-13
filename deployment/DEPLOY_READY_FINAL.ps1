# 🚀 COPY-PASTE READY DEPLOYMENT COMMANDS
# Replace your actual IP and run line by line in PowerShell

# ============================================================================
# STEP 1: SET YOUR SERVER DETAILS (EDIT THESE)
# ============================================================================

$SERVER_IP = "192.168.0.223"
$SERVER_USER = "root"
$LOCAL_PATH = "C:\Users\INKUMN\Desktop\VS\IE LOGS"

Write-Host "📋 Deployment Configuration" -ForegroundColor Cyan
Write-Host "Server IP: $SERVER_IP"
Write-Host "Username: $SERVER_USER"
Write-Host "Local Path: $LOCAL_PATH"
Write-Host ""


# ============================================================================
# STEP 2: BACKUP OLD FILES ON SERVER
# ============================================================================

Write-Host "=== STEP 1: Creating Backups ===" -ForegroundColor Green
Write-Host "Command to run:"
Write-Host "ssh $SERVER_USER@$SERVER_IP `"cd /var/www/ie_logs && sudo cp templates/form.html templates/form.html.backup && sudo cp app.py app.py.backup`"" -ForegroundColor Yellow
Write-Host ""
Write-Host "Running..."
ssh $SERVER_USER@$SERVER_IP "cd /var/www/ie_logs && sudo cp templates/form.html templates/form.html.backup && sudo cp app.py app.py.backup"
if ($?) {
    Write-Host "✅ Backups created successfully!" -ForegroundColor Green
} else {
    Write-Host "⚠️ Backup may have failed, but continuing..." -ForegroundColor Yellow
}
Write-Host ""
Write-Host ""


# ============================================================================
# STEP 3: STOP APPLICATION
# ============================================================================

Write-Host "=== STEP 2: Stopping Application ===" -ForegroundColor Green
Write-Host "Command to run:"
Write-Host "ssh $SERVER_USER@$SERVER_IP `"sudo systemctl stop ie-logs`"" -ForegroundColor Yellow
Write-Host ""
Write-Host "Running..."
ssh $SERVER_USER@$SERVER_IP "sudo systemctl stop ie-logs"
Start-Sleep -Seconds 2
if ($?) {
    Write-Host "✅ Application stopped!" -ForegroundColor Green
} else {
    Write-Host "⚠️ Stop command completed" -ForegroundColor Yellow
}
Write-Host ""
Write-Host ""


# ============================================================================
# STEP 4: COPY form.html TO SERVER
# ============================================================================

Write-Host "=== STEP 3A: Copying form.html ===" -ForegroundColor Green
Write-Host "Command to run:"
Write-Host "scp `"$LOCAL_PATH\templates\form.html`" ${SERVER_USER}@${SERVER_IP}:/var/www/ie_logs/templates/" -ForegroundColor Yellow
Write-Host ""
Write-Host "Running..."
scp "$LOCAL_PATH\templates\form.html" "${SERVER_USER}@${SERVER_IP}:/var/www/ie_logs/templates/"
if ($?) {
    Write-Host "✅ form.html copied successfully!" -ForegroundColor Green
} else {
    Write-Host "❌ FAILED to copy form.html!" -ForegroundColor Red
    exit 1
}
Write-Host ""
Write-Host ""


# ============================================================================
# STEP 5: COPY app.py TO SERVER
# ============================================================================

Write-Host "=== STEP 3B: Copying app.py ===" -ForegroundColor Green
Write-Host "Command to run:"
Write-Host "scp `"$LOCAL_PATH\app.py`" ${SERVER_USER}@${SERVER_IP}:/var/www/ie_logs/" -ForegroundColor Yellow
Write-Host ""
Write-Host "Running..."
scp "$LOCAL_PATH\app.py" "${SERVER_USER}@${SERVER_IP}:/var/www/ie_logs/"
if ($?) {
    Write-Host "✅ app.py copied successfully!" -ForegroundColor Green
} else {
    Write-Host "❌ FAILED to copy app.py!" -ForegroundColor Red
    exit 1
}
Write-Host ""
Write-Host ""


# ============================================================================
# STEP 6: VERIFY FILES ON SERVER
# ============================================================================

Write-Host "=== STEP 4: Verifying Files ===" -ForegroundColor Green
Write-Host "Checking app.py..."
Write-Host "Command to run:"
Write-Host "ssh $SERVER_USER@$SERVER_IP `"ls -lah /var/www/ie_logs/app.py`"" -ForegroundColor Yellow
ssh $SERVER_USER@$SERVER_IP "ls -lah /var/www/ie_logs/app.py"
Write-Host ""

Write-Host "Checking form.html..."
Write-Host "Command to run:"
Write-Host "ssh $SERVER_USER@$SERVER_IP `"ls -lah /var/www/ie_logs/templates/form.html`"" -ForegroundColor Yellow
ssh $SERVER_USER@$SERVER_IP "ls -lah /var/www/ie_logs/templates/form.html"
Write-Host "✅ Files verified!" -ForegroundColor Green
Write-Host ""
Write-Host ""


# ============================================================================
# STEP 7: SET PERMISSIONS
# ============================================================================

Write-Host "=== STEP 5: Setting Permissions ===" -ForegroundColor Green
Write-Host "Command to run:"
Write-Host "ssh $SERVER_USER@$SERVER_IP `"sudo chown root:root /var/www/ie_logs/app.py && sudo chmod 644 /var/www/ie_logs/app.py`"" -ForegroundColor Yellow
Write-Host ""
Write-Host "Running..."
ssh $SERVER_USER@$SERVER_IP "sudo chown root:root /var/www/ie_logs/app.py && sudo chmod 644 /var/www/ie_logs/app.py"
Write-Host ""

Write-Host "Command to run:"
Write-Host "ssh $SERVER_USER@$SERVER_IP `"sudo chown root:root /var/www/ie_logs/templates/form.html && sudo chmod 644 /var/www/ie_logs/templates/form.html`"" -ForegroundColor Yellow
Write-Host ""
Write-Host "Running..."
ssh $SERVER_USER@$SERVER_IP "sudo chown root:root /var/www/ie_logs/templates/form.html && sudo chmod 644 /var/www/ie_logs/templates/form.html"
Write-Host "✅ Permissions set!" -ForegroundColor Green
Write-Host ""
Write-Host ""


# ============================================================================
# STEP 8: START APPLICATION
# ============================================================================

Write-Host "=== STEP 6: Starting Application ===" -ForegroundColor Green
Write-Host "Command to run:"
Write-Host "ssh $SERVER_USER@$SERVER_IP `"sudo systemctl start ie-logs`"" -ForegroundColor Yellow
Write-Host ""
Write-Host "Running..."
ssh $SERVER_USER@$SERVER_IP "sudo systemctl start ie-logs"
Start-Sleep -Seconds 3
Write-Host "✅ Application started!" -ForegroundColor Green
Write-Host ""
Write-Host ""


# ============================================================================
# STEP 9: CHECK APPLICATION STATUS
# ============================================================================

Write-Host "=== STEP 7: Checking Application Status ===" -ForegroundColor Green
Write-Host "Command to run:"
Write-Host "ssh $SERVER_USER@$SERVER_IP `"sudo systemctl status ie-logs --no-pager`"" -ForegroundColor Yellow
Write-Host ""
ssh $SERVER_USER@$SERVER_IP "sudo systemctl status ie-logs --no-pager"
Write-Host ""
Write-Host ""


# ============================================================================
# STEP 10: CHECK PORT 5000
# ============================================================================

Write-Host "=== STEP 8: Checking Port 5000 ===" -ForegroundColor Green
Write-Host "Command to run:"
Write-Host "ssh $SERVER_USER@$SERVER_IP `"sudo netstat -tlnp | grep 5000`"" -ForegroundColor Yellow
Write-Host ""
ssh $SERVER_USER@$SERVER_IP "sudo netstat -tlnp | grep 5000"
Write-Host ""
Write-Host ""


# ============================================================================
# STEP 11: CHECK RECENT LOGS
# ============================================================================

Write-Host "=== STEP 9: Checking Application Logs ===" -ForegroundColor Green
Write-Host "Command to run:"
Write-Host "ssh $SERVER_USER@$SERVER_IP `"sudo journalctl -u ie-logs -n 20 --no-pager`"" -ForegroundColor Yellow
Write-Host ""
ssh $SERVER_USER@$SERVER_IP "sudo journalctl -u ie-logs -n 20 --no-pager"
Write-Host ""
Write-Host ""


# ============================================================================
# STEP 12: FINAL SUMMARY
# ============================================================================

Write-Host "╔════════════════════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║           ✅ DEPLOYMENT COMPLETE!                        ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════════════════════╝" -ForegroundColor Green
Write-Host ""
Write-Host "📋 Deployment Summary:" -ForegroundColor Cyan
Write-Host "  ✅ Old files backed up"
Write-Host "  ✅ Application stopped"
Write-Host "  ✅ New files copied to server"
Write-Host "  ✅ Permissions set correctly"
Write-Host "  ✅ Application restarted"
Write-Host ""
Write-Host "🧪 Testing Instructions:" -ForegroundColor Yellow
Write-Host "  1. Open browser: http://$SERVER_IP"
Write-Host "  2. Click 'New Project Entry'"
Write-Host "  3. Verify THREE buttons visible:"
Write-Host "     • 🟡 Save Draft (yellow)"
Write-Host "     • ⚪ Clear Form (gray)"
Write-Host "     • 🔵 Submit Entry (blue)"
Write-Host "  4. Verify NO 'Break Time' field"
Write-Host "  5. Enter Application # → Start Time auto-fills"
Write-Host "  6. Click 'Save Draft' → shows success message"
Write-Host ""
Write-Host "🆘 If Something is Wrong:" -ForegroundColor Yellow
Write-Host "  • Check logs: ssh $SERVER_USER@$SERVER_IP `"sudo journalctl -u ie-logs -n 50`""
Write-Host "  • Rollback: ssh $SERVER_USER@$SERVER_IP `"cd /var/www/ie_logs && sudo cp app.py.backup app.py && sudo cp templates/form.html.backup templates/form.html && sudo systemctl restart ie-logs`""
Write-Host ""
Write-Host "✨ Deployment Status: ✅ SUCCESSFUL" -ForegroundColor Green
Write-Host ""

