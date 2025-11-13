# 🎯 COPY-PASTE COMMANDS - RUN THESE IN POWERSHELL

## BEFORE YOU START
Edit this line with YOUR server IP:
$CENTOS_SERVER = "YOUR_SERVER_IP_HERE"    # Example: "192.168.1.100"

# ============================================================================
# 1. COPY THIS ENTIRE BLOCK AND PASTE INTO POWERSHELL
# ============================================================================

# SET YOUR SERVER IP HERE (CHANGE 192.168.1.100 TO YOUR IP):
$CENTOS_SERVER = "192.168.1.100"
$CENTOS_USER = "root"
$SOURCE_PATH = "C:\Users\INKUMN\Desktop\VS\IE LOGS"

Write-Host "Deploying to: $CENTOS_SERVER" -ForegroundColor Cyan
Write-Host "Press Enter to continue or Ctrl+C to cancel..."
Read-Host

# ============================================================================
# 2. BACKUP OLD FILES
# ============================================================================
Write-Host "`n=== STEP 1: BACKING UP FILES ===" -ForegroundColor Green
ssh $CENTOS_USER@$CENTOS_SERVER "cd /var/www/ie_logs && sudo cp templates/form.html templates/form.html.backup && sudo cp app.py app.py.backup"
Write-Host "✅ Backup complete!" -ForegroundColor Green

# ============================================================================
# 3. STOP APPLICATION
# ============================================================================
Write-Host "`n=== STEP 2: STOPPING APPLICATION ===" -ForegroundColor Green
ssh $CENTOS_USER@$CENTOS_SERVER "sudo systemctl stop ie-logs"
Write-Host "✅ Application stopped!" -ForegroundColor Green

# ============================================================================
# 4. COPY FILES
# ============================================================================
Write-Host "`n=== STEP 3: COPYING FILES ===" -ForegroundColor Green
Write-Host "Copying form.html..." -ForegroundColor Yellow
scp "$SOURCE_PATH\templates\form.html" "${CENTOS_USER}@${CENTOS_SERVER}:/var/www/ie_logs/templates/"
Write-Host "Copying app.py..." -ForegroundColor Yellow
scp "$SOURCE_PATH\app.py" "${CENTOS_USER}@${CENTOS_SERVER}:/var/www/ie_logs/"
Write-Host "✅ Files copied!" -ForegroundColor Green

# ============================================================================
# 5. SET PERMISSIONS
# ============================================================================
Write-Host "`n=== STEP 4: SETTING PERMISSIONS ===" -ForegroundColor Green
ssh $CENTOS_USER@$CENTOS_SERVER "sudo chown root:root /var/www/ie_logs/app.py && sudo chmod 644 /var/www/ie_logs/app.py && sudo chown root:root /var/www/ie_logs/templates/form.html && sudo chmod 644 /var/www/ie_logs/templates/form.html"
Write-Host "✅ Permissions set!" -ForegroundColor Green

# ============================================================================
# 6. START APPLICATION
# ============================================================================
Write-Host "`n=== STEP 5: STARTING APPLICATION ===" -ForegroundColor Green
ssh $CENTOS_USER@$CENTOS_SERVER "sudo systemctl start ie-logs"
Start-Sleep -Seconds 3
Write-Host "✅ Application started!" -ForegroundColor Green

# ============================================================================
# 7. VERIFY DEPLOYMENT
# ============================================================================
Write-Host "`n=== STEP 6: VERIFYING DEPLOYMENT ===" -ForegroundColor Green
Write-Host "`nService Status:" -ForegroundColor Yellow
ssh $CENTOS_USER@$CENTOS_SERVER "sudo systemctl status ie-logs --no-pager"

Write-Host "`nPort 5000 Status:" -ForegroundColor Yellow
ssh $CENTOS_USER@$CENTOS_SERVER "sudo netstat -tlnp | grep 5000"

Write-Host "`nRecent Logs:" -ForegroundColor Yellow
ssh $CENTOS_USER@$CENTOS_SERVER "sudo journalctl -u ie-logs -n 10 --no-pager"

Write-Host "`n" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green
Write-Host "✅ DEPLOYMENT COMPLETE!" -ForegroundColor Green
Write-Host "================================" -ForegroundColor Green
Write-Host "`nTest your application:" -ForegroundColor Yellow
Write-Host "http://$CENTOS_SERVER" -ForegroundColor Cyan
Write-Host "`nYou should see:" -ForegroundColor Yellow
Write-Host "  ✓ Three buttons (Save Draft, Clear Form, Submit Entry)" -ForegroundColor White
Write-Host "  ✓ No Break Time field" -ForegroundColor White
Write-Host "  ✓ Auto-fill start time when Application # entered" -ForegroundColor White


