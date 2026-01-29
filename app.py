from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import jwt
import datetime
from functools import wraps
import io
import csv
from reportlab.lib.pagesizes import letter, A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.units import inch
import json
import os

app = Flask(__name__)

# Configuration from environment variables or defaults
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-in-production')

# Database configuration - support Docker volumes
database_path = os.environ.get('DATABASE_PATH', 'cut_optimizer.db')
if not database_path.startswith('sqlite:'):
    database_path = f'sqlite:///{database_path}'
app.config['SQLALCHEMY_DATABASE_URI'] = database_path
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app)
db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    projects = db.relationship('Project', backref='user', lazy=True, cascade='all, delete-orphan')

class Project(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    parts_data = db.Column(db.Text, nullable=False)  # JSON string
    lumber_data = db.Column(db.Text, nullable=False)  # JSON string
    cutting_plan = db.Column(db.Text)  # JSON string of optimized plan
    kerf = db.Column(db.Float, default=0.125)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

# Authentication decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'message': 'Token is missing'}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = User.query.get(data['user_id'])
            if not current_user:
                return jsonify({'message': 'User not found'}), 401
        except:
            return jsonify({'message': 'Token is invalid'}), 401
        
        return f(current_user, *args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(current_user, *args, **kwargs):
        if not current_user.is_admin:
            return jsonify({'message': 'Admin access required'}), 403
        return f(current_user, *args, **kwargs)
    return decorated

# Cut Optimization Algorithm
class CutOptimizer:
    def __init__(self, kerf=0.125):
        self.kerf = kerf
    
    def optimize(self, parts, lumber):
        """
        Optimize cutting plan using a First-Fit-Decreasing bin packing algorithm
        parts: [{'width': float, 'length': float, 'quantity': int, 'name': str}]
        lumber: [{'width': float, 'length': float, 'quantity': int, 'name': str}]
        """
        # Expand parts by quantity
        expanded_parts = []
        for part in parts:
            for i in range(part['quantity']):
                expanded_parts.append({
                    'width': part['width'],
                    'length': part['length'],
                    'name': f"{part['name']} #{i+1}",
                    'original_name': part['name']
                })
        
        # Sort parts by area (largest first)
        expanded_parts.sort(key=lambda p: p['width'] * p['length'], reverse=True)
        
        # Expand lumber by quantity
        expanded_lumber = []
        for lumber_piece in lumber:
            for i in range(lumber_piece['quantity']):
                expanded_lumber.append({
                    'width': lumber_piece['width'],
                    'length': lumber_piece['length'],
                    'name': f"{lumber_piece['name']} #{i+1}",
                    'cuts': [],
                    'waste': lumber_piece['width'] * lumber_piece['length']
                })
        
        # Sort lumber by area (largest first)
        expanded_lumber.sort(key=lambda l: l['width'] * l['length'], reverse=True)
        
        unplaced_parts = []
        
        # Try to place each part
        for part in expanded_parts:
            placed = False
            
            # Try each lumber piece
            for lumber_piece in expanded_lumber:
                if self._can_place_part(part, lumber_piece):
                    self._place_part(part, lumber_piece)
                    placed = True
                    break
            
            if not placed:
                unplaced_parts.append(part)
        
        # Calculate statistics
        total_lumber_area = sum(l['width'] * l['length'] for l in expanded_lumber)
        total_parts_area = sum(p['width'] * p['length'] for p in expanded_parts)
        used_lumber = [l for l in expanded_lumber if len(l['cuts']) > 0]
        total_waste = sum(l['waste'] for l in used_lumber)
        
        return {
            'cutting_plan': used_lumber,
            'unused_lumber': [l for l in expanded_lumber if len(l['cuts']) == 0],
            'unplaced_parts': unplaced_parts,
            'statistics': {
                'total_lumber_area': total_lumber_area,
                'total_parts_area': total_parts_area,
                'total_waste': total_waste,
                'efficiency': (total_parts_area / total_lumber_area * 100) if total_lumber_area > 0 else 0,
                'lumber_used': len(used_lumber),
                'parts_placed': len(expanded_parts) - len(unplaced_parts),
                'parts_unplaced': len(unplaced_parts)
            }
        }
    
    def _can_place_part(self, part, lumber_piece):
        """Check if part can fit in lumber using guillotine cuts"""
        # Try both orientations
        orientations = [
            (part['width'], part['length']),
            (part['length'], part['width'])
        ]
        
        for width, length in orientations:
            # Try to find a position using shelf-based placement
            if self._find_position(width, length, lumber_piece):
                return True
        
        return False
    
    def _find_position(self, width, length, lumber_piece):
        """Find a valid position for a part in the lumber"""
        # Start with the full lumber dimensions
        if not lumber_piece['cuts']:
            if width <= lumber_piece['width'] and length <= lumber_piece['length']:
                return {'x': 0, 'y': 0, 'width': width, 'length': length}
        
        # Use a simple shelf algorithm
        # Create a grid to track used space
        used_space = []
        for cut in lumber_piece['cuts']:
            used_space.append({
                'x': cut['x'],
                'y': cut['y'],
                'width': cut['width'] + self.kerf,
                'length': cut['length'] + self.kerf
            })
        
        # Try to place at origin first
        if self._is_position_valid(0, 0, width, length, used_space, lumber_piece):
            return {'x': 0, 'y': 0, 'width': width, 'length': length}
        
        # Try along existing cuts
        test_positions = []
        
        # Try positions along x-axis
        for cut in lumber_piece['cuts']:
            test_positions.append((cut['x'] + cut['width'] + self.kerf, 0))
            test_positions.append((0, cut['y'] + cut['length'] + self.kerf))
            test_positions.append((cut['x'] + cut['width'] + self.kerf, cut['y']))
            test_positions.append((cut['x'], cut['y'] + cut['length'] + self.kerf))
        
        for x, y in test_positions:
            if self._is_position_valid(x, y, width, length, used_space, lumber_piece):
                return {'x': x, 'y': y, 'width': width, 'length': length}
        
        return None
    
    def _is_position_valid(self, x, y, width, length, used_space, lumber_piece):
        """Check if position is valid (within bounds and no overlap)"""
        # Check bounds
        if x + width > lumber_piece['width'] or y + length > lumber_piece['length']:
            return False
        
        if x < 0 or y < 0:
            return False
        
        # Check overlap with existing cuts
        for space in used_space:
            if not (x + width <= space['x'] or 
                    x >= space['x'] + space['width'] or
                    y + length <= space['y'] or 
                    y >= space['y'] + space['length']):
                return False
        
        return True
    
    def _place_part(self, part, lumber_piece):
        """Place a part in the lumber"""
        orientations = [
            (part['width'], part['length'], False),
            (part['length'], part['width'], True)
        ]
        
        for width, length, rotated in orientations:
            position = self._find_position(width, length, lumber_piece)
            if position:
                lumber_piece['cuts'].append({
                    'x': position['x'],
                    'y': position['y'],
                    'width': width,
                    'length': length,
                    'name': part['name'],
                    'original_name': part['original_name'],
                    'rotated': rotated
                })
                # Update waste
                placed_area = width * length
                lumber_piece['waste'] -= placed_area
                return True
        
        return False

# Routes
@app.route('/api/auth/register', methods=['POST'])
@token_required
@admin_required
def register(current_user):
    """Admin creates new user"""
    data = request.get_json()
    
    if not data.get('username') or not data.get('password'):
        return jsonify({'message': 'Username and password required'}), 400
    
    if User.query.filter_by(username=data['username']).first():
        return jsonify({'message': 'Username already exists'}), 400
    
    hashed_password = generate_password_hash(data['password'])
    new_user = User(
        username=data['username'],
        password_hash=hashed_password,
        is_admin=data.get('is_admin', False)
    )
    
    db.session.add(new_user)
    db.session.commit()
    
    return jsonify({'message': 'User created successfully'}), 201

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    
    if not data.get('username') or not data.get('password'):
        return jsonify({'message': 'Username and password required'}), 400
    
    user = User.query.filter_by(username=data['username']).first()
    
    if not user or not check_password_hash(user.password_hash, data['password']):
        return jsonify({'message': 'Invalid credentials'}), 401
    
    token = jwt.encode({
        'user_id': user.id,
        'username': user.username,
        'is_admin': user.is_admin,
        'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)
    }, app.config['SECRET_KEY'], algorithm='HS256')
    
    return jsonify({
        'token': token,
        'user': {
            'id': user.id,
            'username': user.username,
            'is_admin': user.is_admin
        }
    })

@app.route('/api/users', methods=['GET'])
@token_required
@admin_required
def get_users(current_user):
    users = User.query.all()
    return jsonify([{
        'id': u.id,
        'username': u.username,
        'is_admin': u.is_admin,
        'created_at': u.created_at.isoformat()
    } for u in users])

@app.route('/api/users/<int:user_id>', methods=['DELETE'])
@token_required
@admin_required
def delete_user(current_user, user_id):
    if user_id == current_user.id:
        return jsonify({'message': 'Cannot delete yourself'}), 400
    
    user = User.query.get(user_id)
    if not user:
        return jsonify({'message': 'User not found'}), 404
    
    db.session.delete(user)
    db.session.commit()
    
    return jsonify({'message': 'User deleted successfully'})

@app.route('/api/projects', methods=['GET'])
@token_required
def get_projects(current_user):
    projects = Project.query.filter_by(user_id=current_user.id).all()
    return jsonify([{
        'id': p.id,
        'name': p.name,
        'created_at': p.created_at.isoformat(),
        'updated_at': p.updated_at.isoformat()
    } for p in projects])

@app.route('/api/projects/<int:project_id>', methods=['GET'])
@token_required
def get_project(current_user, project_id):
    project = Project.query.filter_by(id=project_id, user_id=current_user.id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404
    
    return jsonify({
        'id': project.id,
        'name': project.name,
        'parts': json.loads(project.parts_data),
        'lumber': json.loads(project.lumber_data),
        'cutting_plan': json.loads(project.cutting_plan) if project.cutting_plan else None,
        'kerf': project.kerf,
        'created_at': project.created_at.isoformat(),
        'updated_at': project.updated_at.isoformat()
    })

@app.route('/api/projects', methods=['POST'])
@token_required
def create_project(current_user):
    data = request.get_json()
    
    if not data.get('name'):
        return jsonify({'message': 'Project name required'}), 400
    
    project = Project(
        name=data['name'],
        user_id=current_user.id,
        parts_data=json.dumps(data.get('parts', [])),
        lumber_data=json.dumps(data.get('lumber', [])),
        kerf=data.get('kerf', 0.125)
    )
    
    db.session.add(project)
    db.session.commit()
    
    return jsonify({'id': project.id, 'message': 'Project created'}), 201

@app.route('/api/projects/<int:project_id>', methods=['PUT'])
@token_required
def update_project(current_user, project_id):
    project = Project.query.filter_by(id=project_id, user_id=current_user.id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404
    
    data = request.get_json()
    
    if 'name' in data:
        project.name = data['name']
    if 'parts' in data:
        project.parts_data = json.dumps(data['parts'])
    if 'lumber' in data:
        project.lumber_data = json.dumps(data['lumber'])
    if 'kerf' in data:
        project.kerf = data['kerf']
    if 'cutting_plan' in data:
        project.cutting_plan = json.dumps(data['cutting_plan'])
    
    db.session.commit()
    
    return jsonify({'message': 'Project updated'})

@app.route('/api/projects/<int:project_id>', methods=['DELETE'])
@token_required
def delete_project(current_user, project_id):
    project = Project.query.filter_by(id=project_id, user_id=current_user.id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404
    
    db.session.delete(project)
    db.session.commit()
    
    return jsonify({'message': 'Project deleted'})

@app.route('/api/optimize', methods=['POST'])
@token_required
def optimize_cuts(current_user):
    data = request.get_json()
    
    parts = data.get('parts', [])
    lumber = data.get('lumber', [])
    kerf = data.get('kerf', 0.125)
    
    if not parts or not lumber:
        return jsonify({'message': 'Parts and lumber required'}), 400
    
    optimizer = CutOptimizer(kerf=kerf)
    result = optimizer.optimize(parts, lumber)
    
    return jsonify(result)

@app.route('/api/projects/<int:project_id>/pdf', methods=['GET'])
@token_required
def export_pdf(current_user, project_id):
    project = Project.query.filter_by(id=project_id, user_id=current_user.id).first()
    if not project:
        return jsonify({'message': 'Project not found'}), 404
    
    if not project.cutting_plan:
        return jsonify({'message': 'No cutting plan available'}), 400
    
    # Create PDF
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Title
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, height - 50, f"Wood & Steel Workshoppe - Cut Optimizer")
    
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 80, f"Project: {project.name}")
    
    c.setFont("Helvetica", 10)
    c.drawString(50, height - 100, f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    cutting_plan = json.loads(project.cutting_plan)
    parts = json.loads(project.parts_data)
    lumber = json.loads(project.lumber_data)
    
    y_position = height - 140
    
    # Parts List
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_position, "Parts List:")
    y_position -= 20
    
    c.setFont("Helvetica", 10)
    for part in parts:
        c.drawString(70, y_position, f"• {part['name']}: {part['width']}\" × {part['length']}\" (qty: {part['quantity']})")
        y_position -= 15
        if y_position < 50:
            c.showPage()
            y_position = height - 50
    
    y_position -= 10
    
    # Lumber Inventory
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y_position, "Lumber Inventory:")
    y_position -= 20
    
    c.setFont("Helvetica", 10)
    for lbr in lumber:
        c.drawString(70, y_position, f"• {lbr['name']}: {lbr['width']}\" × {lbr['length']}\" (qty: {lbr['quantity']})")
        y_position -= 15
        if y_position < 50:
            c.showPage()
            y_position = height - 50
    
    y_position -= 10
    
    # Statistics
    if 'statistics' in cutting_plan:
        stats = cutting_plan['statistics']
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y_position, "Statistics:")
        y_position -= 20
        
        c.setFont("Helvetica", 10)
        c.drawString(70, y_position, f"Efficiency: {stats['efficiency']:.1f}%")
        y_position -= 15
        c.drawString(70, y_position, f"Lumber Used: {stats['lumber_used']} pieces")
        y_position -= 15
        c.drawString(70, y_position, f"Parts Placed: {stats['parts_placed']} / {stats['parts_placed'] + stats['parts_unplaced']}")
        y_position -= 15
        c.drawString(70, y_position, f"Total Waste: {stats['total_waste']:.2f} sq in")
        y_position -= 25
    
    # Cutting Plans
    c.showPage()
    
    for idx, lumber_piece in enumerate(cutting_plan.get('cutting_plan', [])):
        c.setFont("Helvetica-Bold", 14)
        c.drawString(50, height - 50, f"Sheet {idx + 1}: {lumber_piece['name']}")
        c.setFont("Helvetica", 10)
        c.drawString(50, height - 70, f"Size: {lumber_piece['width']}\" × {lumber_piece['length']}\"")
        c.drawString(50, height - 85, f"Waste: {lumber_piece['waste']:.2f} sq in")
        
        # Draw cutting diagram
        scale = min(450 / lumber_piece['width'], 500 / lumber_piece['length'])
        offset_x = 50
        offset_y = height - 650
        
        # Draw lumber outline
        c.setStrokeColor(colors.black)
        c.setLineWidth(2)
        c.rect(offset_x, offset_y, lumber_piece['width'] * scale, lumber_piece['length'] * scale)
        
        # Draw cuts
        colors_list = [colors.lightblue, colors.lightgreen, colors.lightyellow, 
                      colors.lightcoral, colors.lightgrey, colors.lavender]
        
        for cut_idx, cut in enumerate(lumber_piece['cuts']):
            color = colors_list[cut_idx % len(colors_list)]
            c.setFillColor(color)
            c.setStrokeColor(colors.black)
            c.setLineWidth(1)
            
            x = offset_x + cut['x'] * scale
            y = offset_y + cut['y'] * scale
            w = cut['width'] * scale
            h = cut['length'] * scale
            
            c.rect(x, y, w, h, fill=1, stroke=1)
            
            # Add label
            c.setFillColor(colors.black)
            c.setFont("Helvetica", 7)
            label = cut['name']
            if cut.get('rotated'):
                label += " (R)"
            c.drawCentredString(x + w/2, y + h/2, label)
        
        # Parts list for this sheet
        y_pos = offset_y - 30
        c.setFont("Helvetica-Bold", 10)
        c.drawString(50, y_pos, "Parts on this sheet:")
        y_pos -= 15
        
        c.setFont("Helvetica", 9)
        for cut in lumber_piece['cuts']:
            text = f"• {cut['name']}: {cut['width']}\" × {cut['length']}\""
            if cut.get('rotated'):
                text += " (Rotated)"
            c.drawString(70, y_pos, text)
            y_pos -= 12
            if y_pos < 20:
                break
        
        if idx < len(cutting_plan.get('cutting_plan', [])) - 1:
            c.showPage()
    
    # Unplaced parts (if any)
    if cutting_plan.get('unplaced_parts'):
        c.showPage()
        c.setFont("Helvetica-Bold", 14)
        c.setFillColor(colors.red)
        c.drawString(50, height - 50, "WARNING: Unplaced Parts")
        
        y_pos = height - 80
        c.setFont("Helvetica", 10)
        c.setFillColor(colors.black)
        c.drawString(50, y_pos, "The following parts could not be placed. You need more lumber:")
        y_pos -= 20
        
        for part in cutting_plan['unplaced_parts']:
            c.drawString(70, y_pos, f"• {part['name']}: {part['width']}\" × {part['length']}\"")
            y_pos -= 15
            if y_pos < 50:
                c.showPage()
                y_pos = height - 50
    
    c.save()
    
    buffer.seek(0)
    
    # Create response with proper headers for better browser compatibility
    response = send_file(
        buffer, 
        mimetype='application/pdf',
        as_attachment=True, 
        download_name=f'{project.name}_cutting_plan.pdf'
    )
    
    # Add headers for better browser compatibility (especially Brave)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename="{project.name}_cutting_plan.pdf"'
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    response.headers['X-Content-Type-Options'] = 'nosniff'
    
    return response

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy'})

@app.route('/')
def index():
    return send_file('index.html')

# Initialize database and create admin user
def init_db():
    try:
        with app.app_context():
            # Ensure data directory exists
            db_path = app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
            db_dir = os.path.dirname(db_path)
            if db_dir and not os.path.exists(db_dir):
                os.makedirs(db_dir, exist_ok=True)
                print(f"Created database directory: {db_dir}")
            
            # Create all tables
            db.create_all()
            print("Database tables created")
            
            # Create default admin if doesn't exist (with rollback on race condition)
            try:
                if not User.query.filter_by(username='admin').first():
                    admin = User(
                        username='admin',
                        password_hash=generate_password_hash('admin123'),
                        is_admin=True
                    )
                    db.session.add(admin)
                    db.session.commit()
                    print("Default admin user created: username='admin', password='admin123'")
                else:
                    print("Admin user already exists")
            except Exception as e:
                db.session.rollback()
                # Check if it was just a race condition (user created by another worker)
                if User.query.filter_by(username='admin').first():
                    print("Admin user already exists (created by another worker)")
                else:
                    raise
    except Exception as e:
        print(f"Error initializing database: {e}")
        import traceback
        traceback.print_exc()

# Initialize on import (for Gunicorn)
try:
    init_db()
except Exception as e:
    print(f"Failed to initialize database on import: {e}")

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
