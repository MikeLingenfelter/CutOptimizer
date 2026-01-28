# Wood & Steel Workshoppe - Cut Optimizer

A comprehensive web-based tool for optimizing lumber cutting plans for woodworking projects. The system uses advanced bin-packing algorithms to minimize waste and maximize efficiency.

## Features

### Core Functionality
- **Cut Optimization**: Advanced 2D bin packing algorithm with kerf consideration
- **Visual Cutting Plans**: Interactive SVG-based visualization of cut layouts
- **PDF Export**: Professional PDF reports with cutting diagrams and parts lists
- **Project Management**: Save and load cutting plans with custom names
- **CSV Import**: Bulk import parts lists and lumber inventory from CSV files

### User Management
- **Multi-User Support**: Admin and regular user roles
- **Secure Authentication**: JWT-based authentication with encrypted passwords
- **Admin Controls**: Create and manage user accounts

### Technical Features
- **Responsive Design**: Works on desktop, tablet, and mobile devices
- **RESTful API**: Well-structured backend API for future integrations
- **SQLite Database**: Lightweight, serverless database with automatic initialization
- **Real-time Statistics**: Efficiency calculations, waste tracking, and usage metrics

## Technology Stack

### Backend
- **Python 3.8+** with Flask
- **SQLite** for data persistence
- **JWT** for secure authentication
- **ReportLab** for PDF generation
- **Werkzeug** for password hashing
- **Gunicorn** for production WSGI server

### Frontend
- **React 18** (via CDN)
- **Vanilla JavaScript** (no build process required)
- **Custom CSS** with distinctive woodworking-themed design
- **SVG** for cutting plan visualization

### Deployment
- **Docker & Docker Compose** for containerization
- **Nginx** for reverse proxy (optional)
- **Systemd** for traditional Linux deployment (alternative)

## Installation

### Recommended: Docker Deployment

Docker provides the easiest and most consistent deployment across all platforms.

#### Prerequisites
- Docker 20.10+
- Docker Compose 2.0+
- 2GB RAM minimum

#### Quick Start

```bash
# 1. Configure environment
cp .env.example .env
# Edit .env and set SECRET_KEY

# 2. Start application
docker compose up -d

# 3. Access application
# Open browser to http://localhost:5000

# 4. Login with default credentials
# Username: admin
# Password: admin123
```

For detailed Docker instructions, see **DOCKER_DEPLOYMENT.md**

### Alternative: Traditional Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or install packages individually:
```bash
pip install Flask==3.0.0
pip install flask-cors==4.0.0
pip install Flask-SQLAlchemy==3.1.1
pip install PyJWT==2.8.0
pip install reportlab==4.0.7
pip install Werkzeug==3.0.1
```

### Step 2: Initialize the Application

The application will automatically create the database and default admin user on first run:

```bash
python app.py
```

Default admin credentials:
- **Username**: `admin`
- **Password**: `admin123`

**IMPORTANT**: Change the admin password immediately after first login!

### Step 3: Access the Application

Open your web browser and navigate to:
```
http://localhost:5000
```

Or to access from other devices on your network:
```
http://YOUR_SERVER_IP:5000
```

## Deployment on Linux Server

### Option 1: Using Systemd (Recommended for Production)

1. **Create a systemd service file:**

```bash
sudo nano /etc/systemd/system/cut-optimizer.service
```

2. **Add the following configuration:**

```ini
[Unit]
Description=Wood & Steel Workshoppe Cut Optimizer
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/path/to/your/app
Environment="PATH=/path/to/your/venv/bin"
ExecStart=/path/to/your/venv/bin/python app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

3. **Enable and start the service:**

```bash
sudo systemctl enable cut-optimizer
sudo systemctl start cut-optimizer
sudo systemctl status cut-optimizer
```

### Option 2: Using Gunicorn (Production Server)

1. **Install Gunicorn:**

```bash
pip install gunicorn
```

2. **Run with Gunicorn:**

```bash
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Option 3: Using Nginx as Reverse Proxy

1. **Install Nginx:**

```bash
sudo apt-get update
sudo apt-get install nginx
```

2. **Create Nginx configuration:**

```bash
sudo nano /etc/nginx/sites-available/cut-optimizer
```

3. **Add configuration:**

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }

    location /static {
        alias /path/to/your/app/static;
    }
}
```

4. **Enable the site:**

```bash
sudo ln -s /etc/nginx/sites-available/cut-optimizer /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## Usage Guide

### 1. Login
- Use default credentials: `admin` / `admin123`
- Create additional users if you're an admin

### 2. Create a New Project
1. Enter a project name
2. Click "Save Project" to create it

### 3. Add Parts
You can add parts in two ways:

**Manual Entry:**
- Enter part name (e.g., "Table Top")
- Enter width and length in inches
- Enter quantity
- Click "Add"

**CSV Import:**
- Create a CSV file with columns: `name,width,length,quantity`
- Example:
  ```
  name,width,length,quantity
  Table Top,24,48,1
  Shelf,12,36,4
  ```
- Click "Import from CSV" and select your file

### 4. Add Lumber Inventory
Similar to parts, add lumber either manually or via CSV:

**CSV Format:**
```
name,width,length,quantity
4x8 Plywood,48,96,2
2x4 Pine,3.5,96,10
```

### 5. Set Cutting Kerf
- Default is 0.125" (1/8") for standard table saw blades
- Adjust based on your saw blade thickness

### 6. Generate Cutting Plan
- Click "Generate Cutting Plan"
- The system will optimize part placement
- View statistics: efficiency, waste, sheets used

### 7. Review Cutting Plans
- Each sheet shows a visual layout of cuts
- Parts are color-coded for easy identification
- Rotated parts are marked with "(R)"
- Dimensions are shown for each cut

### 8. Export to PDF
- Click "Download PDF Report"
- PDF includes:
  - Project name and date
  - Complete parts list
  - Lumber inventory
  - Statistics
  - Detailed cutting diagrams for each sheet
  - Parts list per sheet

### 9. Save and Load Projects
- Save projects to return to them later
- Load existing projects from the dropdown menu
- Update projects as needed

## CSV File Formats

### Parts List CSV
```csv
name,width,length,quantity
Table Top,30,60,1
Side Panel,18,30,2
Bottom Shelf,20,48,1
```

### Lumber Inventory CSV
```csv
name,width,length,quantity
4x8 Plywood Sheet,48,96,3
2x4 Pine Board,3.5,96,5
1x6 Oak Board,5.5,72,4
```

**Notes:**
- Column names can be uppercase or lowercase
- All dimensions are in inches
- Quantity is optional (defaults to 1)

## API Documentation

### Authentication Endpoints

#### POST /api/auth/login
```json
Request:
{
  "username": "admin",
  "password": "admin123"
}

Response:
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "user": {
    "id": 1,
    "username": "admin",
    "is_admin": true
  }
}
```

#### POST /api/auth/register (Admin only)
```json
Request:
{
  "username": "newuser",
  "password": "password123",
  "is_admin": false
}

Response:
{
  "message": "User created successfully"
}
```

### Project Endpoints

#### GET /api/projects
Returns list of user's projects

#### POST /api/projects
Create new project

#### GET /api/projects/{id}
Get project details

#### PUT /api/projects/{id}
Update project

#### DELETE /api/projects/{id}
Delete project

### Optimization Endpoint

#### POST /api/optimize
```json
Request:
{
  "parts": [
    {"name": "Part 1", "width": 24, "length": 48, "quantity": 2}
  ],
  "lumber": [
    {"name": "Sheet 1", "width": 48, "length": 96, "quantity": 1}
  ],
  "kerf": 0.125
}

Response:
{
  "cutting_plan": [...],
  "statistics": {
    "efficiency": 85.5,
    "lumber_used": 1,
    "parts_placed": 2,
    "total_waste": 150.25
  }
}
```

## Configuration

### Security Settings

**IMPORTANT**: Before deploying to production, change the secret key in `app.py`:

```python
app.config['SECRET_KEY'] = 'your-secure-random-key-here'
```

Generate a secure key:
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### Database Location

By default, the SQLite database is created as `cut_optimizer.db` in the application directory. To change this:

```python
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:////path/to/your/database.db'
```

### Port Configuration

To change the default port (5000), edit `app.py`:

```python
app.run(debug=False, host='0.0.0.0', port=8080)
```

## Troubleshooting

### Common Issues

**1. "Connection refused" error:**
- Check if the Flask app is running: `ps aux | grep python`
- Verify the port is not blocked by firewall
- Try accessing via `http://localhost:5000` first

**2. "Token is invalid" error:**
- Clear browser cache and localStorage
- Log out and log back in
- Check system time is synchronized

**3. Parts not placed (unplaced_parts warning):**
- Add more lumber sheets
- Reduce part quantities
- Check part dimensions fit within lumber dimensions

**4. PDF download not working:**
- Save the project first
- Generate cutting plan before downloading PDF
- Check browser popup blocker settings

**5. CSV import fails:**
- Verify CSV format matches examples
- Check for special characters in names
- Ensure numeric values are valid

### Performance Optimization

For large projects (100+ parts):
- Break into multiple smaller projects
- Use lumber sizes that closely match part dimensions
- Reduce kerf if appropriate for your cutting method

## Additional Features & Suggestions

### Implemented Features
1. **Kerf Accounting**: Automatically accounts for saw blade width
2. **Rotation Handling**: Parts can be rotated for better fit
3. **Multi-user Support**: Separate projects per user
4. **Visual Feedback**: Color-coded cutting diagrams
5. **Waste Calculation**: Real-time waste and efficiency metrics
6. **PDF Reports**: Professional, printable cutting plans

### Potential Enhancements
1. **Material Costs**: Add price per sheet to calculate project costs
2. **Grain Direction**: Track and optimize wood grain orientation
3. **3D Visualization**: View cutting plans in 3D
4. **Mobile App**: Native iOS/Android applications
5. **Cloud Sync**: Sync projects across devices
6. **Templates**: Save common part configurations
7. **Multiple Materials**: Handle different wood types in one project
8. **Edge Banding**: Track which edges need finishing
9. **Hardware Lists**: Generate shopping lists for fasteners
10. **Print Labels**: Generate labels for each cut piece

## Maintenance

### Backup Database

```bash
cp cut_optimizer.db cut_optimizer_backup_$(date +%Y%m%d).db
```

### Update Application

1. Stop the service
2. Pull latest changes
3. Install any new dependencies
4. Restart the service

```bash
sudo systemctl stop cut-optimizer
git pull
pip install -r requirements.txt
sudo systemctl start cut-optimizer
```

### View Logs

```bash
sudo journalctl -u cut-optimizer -f
```

## Support & Contributing

For issues, questions, or contributions, please refer to your internal documentation or contact your system administrator.

## License

Proprietary - Wood & Steel Workshoppe

## Credits

Developed for woodworking professionals and enthusiasts who want to maximize material efficiency and minimize waste.

---

**Version**: 1.0.0  
**Last Updated**: January 2026
