# 🌩️ Cloud File Storage

A modern, feature-rich cloud file storage application built with Flask, featuring secure file management, sharing capabilities, versioning, and a beautiful user interface.

## ✨ Features

### 🔐 **User Authentication & Security**
- User registration and login system
- Secure password hashing with PBKDF2
- Session management with Flask-Login
- User-specific file isolation

### 📁 **File Management**
- **Upload Files**: Support for multiple file types (txt, pdf, png, jpg, jpeg, gif, doc, docx, xls, xlsx, zip, mp3, mp4)
- **File Size Limit**: 16MB maximum file size
- **Duplicate Detection**: SHA256 hash-based duplicate prevention
- **Auto-Categorization**: Automatic file categorization by type (Images, Documents, Audio, Video, Archives, Others)
- **File Rename**: Inline file renaming with Enter/Escape support
- **File Download**: Secure file download with ownership verification

### 🗑️ **Trash & Restore System**
- **Soft Delete**: Files moved to trash instead of permanent deletion
- **30-Day Grace Period**: Files can be restored within 30 days
- **Automatic Cleanup**: Expired files automatically removed after 30 days
- **Restore Functionality**: One-click file restoration
- **Permanent Delete**: Option to permanently delete from trash
- **Expiration Warnings**: Visual alerts for files approaching 30-day limit

### 🔗 **Advanced Sharing**
- **Share Links**: Generate secure, time-limited share links
- **Password Protection**: Optional password protection for shared files
- **Download Permissions**: Control whether shared files can be downloaded
- **Expiration Control**: Set custom expiration times (1 hour, 24 hours, 3 days, 1 week, or never)
- **Download Limits**: Set maximum download counts
- **Share Link Management**: Revoke share links anytime
- **QR Code Ready**: Share links compatible with QR code generation

### 📊 **File Versioning**
- **Version History**: Complete version history for all files
- **Upload New Versions**: Create new versions while preserving history
- **Version Download**: Download any specific version
- **Version Revert**: Revert to any previous version
- **Version Management**: View, download, and manage all file versions

### 🎨 **Modern UI/UX**
- **Responsive Design**: Works perfectly on desktop and mobile
- **Glass Morphism**: Modern glassmorphism design with backdrop blur
- **Animated Gradients**: Beautiful animated background gradients
- **File Type Icons**: Color-coded icons for different file types
- **Hover Effects**: Smooth animations and micro-interactions
- **Loading States**: Professional loading indicators
- **Toast Notifications**: Smart notification system
- **Dark/Light Theme**: Adaptive color scheme

### 📈 **Analytics & Statistics**
- **Storage Statistics**: Total files, storage used, and security status
- **Download Tracking**: Track download counts for shared files
- **File Categories**: Organized file management by categories
- **Search & Filter**: Category-based file filtering

## 🚀 Installation

### Prerequisites
- Python 3.7+
- pip (Python package installer)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd cloud_file_handler
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the application**
   - Open your browser and go to `http://localhost:5000`
   - Register a new account or login

## 📋 Requirements

```
Flask==2.3.3
Flask-SQLAlchemy==3.0.5
Flask-Login==0.6.3
Werkzeug==2.3.7
```

## 🗂️ Project Structure

```
cloud_file_handler/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── instance/
│   └── cloud_files.db    # SQLite database
├── static/
│   ├── css/
│   │   └── style.css     # Custom CSS styles
│   └── uploads/          # File storage directory
└── templates/
    ├── base.html         # Base template
    ├── index.html        # Home page
    ├── login.html        # Login page
    ├── register.html     # Registration page
    ├── dashboard.html    # Main dashboard
    ├── shared_file.html  # Shared file view
    └── share_expired.html # Expired share page
```

## 🎯 Usage Guide

### Getting Started
1. **Register**: Create a new account with username, email, and password
2. **Login**: Access your personal dashboard
3. **Upload**: Drag and drop or select files to upload
4. **Organize**: Files are automatically categorized by type

### File Management
- **Upload**: Click "Upload File" or drag files to the upload area
- **Rename**: Click the pencil icon next to any file name
- **Download**: Click the download button to save files locally
- **Delete**: Click trash icon to move files to trash (30-day grace period)

### Sharing Files
1. Click the share button (📤) next to any file
2. Configure sharing options:
   - **Expiration**: Set how long the link remains active
   - **Download Limit**: Set maximum number of downloads
   - **Password**: Add optional password protection
   - **Download Permission**: Allow or disable downloads
3. Copy the generated share link
4. Share with others or generate QR codes

### File Versioning
1. Click the versions button (🕒) next to any file
2. **View Versions**: See complete version history
3. **Upload New Version**: Add updated versions while preserving history
4. **Download Version**: Download any specific version
5. **Revert**: Restore any previous version

### Trash Management
1. Click "View Trash" to see deleted files
2. **Restore**: Click the restore button to recover files
3. **Permanent Delete**: Click the permanent delete button to remove forever
4. **Automatic Cleanup**: Files older than 30 days are automatically removed

## 🔧 Configuration

### Environment Variables
- `SECRET_KEY`: Flask secret key for sessions (change in production)
- `MAX_CONTENT_LENGTH`: Maximum file upload size (default: 16MB)
- `UPLOAD_FOLDER`: Directory for file storage (default: static/uploads)

### Database
- Uses SQLite by default (cloud_files.db)
- Automatic migrations on startup
- Supports PostgreSQL, MySQL with configuration changes

## 🛡️ Security Features

- **Password Hashing**: PBKDF2 with SHA256
- **File Validation**: Strict file type and size validation
- **Ownership Verification**: All operations verify user ownership
- **Secure Filenames**: Automatic filename sanitization
- **Session Security**: Secure session management
- **CSRF Protection**: Built-in CSRF protection (can be enabled)

## 🎨 UI/UX Features

### Design Elements
- **Glass Morphism**: Modern translucent design
- **Gradient Backgrounds**: Animated color gradients
- **Smooth Animations**: CSS transitions and hover effects
- **Responsive Layout**: Mobile-first design approach
- **Color-Coded Categories**: Visual file type identification

### User Experience
- **Intuitive Navigation**: Clear menu structure
- **Visual Feedback**: Loading states and progress indicators
- **Smart Notifications**: Auto-dismissing toast messages
- **Keyboard Shortcuts**: Enter/Escape for inline editing
- **Drag & Drop**: File upload with drag and drop support

## 📱 Mobile Support

- **Responsive Design**: Optimized for all screen sizes
- **Touch-Friendly**: Large buttons and touch targets
- **Mobile Navigation**: Collapsible navigation menu
- **Mobile Upload**: Touch-optimized file selection

## 🔄 API Endpoints

### Authentication
- `GET /` - Home page
- `GET /login` - Login page
- `POST /login` - User login
- `GET /register` - Registration page
- `POST /register` - User registration
- `GET /logout` - User logout

### File Management
- `GET /dashboard` - Main dashboard
- `POST /upload` - File upload
- `GET /download/<file_id>` - File download
- `POST /rename/<file_id>` - Rename file
- `GET /delete/<file_id>` - Move to trash
- `GET /restore/<file_id>` - Restore from trash
- `GET /permanent_delete/<file_id>` - Permanent delete

### Sharing
- `POST /share/<file_id>` - Create share link
- `GET /share/<token>` - View shared file
- `GET /share/<token>/download` - Download shared file
- `POST /share/<token>/verify` - Verify share password
- `POST /revoke_share/<file_id>` - Revoke share link

### Versioning
- `GET /files/<file_id>/versions` - List versions
- `POST /files/<file_id>/versions` - Upload new version
- `GET /files/<file_id>/versions/<version_id>/download` - Download version
- `POST /files/<file_id>/versions/<version_id>/revert` - Revert to version

## 🚀 Deployment

### Production Setup
1. **Environment Variables**
   ```bash
   export FLASK_ENV=production
   export SECRET_KEY=your-secret-key-here
   ```

2. **Database Migration**
   ```bash
   python -c "from app import app, db; app.app_context().run(lambda: db.create_all())"
   ```

3. **Web Server**
   - Use Gunicorn or uWSGI for production
   - Configure reverse proxy with Nginx
   - Enable HTTPS with SSL certificates

### Docker Deployment
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support, email your-email@example.com or create an issue in the repository.

## 🔮 Future Enhancements

- [ ] **Cloud Storage Integration**: AWS S3, Google Drive, Dropbox
- [ ] **Advanced Search**: Full-text search and filtering
- [ ] **Collaboration**: Real-time file collaboration
- [ ] **API Documentation**: Swagger/OpenAPI documentation
- [ ] **Mobile App**: Native mobile applications
- [ ] **Advanced Analytics**: Detailed usage analytics
- [ ] **Backup System**: Automated backup and recovery
- [ ] **Multi-language Support**: Internationalization

---

**Built with ❤️ using Flask, Bootstrap, and modern web technologies.**

