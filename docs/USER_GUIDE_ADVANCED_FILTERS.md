# Advanced Filters - Quick Start Guide

## What's New?

Your dashboards now have **Advanced Filters** with up to 9 searchable columns. Click the "Advanced Filters" button to open/close the filter panel.

---

## How to Use Filters

### 1. **Open the Filter Panel**
   - Click the **"Advanced Filters"** button (has funnel icon)
   - The filter panel will expand showing all available filters
   - Click again to collapse it

### 2. **Apply Filters**
   - **Text Fields** (App#, Account, Court, Reviewed By, Stage, Time, Created By):
     - Type what you're looking for
     - Matches anything containing your text (case-insensitive)
     - Leave empty to show all
   
   - **Status Dropdown** (Approve, Review, Reject):
     - Select a status from the dropdown
     - Leave as "Status" to show all statuses
   
   - **Date Field**:
     - Click to open date picker
     - Select a date to filter for that specific date
     - Leave empty to show all dates

### 3. **Multiple Filters**
   - Use multiple filters together
   - ALL selected filters must match for a row to appear
   - Example: Filter App# containing "APP-9" AND Status = "Review" will show only review logs starting with APP-9

### 4. **Clear Filters**
   - Click the **"Reset Filters"** button
   - All filter fields will be cleared
   - Table will show all records again

---

## Filter Behavior

| Scenario | Result |
|----------|--------|
| No filters selected | Shows ALL records |
| One filter applied | Shows records matching that filter |
| Multiple filters applied | Shows records matching ALL filters (AND logic) |
| Search text in any field | Searches anywhere in that column (partial match) |
| Date filter applied | Shows exact date matches only |

---

## Examples

### Example 1: Find a specific application
1. Click "Advanced Filters"
2. Type "APP-9090" in the Application # field
3. Only rows with APP-9090 will show
4. Click "Reset Filters" to see all again

### Example 2: Find all approved items for an account
1. Click "Advanced Filters"
2. Type "Acme Corp" in Account Name field
3. Select "Approve" from Status dropdown
4. Only approved items for Acme Corp will show

### Example 3: Find items from a specific date
1. Click "Advanced Filters"
2. Click the Date field and pick a date
3. Only items from that date will show

### Example 4: Find items reviewed by someone in a specific stage
1. Click "Advanced Filters"
2. Type the reviewer name in "Reviewed By" field
3. Type "InProgress" in Stage field
4. Only items matching both criteria will show

---

## Dashboard Views

### Admin - All Project Entries
**Filters Available** (9 columns):
- Application #
- Account Name
- Project Court
- Reviewed By
- Status
- Stage
- Total Time
- Date
- Created By

✅ Can see all projects from all users  
✅ Can export filtered results  
✅ Can export all data

### Team Projects
**Filters Available** (9 columns):
- Application #
- Account Name
- Project Court
- Reviewed By
- Status
- Stage
- Total Time
- Date
- Created By

✅ Shows projects shared with your team  
✅ See who created each log

### My Projects
**Filters Available** (8 columns):
- Application #
- Account Name
- Project Court
- Reviewed By
- Status
- Stage
- Total Time
- Date

⚠️ No "Created By" filter (always your own projects)

---

## Tips & Tricks

1. **Real-time Filtering**: As you type, results update instantly
2. **Case-Insensitive**: Search for "acme" or "ACME" - both work
3. **Partial Matching**: Type "App" to find all containing "App"
4. **Quick Reset**: Can't find what you want? Click "Reset Filters" to start fresh
5. **Date Picker**: Click the date field to get a calendar widget
6. **Mobile Friendly**: Filters work great on phones and tablets

---

## Troubleshooting

### Problem: "No results showing but I know data exists"
**Solution**: Click "Reset Filters" to check if a filter is too restrictive

### Problem: "Date filter not working"
**Solution**: Make sure you're selecting the exact date of the record (use date picker)

### Problem: "Can't find record I just created"
**Solution**: Filters update instantly - if still not found, refresh the page

### Problem: "Filter panel won't open"
**Solution**: Click the "Advanced Filters" button with the funnel icon

---

## FAQ

**Q: Can I save my filter settings?**  
A: Not yet - filters reset when you leave the page. This is planned for a future update.

**Q: Do filters work on mobile?**  
A: Yes! The filter panel is fully responsive and works on all devices.

**Q: Can I filter by multiple statuses?**  
A: Currently, the Status dropdown allows one selection. Multiple status filtering is planned.

**Q: How many records can filters handle?**  
A: Filters work smoothly with 500-1000 records. For larger datasets, contact your admin.

---

## Feature Release Notes

**Release Date**: November 13, 2025  
**Version**: 1.0  
**Type**: Enhancement  

**New**: Advanced filtering system with 8-9 searchable columns per view  
**Improved**: User can now find specific records much faster  
**Changed**: Old simple search replaced with comprehensive filter panel  

---

**Need Help?** Contact your system administrator
