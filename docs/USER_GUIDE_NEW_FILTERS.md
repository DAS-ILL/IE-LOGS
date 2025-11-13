# New Filter Features - User Guide

**Release Date**: November 13, 2025  
**Feature Version**: 1.0  
**Status**: Live & Ready to Use  

---

## What's New?

Your dashboard filters have been upgraded with **Excel-like dropdown menus** and **multi-select capabilities**!

### Before vs After

| Feature | Before | After |
|---------|--------|-------|
| Filter Type | Text input | Dropdown with options |
| Selection | Type to search | Click from list |
| Multiple Selections | ❌ One at a time | ✅ Multiple (Ctrl/Cmd) |
| Available Options | Hidden | Visible immediately |
| User Experience | Basic | Excel-like |

---

## How to Use the New Filters

### Step 1: Open Filters
1. Click the **"Advanced Filters"** button (funnel icon)
2. Filter panel expands showing all filter options

### Step 2: Select Values

#### Single Select (Pick One)
```
Example: Filter by one Application #
1. Click "Application #" dropdown
2. Click to select "APP-9090"
3. Filters immediately
```

#### Multi-Select (Pick Multiple)
```
Example: Filter by multiple Application #'s
1. Click "Application #" dropdown
2. Hold CTRL (Windows) or CMD (Mac)
3. Click "APP-9090"
4. Click "APP-TEST4"
5. Click "APP-9091" (all stay selected)
6. All three are now selected ✓
7. Click outside dropdown to close
8. Filters show entries from all 3 applications
```

### Step 3: Combine Filters
```
Example: Advanced filtering
Application #: Select "APP-9090"
Status: Select "Approve" + "Review"
Court: Select "Phoenix Court"

Result: Shows APP-9090 entries from Phoenix Court
        that are either Approved or in Review status
```

### Step 4: Clear Filters
1. Click **"Reset Filters"** button
2. All selections cleared
3. Shows all data again

---

## Filter Options Explained

### 1. **Application #** (Multi-select)
- Select one or more project application numbers
- Helps you find specific projects

### 2. **Account Name** (Multi-select)
- Select one or more client/account names
- Groups entries by customer

### 3. **Project Court** (Multi-select)
- Filter by court location
- Geographic organization

### 4. **Reviewed By** (Multi-select)
- Filter by reviewer name
- See who reviewed projects

### 5. **Status** (Multi-select)
- **Approve**: Project approved
- **Review**: Awaiting review
- **Reject**: Project rejected

### 6. **Stage** (Multi-select)
- Current project stage/phase
- Track project progress

### 7. **Total Time** (Multi-select)
- Project duration in minutes
- Find long/short projects

### 8. **Date** (Single select)
- Filter by specific date
- Click calendar icon to pick date
- Note: Shows exact date matches only

### 9. **Created By** (Multi-select in Admin view)
- Who created the entry
- Track by team member
- Only available in admin view

---

## Practical Examples

### Example 1: Find All Pending Reviews
```
1. Click "Advanced Filters"
2. Status dropdown → Select "Review"
3. See all projects awaiting review
```

### Example 2: Check Multiple Applications at Once
```
1. Application # dropdown
2. Hold Ctrl, select: "APP-9090", "APP-TEST4", "APP-9091"
3. See all three applications
```

### Example 3: Complex Filter
```
Filter by:
- Account Name: "Acme Corp"
- Status: "Approve" (select) + "Review" (select)
- Court: "Phoenix Court"

Result: All Acme Corp projects from Phoenix Court 
        that are either approved or in review
```

### Example 4: Find Today's Entries
```
1. Date dropdown
2. Click calendar icon
3. Pick today's date
4. See only today's entries
```

### Example 5: See Specific Reviewer's Work
```
1. Reviewed By dropdown
2. Hold Ctrl, select: "John Smith", "Jane Doe"
3. See all projects reviewed by either person
```

---

## Tips & Tricks

### 💡 Tip 1: Quick Selection
- Dropdowns are pre-populated with all available values
- No need to type or guess values
- Click directly from the list

### 💡 Tip 2: Multi-Select Keys
| Operating System | Hold Key While Clicking |
|------------------|-------------------------|
| Windows | CTRL |
| Mac | CMD ⌘ |
| Linux | CTRL |

### 💡 Tip 3: Deselect
```
To remove a selection:
1. Hold Ctrl/Cmd
2. Click the selected value again
3. It will deselect
```

### 💡 Tip 4: Clear All
- Click "Reset Filters" button to clear everything
- Much faster than manually deselecting

### 💡 Tip 5: Combine Filters
- Use multiple filters together for specific results
- Each additional filter narrows down results further

---

## Also Fixed This Week

### ✅ Timezone Bug Fix
**What was it?**
- When you saved a project as draft and reopened it, the start time would sometimes change

**What's fixed?**
- All times remain accurate across save/reopen/submit
- No more unexpected time changes

**Your action?**
- None needed - automatically fixed for all existing and new projects

---

## Troubleshooting

### Problem: Dropdown not showing options
**Solution**: 
- Refresh the page (Ctrl+R or Cmd+R)
- Options should load automatically

### Problem: Can't select multiple values
**Solution**:
- Make sure to **hold CTRL/CMD** while clicking
- Without holding, only one value can be selected
- You should see the key listed in the help text: "Hold Ctrl/Cmd for multi-select"

### Problem: Filter not working
**Solution**:
- Make sure at least one value is selected in the dropdown
- Empty dropdowns don't filter (shows all data)
- Check that you're using the dropdown (not old text input)

### Problem: Selected values disappeared
**Solution**:
- Click "Reset Filters" to intentionally clear
- Page refresh clears selections (working as designed)
- Filter state resets when you navigate away

---

## FAQ

**Q: Why use dropdowns instead of text input?**  
A: Dropdowns show you what's available and prevent typos. Much like Excel!

**Q: Can I select all values?**  
A: Not with a button yet, but select individually while holding Ctrl/Cmd. Coming soon as a feature!

**Q: What if a value I need isn't in the list?**  
A: The list shows all values that exist in the database. If something's missing, it hasn't been entered yet.

**Q: Do filters save when I leave?**  
A: No. Filters are cleared when you navigate away or refresh. This is by design (stateless filters).

**Q: How many values can I select?**  
A: As many as you want! Select multiple with Ctrl/Cmd held down.

**Q: Does this work on mobile?**  
A: Yes! Multi-select on mobile requires long-press on each option. Dropdowns work on all devices.

**Q: Can I filter by multiple dates?**  
A: Currently only one date at a time. Date range filtering coming soon!

---

## Contact & Support

**Have issues?**  
- Take a screenshot if something looks wrong
- Note the time and what you were doing
- Contact your system administrator

**Have suggestions?**  
- We'd love to hear feedback!
- Feature requests are actively considered
- Send suggestions to the admin team

---

## Version History

| Version | Date | What's New |
|---------|------|-----------|
| 1.0 | Nov 13, 2025 | Initial release with dropdowns & multi-select |

---

## Getting Started Checklist

- [ ] Opened dashboard
- [ ] Clicked "Advanced Filters"
- [ ] Saw dropdown menus with options
- [ ] Selected one value from a dropdown
- [ ] Held Ctrl/Cmd and selected multiple values
- [ ] Clicked "Reset Filters" to clear
- [ ] Tried combining multiple filters
- [ ] Successfully found data using new filters

✅ **You're ready to use the new filters!**

---

## Need More Help?

**For basic questions**:
- Check the examples above
- Try the practical examples
- Review the tips & tricks

**For technical issues**:
- Refresh your browser
- Clear browser cache
- Contact your system administrator

**For feature requests**:
- Note what you'd like improved
- Send to your admin team
- Features are regularly updated

---

**Welcome to the new filter experience! 🎉**

*Last Updated: November 13, 2025*
