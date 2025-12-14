from app import app, db, Plan
import json

with app.app_context():
    # Update Basic Plan - Only features that are actually implemented
    basic = Plan.query.filter_by(name='Basic').first()
    if basic:
        basic.features = json.dumps([
            '50GB Cloud Storage',
            'File Upload & Download',
            'File Sharing Links',
            'File Versioning (Upload & Download)',
            '30-Day Trash Recovery',
            'Auto File Categorization'
        ])
        print("✓ Updated Basic plan features")
    
    # Update Pro Plan - All implemented features
    pro = Plan.query.filter_by(name='Pro').first()
    if pro:
        pro.features = json.dumps([
            '100GB Cloud Storage',
            'File Upload & Download',
            'File Sharing Links',
            'File Versioning (Upload & Download)',
            'Password-Protected Shares',
            'Download Limits on Shares',
            'Share Link Expiration Control',
            '30-Day Trash Recovery',
            'Auto File Categorization'
        ])
        print("✓ Updated Pro plan features")
    
    # Update Enterprise Plan - All implemented features
    enterprise = Plan.query.filter_by(name='Enterprise').first()
    if enterprise:
        enterprise.features = json.dumps([
            '1TB Cloud Storage',
            'File Upload & Download',
            'File Sharing Links',
            'Unlimited File Versions',
            'File Version Revert',
            'Password-Protected Shares',
            'Download Limits on Shares',
            'Share Link Expiration Control',
            'Download Permission Control',
            '30-Day Trash Recovery',
            'Auto File Categorization'
        ])
        print("✓ Updated Enterprise plan features")
    
    db.session.commit()
    print("\n✅ All plan features updated successfully!")
    print("\nNote: All listed features are actually implemented in the codebase.")

