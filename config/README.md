# Google Workspace Configuration

This directory contains configuration files for Google Workspace integration.

## Required Files (Not Included in Git)

### 1. `credentials_service.json`
Google Cloud Service Account credentials for server-to-server authentication.

**How to get it:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable APIs: Gmail API, Google Calendar API, Google Drive API
4. Go to "IAM & Admin" > "Service Accounts"
5. Create a service account
6. Create and download a JSON key
7. Rename to `credentials_service.json` and place in this folder

### 2. `credentials.json` (Optional)
OAuth 2.0 client credentials for user authentication.

**How to get it:**
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Go to "APIs & Services" > "Credentials"
3. Create "OAuth 2.0 Client ID" (Desktop application)
4. Download the JSON file
5. Rename to `credentials.json` and place in this folder

### 3. `token.pickle` (Auto-generated)
This file is automatically created after first OAuth authentication.
Do not create manually.

## Security Notes

⚠️ **NEVER commit these files to Git!**
- They contain sensitive credentials
- The `.gitignore` file excludes them automatically
- Use `.template` files as reference only

## Template Files

- `credentials_service.json.template` - Example structure for service account credentials
- Replace placeholder values with your actual credentials
