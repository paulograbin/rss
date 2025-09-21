# RSS Feed Reader

A simple Python GUI application for reading multiple RSS feeds with the ability to mark posts as read/unread.

## Features

- **Add Multiple RSS Feeds**: Enter any RSS feed URL to add it to your reader
- **Table View**: Display posts in a clean table format showing:
  - Source name
  - Post title
  - Published date and time
  - Read status
- **Mark as Read/Unread**: Right-click on any post to mark it as read or unread
- **Hide Read Items**: Toggle to show/hide read posts
- **Open Links**: Double-click or right-click to open articles in your browser
- **Refresh Feeds**: Update all feeds to get the latest posts
- **Real-time Counters**: See total posts and unread count at a glance
- **Persistent Storage**: Read status is automatically saved and restored between app sessions
- **Modern UI**: Clean, modern interface with emoji icons and professional styling

## Requirements

- Python 3.6+
- Required packages (automatically installed):
  - feedparser
  - requests
  - tkinter (usually included with Python)

## Installation

1. Clone or download this project
2. Install dependencies:
   ```bash
   pip3 install -r requirements.txt
   ```
   Or on Fedora/RHEL systems:
   ```bash
   sudo dnf install python3-feedparser python3-requests python3-tkinter
   ```

## Usage

1. Run the application:
   ```bash
   python3 rss_reader.py
   ```

2. Add RSS feeds:
   - Enter a feed URL in the text field (e.g., `https://feeds.bbci.co.uk/news/rss.xml`)
   - Click "Add Feed" or press Enter
   - Wait for the feed to load

3. Manage posts:
   - **Double-click** a post to mark it as read and open the link
   - **Right-click** for context menu options:
     - Mark as Read/Unread
     - Open Link
   - Use the **"Hide read items"** checkbox to filter the view
   - Click **"Refresh All"** to update all feeds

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

### Error Handling
- Network timeouts and connection errors
- Invalid RSS feed detection
- Malformed URL validation
- User-friendly error messages

## Keyboard Shortcuts

- **Enter** in URL field: Add the feed
- **Double-click** on post: Mark as read and open link
- **Right-click** on post: Show context menu

## Future Enhancements

Potential improvements for future versions:
- Feed categories and filtering
- Search functionality
- Automatic refresh intervals
- Export/import of feed lists
- Dark mode theme
- Persistent storage of feed URLs (currently only read status is saved)
