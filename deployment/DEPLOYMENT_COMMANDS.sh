# 🚀 IE LOGS - DEPLOYMENT COMMANDS
# Complete copy-paste commands for CentOS deployment

# ============================================================================
# STEP 1: BACKUP EXISTING FILES (Run on CentOS server)
# ============================================================================

echo "=== STEP 1: BACKING UP EXISTING FILES ==="
cd /var/www/ie_logs
sudo cp templates/form.html templates/form.html.backup.$(date +%Y%m%d_%H%M%S)
sudo cp app.py app.py.backup.$(date +%Y%m%d_%H%M%S)
echo "✅ Backups created successfully!"


# ============================================================================
# STEP 2: STOP APPLICATION (Run on CentOS server)
# ============================================================================

echo "=== STEP 2: STOPPING APPLICATION ==="
sudo systemctl stop ie-logs
sleep 2
echo "✅ Application stopped!"


# ============================================================================
# STEP 3: COPY NEW FILES FROM WINDOWS TO CENTOS
# ============================================================================

# RUN THIS ON YOUR WINDOWS MACHINE (NOT on CentOS):
# Use SCP (Secure Copy) to transfer files to server
# Replace:
#   - CENTOS_IP with your server IP (e.g., 192.168.1.100)
#   - root with your username if different
#   - Password will be prompted

scp C:\Users\INKUMN\Desktop\VS\IE\ LOGS\templates\form.html root@192.168.1.100:/var/www/ie_logs/templates/
scp C:\Users\INKUMN\Desktop\VS\IE\ LOGS\app.py root@192.168.1.100:/var/www/ie_logs/


# ============================================================================
# STEP 4: VERIFY FILES WERE COPIED (Run on CentOS server)
# ============================================================================

echo "=== STEP 4: VERIFYING FILES ==="
ls -lah /var/www/ie_logs/app.py
ls -lah /var/www/ie_logs/templates/form.html
echo "✅ Files verified!"


# ============================================================================
# STEP 5: SET CORRECT PERMISSIONS (Run on CentOS server)
# ============================================================================

echo "=== STEP 5: SETTING PERMISSIONS ==="
sudo chown root:root /var/www/ie_logs/app.py
sudo chmod 644 /var/www/ie_logs/app.py
sudo chown root:root /var/www/ie_logs/templates/form.html
sudo chmod 644 /var/www/ie_logs/templates/form.html
echo "✅ Permissions set!"


# ============================================================================
# STEP 6: START APPLICATION (Run on CentOS server)
# ============================================================================

echo "=== STEP 6: STARTING APPLICATION ==="
sudo systemctl start ie-logs
sleep 3
echo "✅ Application started!"


# ============================================================================
# STEP 7: CHECK APPLICATION STATUS (Run on CentOS server)
# ============================================================================

echo "=== STEP 7: CHECKING APPLICATION STATUS ==="
sudo systemctl status ie-logs
echo ""
echo "Checking if service is running on port 5000..."
sudo netstat -tlnp | grep 5000
echo "✅ Status check complete!"


# ============================================================================
# STEP 8: CHECK NGINX STATUS (Run on CentOS server)
# ============================================================================

echo "=== STEP 8: CHECKING NGINX ==="
sudo systemctl status nginx
sudo netstat -tlnp | grep 80
echo "✅ Nginx verified!"


# ============================================================================
# STEP 9: VIEW LOGS FOR ANY ERRORS (Run on CentOS server)
# ============================================================================

echo "=== STEP 9: CHECKING APPLICATION LOGS ==="
sudo journalctl -u ie-logs -n 20
echo ""
echo "=== NGINX ERROR LOG ==="
sudo tail -20 /var/log/nginx/error.log
echo "✅ Log check complete!"


# ============================================================================
# STEP 10: TEST IN BROWSER (Run on your Windows machine)
# ============================================================================

# Open your browser and navigate to:
# http://YOUR_CENTOS_IP
# 
# Then:
# 1. Enter a test Application #
# 2. Check that Start Time auto-fills
# 3. Verify "Save Draft" button is yellow and visible
# 4. Verify "Clear Form" button is present
# 5. Verify "Submit Entry" button is blue and visible
# 6. No "Break Time" field should be visible
# 7. Try clicking "Save Draft" - should save with just App#
# 8. Go to Dashboard and see draft project listed


# ============================================================================
# ✅ DEPLOYMENT COMPLETE!
# ============================================================================

# If you see any errors:
# 1. Check Step 9 logs
# 2. Verify files copied correctly (Step 4)
# 3. Check permissions (Step 5)
# 4. Review IMPLEMENTATION_CHANGES.md for details

