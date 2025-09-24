# 📰 MongoDB Atlas RSS Reader

A modern, web-based RSS feed reader with **historical archiving** that solves the common problem of RSS feeds only keeping the latest 20 items. Built with Flask, MongoDB Atlas, and automatic background processing.

## 🎯 Problem Solved

**Traditional RSS Problem**: RSS feeds typically only maintain the last 20 items, causing older articles to disappear when feeds update.

**Our Solution**: Automatic background archiving to MongoDB Atlas that captures articles before they disappear from RSS feeds, creating a permanent, searchable archive.

## ✨ Key Features

### 📚 **Historical RSS Archiving**
- **Automatic Background Collection**: Hourly refresh captures new articles before they disappear
- **Persistent Cloud Storage**: MongoDB Atlas ensures your articles are never lost
- **Duplicate Prevention**: Smart deduplication prevents storing the same article twice
- **Complete Article History**: Build a comprehensive archive over time

### ⚙️ **Feed Management System**
- **Web-Based Feed Management**: Add, remove, and organize feeds through modern interface
- **Feed Metadata**: Add custom titles and descriptions to organize your sources
- **Feed Health Monitoring**: Track last fetch times and error counts
- **Status Tracking**: Monitor feed activity and troubleshoot issues

### 🌐 **Modern Web Interface**
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- **Real-Time Updates**: Interface updates immediately with new content
- **Advanced Filtering**: Hide/show read items, search through archives
- **Modal Feed Management**: Professional interface for managing RSS sources

### 🤖 **Smart Features**
- **AI-Powered Summaries**: Generate article summaries using AI (when available)
- **Full Article Content**: Display complete article text when available in feeds
- **Read Status Tracking**: Mark articles as read/unread with persistent storage  
- **Statistics Dashboard**: Track total articles, unread counts, and feed health

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Browser   │◄──►│  Flask Web App  │◄──►│ MongoDB Atlas   │
│                 │    │                 │    │                 │
│ • Modern UI     │    │ • Feed Management│    │ • Article Archive│
│ • Feed Management│    │ • API Endpoints │    │ • Feed URLs     │
│ • Article View  │    │ • Background Jobs│    │ • Read Status   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                    ┌─────────────────┐
                    │   Scheduler     │
                    │                 │
                    │ • Hourly Refresh│
                    │ • Auto Archive  │
                    │ • Error Handling│
                    └─────────────────┘
```

## 🚀 Quick Start

### 1. **Prerequisites**
- Python 3.7+
- MongoDB Atlas account (free tier available)

### 2. **Installation**
```bash
# Clone the repository
git clone <your-repo-url>
cd pythonRss

# Install dependencies
pip install -r requirements.txt
```

### 3. **MongoDB Atlas Setup**
Follow the detailed guide in [`MONGODB_SETUP.md`](MONGODB_SETUP.md) to:
- Create a free MongoDB Atlas cluster
- Configure database access
- Get your connection string

### 4. **Environment Configuration**
```bash
# Copy the environment template
cp .env.example .env

# Edit .env with your MongoDB Atlas connection string
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/
DATABASE_NAME=rss_archive
```

### 5. **Test Database Connection**
```bash
python test_mongodb.py
```

### 6. **Start the Application**
```bash
python app.py
```

Open your browser to `http://localhost:5000`

## 📖 Usage Guide

### **Adding RSS Feeds**

#### Quick Add (Main Interface):
1. Enter RSS feed URL in the input field
2. Click "➕ Add Feed" or press Enter
3. System validates and imports articles automatically

#### Advanced Add (Feed Management):
1. Click "⚙️ Manage Feeds" button
2. Fill in URL, custom title, and description
3. Click "➕ Add Feed"
4. View all feeds with status information

### **Managing Articles**
- **Mark as Read/Unread**: Click status buttons on each article
- **Open Articles**: Click titles to open in new tab
- **View Full Content**: Click "📄 Show Content" for complete article text
- **Generate Summaries**: Click "🤖 Generate Summary" for AI-powered summaries
- **Filter Articles**: Use "👁️ Hide read items" checkbox

### **Feed Management**
- **View All Feeds**: Access through "⚙️ Manage Feeds" modal
- **Monitor Health**: See last fetch times and error counts
- **Remove Feeds**: Click "🗑️ Remove" (keeps existing articles)
- **Feed Status**: Track active/inactive feeds and error states

## 🔄 Automatic Background Processing

### **Hourly Refresh Schedule**
- **Automatic Discovery**: Fetches new articles from all active feeds every hour
- **Smart Processing**: Only processes feeds that are marked as active
- **Error Handling**: Failed feeds don't stop processing of other feeds
- **Immediate Start**: Initial refresh runs 5 seconds after app startup

### **Data Management**  
- **Duplicate Prevention**: Uses content hashing to prevent duplicate articles
- **Storage Optimization**: Efficient indexing for fast queries
- **Status Tracking**: Updates feed fetch times and error counts
- **Historical Preservation**: Never deletes articles, builds permanent archive

## 📁 Project Structure

```
pythonRss/
├── app.py                 # Flask web application & scheduler
├── database.py            # MongoDB Atlas operations
├── templates/
│   └── index.html        # Modern web interface
├── requirements.txt       # Python dependencies
├── .env                  # Environment configuration
├── test_mongodb.py       # Database connection testing
├── MONGODB_SETUP.md      # Database setup guide
└── README.md             # This file
```

## 🛠️ Configuration

### **Environment Variables (.env)**
```bash
# MongoDB Atlas connection (required)
MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/

# Database name (optional, defaults to 'rss_archive')
DATABASE_NAME=rss_archive
```

### **Default Feeds**
The application initializes with a default feed:
- **Brazil Journal**: https://braziljournal.com/feed

## 📊 API Endpoints

### **Feed Management**
- `GET /api/feeds` - List all feeds with metadata
- `POST /api/feeds` - Add new feed with title/description
- `DELETE /api/feeds/<url>` - Remove feed (mark inactive)

### **Article Management**  
- `GET /api/items` - Get articles with filtering options
- `POST /api/mark_read` - Mark articles as read/unread
- `POST /api/generate_summary/<id>` - Generate AI summary

### **System Status**
- `GET /api/scheduler/status` - Background scheduler status
- `POST /api/refresh` - Manual feed refresh trigger

## 🔧 Advanced Features

### **AI Summarization**
- **Multiple Backends**: Supports Generative AI Hub SDK, Amazon Bedrock
- **Smart Fallback**: Uses extractive summarization when AI unavailable
- **On-Demand Generation**: Click button to generate summaries
- **Persistent Storage**: Summaries saved to database for reuse

### **Background Scheduler**
- **APScheduler Integration**: Robust job scheduling with error handling
- **Configurable Intervals**: Default 1-hour refresh (customizable)
- **Status Monitoring**: API endpoint to check scheduler health
- **Graceful Shutdown**: Proper cleanup when application stops

## 🚨 Troubleshooting

### **Common Issues**

**Database Connection Errors**:
- Verify MongoDB Atlas connection string in `.env`
- Check network connectivity and firewall settings
- Ensure database user has proper permissions

**Feed Addition Failures**:
- Verify RSS feed URL is valid and accessible
- Check feed contains valid RSS/XML content
- Review error messages for specific issues

**Scheduler Not Running**:
- Check `/api/scheduler/status` endpoint
- Review application logs for scheduler errors
- Ensure no port conflicts or permission issues

### **Debug Mode**
Run with debug mode for detailed error information:
```bash
FLASK_DEBUG=1 python app.py
```

## 🔮 Future Enhancements

Potential improvements for future versions:
- **Search Functionality**: Full-text search across article archive
- **Feed Categories**: Organize feeds into custom categories
- **Export Features**: Export articles to various formats
- **Analytics Dashboard**: Reading patterns and feed statistics
- **Dark Mode**: Alternative UI theme
- **Mobile App**: Native mobile application
- **Webhook Integration**: Real-time feed notifications

## 📄 License

This project is open source. Feel free to use, modify, and distribute.

## 🤝 Contributing

Contributions welcome! Please feel free to submit pull requests or report issues.

---

**Built with ❤️ using Flask, MongoDB Atlas, and modern web technologies.**

> **Note**: This RSS reader solves the fundamental limitation of RSS feeds by creating a permanent archive that grows over time, ensuring you never lose access to articles even after they disappear from the original RSS feeds.
