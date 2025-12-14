from app import app, db, User
from werkzeug.security import generate_password_hash
from sqlalchemy import inspect

email = "admin@example.com"
username = "admin"
password = "Admin@123!"

with app.app_context():
    # Ensure is_admin column exists
    try:
        inspector = db.inspect(db.engine)
        columns = [c['name'] for c in inspector.get_columns('user')]
        if 'is_admin' not in columns:
            print("Adding is_admin column to user table...")
            db.session.execute(db.text('ALTER TABLE user ADD COLUMN is_admin BOOLEAN DEFAULT 0'))
            db.session.commit()
            print("Column added successfully!")
    except Exception as e:
        print(f"Note: {e}")
    
    # Create or update admin user
    user = User.query.filter_by(email=email).first()
    if not user:
        # Check if username exists
        existing_username = User.query.filter_by(username=username).first()
        if existing_username:
            # Update existing user with admin@example.com email
            print(f"Username '{username}' already exists. Updating that user to admin...")
            existing_username.email = email
            existing_username.is_admin = True
            existing_username.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
            db.session.commit()
            user = existing_username
            print(f"✓ Existing user updated to admin successfully!")
        else:
            user = User(
                username=username,
                email=email,
                password_hash=generate_password_hash(password, method='pbkdf2:sha256'),
                is_admin=True
            )
            db.session.add(user)
            db.session.commit()
            print(f"✓ Admin user created successfully!")
    else:
        user.is_admin = True
        user.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
        db.session.commit()
        print(f"✓ Admin user updated successfully!")
    
    # Verify admin was created
    verify_user = User.query.filter_by(email=email).first()
    if verify_user and verify_user.is_admin:
        print(f"\n{'='*50}")
        print(f"Admin Login Credentials:")
        print(f"{'='*50}")
        print(f"Email/Username: {email}")
        print(f"Username: {verify_user.username}")
        print(f"Password: {password}")
        print(f"Admin Status: {verify_user.is_admin}")
        print(f"{'='*50}")
        print(f"\n✓ You can now login with these credentials!")
        print(f"✓ After login, you'll see the 'Admin' link in the navbar")
    else:
        print("\n✗ ERROR: Admin account was not created properly!")

