# Wood & Steel Workshoppe - Cut Optimizer
## User Guide

### Table of Contents
1. [Getting Started](#getting-started)
2. [Interface Overview](#interface-overview)
3. [Creating Your First Project](#creating-your-first-project)
4. [Advanced Features](#advanced-features)
5. [Tips & Best Practices](#tips--best-practices)
6. [Troubleshooting](#troubleshooting)

---

## Getting Started

### First Login
1. Open your web browser
2. Navigate to the application URL (e.g., http://localhost:5000)
3. Login with your credentials
   - Default: `admin` / `admin123`
   - **Important**: Change this password after first login!

### The Dashboard
After logging in, you'll see:
- **Header**: Shows application name, your username, and admin badge (if applicable)
- **Tabs**: Navigate between Cut Optimizer and User Management
- **Main Content**: Where you'll work on your projects

---

## Interface Overview

### Cut Optimizer Tab
This is where you'll spend most of your time. It contains:

1. **Project Section**
   - Enter project name
   - Save/update projects
   - Load existing projects
   - Start new projects

2. **Parts List Section**
   - Add parts manually
   - Import from CSV
   - View and remove parts
   - Each part shows: name, dimensions (width × length), quantity

3. **Lumber Inventory Section**
   - Add lumber manually
   - Import from CSV
   - View and remove lumber
   - Each piece shows: name, dimensions, quantity

4. **Settings Section**
   - Adjust cutting kerf (blade width)
   - Default: 0.125" (1/8") for standard table saw

5. **Generate Cutting Plan Button**
   - Large button in center
   - Runs optimization algorithm

6. **Results Section** (appears after optimization)
   - Statistics cards showing efficiency, waste, sheets used
   - Visual cutting diagrams for each sheet
   - Color-coded parts placement
   - Download PDF button

### User Management Tab (Admin Only)
- Create new users
- View all users
- Delete users (except yourself)
- Set admin privileges

---

## Creating Your First Project

### Step 1: Name Your Project
```
Project Name: "Coffee Table - Oak"
```

### Step 2: Add Parts
You have two options:

**Option A: Manual Entry**
1. Enter part name: "Table Top"
2. Enter width: 24
3. Enter length: 48
4. Enter quantity: 1
5. Click "Add"

Repeat for all parts:
- Table Top: 24" × 48" (qty: 1)
- Legs: 3.5" × 16" (qty: 4)
- Side Rails: 3.5" × 18" (qty: 2)
- End Rails: 3.5" × 14" (qty: 2)

**Option B: CSV Import**
1. Create a CSV file (sample_parts.csv):
```csv
name,width,length,quantity
Table Top,24,48,1
Leg,3.5,16,4
Side Rail,3.5,18,2
End Rail,3.5,14,2
```
2. Click "Import from CSV"
3. Select your file
4. Parts appear in the list

### Step 3: Add Lumber
Similar process as adding parts:

**Manual Entry:**
- 4x8 Plywood: 48" × 96" (qty: 1)
- 2x4 Pine: 3.5" × 96" (qty: 2)

**Or Import CSV:**
```csv
name,width,length,quantity
4x8 Plywood,48,96,1
2x4 Pine,3.5,96,2
```

### Step 4: Check Settings
- Verify kerf is set correctly for your saw
- Standard table saw: 0.125"
- Thin kerf blade: 0.09375" (3/32")
- Track saw: 0.078125" (5/64")

### Step 5: Generate Plan
1. Click "Generate Cutting Plan"
2. Wait for optimization (usually 1-3 seconds)
3. Review statistics:
   - **Efficiency**: Higher is better (aim for >80%)
   - **Sheets Used**: Number of lumber pieces needed
   - **Parts Placed**: Should match your total parts
   - **Waste**: Lower is better

### Step 6: Review Cutting Plans
For each sheet, you'll see:
- Visual diagram with color-coded parts
- Part dimensions
- Rotation indicators (R) for rotated parts
- List of all parts on that sheet

### Step 7: Save Project
1. Click "Save Project"
2. Project is now saved and can be loaded later

### Step 8: Export to PDF
1. Click "Download PDF Report"
2. PDF includes:
   - Project name and date
   - Complete parts list
   - Lumber inventory
   - Statistics
   - Cutting diagrams (one page per sheet)
   - Parts list for each sheet

---

## Advanced Features

### Loading Existing Projects
1. In Project section, find "Load Existing Project" dropdown
2. Select your project
3. All data loads automatically
4. Make changes if needed
5. Click "Update Project" to save changes

### Understanding Rotation
- Parts marked with "(R)" are rotated 90°
- This helps fit more parts efficiently
- Plan your cuts accordingly

### Handling Unplaced Parts
If you see a warning about unplaced parts:
1. **Add more lumber** - Most common solution
2. **Reduce quantities** - If possible
3. **Check dimensions** - Ensure parts fit within lumber
4. **Adjust kerf** - If you measured incorrectly

Example Warning:
```
WARNING: 2 parts could not be placed. You need more lumber!
• Drawer Side: 6" × 16"
• Drawer Side: 6" × 16"
```

Solution: Add another sheet of lumber or reduce drawer quantity.

### Optimizing Material Usage

**Before Optimization:**
- Total lumber: 2 sheets (768 sq in each = 1536 sq in)
- Total parts: 450 sq in
- Potential efficiency: 29%

**After Optimization:**
- Sheets used: 1
- Actual efficiency: 58%
- Saved: 1 sheet of lumber!

---

## Tips & Best Practices

### 1. Measure Twice, Cut Once
- Always verify your measurements
- Account for actual lumber dimensions (2x4 is actually 1.5" × 3.5")
- Check kerf for your specific blade

### 2. Organize Parts by Size
- Large parts first
- Group similar-sized parts
- Keep drawer parts together

### 3. Name Parts Clearly
Good names:
- "Drawer Front - Left"
- "Shelf - Top"
- "Side Panel A"

Avoid:
- "Part 1"
- "Wood piece"
- "Thing"

### 4. Use CSV for Large Projects
For projects with many parts:
- Create CSV in spreadsheet software
- Easier to edit and verify
- Can reuse templates for similar projects

### 5. Save Often
- Save project before generating plan
- Update after making changes
- Keep backup CSV files

### 6. Account for Grain Direction
- Note grain requirements in part names
- Example: "Table Top (grain →)"
- Plan cuts accordingly

### 7. Label Parts During Cutting
- Print PDF report
- Mark each piece as you cut
- Use masking tape and permanent marker
- Reference sheet number and part name

### 8. Quality Control Checklist
Before cutting:
- [ ] All parts listed?
- [ ] Quantities correct?
- [ ] Lumber available?
- [ ] Kerf setting accurate?
- [ ] PDF downloaded?
- [ ] Parts labeled?

### 9. Common Measurements Reference
| Material | Nominal Size | Actual Size |
|----------|-------------|-------------|
| 1x2 | 1" × 2" | 0.75" × 1.5" |
| 1x4 | 1" × 4" | 0.75" × 3.5" |
| 1x6 | 1" × 6" | 0.75" × 5.5" |
| 2x4 | 2" × 4" | 1.5" × 3.5" |
| 2x6 | 2" × 6" | 1.5" × 5.5" |
| 4x8 Plywood | 48" × 96" | 48" × 96" |

### 10. Waste Management
Use waste pieces for:
- Test cuts
- Small projects
- Shims and spacers
- Practice joinery

---

## Troubleshooting

### Issue: Parts Not Fitting
**Symptoms:** Unplaced parts warning
**Solutions:**
1. Add more lumber sheets
2. Verify part dimensions are accurate
3. Check if parts are too large for available lumber
4. Reduce quantities temporarily to test

### Issue: Low Efficiency
**Symptoms:** Efficiency below 60%
**Solutions:**
1. Use lumber sizes closer to part dimensions
2. Combine similar-sized parts in one project
3. Adjust part sizes if possible (design flexibility)
4. Consider different lumber sizes

### Issue: PDF Won't Download
**Symptoms:** Click download but nothing happens
**Solutions:**
1. Save project first
2. Regenerate cutting plan
3. Check browser popup blocker
4. Try different browser

### Issue: CSV Import Fails
**Symptoms:** Error message or no parts appear
**Solutions:**
1. Verify CSV format exactly matches examples
2. Check for special characters in names
3. Ensure numeric values are valid
4. Remove any empty rows
5. Use comma as separator (not semicolon)

### Issue: Can't Login
**Symptoms:** "Invalid credentials" message
**Solutions:**
1. Verify username and password
2. Check Caps Lock is off
3. Try default credentials if first time
4. Contact admin for password reset

### Issue: Slow Performance
**Symptoms:** Long optimization times
**Solutions:**
1. Reduce number of parts (break into multiple projects)
2. Close other browser tabs
3. Check internet connection
4. Contact admin if persistent

---

## Keyboard Shortcuts

- **Tab**: Move between input fields
- **Enter**: Submit form (login, add part, etc.)
- **Ctrl/Cmd + S**: Save project (when project name field focused)
- **Escape**: Close modals

---

## Mobile Usage

The application works on mobile devices:
- Portrait mode recommended for forms
- Landscape mode better for viewing cutting plans
- Pinch to zoom on cutting diagrams
- Swipe to scroll through sheets

---

## Frequently Asked Questions

**Q: Can I edit a part after adding it?**
A: Remove the part and re-add it with correct values.

**Q: How many projects can I save?**
A: Unlimited. Storage is server-limited only.

**Q: Can I share projects with other users?**
A: Not currently. Each user has separate projects.

**Q: What units does the system use?**
A: All measurements are in inches.

**Q: Can I undo an optimization?**
A: Just generate a new plan with different parameters.

**Q: How accurate is the optimization?**
A: Very accurate for 2D cutting. Algorithm places parts optimally considering kerf.

**Q: Can I customize colors in the PDF?**
A: Not currently. Colors are auto-assigned for clarity.

**Q: What if I need 3D cutting optimization?**
A: This tool is for 2D sheet cutting only. For 3D (lumber lengths), consider other specialized tools.

---

## Support

For additional help:
1. Check this user guide
2. Review README.md for technical details
3. Contact your system administrator
4. Check application logs (admin only)

---

## Version History

**Version 1.0.0** (January 2026)
- Initial release
- 2D cut optimization
- Multi-user support
- PDF export
- CSV import
- Project management

---

**Happy Woodworking!**

Remember: This tool helps optimize cuts, but always prioritize safety in your workshop.
