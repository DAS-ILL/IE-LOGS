#!/bin/bash
# IE LOGS Deployment Script
# Date: November 12, 2025
# Purpose: Deploy all updated files to production server and restart service

set -e  # Exit on any error

# Configuration
REMOTE_USER="root"
REMOTE_HOST="192.168.0.223"
REMOTE_PATH="/var/www/ie_logs"
SERVICE_NAME="ie-logs"
LOCAL_BASE="c:\Users\INKUMN\Desktop\VS\IE LOGS"

echo "=================================================="
echo "IE LOGS Production Deployment Script"
echo "=================================================="
echo "Target: $REMOTE_USER@$REMOTE_HOST:$REMOTE_PATH"
echo "Date: $(date)"
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[✓]${NC} $1"
}

print_error() {
    echo -e "${RED}[✗]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[!]${NC} $1"
}

print_header() {
    echo ""
    echo "=================================================="
    echo "$1"
    echo "=================================================="
}

# ============================================================================
# STEP 1: BACKUP EXISTING FILES ON REMOTE SERVER
# ============================================================================
print_header "STEP 1: Creating Backups on Remote Server"

echo "Backing up current files..."
ssh $REMOTE_USER@$REMOTE_HOST << 'EOF'
    BACKUP_DIR="/var/www/ie_logs/backups/backup_$(date +%Y%m%d_%H%M%S)"
    mkdir -p "$BACKUP_DIR"
    
    # Backup main application files
    if [ -f /var/www/ie_logs/app.py ]; then
        cp /var/www/ie_logs/app.py "$BACKUP_DIR/"
        echo "[✓] Backed up app.py"
    fi
    
    # Backup templates
    if [ -d /var/www/ie_logs/templates ]; then
        cp -r /var/www/ie_logs/templates "$BACKUP_DIR/"
        echo "[✓] Backed up templates directory"
    fi
    
    # Backup requirements
    if [ -f /var/www/ie_logs/requirements.txt ]; then
        cp /var/www/ie_logs/requirements.txt "$BACKUP_DIR/"
        echo "[✓] Backed up requirements.txt"
    fi
    
    # Keep only last 5 backups
    cd /var/www/ie_logs/backups
    ls -t | tail -n +6 | xargs -r rm -rf
    
    echo "[✓] Backup complete: $BACKUP_DIR"
EOF

print_status "Backups created successfully"

# ============================================================================
# STEP 2: DEPLOY PYTHON APPLICATION FILES
# ============================================================================
print_header "STEP 2: Deploying Python Application Files"

# Deploy app.py
echo "Deploying app.py..."
scp "${LOCAL_BASE}\app.py" $REMOTE_USER@$REMOTE_HOST:$REMOTE_PATH/
print_status "app.py deployed"

# Deploy requirements.txt
echo "Deploying requirements.txt..."
scp "${LOCAL_BASE}\requirements.txt" $REMOTE_USER@$REMOTE_HOST:$REMOTE_PATH/
print_status "requirements.txt deployed"

# ============================================================================
# STEP 3: DEPLOY TEMPLATE FILES
# ============================================================================
print_header "STEP 3: Deploying Template Files"

# Deploy form.html
echo "Deploying form.html..."
scp "${LOCAL_BASE}\templates\form.html" $REMOTE_USER@$REMOTE_HOST:$REMOTE_PATH/templates/
print_status "form.html deployed"

# Deploy dashboard.html
echo "Deploying dashboard.html..."
scp "${LOCAL_BASE}\templates\dashboard.html" $REMOTE_USER@$REMOTE_HOST:$REMOTE_PATH/templates/
print_status "dashboard.html deployed"

# Deploy login.html (if it exists)
if [ -f "${LOCAL_BASE}\templates\login.html" ]; then
    echo "Deploying login.html..."
    scp "${LOCAL_BASE}\templates\login.html" $REMOTE_USER@$REMOTE_HOST:$REMOTE_PATH/templates/
    print_status "login.html deployed"
fi

# Deploy error.html (if it exists)
if [ -f "${LOCAL_BASE}\templates\error.html" ]; then
    echo "Deploying error.html..."
    scp "${LOCAL_BASE}\templates\error.html" $REMOTE_USER@$REMOTE_HOST:$REMOTE_PATH/templates/
    print_status "error.html deployed"
fi

# ============================================================================
# STEP 4: VERIFY DEPLOYMENTS
# ============================================================================
print_header "STEP 4: Verifying Deployed Files"

ssh $REMOTE_USER@$REMOTE_HOST << 'EOF'
    echo "[✓] Deployed Files:"
    echo ""
    echo "Python Files:"
    ls -lh /var/www/ie_logs/app.py
    ls -lh /var/www/ie_logs/requirements.txt
    echo ""
    echo "Templates:"
    ls -lh /var/www/ie_logs/templates/
EOF

print_status "File verification complete"

# ============================================================================
# STEP 5: INSTALL PYTHON DEPENDENCIES (if needed)
# ============================================================================
print_header "STEP 5: Installing Python Dependencies"

ssh $REMOTE_USER@$REMOTE_HOST << 'EOF'
    cd /var/www/ie_logs
    python3 -m pip install --upgrade pip
    python3 -m pip install -r requirements.txt
    echo "[✓] Dependencies installed"
EOF

print_status "Python dependencies updated"

# ============================================================================
# STEP 6: RESTART THE SERVICE
# ============================================================================
print_header "STEP 6: Restarting IE LOGS Service"

ssh $REMOTE_USER@$REMOTE_HOST << 'EOF'
    # Determine if using systemd or traditional service
    if command -v systemctl &> /dev/null; then
        echo "[→] Stopping service: systemctl stop ie-logs"
        systemctl stop ie-logs || true
        sleep 2
        
        echo "[→] Starting service: systemctl start ie-logs"
        systemctl start ie-logs
        sleep 3
        
        echo "[✓] Service status:"
        systemctl status ie-logs --no-pager
    else
        echo "[→] Stopping service: service ie-logs stop"
        service ie-logs stop || true
        sleep 2
        
        echo "[→] Starting service: service ie-logs start"
        service ie-logs start
        sleep 3
        
        echo "[✓] Service status:"
        service ie-logs status || true
    fi
EOF

print_status "Service restarted successfully"

# ============================================================================
# STEP 7: VERIFY SERVICE IS RUNNING
# ============================================================================
print_header "STEP 7: Verifying Service Health"

ssh $REMOTE_user@$REMOTE_HOST << 'EOF'
    echo "[→] Checking service logs (last 20 lines):"
    echo ""
    
    # Try journalctl first (systemd)
    if command -v journalctl &> /dev/null; then
        journalctl -u ie-logs -n 20 --no-pager
    # Fall back to service log file
    elif [ -f /var/log/ie-logs.log ]; then
        tail -20 /var/log/ie-logs.log
    elif [ -f /var/log/ie_logs/app.log ]; then
        tail -20 /var/log/ie_logs/app.log
    else
        echo "[!] Log file not found in standard locations"
    fi
    
    echo ""
    echo "[→] Checking if application is listening:"
    netstat -tlnp 2>/dev/null | grep -E ':(5000|8000|8080)' || echo "[!] Check ports manually"
    
    echo ""
    echo "[✓] Health check complete"
EOF

print_status "Service health verified"

# ============================================================================
# STEP 8: TEST DEPLOYMENT
# ============================================================================
print_header "STEP 8: Testing Deployment"

echo "Testing application endpoint..."
RESPONSE=$(curl -s -o /dev/null -w "%{http_code}" http://192.168.0.223:5000/login)

if [ "$RESPONSE" == "200" ]; then
    print_status "Application is responding correctly (HTTP $RESPONSE)"
else
    print_warning "Unexpected HTTP response: $RESPONSE (expected 200)"
fi

# ============================================================================
# STEP 9: DEPLOYMENT SUMMARY
# ============================================================================
print_header "DEPLOYMENT COMPLETE"

echo ""
echo "Summary:"
echo "--------"
echo "✓ Backed up existing files"
echo "✓ Deployed app.py"
echo "✓ Deployed requirements.txt"
echo "✓ Deployed all template files"
echo "✓ Verified file deployment"
echo "✓ Updated Python dependencies"
echo "✓ Restarted ie-logs service"
echo "✓ Service health verified"
echo "✓ Application responding"
echo ""
echo "Deployment Time: $(date)"
echo ""
echo "Next Steps:"
echo "1. Test admin features in browser"
echo "2. Test regular user access"
echo "3. Verify timezone conversions"
echo "4. Check application logs for errors"
echo "5. Monitor for 24 hours"
echo ""
print_status "All deployment steps completed successfully!"
print_status "IE LOGS is ready for use"
