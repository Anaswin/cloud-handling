from flask import Flask, render_template, request, redirect, url_for, flash, send_file, jsonify, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import os
import hashlib
from datetime import datetime, timedelta
import secrets
import string

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cloud_files.db'
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200))
    files = db.relationship('File', backref='owner', lazy=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class File(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_hash = db.Column(db.String(64), nullable=False)
    file_size = db.Column(db.Integer)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    shared_links = db.relationship('SharedLink', backref='file', lazy=True, cascade='all, delete-orphan')
    category = db.Column(db.String(50))  # Auto-assigned based on extension
    is_deleted = db.Column(db.Boolean, default=False)
    deleted_at = db.Column(db.DateTime)

class SharedLink(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    token = db.Column(db.String(32), unique=True, nullable=False)
    file_id = db.Column(db.Integer, db.ForeignKey('file.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    expires_at = db.Column(db.DateTime)
    download_count = db.Column(db.Integer, default=0)
    max_downloads = db.Column(db.Integer)  # None means unlimited
    is_active = db.Column(db.Boolean, default=True)
    password_hash = db.Column(db.String(200))  # Optional password protection
    allow_download = db.Column(db.Boolean, default=True)

class FileVersion(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    file_id = db.Column(db.Integer, db.ForeignKey('file.id'), nullable=False)
    version_number = db.Column(db.Integer, nullable=False)
    filename = db.Column(db.String(255), nullable=False)  # stored filename in uploads
    original_filename = db.Column(db.String(255), nullable=False)
    file_hash = db.Column(db.String(64), nullable=False)
    file_size = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def calculate_file_hash(file_path):
    """Calculate SHA256 hash of a file for duplicate detection"""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

def allowed_file(filename):
    """Check if file extension is allowed"""
    ALLOWED_EXTENSIONS = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx', 'xls', 'xlsx', 'zip', 'mp3', 'mp4'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def categorize_filename(filename):
    """Return a simple category string based on file extension."""
    ext = filename.rsplit('.', 1)[-1].lower() if '.' in filename else ''
    if ext in {'png', 'jpg', 'jpeg', 'gif'}:
        return 'Images'
    if ext in {'pdf'}:
        return 'Documents'
    if ext in {'doc', 'docx', 'xls', 'xlsx', 'txt'}:
        return 'Documents'
    if ext in {'mp3'}:
        return 'Audio'
    if ext in {'mp4'}:
        return 'Video'
    if ext in {'zip'}:
        return 'Archives'
    return 'Others'

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Check if user already exists
        user = User.query.filter_by(username=username).first()
        if user:
            flash('Username already exists!', 'danger')
            return redirect(url_for('register'))
        
        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already registered!', 'danger')
            return redirect(url_for('register'))
        
        # Create new user
        new_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password, method='pbkdf2:sha256')
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registration successful! Please login.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password!', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out!', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    category_filter = request.args.get('category')
    show_trash = request.args.get('trash', 'false').lower() == 'true'
    
    if show_trash:
        # Show deleted files
        query = File.query.filter_by(user_id=current_user.id, is_deleted=True)
        user_files = query.all()
        categories = ['All']  # No category filter for trash
    else:
        # Show active files
        query = File.query.filter_by(user_id=current_user.id, is_deleted=False)
        if category_filter and category_filter != 'All':
            query = query.filter_by(category=category_filter)
        user_files = query.all()
        # Build category list from user's active files
        categories = ['All'] + sorted({f.category or 'Others' for f in File.query.filter_by(user_id=current_user.id, is_deleted=False).all()})
    
    return render_template('dashboard.html', 
                         files=user_files, 
                         categories=categories, 
                         active_category=category_filter or 'All',
                         show_trash=show_trash)

@app.route('/upload', methods=['POST'])
@login_required
def upload_file():
    if 'file' not in request.files:
        flash('No file selected!', 'danger')
        return redirect(url_for('dashboard'))
    
    file = request.files['file']
    
    if file.filename == '':
        flash('No file selected!', 'danger')
        return redirect(url_for('dashboard'))
    
    if file and allowed_file(file.filename):
        # Secure the filename
        original_filename = file.filename
        filename = secure_filename(file.filename)
        
        # Create unique filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        name, ext = os.path.splitext(filename)
        unique_filename = f"{name}_{timestamp}_{current_user.id}{ext}"
        
        # Save file temporarily to calculate hash
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(temp_path)
        
        # Calculate file hash for duplicate detection
        file_hash = calculate_file_hash(temp_path)
        file_size = os.path.getsize(temp_path)
        
        # Check for duplicates
        existing_file = File.query.filter_by(file_hash=file_hash, user_id=current_user.id).first()
        
        if existing_file:
            # Remove the temporary file
            os.remove(temp_path)
            flash(f'This file already exists in your cloud storage as "{existing_file.original_filename}"!', 'warning')
            return redirect(url_for('dashboard'))
        
        # Save file information to database
        new_file = File(
            filename=unique_filename,
            original_filename=original_filename,
            file_hash=file_hash,
            file_size=file_size,
            user_id=current_user.id,
            category=categorize_filename(original_filename)
        )
        
        db.session.add(new_file)
        db.session.commit()
        
        flash(f'File "{original_filename}" uploaded successfully!', 'success')
    else:
        flash('Invalid file type! Allowed types: txt, pdf, png, jpg, jpeg, gif, doc, docx, xls, xlsx, zip, mp3, mp4', 'danger')
    
    return redirect(url_for('dashboard'))

@app.route('/download/<int:file_id>')
@login_required
def download_file(file_id):
    file = File.query.get_or_404(file_id)
    
    # Security check - ensure user owns the file
    if file.user_id != current_user.id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('dashboard'))
    
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True, download_name=file.original_filename)
    else:
        flash('File not found!', 'danger')
        return redirect(url_for('dashboard'))

@app.route('/delete/<int:file_id>')
@login_required
def delete_file(file_id):
    file = File.query.get_or_404(file_id)
    
    # Security check - ensure user owns the file
    if file.user_id != current_user.id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('dashboard'))
    
    # Soft delete - mark as deleted instead of removing
    file.is_deleted = True
    file.deleted_at = datetime.utcnow()
    
    # Deactivate all share links for this file
    SharedLink.query.filter_by(file_id=file_id, is_active=True).update({'is_active': False})
    
    db.session.commit()
    
    flash(f'File "{file.original_filename}" moved to trash! You can restore it within 30 days.', 'info')
    return redirect(url_for('dashboard'))

def format_file_size(size):
    """Convert file size to human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} TB"

@app.template_filter('filesize')
def filesize_filter(size):
    return format_file_size(size)

def generate_share_token():
    """Generate a unique share token"""
    alphabet = string.ascii_letters + string.digits
    while True:
        token = ''.join(secrets.choice(alphabet) for _ in range(16))
        # Check if token already exists
        if not SharedLink.query.filter_by(token=token).first():
            return token

@app.route('/share/<int:file_id>', methods=['POST'])
@login_required
def share_file(file_id):
    file = File.query.get_or_404(file_id)
    
    # Security check - ensure user owns the file
    if file.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Get sharing options from request
    expires_in_hours = request.json.get('expires_in', 24)  # Default 24 hours
    max_downloads = request.json.get('max_downloads', None)
    password = request.json.get('password')
    allow_download = request.json.get('allow_download', True)
    
    # Check if there's an existing active share link
    existing_link = SharedLink.query.filter_by(
        file_id=file_id,
        is_active=True
    ).first()
    
    if existing_link:
        # Update existing link
        expires_at = datetime.utcnow() + timedelta(hours=expires_in_hours) if expires_in_hours else None
        existing_link.expires_at = expires_at
        existing_link.max_downloads = max_downloads
        existing_link.allow_download = bool(allow_download)
        # Update password (allow clearing by sending empty value)
        if password is not None:
            existing_link.password_hash = generate_password_hash(password, method='pbkdf2:sha256') if password else None
        db.session.commit()
        share_url = url_for('view_shared_file', token=existing_link.token, _external=True)
    else:
        # Create new share link
        token = generate_share_token()
        expires_at = datetime.utcnow() + timedelta(hours=expires_in_hours) if expires_in_hours else None
        
        share_link = SharedLink(
            token=token,
            file_id=file_id,
            expires_at=expires_at,
            max_downloads=max_downloads,
            password_hash=generate_password_hash(password, method='pbkdf2:sha256') if password else None,
            allow_download=bool(allow_download)
        )
        
        db.session.add(share_link)
        db.session.commit()
        
        share_url = url_for('view_shared_file', token=token, _external=True)
    
    return jsonify({
        'success': True,
        'share_url': share_url,
        'expires_at': expires_at.isoformat() if expires_at else None,
        'max_downloads': max_downloads
    })

@app.route('/share/<token>')
def view_shared_file(token):
    share_link = SharedLink.query.filter_by(token=token, is_active=True).first_or_404()
    
    # Check if link has expired
    if share_link.expires_at and share_link.expires_at < datetime.utcnow():
        share_link.is_active = False
        db.session.commit()
        flash('This share link has expired!', 'danger')
        return render_template('share_expired.html'), 410
    
    # Check download limit
    if share_link.max_downloads and share_link.download_count >= share_link.max_downloads:
        share_link.is_active = False
        db.session.commit()
        flash('This share link has reached its download limit!', 'danger')
        return render_template('share_expired.html'), 410
    
    file = share_link.file
    owner = User.query.get(file.user_id)
    
    requires_password = bool(share_link.password_hash)
    is_verified = session.get(f'share_verified_{token}', False)
    return render_template('shared_file.html', 
                          file=file, 
                          share_link=share_link, 
                          owner=owner,
                          token=token,
                          requires_password=requires_password,
                          is_verified=is_verified)

@app.route('/share/<token>/download')
def download_shared_file(token):
    share_link = SharedLink.query.filter_by(token=token, is_active=True).first_or_404()
    
    # Check if link has expired
    if share_link.expires_at and share_link.expires_at < datetime.utcnow():
        share_link.is_active = False
        db.session.commit()
        flash('This share link has expired!', 'danger')
        return redirect(url_for('index'))
    
    # Check download limit
    if share_link.max_downloads and share_link.download_count >= share_link.max_downloads:
        share_link.is_active = False
        db.session.commit()
        flash('This share link has reached its download limit!', 'danger')
        return redirect(url_for('index'))
    
    # Check password requirement
    if share_link.password_hash:
        if not session.get(f'share_verified_{token}', False):
            flash('Password required to download this file.', 'warning')
            return redirect(url_for('view_shared_file', token=token))
    # Check permission
    if not share_link.allow_download:
        flash('Downloads are disabled for this shared link.', 'danger')
        return redirect(url_for('view_shared_file', token=token))
    
    file = share_link.file
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    
    if os.path.exists(file_path):
        # Increment download count
        share_link.download_count += 1
        
        # Check if this was the last allowed download
        if share_link.max_downloads and share_link.download_count >= share_link.max_downloads:
            share_link.is_active = False
        
        db.session.commit()
        
        return send_file(file_path, as_attachment=True, download_name=file.original_filename)
    else:
        flash('File not found!', 'danger')
        return redirect(url_for('index'))

@app.route('/share/<token>/verify', methods=['POST'])
def verify_shared_password(token):
    share_link = SharedLink.query.filter_by(token=token, is_active=True).first_or_404()
    # If no password is set, mark as verified implicitly
    if not share_link.password_hash:
        session[f'share_verified_{token}'] = True
        return redirect(url_for('view_shared_file', token=token))
    
    supplied_password = request.form.get('password')
    if not supplied_password:
        flash('Please enter the password.', 'danger')
        return redirect(url_for('view_shared_file', token=token))
    
    if check_password_hash(share_link.password_hash, supplied_password):
        session[f'share_verified_{token}'] = True
        return redirect(url_for('view_shared_file', token=token))
    else:
        flash('Incorrect password. Please try again.', 'danger')
        return redirect(url_for('view_shared_file', token=token))

@app.route('/rename/<int:file_id>', methods=['POST'])
@login_required
def rename_file(file_id):
    file = File.query.get_or_404(file_id)
    # Security check - ensure user owns the file
    if file.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    data = request.get_json(silent=True) or {}
    new_name = data.get('new_name', '').strip()
    if not new_name:
        return jsonify({'error': 'New name is required'}), 400
    
    # Preserve extension if user omitted it
    name, ext = os.path.splitext(file.original_filename)
    if not os.path.splitext(new_name)[1]:
        new_name = f"{new_name}{ext}"
    
    file.original_filename = secure_filename(new_name)
    db.session.commit()
    return jsonify({'success': True, 'new_name': file.original_filename})

@app.route('/restore/<int:file_id>')
@login_required
def restore_file(file_id):
    file = File.query.get_or_404(file_id)
    
    # Security check - ensure user owns the file
    if file.user_id != current_user.id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('dashboard'))
    
    # Check if file is actually deleted
    if not file.is_deleted:
        flash('File is not in trash!', 'warning')
        return redirect(url_for('dashboard'))
    
    # Check if file is within 30-day restore period
    if file.deleted_at:
        days_since_deletion = (datetime.utcnow() - file.deleted_at).days
        if days_since_deletion > 30:
            flash('File cannot be restored - 30-day limit exceeded!', 'danger')
            return redirect(url_for('dashboard', trash='true'))
    
    # Restore the file
    file.is_deleted = False
    file.deleted_at = None
    db.session.commit()
    
    flash(f'File "{file.original_filename}" restored successfully!', 'success')
    return redirect(url_for('dashboard', trash='true'))

@app.route('/permanent_delete/<int:file_id>')
@login_required
def permanent_delete_file(file_id):
    file = File.query.get_or_404(file_id)
    
    # Security check - ensure user owns the file
    if file.user_id != current_user.id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('dashboard'))
    
    # Check if file is actually deleted
    if not file.is_deleted:
        flash('File is not in trash!', 'warning')
        return redirect(url_for('dashboard'))
    
    # Delete physical file
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
    if os.path.exists(file_path):
        os.remove(file_path)
    
    # Delete database record
    db.session.delete(file)
    db.session.commit()
    
    flash(f'File "{file.original_filename}" permanently deleted!', 'warning')
    return redirect(url_for('dashboard', trash='true'))

def cleanup_expired_files():
    """Clean up files that have been in trash for more than 30 days"""
    thirty_days_ago = datetime.utcnow() - timedelta(days=30)
    expired_files = File.query.filter(
        File.is_deleted == True,
        File.deleted_at < thirty_days_ago
    ).all()
    
    for file in expired_files:
        # Delete physical file
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        if os.path.exists(file_path):
            os.remove(file_path)
        
        # Delete database record
        db.session.delete(file)
    
    if expired_files:
        db.session.commit()
        print(f"Cleaned up {len(expired_files)} expired files from trash")

@app.route('/files/<int:file_id>/versions', methods=['GET'])
@login_required
def list_versions(file_id):
    file = File.query.get_or_404(file_id)
    if file.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    versions = FileVersion.query.filter_by(file_id=file_id).order_by(FileVersion.version_number.desc()).all()
    return jsonify({'versions': [
        {
            'id': v.id,
            'version_number': v.version_number,
            'original_filename': v.original_filename,
            'file_size': v.file_size,
            'created_at': v.created_at.isoformat()
        } for v in versions
    ]})

@app.route('/files/<int:file_id>/versions', methods=['POST'])
@login_required
def upload_new_version(file_id):
    file = File.query.get_or_404(file_id)
    if file.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    new_file = request.files['file']
    if new_file.filename == '':
        return jsonify({'error': 'No file provided'}), 400
    if not allowed_file(new_file.filename):
        return jsonify({'error': 'Invalid file type'}), 400
    # Save uploaded temp
    original_filename = new_file.filename
    filename = secure_filename(new_file.filename)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    name, ext = os.path.splitext(filename)
    unique_filename = f"{name}_{timestamp}_{current_user.id}{ext}"
    temp_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
    new_file.save(temp_path)
    file_hash = calculate_file_hash(temp_path)
    file_size = os.path.getsize(temp_path)
    # Create version from current file state
    last_version = FileVersion.query.filter_by(file_id=file_id).order_by(FileVersion.version_number.desc()).first()
    next_version_number = (last_version.version_number + 1) if last_version else 1
    version = FileVersion(
        file_id=file_id,
        version_number=next_version_number,
        filename=file.filename,
        original_filename=file.original_filename,
        file_hash=file.file_hash,
        file_size=file.file_size,
    )
    db.session.add(version)
    # Replace current file metadata with new one
    file.filename = unique_filename
    file.original_filename = original_filename
    file.file_hash = file_hash
    file.file_size = file_size
    file.upload_date = datetime.utcnow()
    file.category = categorize_filename(original_filename)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/files/<int:file_id>/versions/<int:version_id>/download')
@login_required
def download_version(file_id, version_id):
    file = File.query.get_or_404(file_id)
    if file.user_id != current_user.id:
        flash('Unauthorized access!', 'danger')
        return redirect(url_for('dashboard'))
    version = FileVersion.query.filter_by(id=version_id, file_id=file_id).first_or_404()
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], version.filename)
    if os.path.exists(file_path):
        return send_file(file_path, as_attachment=True, download_name=version.original_filename)
    else:
        flash('Version file not found!', 'danger')
        return redirect(url_for('dashboard'))

@app.route('/files/<int:file_id>/versions/<int:version_id>/revert', methods=['POST'])
@login_required
def revert_version(file_id, version_id):
    file = File.query.get_or_404(file_id)
    if file.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    version = FileVersion.query.filter_by(id=version_id, file_id=file_id).first_or_404()
    # Save current as a new version before reverting
    last_version = FileVersion.query.filter_by(file_id=file_id).order_by(FileVersion.version_number.desc()).first()
    next_version_number = (last_version.version_number + 1) if last_version else 1
    current_snapshot = FileVersion(
        file_id=file_id,
        version_number=next_version_number,
        filename=file.filename,
        original_filename=file.original_filename,
        file_hash=file.file_hash,
        file_size=file.file_size,
    )
    db.session.add(current_snapshot)
    # Revert fields
    file.filename = version.filename
    file.original_filename = version.original_filename
    file.file_hash = version.file_hash
    file.file_size = version.file_size
    file.upload_date = datetime.utcnow()
    file.category = categorize_filename(version.original_filename)
    db.session.commit()
    return jsonify({'success': True})

@app.route('/revoke_share/<int:file_id>', methods=['POST'])
@login_required
def revoke_share(file_id):
    file = File.query.get_or_404(file_id)
    
    # Security check - ensure user owns the file
    if file.user_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    # Deactivate all share links for this file
    SharedLink.query.filter_by(file_id=file_id, is_active=True).update({'is_active': False})
    db.session.commit()
    
    return jsonify({'success': True, 'message': 'Share link revoked successfully'})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        # Lightweight schema guard: ensure new columns exist (SQLite tolerant)
        try:
            # Check if password_hash column exists; if not, add it
            inspector = db.inspect(db.engine)
            columns = [c['name'] for c in inspector.get_columns('shared_link')]
            if 'password_hash' not in columns:
                db.session.execute(db.text('ALTER TABLE shared_link ADD COLUMN password_hash VARCHAR(200)'))
                db.session.commit()
            if 'allow_download' not in columns:
                db.session.execute(db.text('ALTER TABLE shared_link ADD COLUMN allow_download BOOLEAN DEFAULT 1'))
                db.session.commit()
            # Ensure File.category exists
            file_columns = [c['name'] for c in inspector.get_columns('file')]
            if 'category' not in file_columns:
                db.session.execute(db.text('ALTER TABLE file ADD COLUMN category VARCHAR(50)'))
                db.session.commit()
                # Backfill existing rows
                for f in File.query.all():
                    f.category = categorize_filename(f.original_filename)
                db.session.commit()
            # Ensure File.is_deleted and deleted_at exist
            if 'is_deleted' not in file_columns:
                db.session.execute(db.text('ALTER TABLE file ADD COLUMN is_deleted BOOLEAN DEFAULT 0'))
                db.session.commit()
            if 'deleted_at' not in file_columns:
                db.session.execute(db.text('ALTER TABLE file ADD COLUMN deleted_at DATETIME'))
                db.session.commit()
            # Create FileVersion table
            try:
                db.session.execute(db.text('SELECT 1 FROM file_version LIMIT 1'))
            except Exception:
                db.session.execute(db.text('''
                    CREATE TABLE IF NOT EXISTS file_version (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        file_id INTEGER NOT NULL,
                        version_number INTEGER NOT NULL,
                        filename VARCHAR(255) NOT NULL,
                        original_filename VARCHAR(255) NOT NULL,
                        file_hash VARCHAR(64) NOT NULL,
                        file_size INTEGER,
                        created_at DATETIME,
                        FOREIGN KEY(file_id) REFERENCES file(id)
                    )
                '''))
                db.session.commit()
        except Exception:
            # Ignore if not supported or already exists
            pass
        
        # Run cleanup on startup
        cleanup_expired_files()
    app.run(debug=True)
