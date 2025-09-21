#!/usr/bin/env python3
"""
RSS Reader Web Application
A Flask-based web application for reading multiple RSS feeds and managing read status.
"""
from sys import int_info

from flask import Flask, render_template, request, jsonify
import feedparser
import requests
from datetime import datetime
from urllib.parse import urlparse
import json
import os
import hashlib
import threading
import time
import asyncio
from concurrent.futures import ThreadPoolExecutor



try:
    from gen_ai_hub.proxy.native.amazon.clients import Session
    bedrock = Session().client(model_name="amazon--nova-lite")
    AI_AVAILABLE = True
except Exception as e:
    print(f"Warning: AI functionality not available: {e}")
    bedrock = None
    AI_AVAILABLE = False


app = Flask(__name__)

class FeedItem:
    """Represents a single RSS feed item."""
    
    def __init__(self, title, link, published, source, description="", content=""):
        self.title = title
        self.link = link
        self.published = published
        self.source = source
        self.description = description
        self.content = content  # Full article content when available
        self.is_read = False
        self.summary = None
        self.id = self.generate_unique_id()
    
    def generate_unique_id(self):
        """Generate a unique identifier for this feed item."""
        content = f"{self.link}_{self.title}_{self.source}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()
    
    def to_dict(self):
        """Convert the FeedItem to a dictionary for JSON serialization."""
        return {
            'id': self.id,
            'title': self.title,
            'link': self.link,
            'published': self.published,
            'source': self.source,
            'description': self.description,
            'content': self.content,
            'is_read': self.is_read,
            'summary': self.summary
        }

class RSSReader:
    """RSS Reader backend logic."""
    
    def __init__(self):
        self.feeds = []
        self.feed_items = []
        self.storage_file = "rss_reader_data.json"
        self.load_read_status()
        
        # Add default feeds
        default_feeds = [
            "https://braziljournal.com/feed",
        ]
        
        for feed_url in default_feeds:
            self.add_feed(feed_url)
    
    def save_read_status(self):
        """Save the read status, summaries, titles, and links of all items to a JSON file."""
        try:
            item_data = {}
            for item in self.feed_items:
                item_data[item.id] = {
                    'is_read': item.is_read,
                    'summary': item.summary,
                    'title': item.title,
                    'link': item.link,
                    'source': item.source,
                    'published': item.published
                }
            
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(item_data, f, indent=2)
        except Exception as e:
            print(f"Error saving data: {e}")
    
    def load_read_status(self):
        """Load the saved item data including read status, summaries, titles, and links from JSON file."""
        try:
            if os.path.exists(self.storage_file):
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    self.saved_item_data = json.load(f)
            else:
                self.saved_item_data = {}
        except Exception as e:
            print(f"Error loading data: {e}")
            self.saved_item_data = {}
    
    def apply_saved_read_status(self):
        """Apply the saved read status to newly loaded items."""
        for item in self.feed_items:
            if item.id in self.saved_item_data:
                item.is_read = self.saved_item_data[item.id].get('is_read', False)
                item.summary = self.saved_item_data[item.id].get('summary', None)
    
    def add_feed(self, url):
        """Add a new RSS feed."""
        if url in self.feeds:
            return {"success": False, "message": "Feed already exists"}
        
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
            
            # Add to feeds list
            self.feeds.append(url)
            
            # Parse feed items
            source_name = feed.feed.get('title', urlparse(url).netloc)
            new_items = []
            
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
                    # Handle multiple content entries
                    if isinstance(entry.content, list) and entry.content:
                        content = entry.content[0].get('value', '')
                    else:
                        content = entry.content.get('value', '')
                elif 'summary' in entry and len(entry.summary) > len(description):
                    # Sometimes full content is in summary field
                    content = entry.summary
                
                item = FeedItem(title, link, published, source_name, description, content)
                
                # Check if item already exists
                if not any(existing.id == item.id for existing in self.feed_items):
                    new_items.append(item)
            
            self.feed_items.extend(new_items)
            self.apply_saved_read_status()
            
            return {"success": True, "message": f"Added {len(new_items)} new items from {source_name}"}
            
        except Exception as e:
            return {"success": False, "message": f"Error adding feed: {str(e)}"}
    
    def refresh_all_feeds(self):
        """Refresh all feeds."""
        if not self.feeds:
            return {"success": False, "message": "No feeds to refresh"}
        
        total_new = 0
        
        for url in self.feeds[:]:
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
                        # Handle multiple content entries
                        if isinstance(entry.content, list) and entry.content:
                            content = entry.content[0].get('value', '')
                        else:
                            content = entry.content.get('value', '')
                    elif 'summary' in entry and len(entry.summary) > len(description):
                        # Sometimes full content is in summary field
                        content = entry.summary
                    
                    item = FeedItem(title, link, published, source_name, description, content)
                    
                    # Check if item already exists
                    if not any(existing.id == item.id for existing in self.feed_items):
                        self.feed_items.append(item)
                        total_new += 1
                        
            except Exception as e:
                print(f"Error refreshing {url}: {e}")
        
        self.apply_saved_read_status()
        return {"success": True, "message": f"Refresh complete. {total_new} new items added."}
    
    def get_items(self, hide_read=True):
        """Get all feed items, optionally filtering out read items."""
        if hide_read:
            items = [item for item in self.feed_items if not item.is_read]
        else:
            items = self.feed_items[:]
        
        # Sort by published date (newest first)
        items.sort(key=lambda x: x.published, reverse=True)
        
        return [item.to_dict() for item in items]
    
    def mark_item_read(self, item_id, is_read):
        """Mark an item as read or unread."""
        for item in self.feed_items:
            if item.id == item_id:
                item.is_read = is_read
                self.save_read_status()
                return {"success": True, "message": f"Item marked as {'read' if is_read else 'unread'}"}
        
        return {"success": False, "message": "Item not found"}
    
    def get_stats(self):
        """Get statistics about the feeds."""
        total = len(self.feed_items)
        unread = len([item for item in self.feed_items if not item.is_read])
        return {"total": total, "unread": unread}
    
    def generate_summary(self, item_id):
        print(f"Generating summary {AI_AVAILABLE} for item {item_id}")

        """Generate a summary for a specific feed item."""
        for item in self.feed_items:
            if item.id == item_id:
                try:
                    if AI_AVAILABLE and bedrock:
                        system_list = [
                            {"text": "You should generate a simple yet very descriptive summary of the news articles"}
                        ]

                        # Use full content if available, otherwise fall back to title and description
                        content_to_summarize = item.content if item.content and item.content.strip() else item.description
                        
                        # Define one or more messages using the "user" and "assistant" roles.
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

                        # Configure the inference parameters.
                        inf_params = {"maxTokens": 500, "temperature": 0.7}

                        # Get the response from the model
                        response = bedrock.converse(
                            messages=message_list,
                            system=system_list,
                            inferenceConfig=inf_params
                        )
                        print(f"summary for {item.title}, {item.description}")
                        print("")
                        summary_text = response['output']['message']['content'][0]['text']
                        print(f"generated summary {summary_text}")

                        if summary_text:
                            item.summary = summary_text
                            self.save_read_status()

                        return {"success": True, "summary": summary_text}
                    else:
                        print("else")
                        # Use fallback summarization when AI is not available
                        content_for_fallback = item.content if item.content and item.content.strip() else item.description
                        fallback_summary = generate_article_summary(item.title, content_for_fallback)
                        return {"success": True, "summary": fallback_summary}
                        
                except Exception as e:
                    # If AI fails, use fallback
                    print(f"exception!!!! {e}")
                    fallback_summary = generate_article_summary(item.title, item.description)
                    return {"success": True, "summary": fallback_summary}
        
        return {"success": False, "message": "Item not found"}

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


# Initialize the RSS reader
rss_reader = RSSReader()

@app.route('/')
def index():
    """Serve the main page."""
    return render_template('index.html')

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

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)
