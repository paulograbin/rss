# MongoDB Atlas Setup Guide

This guide will help you set up MongoDB Atlas for your RSS Reader application.

## Step 1: Create MongoDB Atlas Account

1. Go to [MongoDB Atlas](https://cloud.mongodb.com)
2. Sign up for a free account or log in if you already have one
3. Create a new project (or use an existing one)

## Step 2: Create a Cluster

1. Click "Create a Cluster" or "Build a Database"
2. Choose the **FREE** tier (M0 Sandbox)
3. Select a cloud provider and region (any will work)
4. Give your cluster a name (e.g., `rss-reader-cluster`)
5. Click "Create Cluster"

## Step 3: Create Database User

1. In the Atlas dashboard, go to "Database Access" in the left sidebar
2. Click "Add New Database User"
3. Choose "Password" authentication
4. Create a username and secure password (write these down!)
5. Set database user privileges to "Read and write to any database"
6. Click "Add User"

## Step 4: Configure Network Access

1. Go to "Network Access" in the left sidebar
2. Click "Add IP Address"
3. For development, you can click "Allow Access from Anywhere" (0.0.0.0/0)
   - For production, add only specific IP addresses
4. Click "Confirm"

## Step 5: Get Connection String

1. Go back to "Database" in the sidebar
2. Click "Connect" on your cluster
3. Choose "Connect your application"
4. Select "Python" as the driver and version 3.6 or later
5. Copy the connection string (it looks like this):
   ```
   mongodb+srv://<username>:<password>@cluster0.abc12.mongodb.net/?retryWrites=true&w=majority
   ```

## Step 6: Update Your .env File

1. Open the `.env` file in your project
2. Replace the MONGODB_URI with your actual connection string
3. Make sure to:
   - Replace `<username>` with your database username
   - Replace `<password>` with your database password
   - Add `/rss_archive` before the `?` to specify the database name

Example:
```
MONGODB_URI=mongodb+srv://myuser:mypassword@cluster0.abc12.mongodb.net/rss_archive?retryWrites=true&w=majority
DATABASE_NAME=rss_archive
```

## Step 7: Test Connection

Run the test script to verify everything is working:

```bash
python test_mongodb.py
```

You should see:
```
🧪 Testing MongoDB Atlas connection...
✅ Successfully connected to MongoDB Atlas!
✅ Successfully added test feed item!
✅ Successfully retrieved X items from database
📊 Database statistics:
  Total items: X
  Unread items: X
📡 Available sources: Test Source
🎉 All MongoDB tests passed successfully!
```

## Step 8: Run Your RSS Reader

Once the test passes, you can run your RSS reader:

```bash
python app.py
```

Your RSS reader will now:
- Store all RSS items permanently in MongoDB Atlas
- Never lose articles when feeds update
- Build a complete historical archive
- Support searching and filtering across all historical data

## Troubleshooting

### Connection Timeout
- Check that your IP address is whitelisted in Network Access
- Verify your username and password are correct

### Authentication Failed
- Double-check your username and password in the connection string
- Make sure the database user has proper permissions

### Database Not Found
- The database will be created automatically when you first add data
- Make sure you have `/rss_archive` in your connection string

### SSL/TLS Errors
- Make sure your connection string includes `retryWrites=true&w=majority`
- Your system should support TLS 1.2+

## Security Notes

- Never commit your `.env` file to version control
- Use strong passwords for database users
- Consider restricting IP access for production deployments
- Regularly rotate database passwords

## What's Different Now?

Your RSS reader now uses MongoDB Atlas instead of local JSON files:

- **Historical Archive**: All articles are permanently stored
- **No Data Loss**: Articles don't disappear when feeds update
- **Scalable**: Can handle millions of articles
- **Fast Search**: Built-in indexing for quick queries
- **Cloud Backup**: Your data is automatically backed up
- **Collaborative**: Multiple instances can share the same database

Enjoy your new persistent RSS reader! 🎉
