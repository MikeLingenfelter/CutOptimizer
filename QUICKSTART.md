# Quick Start Guide
## Wood & Steel Workshoppe - Cut Optimizer

Get up and running in 5 minutes!

## 🐳 Quick Start with Docker (Recommended)

### 1. Install Docker
If you don't have Docker installed:
- **Linux**: `curl -fsSL https://get.docker.com | sh`
- **macOS/Windows**: Download [Docker Desktop](https://www.docker.com/products/docker-desktop)

### 2. Configure Environment
```bash
# Copy environment template
cp .env.example .env

# Generate secure secret key
python3 -c "import secrets; print(secrets.token_hex(32))"

# Edit .env and update SECRET_KEY
nano .env
```

### 3. Start the Application
```bash
# Build and start
docker compose up -d

# View logs
docker compose logs -f
```

### 4. Open Browser
Navigate to: http://localhost:5000

### 5. Login
- Username: `admin`
- Password: `admin123`

That's it! You're ready to optimize your first cutting plan.

---

## 🚀 Quick Installation (Non-Docker)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Start the Application
```bash
python app.py
```

### 3. Open Browser
Navigate to: http://localhost:5000

### 4. Login
- Username: `admin`
- Password: `admin123`

That's it! You're ready to optimize your first cutting plan.

---

## 📦 What's Included

### Core Files
- **app.py** - Main Flask backend application
- **index.html** - React frontend interface
- **requirements.txt** - Python dependencies

### Documentation
- **README.md** - Comprehensive documentation
- **USER_GUIDE.md** - Detailed user instructions
- **PRODUCTION_DEPLOYMENT.md** - Production setup guide

### Configuration Files
- **cut-optimizer.service** - Systemd service template
- **nginx-cut-optimizer.conf** - Nginx configuration
- **deploy.sh** - Automated deployment script

### Sample Data
- **sample_parts.csv** - Example parts list
- **sample_lumber.csv** - Example lumber inventory

---

## 🎯 Quick Test

Try this simple example:

### 1. Create a Project
Project Name: "Test Bookshelf"

### 2. Add Parts (Manual)
- Shelf: 11.25" × 36" (qty: 4)
- Side: 11.25" × 48" (qty: 2)
- Back: 36" × 48" (qty: 1)

### 3. Add Lumber
- 4x8 Plywood: 48" × 96" (qty: 1)

### 4. Generate Plan
Click "Generate Cutting Plan"

### 5. Review Results
You should see:
- Efficiency: ~85%
- All parts placed on 1 sheet
- Visual cutting diagram

### 6. Download PDF
Click "Download PDF Report" to get printable cutting plan

---

## 🔧 System Requirements

### Minimum
- Python 3.8+
- 1GB RAM
- Modern web browser
- 100MB disk space

### Recommended
- Python 3.10+
- 2GB RAM
- Chrome/Firefox/Safari latest
- 1GB disk space

---

## 📁 File Structure

```
cut-optimizer/
├── app.py                          # Backend server
├── index.html                      # Frontend interface
├── requirements.txt                # Python packages
├── README.md                       # Full documentation
├── USER_GUIDE.md                   # User manual
├── PRODUCTION_DEPLOYMENT.md        # Deployment guide
├── deploy.sh                       # Deployment script
├── cut-optimizer.service           # Systemd service
├── nginx-cut-optimizer.conf        # Nginx config
├── sample_parts.csv                # Example CSV
├── sample_lumber.csv               # Example CSV
└── cut_optimizer.db               # Database (auto-created)
```

---

## 🎨 Key Features at a Glance

### ✅ Optimization
- Advanced 2D bin packing algorithm
- Automatic part rotation
- Kerf accounting (saw blade width)
- Waste minimization

### ✅ User Interface
- Clean, professional design
- Real-time visual feedback
- Responsive (works on mobile)
- Intuitive workflow

### ✅ Data Management
- Save/load projects
- CSV import/export
- Multi-user support
- Secure authentication

### ✅ Export Options
- Professional PDF reports
- Cutting diagrams
- Parts lists
- Statistics

---

## 🐳 Docker Management

### Common Docker Commands
```bash
# Start services
docker compose up -d

# Stop services
docker compose down

# View logs
docker compose logs -f

# Restart after changes
docker compose restart

# Rebuild after code changes
docker compose up -d --build

# Check status
docker compose ps

# Backup database
docker run --rm -v cut-optimizer_cut-optimizer-data:/data \
  -v $(pwd):/backup alpine \
  tar czf /backup/backup-$(date +%Y%m%d).tar.gz -C /data .
```

For detailed Docker instructions, see **DOCKER_DEPLOYMENT.md**

---

## 🛠️ Common Tasks

### Import CSV Parts List
1. Create CSV: `name,width,length,quantity`
2. Click "Import from CSV" in Parts section
3. Select your file

### Change Kerf Setting
1. Go to Settings section
2. Adjust "Cutting Kerf" value
3. Typical values:
   - Standard blade: 0.125"
   - Thin kerf: 0.09375"

### Create New User (Admin Only)
1. Click "User Management" tab
2. Click "Create User"
3. Enter username and password
4. Optional: Check "Admin User"
5. Click "Create"

---

## ⚡ Tips for Best Results

### 1. Accurate Measurements
Use actual lumber dimensions:
- 2x4 is actually 1.5" × 3.5"
- Measure your stock
- Account for planer if needed

### 2. Organize Parts
- Group by size
- Name clearly
- Use consistent naming

### 3. Right Lumber Size
- Match lumber to part sizes
- Avoid too-large sheets if possible
- Consider standard sizes

### 4. Save Often
- Save before generating plan
- Update after changes
- Keep backup CSVs

---

## 🆘 Quick Troubleshooting

### Can't Start Application
```bash
# Check Python version
python --version  # Should be 3.8+

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall

# Run with debug
python app.py
```

### Can't Login
- Default: admin/admin123
- Check Caps Lock
- Clear browser cache
- Try different browser

### Parts Not Placed
- Add more lumber
- Verify dimensions
- Check kerf setting
- Reduce quantities

### CSV Import Fails
- Use exact format: `name,width,length,quantity`
- No spaces after commas
- Save as CSV (not Excel)
- Check for special characters

---

## 📞 Getting Help

1. **User Guide** - Read USER_GUIDE.md for detailed instructions
2. **README** - Check README.md for technical details
3. **Logs** - Review console output for errors
4. **Admin** - Contact system administrator

---

## 🚀 Next Steps

### For Users
1. Read USER_GUIDE.md
2. Try sample CSV files
3. Create your first real project
4. Explore advanced features

### For Administrators
1. Read PRODUCTION_DEPLOYMENT.md
2. Set up secure hosting
3. Configure SSL certificate
4. Set up backups
5. Create user accounts

### For Developers
1. Review app.py code
2. Check API endpoints
3. Customize as needed
4. Add new features

---

## 📝 Quick Reference

### Default Credentials
- Username: `admin`
- Password: `admin123`

### Default Port
- Development: `5000`
- Production: Configure in Nginx

### Database
- Type: SQLite
- File: `cut_optimizer.db`
- Auto-created on first run

### API Base URL
- Local: `http://localhost:5000/api`
- Production: `https://yourdomain.com/api`

---

## ✨ Additional Features to Explore

- **Project History** - View all past projects
- **Statistics Dashboard** - Track efficiency over time
- **User Management** - Create teams and roles
- **PDF Customization** - Professional reports
- **CSV Templates** - Reusable part lists

---

## 🎓 Learning Resources

- **In-App Help** - Tooltips and guidance
- **Sample Files** - Learn from examples
- **User Guide** - Step-by-step tutorials
- **Video Demos** - (Coming soon)

---

**Ready to optimize your cuts? Start the app and begin your first project!**

```bash
python app.py
```

Then open: http://localhost:5000

---

**Version 1.0.0** | January 2026 | Wood & Steel Workshoppe
