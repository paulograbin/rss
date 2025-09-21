# RSS Feed Reader

A web-based Python application for reading multiple RSS feeds with the ability to mark posts as read/unread.

## Features

- **Add Multiple RSS Feeds**: Enter any RSS feed URL to add it to your reader
- **Table View**: Display posts in a clean table format showing:
  - Source name
  - Post title
  - Published date and time
  - Read status
- **Mark as Read/Unread**: Click buttons to mark posts as read or unread
- **Hide Read Items**: Toggle to show/hide read posts
- **Open Links**: Click on titles or "Open Link" buttons to view articles in your browser
- **Refresh Feeds**: Update all feeds to get the latest posts
- **Real-time Counters**: See total posts and unread count at a glance
- **Persistent Storage**: Read status is automatically saved and restored between app sessions
- **Full Article Content**: View complete article content when available in RSS feeds
  - **Hidden by Default**: Content is hidden to keep the interface clean
  - **Toggle Visibility**: Click "📄 Show Content" to reveal full article text
  - **Smart Fallback**: Shows helpful message when full content isn't available in feed
  - **Scrollable Display**: Long articles are contained in scrollable sections
- **AI-Powered Summaries**: Generate article summaries using AI (requires AI libraries)
  - **On-demand Generation**: Click "🤖 Generate Summary" to create summaries
  - **Smart Fallback**: Uses extractive summarization when AI libraries aren't available
  - **Toggle Visibility**: Show/hide summaries as needed
- **Modern UI**: Clean, modern interface with emoji icons and professional styling

## Requirements

- Python 3.6+
- Required packages:
  - Flask
  - feedparser
  - requests

## Installation

1. Clone or download this project
2. Install dependencies:
   ```bash
   pip3 install -r requirements.txt
   ```
   Or install individually:
   ```bash
   pip3 install Flask feedparser requests
   ```

## Usage

1. **Start the web server**:
   ```bash
   python3 app.py
   ```
   The server will start on `http://127.0.0.1:5000`

2. **Open in your web browser**:
   - Navigate to `http://127.0.0.1:5000` or `http://localhost:5000`
   - The MacMagazine feed will load automatically

3. **Add RSS feeds**:
   - Enter a feed URL in the text field (e.g., `https://feeds.bbci.co.uk/news/rss.xml`)
   - Click "➕ Add Feed" or press Enter
   - Wait for the feed to load

4. **Manage posts**:
   - **Click on the title** to open the article in a new tab
   - **Click "✅ Mark as Read"** to mark posts as read
   - **Click "📖 Mark as Unread"** to mark posts as unread  
   - **Click "🌐 Open Link"** to open articles in a new tab
   - Use the **"👁️ Hide read items"** checkbox to filter the view
   - Click **"🔄 Refresh All"** to update all feeds

5. **View statistics**:
   - See total post count and unread count in the top right
   - Statistics update automatically as you mark items as read/unread

## Default Feed

The application automatically loads **MacMagazine** RSS feed on startup:
- **MacMagazine**: `https://macmagazine.com.br/feed/`

## Additional RSS Feeds

Here are some other popular RSS feeds you can add:

- **BBC News**: `https://feeds.bbci.co.uk/news/rss.xml`
- **CNN**: `https://rss.cnn.com/rss/edition.rss`
- **TechCrunch**: `https://techcrunch.com/feed/`
- **Reddit Programming**: `https://www.reddit.com/r/programming/.rss`
- **Hacker News**: `https://feeds.feedburner.com/oreilly/radar`

## Features in Detail

### Threading
The application uses background threads for fetching RSS feeds to prevent the UI from freezing during network operations.

### Data Storage
- Feed items are stored in memory during the session
- Read status is automatically saved to `rss_reader_data.json` file
- Persistent storage preserves read status between app sessions
- Data is saved immediately when items are marked as read/unread

### AI Summarization
- **Automatic Fallback**: Uses simple extractive summarization when AI libraries aren't available
- **On-demand Generation**: Click "🤖 Generate Summary" button to generate summaries
- **Smart Caching**: Generated summaries are cached for performance
- **Multiple Backends**: Supports Generative AI Hub SDK, LangChain, and fallback methods
- **Error Handling**: Graceful degradation when AI services are unavailable

### Error Handling
- Network timeouts and connection errors
- Invalid RSS feed detection
- Malformed URL validation
- User-friendly error messages
- AI service fallbacks and error recovery

## Web Interface Features

- **Enter** in URL field: Add the feed
- **Click on post title**: Open article in new tab
- **Responsive design**: Works on desktop, tablet, and mobile devices
- **Real-time updates**: Interface updates immediately when actions are performed
- **Loading indicators**: Visual feedback during feed operations
- **Status messages**: Success and error messages for user actions

## Future Enhancements

Potential improvements for future versions:
- Feed categories and filtering
- Search functionality
- Automatic refresh intervals
- Export/import of feed lists
- Dark mode theme
- Persistent storage of feed URLs (currently only read status is saved)
