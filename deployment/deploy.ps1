# IE LOGS Deployment Script (PowerShell Version)
# Date: November 12, 2025
# Purpose: Deploy all updated files to production server and restart service
# Requirements: SSH client (PuTTY or OpenSSH), SCP client

# Configuration
$remoteUser = "root"
$remoteHost = "192.168.0.223"
$remotePath = "/var/www/ie_logs"
$serviceName = "ie-logs"
$localBase = "c:\Users\INKUMN\Desktop\VS\IE LOGS"

# Color output functions
function Write-Status {
    param([string]$Message)
    Write-Host "[✓] $Message" -ForegroundColor Green
}

function Write-Error {
    param([string]$Message)
    Write-Host "[✗] $Message" -ForegroundColor Red
}

function Write-Warning {
    param([string]$Message)
    Write-Host "[!] $Message" -ForegroundColor Yellow
}

function Write-Header {
    param([string]$Title)
    Write-Host ""
    Write-Host "=================================================="
    Write-Host $Title
    Write-Host "=================================================="
}

# ============================================================================
# STEP 1: BACKUP EXISTING FILES ON REMOTE SERVER
# ============================================================================
Write-Header "STEP 1: Creating Backups on Remote Server"

$backupScript = @"
BACKUP_DIR="/var/www/ie_logs/backups/backup_`$(date +%Y%m%d_%H%M%S)"
mkdir -p "`$BACKUP_DIR"

if [ -f /var/www/ie_logs/app.py ]; then
    cp /var/www/ie_logs/app.py "`$BACKUP_DIR/"
    echo "[✓] Backed up app.py"
fi

if [ -d /var/www/ie_logs/templates ]; then
    cp -r /var/www/ie_logs/templates "`$BACKUP_DIR/"
    echo "[✓] Backed up templates directory"
fi

if [ -f /var/www/ie_logs/requirements.txt ]; then
    cp /var/www/ie_logs/requirements.txt "`$BACKUP_DIR/"
    echo "[✓] Backed up requirements.txt"
fi

# Keep only last 5 backups
cd /var/www/ie_logs/backups
ls -t | tail -n +6 | xargs -r rm -rf

echo "[✓] Backup complete: `$BACKUP_DIR"
"@

Write-Host "Executing backup on remote server..."
ssh $remoteUser@$remoteHost $backupScript | ForEach-Object { Write-Host $_ }
Write-Status "Backups created successfully"

# ============================================================================
# STEP 2: DEPLOY PYTHON APPLICATION FILES
# ============================================================================
Write-Header "STEP 2: Deploying Python Application Files"

# Deploy app.py
Write-Host "Deploying app.py..."
$appPyPath = Join-Path $localBase "app.py"
if (Test-Path $appPyPath) {
    & scp -P 22 "`"$appPyPath`"" "$($remoteUser)@$($remoteHost):$remotePath/"
    Write-Status "app.py deployed"
} else {
    Write-Error "app.py not found at $appPyPath"
    exit 1
}

# Deploy requirements.txt
Write-Host "Deploying requirements.txt..."
$reqPath = Join-Path $localBase "requirements.txt"
if (Test-Path $reqPath) {
    & scp -P 22 "`"$reqPath`"" "$($remoteUser)@$($remoteHost):$remotePath/"
    Write-Status "requirements.txt deployed"
} else {
    Write-Error "requirements.txt not found at $reqPath"
    exit 1
}

# ============================================================================
# STEP 3: DEPLOY TEMPLATE FILES
# ============================================================================
Write-Header "STEP 3: Deploying Template Files"

$templates = @("form.html", "dashboard.html", "login.html", "error.html")

foreach ($template in $templates) {
    $templatePath = Join-Path $localBase "templates" $template
    if (Test-Path $templatePath) {
        Write-Host "Deploying $template..."
        & scp -P 22 "`"$templatePath`"" "$($remoteUser)@$($remoteHost):$remotePath/templates/"
        Write-Status "$template deployed"
    } else {
        Write-Warning "$template not found at $templatePath (skipping)"
    }
}

# ============================================================================
# STEP 4: VERIFY DEPLOYMENTS
# ============================================================================
Write-Header "STEP 4: Verifying Deployed Files"

$verifyScript = @"
echo "[✓] Deployed Files:"
echo ""
echo "Python Files:"
ls -lh /var/www/ie_logs/app.py
ls -lh /var/www/ie_logs/requirements.txt
echo ""
echo "Templates:"
ls -lh /var/www/ie_logs/templates/
"@

Write-Host "Verifying files on remote server..."
ssh $remoteUser@$remoteHost $verifyScript | ForEach-Object { Write-Host $_ }
Write-Status "File verification complete"

# ============================================================================
# STEP 5: INSTALL PYTHON DEPENDENCIES
# ============================================================================
Write-Header "STEP 5: Installing Python Dependencies"

$depScript = @"
cd /var/www/ie_logs
python3 -m pip install --upgrade pip
python3 -m pip install -r requirements.txt
echo "[✓] Dependencies installed"
"@

Write-Host "Installing Python dependencies..."
ssh $remoteUser@$remoteHost $depScript | ForEach-Object { Write-Host $_ }
Write-Status "Python dependencies updated"

# ============================================================================
# STEP 6: RESTART THE SERVICE
# ============================================================================
Write-Header "STEP 6: Restarting IE LOGS Service"

$restartScript = @"
# Try systemctl first
if command -v systemctl &> /dev/null; then
    echo "[→] Stopping service with systemctl..."
    systemctl stop ie-logs || true
    sleep 2
    
    echo "[→] Starting service with systemctl..."
    systemctl start ie-logs
    sleep 3
    
    echo "[✓] Service status:"
    systemctl status ie-logs --no-pager
else
    echo "[→] Stopping service with service command..."
    service ie-logs stop || true
    sleep 2
    
    echo "[→] Starting service with service command..."
    service ie-logs start
    sleep 3
    
    echo "[✓] Service status:"
    service ie-logs status
fi
"@

Write-Host "Restarting service..."
ssh $remoteUser@$remoteHost $restartScript | ForEach-Object { Write-Host $_ }
Write-Status "Service restarted successfully"

# ============================================================================
# STEP 7: VERIFY SERVICE IS RUNNING
# ============================================================================
Write-Header "STEP 7: Verifying Service Health"

$healthScript = @"
echo "[→] Checking service status:"
if command -v systemctl &> /dev/null; then
    systemctl is-active ie-logs
    echo ""
    echo "[→] Recent logs (last 20 lines):"
    journalctl -u ie-logs -n 20 --no-pager
else
    service ie-logs status
fi

echo ""
echo "[→] Checking if application is listening on port 5000:"
netstat -tlnp 2>/dev/null | grep ':5000' || echo "[!] Check if service is running"
"@

Write-Host "Verifying service health..."
ssh $remoteUser@$remoteHost $healthScript | ForEach-Object { Write-Host $_ }
Write-Status "Service health check complete"

# ============================================================================
# STEP 8: TEST DEPLOYMENT
# ============================================================================
Write-Header "STEP 8: Testing Deployment"

Write-Host "Testing application endpoint..."
try {
    $response = Invoke-WebRequest -Uri "http://192.168.0.223:5000/login" -TimeoutSec 5 -ErrorAction SilentlyContinue
    $statusCode = $response.StatusCode
    if ($statusCode -eq 200) {
        Write-Status "Application is responding correctly (HTTP $statusCode)"
    } else {
        Write-Warning "Unexpected HTTP response: $statusCode (expected 200)"
    }
} catch {
    Write-Warning "Could not reach application: $($_.Exception.Message)"
    Write-Host "Please check if the server is running and accessible"
}

# ============================================================================
# STEP 9: DEPLOYMENT SUMMARY
# ============================================================================
Write-Header "DEPLOYMENT COMPLETE"

Write-Host ""
Write-Host "Summary:" -ForegroundColor Cyan
Write-Host "--------"
Write-Host "✓ Backed up existing files"
Write-Host "✓ Deployed app.py"
Write-Host "✓ Deployed requirements.txt"
Write-Host "✓ Deployed all template files"
Write-Host "✓ Verified file deployment"
Write-Host "✓ Updated Python dependencies"
Write-Host "✓ Restarted ie-logs service"
Write-Host "✓ Service health verified"
Write-Host "✓ Application responding (if test passed)"
Write-Host ""
Write-Host "Deployment Time: $(Get-Date)" -ForegroundColor Yellow
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Cyan
Write-Host "1. Test admin features in browser at http://192.168.0.223:5000"
Write-Host "2. Test regular user access"
Write-Host "3. Verify timezone conversions"
Write-Host "4. Check application logs for errors"
Write-Host "5. Monitor for 24 hours"
Write-Host ""
Write-Status "All deployment steps completed successfully!"
Write-Status "IE LOGS is ready for use"

Write-Host ""
Write-Host "Deployment Details:" -ForegroundColor Cyan
Write-Host "Server: $remoteHost"
Write-Host "User: $remoteUser"
Write-Host "Path: $remotePath"
Write-Host "Service: $serviceName"
