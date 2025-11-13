# IE LOGS - Quick Reference & User Guide

## 🚀 Getting Started

### Accessing the Application
```
URL: http://<centos-server-ip>
```

### Login
1. Enter your username
2. Enter your password
3. Click "Sign In"

---

## 📋 Form Fields Explanation

### Basic Information
- **Completed Date**: Date when the project work was completed
- **Application #**: Unique identifier for the application/project
- **Account Name**: Customer or account name

### Project Details
- **Project Court**: Type of project
  - `New` - New project
  - `Rereview-QSS` - Re-review QSS
  - `Rereview-Illuminei` - Re-review Illuminei
  
- **Reviewed By**: Staff member who reviewed the project (16 options)
  - Oliver T
  - Guruprasath D
  - Vignesh M
  - And more...

- **Project Status**: Current status of the project
  - `Approve` - Project approved
  - `Review` - Under review
  - `Reject` - Project rejected

### Time Tracking
- **Start Time**: When work started (auto-captures server time)
- **Break Time**: Total break duration in minutes (optional)
- **End Time**: When work ended (auto-captures server time)
- **Total Time**: Auto-calculated from start/end time minus breaks

### Additional Information
- **Partner Installer Account**: Third-party account involved (optional)
- **Third Party - Salesforce**: Is this for Salesforce? (YES/NO)

### Comments & Content
- **Comments**: Any additional notes or observations
- **Content**: Description of the work completed
- **New Learning**: Check if this was a learning opportunity

---

## ✅ Form Submission Workflow

### Step 1: Fill Basic Information
1. Select today's date (auto-filled)
2. Enter application number (e.g., APP-001)
3. Enter account name

### Step 2: Select Project Details
1. Choose project court from dropdown
2. Select reviewer from list
3. Select project status

### Step 3: Enter Time
1. Set start time (when work began)
2. Set end time (when work ended)
3. If you took a break, enter break duration
4. Total time will auto-calculate

### Step 4: Add Details
1. Enter comments (optional)
2. Add content description (optional)
3. Check "New Learning" if applicable

### Step 5: Submit
1. Review all information
2. Click "Submit Entry"
3. Wait for confirmation message
4. You'll be redirected to dashboard

---

## 📊 Dashboard Features

### Recent Entries Table
Shows your last 10 project entries with:
- Application #
- Account Name
- Project Court
- Reviewer
- Status (color-coded)
- Total Time
- Date Submitted

### Statistics
- **Total Entries**: Number of projects you've logged
- **Total Hours**: Sum of all time logged
- **Approved Projects**: Count of approved entries

### Actions
- **New Entry**: Create a new project entry
- **View**: Click eye icon to view entry details
- **Export**: Export entries to Excel

---

## 🔑 Key Features

### Automatic Timestamp
✓ System automatically captures start/end times from server
✓ Prevents manual manipulation of time entries
✓ Ensures accurate time tracking

### Data Validation
✓ All required fields must be filled
✓ End time must be after start time
✓ Application numbers must be unique per day

### Real-time Calculation
✓ Total time automatically calculated
✓ Break time deducted from total
✓ Results shown in hours and minutes

### Export to Excel
✓ Export selected entries
✓ Ready-to-use format
✓ Perfect for reports and analysis

### CRM Integration (Coming Soon)
✓ Data can be pushed to CRM systems
✓ Salesforce integration planned
✓ Custom API support available

---

## 📱 Browser Compatibility

Supported Browsers:
- Google Chrome (Latest)
- Microsoft Edge (Latest)
- Mozilla Firefox (Latest)
- Safari (Latest)

Recommended: Google Chrome or Microsoft Edge

---

## ⚙️ Account Management

### Change Password
1. Not available in current version
2. Contact administrator

### Logout
1. Click your username (top right)
2. Click "Logout"
3. You'll be redirected to login page

---

## 🆘 Troubleshooting

### Cannot Login
- Verify username is correct
- Check password (case-sensitive)
- Contact administrator if forgot password

### Cannot Submit Form
- Ensure all required fields are filled (marked with *)
- Check that end time is after start time
- Verify database connection

### Missing Dropdown Options
- Page might not have loaded fully
- Refresh the page (F5)
- Check browser console for errors

### Time Not Calculating
- Ensure both start and end times are set
- Check that end time is later than start time
- Format should be: YYYY-MM-DD HH:MM

### Export Not Working
- Select at least one entry
- Check browser download folder
- Ensure JavaScript is enabled

---

## 📞 Support Contact

**For Technical Issues:**
1. Contact IT Support: it@company.com
2. Provide error message and timestamp
3. Describe what you were trying to do

**For Access Issues:**
1. Contact Administrator
2. Request account setup or password reset

---

## 🎯 Best Practices

### When Entering Data
✓ Fill in data as soon as project is completed
✓ Be accurate with start/end times
✓ Add meaningful comments
✓ Use correct application numbers

### Time Entry
✓ Use server time (not local time)
✓ Include actual break time
✓ Round to nearest minute
✓ Don't manipulate times manually

### Choosing Status
✓ **Approve**: Project is complete and approved
✓ **Review**: Needs review before approval
✓ **Reject**: Has issues or was rejected

### Comments
✓ Be descriptive but concise
✓ Note any blockers or issues
✓ Mention customer satisfaction
✓ Flag items needing follow-up

---

## 🔒 Security Notes

- **Do Not Share Credentials**: Keep your password private
- **Logout**: Always logout when finished
- **Suspicious Activity**: Report to administrator
- **Data Protection**: All data is encrypted and backed up

---

## 📊 Report & Analytics

### Get Your Data
1. Go to Dashboard
2. Click "Export" button
3. Select date range
4. Download Excel file

### Common Reports
- Monthly project count
- Total hours logged
- Project court breakdown
- Reviewer performance
- Status distribution

---

## 🎓 Learning Resources

### Video Tutorials (Coming Soon)
- How to login
- How to fill the form
- How to export data

### Documentation
- User Guide (this document)
- Administrator Guide
- API Documentation

---

## 💡 Tips & Tricks

### Speed Up Entry
- Use Tab key to move between fields
- Date and time can be typed manually
- Ctrl+A selects all text in a field

### Bulk Actions
- Export multiple entries at once
- Filter by date range
- Sort by any column

### Mobile Access
- Application works on mobile browsers
- Touch-friendly interface
- Responsive design

---

## 🚨 Error Messages

### "Invalid time range"
**Cause**: End time is before or equal to start time
**Fix**: Ensure end time is later than start time

### "Database connection error"
**Cause**: Cannot reach SQL Server
**Fix**: Check network connectivity or contact IT

### "Missing required field"
**Cause**: A required field (marked *) is empty
**Fix**: Fill all required fields before submitting

### "Application number already exists"
**Cause**: Same application # entered twice on same day
**Fix**: Use unique application numbers or correct date

---

## 📅 Frequently Asked Questions

**Q: Can I edit entries after submission?**
A: Contact administrator to enable edit functionality

**Q: How long is data retained?**
A: All data is permanently stored in the database

**Q: Can I submit entries for past dates?**
A: Yes, select any date in "Completed Date" field

**Q: What time zone is used?**
A: Server time zone (same as CentOS server)

**Q: How many entries can I submit daily?**
A: Unlimited entries per day

**Q: Can I download data in other formats?**
A: Currently supports Excel export only

**Q: Is there a mobile app?**
A: Web version works on mobile browsers; native app coming soon

---

## 🔄 Data Sync with Excel

### One-Way Sync (IE LOGS → Excel)
```
1. Click "Export" on Dashboard
2. Select entries to export
3. Download Excel file
4. Can be imported to master Excel
```

### CRM Sync (Coming Soon)
```
1. Select entry on Dashboard
2. Click "Push to CRM"
3. Data syncs automatically
4. View confirmation message
```

---

## 📞 Escalation Path

**Level 1**: FAQ & Documentation
**Level 2**: IT Support Desk
**Level 3**: Application Administrator
**Level 4**: Database Administrator

---

## 📝 Feedback & Feature Requests

Have a suggestion? Found a bug?
- Email: support@company.com
- Subject: IE LOGS Feedback
- Include: Feature description and why it's useful

---

**User Guide Version:** 1.0
**Last Updated:** November 2025
**Document Language:** English

---

## Quick Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| Tab | Next field |
| Shift+Tab | Previous field |
| Enter | Submit form |
| Escape | Cancel/Close |
| F5 | Refresh page |
| Ctrl+A | Select all |
| Ctrl+C | Copy |
| Ctrl+V | Paste |

---

**Have a great day! Log your projects efficiently with IE LOGS! 🎉**
