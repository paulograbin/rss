#!/usr/bin/env python3
"""
RSS Reader Web Application
A Flask-based web application for reading multiple RSS feeds and managing read status.
Now with MongoDB Atlas for persistent storage and historical archiving.
"""

from flask import Flask, render_template, request, jsonify
import feedparser
import requests
from datetime import datetime
from urllib.parse import urlparse
import threading
import time
import atexit
from database import get_database, close_database, DatabaseError
from dotenv import load_dotenv
import os
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
import logging

# Load environment variables
load_dotenv()

# Configure logging for scheduler
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)



try:
    from gen_ai_hub.proxy.native.amazon.clients import Session
    bedrock = Session().client(model_name="amazon--nova-lite")
    AI_AVAILABLE = True
except Exception as e:
    print(f"Warning: AI functionality not available: {e}")
    bedrock = None
    AI_AVAILABLE = False


app = Flask(__name__)

class RSSReader:
    """RSS Reader backend logic with MongoDB storage."""
    
    def __init__(self):
        try:
            self.db = get_database()
            # Initialize with default feeds if database is empty
            self._initialize_default_feeds()
            print("RSS Reader initialized with MongoDB Atlas")
        except DatabaseError as e:
            print(f"Database initialization error: {e}")
            self.db = None
    
    def _initialize_default_feeds(self):
        """Initialize with default feeds if database is empty."""
        if not self.db:
            return
        
        try:
            existing_feeds = self.db.get_feed_urls()
            if not existing_feeds:
                # Add default feeds
                default_feeds = [
                    {"url": "https://braziljournal.com/feed", "title": "Brazil Journal", "description": "Brazilian business and finance news"},
                ]
                
                for feed in default_feeds:
                    self.db.add_feed_url(feed["url"], feed["title"], feed["description"])
                    print(f"Added default feed: {feed['title']}")
        except Exception as e:
            print(f"Error initializing default feeds: {e}")
    
    def get_feed_urls(self):
        """Get all active feed URLs from database."""
        if not self.db:
            return []
        
        try:
            feeds = self.db.get_feed_urls(active_only=True)
            return [feed["url"] for feed in feeds]
        except DatabaseError as e:
            print(f"Error getting feed URLs: {e}")
            return []
    
    def add_feed(self, url, title="", description=""):
        """Add a new RSS feed and fetch its items."""
        if not self.db:
            return {"success": False, "message": "Database not available"}
        
        # Check if feed URL already exists in database
        try:
            existing_feeds = self.db.get_feed_urls()
            existing_urls = [feed["url"] for feed in existing_feeds]
            if url in existing_urls:
                return {"success": False, "message": "Feed already exists"}
        except Exception as e:
            return {"success": False, "message": f"Error checking existing feeds: {str(e)}"}
        
        # Validate URL format
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            return {"success": False, "message": "Invalid URL format"}
        
        try:
            # Fetch and parse the feed
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            feed = feedparser.parse(response.content)
            
            if feed.bozo and not feed.entries:
                return {"success": False, "message": "Invalid RSS feed or no entries found"}
            
            # Get feed title from parsed feed if not provided
            if not title:
                title = feed.feed.get('title', urlparse(url).netloc)
            
            # Add feed URL to database
            if not self.db.add_feed_url(url, title, description):
                return {"success": False, "message": "Feed URL already exists in database"}
            
            # Parse and store feed items
            source_name = title
            new_items_count = 0
            
            for entry in feed.entries:
                title = entry.get('title', 'No title')
                link = entry.get('link', '')
                
                # Parse published date
                published_parsed = entry.get('published_parsed')
                if published_parsed:
                    published = datetime(*published_parsed[:6]).strftime('%Y-%m-%d %H:%M')
                else:
                    published = 'Unknown'
                
                description = entry.get('description', '')
                
                # Extract full content if available
                content = ""
                if 'content' in entry and entry.content:
                    if isinstance(entry.content, list) and entry.content:
                        content = entry.content[0].get('value', '')
                    else:
                        content = entry.content.get('value', '')
                elif 'summary' in entry and len(entry.summary) > len(description):
                    content = entry.summary
                
                # Add to database
                if self.db.add_feed_item(title, link, published, source_name, description, content, url):
                    new_items_count += 1
            
            return {"success": True, "message": f"Added {new_items_count} new items from {source_name}"}
            
        except Exception as e:
            return {"success": False, "message": f"Error adding feed: {str(e)}"}
    
    def refresh_all_feeds(self):
        """Refresh all feeds and add new items to database."""
        if not self.db:
            return {"success": False, "message": "Database not available"}
        
        # Get feed URLs from database
        feed_urls = self.get_feed_urls()
        if not feed_urls:
            return {"success": False, "message": "No feeds to refresh"}
        
        total_new = 0
        
        for url in feed_urls:
            try:
                response = requests.get(url, timeout=10)
                response.raise_for_status()
                
                feed = feedparser.parse(response.content)
                source_name = feed.feed.get('title', urlparse(url).netloc)
                
                for entry in feed.entries:
                    title = entry.get('title', 'No title')
                    link = entry.get('link', '')
                    
                    published_parsed = entry.get('published_parsed')
                    if published_parsed:
                        published = datetime(*published_parsed[:6]).strftime('%Y-%m-%d %H:%M')
                    else:
                        published = 'Unknown'
                    
                    description = entry.get('description', '')
                    
                    # Extract full content if available
                    content = ""
                    if 'content' in entry and entry.content:
                        if isinstance(entry.content, list) and entry.content:
                            content = entry.content[0].get('value', '')
                        else:
                            content = entry.content.get('value', '')
                    elif 'summary' in entry and len(entry.summary) > len(description):
                        content = entry.summary
                    
                    # Add to database
                    if self.db.add_feed_item(title, link, published, source_name, description, content, url):
                        total_new += 1
                        
            except Exception as e:
                print(f"Error refreshing {url}: {e}")
        
        return {"success": True, "message": f"Refresh complete. {total_new} new items added."}
    
    def get_items(self, hide_read=True):
        """Get all feed items from database."""
        if not self.db:
            return []
        
        try:
            items = self.db.get_feed_items(hide_read=hide_read, limit=100)
            # Convert database format to match expected API format
            for item in items:
                item['id'] = item['item_id']  # Frontend expects 'id' field
            return items
        except DatabaseError as e:
            print(f"Error getting items: {e}")
            return []
    
    def mark_item_read(self, item_id, is_read):
        """Mark an item as read or unread."""
        if not self.db:
            return {"success": False, "message": "Database not available"}
        
        try:
            success = self.db.mark_item_read(item_id, is_read)
            if success:
                return {"success": True, "message": f"Item marked as {'read' if is_read else 'unread'}"}
            else:
                return {"success": False, "message": "Item not found"}
        except DatabaseError as e:
            return {"success": False, "message": f"Database error: {str(e)}"}
    
    def get_stats(self):
        """Get statistics about the feeds."""
        if not self.db:
            return {"total": 0, "unread": 0}
        
        try:
            return self.db.get_stats()
        except DatabaseError as e:
            print(f"Error getting stats: {e}")
            return {"total": 0, "unread": 0}
    
    def generate_summary(self, item_id):
        """Generate a summary for a specific feed item."""
        if not self.db:
            return {"success": False, "message": "Database not available"}
        
        try:
            item = self.db.get_item_by_id(item_id)
            if not item:
                return {"success": False, "message": "Item not found"}
            
            if AI_AVAILABLE and bedrock:
                try:
                    system_list = [
                        {"text": "You should generate a simple yet very descriptive summary of the news articles"}
                    ]

                    # Use full content if available, otherwise fall back to title and description
                    content_to_summarize = item.get('content', '') if item.get('content', '').strip() else item.get('description', '')
                    
                    message_list = [
                        {
                            "role": "user",
                            "content": [
                                {
                                    "text": f"Please create a concise summary of this article. Content: {content_to_summarize}"
                                }
                            ]
                        },
                    ]

                    inf_params = {"maxTokens": 500, "temperature": 0.7}

                    response = bedrock.converse(
                        messages=message_list,
                        system=system_list,
                        inferenceConfig=inf_params
                    )
                    
                    summary_text = response['output']['message']['content'][0]['text']
                    
                    if summary_text:
                        self.db.update_item_summary(item_id, summary_text)
                        return {"success": True, "summary": summary_text}
                        
                except Exception as e:
                    print(f"AI summarization failed: {e}")
                    # Fall through to fallback
            
            # Fallback summarization
            content_for_fallback = item.get('content', '') if item.get('content', '').strip() else item.get('description', '')
            fallback_summary = generate_article_summary(item.get('title', ''), content_for_fallback)
            self.db.update_item_summary(item_id, fallback_summary)
            return {"success": True, "summary": fallback_summary}
            
        except DatabaseError as e:
            return {"success": False, "message": f"Database error: {str(e)}"}

# AI Summarization Functions
def generate_article_summary(title, description):
    """Generate a summary using AI models."""
    try:
        if AI_AVAILABLE:
            # This would use the Generative AI Hub SDK when available
            # For now, fall back to simple summarization
            pass
        
        # Simple fallback summarization that always works
        content = f"Title: {title}\n\nContent: {description}"
        summary = create_simple_summary(content)
        return summary
        
    except Exception as e:
        print(f"Error in AI summarization: {e}")
        return create_simple_summary(f"Title: {title}")

def create_simple_summary(content):
    """Create a simple extractive summary as fallback."""
    # Remove HTML tags if present
    import re
    clean_content = re.sub('<[^<]+?>', '', content)
    
    # Split into sentences
    sentences = clean_content.split('.')
    
    # Take first 2-3 meaningful sentences
    summary_sentences = []
    for sentence in sentences[:3]:
        sentence = sentence.strip()
        if len(sentence) > 20:  # Only meaningful sentences
            summary_sentences.append(sentence)
    
    return '. '.join(summary_sentences) + '.' if summary_sentences else "No summary available."


# Background scheduler for automatic feed refresh
def scheduled_feed_refresh():
    """Background job to refresh all feeds periodically."""
    try:
        logger.info("Starting scheduled feed refresh...")
        result = rss_reader.refresh_all_feeds()
        if result["success"]:
            logger.info(f"Scheduled refresh completed: {result['message']}")
        else:
            logger.error(f"Scheduled refresh failed: {result['message']}")
    except Exception as e:
        logger.error(f"Error in scheduled feed refresh: {e}")

# Initialize the RSS reader
rss_reader = RSSReader()

# Initialize and start the background scheduler
scheduler = BackgroundScheduler()
scheduler.start()

# Schedule feed refresh every hour (this solves the RSS feed limitation problem!)
scheduler.add_job(
    func=scheduled_feed_refresh,
    trigger=IntervalTrigger(hours=1),
    id='feed_refresh_job',
    name='Refresh RSS feeds',
    replace_existing=True
)

# Also run an initial refresh when the app starts
def initial_feed_refresh():
    """Run initial feed refresh in a separate thread to avoid blocking startup."""
    time.sleep(5)  # Wait a bit for the app to fully start
    scheduled_feed_refresh()

# Start initial refresh in background thread
initial_refresh_thread = threading.Thread(target=initial_feed_refresh, daemon=True)
initial_refresh_thread.start()

# Shut down the scheduler when exiting the app
atexit.register(lambda: scheduler.shutdown())

logger.info("RSS Reader started with automatic feed refresh every hour")

@app.route('/')
def index():
    """Serve the main page."""
    return render_template('index.html')

@app.route('/api/scheduler/status')
def scheduler_status():
    """API endpoint to get scheduler status."""
    jobs = []
    for job in scheduler.get_jobs():
        jobs.append({
            'id': job.id,
            'name': job.name,
            'next_run': job.next_run_time.isoformat() if job.next_run_time else None,
            'trigger': str(job.trigger)
        })
    
    return jsonify({
        "scheduler_running": scheduler.running,
        "jobs": jobs
    })

@app.route('/api/items')
def get_items():
    """API endpoint to get all items."""
    hide_read = request.args.get('hide_read', 'true').lower() == 'true'
    items = rss_reader.get_items(hide_read)
    stats = rss_reader.get_stats()
    return jsonify({"items": items, "stats": stats})

@app.route('/api/add_feed', methods=['POST'])
def add_feed():
    """API endpoint to add a new feed."""
    data = request.get_json()
    url = data.get('url', '').strip()
    
    if not url:
        return jsonify({"success": False, "message": "URL is required"})
    
    result = rss_reader.add_feed(url)
    return jsonify(result)

@app.route('/api/refresh', methods=['POST'])
def refresh_feeds():
    """API endpoint to refresh all feeds."""
    result = rss_reader.refresh_all_feeds()
    return jsonify(result)

@app.route('/api/mark_read', methods=['POST'])
def mark_read():
    """API endpoint to mark an item as read/unread."""
    data = request.get_json()
    item_id = data.get('item_id')
    is_read = data.get('is_read', True)
    
    if not item_id:
        return jsonify({"success": False, "message": "Item ID is required"})
    
    result = rss_reader.mark_item_read(item_id, is_read)
    return jsonify(result)

@app.route('/api/generate_summary/<item_id>', methods=['POST'])
def api_generate_summary(item_id):
    """API endpoint to generate a summary for a specific item."""
    result = rss_reader.generate_summary(item_id)

    return jsonify(result)

@app.route('/api/feeds')
def get_feeds():
    """API endpoint to get all feed URLs."""
    if not rss_reader.db:
        return jsonify({"success": False, "message": "Database not available"})
    
    try:
        feeds = rss_reader.db.get_feed_urls()
        return jsonify({"success": True, "feeds": feeds})
    except Exception as e:
        return jsonify({"success": False, "message": f"Error getting feeds: {str(e)}"})

@app.route('/api/feeds', methods=['POST'])
def add_feed_with_details():
    """API endpoint to add a new feed with title and description."""
    data = request.get_json()
    url = data.get('url', '').strip()
    title = data.get('title', '').strip()
    description = data.get('description', '').strip()
    
    if not url:
        return jsonify({"success": False, "message": "URL is required"})
    
    result = rss_reader.add_feed(url, title, description)
    return jsonify(result)

@app.route('/api/feeds/<path:feed_url>', methods=['DELETE'])
def remove_feed(feed_url):
    """API endpoint to remove a feed URL and all its articles."""
    if not rss_reader.db:
        return jsonify({"success": False, "message": "Database not available"})
    
    try:
        result = rss_reader.db.remove_feed_with_articles(feed_url)
        return jsonify(result)
    except Exception as e:
        return jsonify({"success": False, "message": f"Error removing feed: {str(e)}"})

@app.route('/api/feeds/<path:feed_url>/count')
def get_feed_article_count(feed_url):
    """API endpoint to get article count for a specific feed."""
    if not rss_reader.db:
        return jsonify({"success": False, "message": "Database not available"})
    
    try:
        count = rss_reader.db.get_feed_article_count(feed_url)
        return jsonify({"success": True, "count": count})
    except Exception as e:
        return jsonify({"success": False, "message": f"Error getting article count: {str(e)}"})

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
