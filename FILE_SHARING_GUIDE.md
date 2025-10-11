# File Sharing Feature Guide

## Overview
The file sharing feature allows users to share their uploaded files with others through secure, temporary links without requiring recipients to have an account.

## How to Use

### For File Owners

1. **Generate a Share Link**
   - Click the blue "Share" button next to any file in your dashboard
   - Configure sharing options:
     - **Expiration Time**: Choose when the link expires (1 hour to never)
     - **Download Limit**: Set maximum number of downloads (optional)
   - Click "Generate Share Link"
   - Copy the generated link using the "Copy" button

2. **Share the Link**
   - Send the copied link to anyone you want to share the file with
   - Recipients don't need an account to download

3. **Revoke Access**
   - Open the share modal for the file
   - Click "Revoke Share Link" to immediately disable access

### For Recipients

1. **Access Shared File**
   - Open the share link in any browser
   - View file details including:
     - File name and size
     - Who shared it
     - When it expires
     - Download limits (if any)

2. **Download the File**
   - Click the "Download File" button
   - File will download to your device

## Security Features

- **Unique Tokens**: Each share link has a cryptographically secure random token
- **Expiration Control**: Links can expire after a set time
- **Download Limits**: Restrict how many times a file can be downloaded
- **Instant Revocation**: File owners can revoke links at any time
- **Owner Verification**: Only file owners can create/revoke share links for their files

## Share Link Options

| Option | Description | Values |
|--------|-------------|---------|
| Expiration Time | When the link becomes invalid | 1 Hour, 24 Hours, 3 Days, 1 Week, Never |
| Download Limit | Max number of downloads | Any number (leave empty for unlimited) |

## Technical Details

### Share Link Format
```
http://your-domain.com/share/[16-character-token]
```

### API Endpoints

- `POST /share/<file_id>` - Create/update share link
- `GET /share/<token>` - View shared file page
- `GET /share/<token>/download` - Download shared file
- `POST /revoke_share/<file_id>` - Revoke all share links for a file

### Database Schema

The `SharedLink` table stores:
- `token`: Unique identifier for the share
- `file_id`: Reference to the shared file
- `created_at`: When the link was created
- `expires_at`: When the link expires (nullable)
- `download_count`: Number of times downloaded
- `max_downloads`: Maximum allowed downloads (nullable)
- `is_active`: Whether the link is currently valid

## Limitations

- Maximum file size: 16MB (as per existing upload limit)
- One active share link per file (creating a new one updates the existing)
- Expired links cannot be reactivated

## Future Enhancements

Potential improvements for the file sharing feature:
- Password protection for share links
- Email notifications when files are downloaded
- Analytics dashboard for shared files
- Bulk sharing of multiple files
- Custom share link aliases
- QR code generation for mobile sharing