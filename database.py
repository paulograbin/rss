#!/usr/bin/env python3
"""
MongoDB Database Operations for RSS Reader
Handles all database connections and CRUD operations for RSS feed items.
"""

import os
from datetime import datetime
from typing import List, Dict, Optional, Any
import hashlib
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import DuplicateKeyError, ConnectionFailure
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class DatabaseError(Exception):
    """Custom exception for database operations."""
    pass

class FeedItemDatabase:
    """Database operations for RSS feed items."""
    
    def __init__(self):
        self.client = None
        self.db = None
        self.collection = None
        self._connect()
        self._setup_indexes()
    
    def _connect(self):
        """Establish connection to MongoDB Atlas."""
        try:
            mongodb_uri = os.getenv('MONGODB_URI')
            database_name = os.getenv('DATABASE_NAME', 'rss_archive')
            
            if not mongodb_uri:
                raise DatabaseError("MONGODB_URI environment variable not set")
            
            if '<username>' in mongodb_uri or '<password>' in mongodb_uri:
                raise DatabaseError("Please update .env file with your actual MongoDB Atlas credentials")
            
            self.client = MongoClient(mongodb_uri)
            self.db = self.client[database_name]
            self.collection = self.db['feed_items']
            
            # Test the connection
            self.client.admin.command('ping')
            print(f"Successfully connected to MongoDB Atlas database: {database_name}")
            
        except ConnectionFailure as e:
            raise DatabaseError(f"Failed to connect to MongoDB Atlas: {e}")
        except Exception as e:
            raise DatabaseError(f"Database connection error: {e}")
    
    def _setup_indexes(self):
        """Create necessary indexes for efficient querying."""
        try:
            # Unique index on item_id to prevent duplicates
            self.collection.create_index("item_id", unique=True)
            
            # Indexes for common query patterns
            self.collection.create_index([("published", DESCENDING)])
            self.collection.create_index([("source", ASCENDING)])
            self.collection.create_index([("is_read", ASCENDING)])
            self.collection.create_index([("discovered_at", DESCENDING)])
            self.collection.create_index([("feed_url", ASCENDING)])
            
            # Compound indexes for common filter combinations
            self.collection.create_index([("is_read", ASCENDING), ("published", DESCENDING)])
            self.collection.create_index([("source", ASCENDING), ("published", DESCENDING)])
            
            print("Database indexes created successfully")
            
        except Exception as e:
            print(f"Warning: Could not create indexes: {e}")
    
    def generate_item_id(self, link: str, title: str, source: str) -> str:
        """Generate a unique identifier for a feed item."""
        content = f"{link}_{title}_{source}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()
    
    def add_feed_item(self, title: str, link: str, published: str, source: str, 
                      description: str = "", content: str = "", feed_url: str = "") -> bool:
        """
        Add a new feed item to the database.
        Returns True if added, False if already exists.
        """
        try:
            item_id = self.generate_item_id(link, title, source)
            
            document = {
                "item_id": item_id,
                "title": title,
                "link": link,
                "published": published,
                "source": source,
                "description": description,
                "content": content,
                "is_read": False,
                "summary": None,
                "discovered_at": datetime.utcnow(),
                "feed_url": feed_url,
                "last_seen": datetime.utcnow()
            }
            
            result = self.collection.insert_one(document)
            return bool(result.inserted_id)
            
        except DuplicateKeyError:
            # Item already exists, update last_seen
            self.collection.update_one(
                {"item_id": item_id},
                {"$set": {"last_seen": datetime.utcnow()}}
            )
            return False
        except Exception as e:
            raise DatabaseError(f"Error adding feed item: {e}")
    
    def get_feed_items(self, hide_read: bool = True, limit: int = 100, skip: int = 0) -> List[Dict[str, Any]]:
        """
        Retrieve feed items from the database.
        """
        try:
            query = {}
            if hide_read:
                query["is_read"] = False
            
            cursor = self.collection.find(query).sort("published", DESCENDING).skip(skip).limit(limit)
            items = []
            
            for doc in cursor:
                # Convert ObjectId to string for JSON serialization
                doc["_id"] = str(doc["_id"])
                # Convert datetime objects to ISO strings
                if "discovered_at" in doc and doc["discovered_at"]:
                    doc["discovered_at"] = doc["discovered_at"].isoformat()
                if "last_seen" in doc and doc["last_seen"]:
                    doc["last_seen"] = doc["last_seen"].isoformat()
                items.append(doc)
            
            return items
            
        except Exception as e:
            raise DatabaseError(f"Error retrieving feed items: {e}")
    
    def mark_item_read(self, item_id: str, is_read: bool = True) -> bool:
        """Mark a feed item as read or unread."""
        try:
            result = self.collection.update_one(
                {"item_id": item_id},
                {"$set": {"is_read": is_read}}
            )
            return result.modified_count > 0
            
        except Exception as e:
            raise DatabaseError(f"Error updating read status: {e}")
    
    def update_item_summary(self, item_id: str, summary: str) -> bool:
        """Update the summary for a feed item."""
        try:
            result = self.collection.update_one(
                {"item_id": item_id},
                {"$set": {"summary": summary}}
            )
            return result.modified_count > 0
            
        except Exception as e:
            raise DatabaseError(f"Error updating summary: {e}")
    
    def get_item_by_id(self, item_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific feed item by its ID."""
        try:
            doc = self.collection.find_one({"item_id": item_id})
            if doc:
                doc["_id"] = str(doc["_id"])
                if "discovered_at" in doc and doc["discovered_at"]:
                    doc["discovered_at"] = doc["discovered_at"].isoformat()
                if "last_seen" in doc and doc["last_seen"]:
                    doc["last_seen"] = doc["last_seen"].isoformat()
            return doc
            
        except Exception as e:
            raise DatabaseError(f"Error retrieving item: {e}")
    
    def get_stats(self) -> Dict[str, int]:
        """Get statistics about the feed items."""
        try:
            total = self.collection.count_documents({})
            unread = self.collection.count_documents({"is_read": False})
            return {"total": total, "unread": unread}
            
        except Exception as e:
            raise DatabaseError(f"Error getting statistics: {e}")
    
    def get_sources(self) -> List[str]:
        """Get all unique sources in the database."""
        try:
            sources = self.collection.distinct("source")
            return sorted(sources)
            
        except Exception as e:
            raise DatabaseError(f"Error getting sources: {e}")
    
    def search_items(self, query: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Search feed items by title or description."""
        try:
            search_query = {
                "$or": [
                    {"title": {"$regex": query, "$options": "i"}},
                    {"description": {"$regex": query, "$options": "i"}},
                    {"content": {"$regex": query, "$options": "i"}}
                ]
            }
            
            cursor = self.collection.find(search_query).sort("published", DESCENDING).limit(limit)
            items = []
            
            for doc in cursor:
                doc["_id"] = str(doc["_id"])
                if "discovered_at" in doc and doc["discovered_at"]:
                    doc["discovered_at"] = doc["discovered_at"].isoformat()
                if "last_seen" in doc and doc["last_seen"]:
                    doc["last_seen"] = doc["last_seen"].isoformat()
                items.append(doc)
            
            return items
            
        except Exception as e:
            raise DatabaseError(f"Error searching items: {e}")
    
    def cleanup_old_items(self, days: int = 365) -> int:
        """
        Remove items older than specified days.
        Returns number of items deleted.
        """
        try:
            from datetime import timedelta
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            result = self.collection.delete_many({
                "discovered_at": {"$lt": cutoff_date}
            })
            
            return result.deleted_count
            
        except Exception as e:
            raise DatabaseError(f"Error cleaning up old items: {e}")
    
    def add_feed_url(self, url: str, title: str = "", description: str = "") -> bool:
        """
        Add a new feed URL to the feeds collection.
        Returns True if added, False if already exists.
        """
        try:
            feeds_collection = self.db['feed_urls']
            
            # Check if feed already exists
            existing = feeds_collection.find_one({"url": url})
            if existing:
                return False
            
            document = {
                "url": url,
                "title": title or url,
                "description": description,
                "added_at": datetime.utcnow(),
                "last_fetched": None,
                "active": True,
                "error_count": 0,
                "last_error": None
            }
            
            result = feeds_collection.insert_one(document)
            return bool(result.inserted_id)
            
        except Exception as e:
            raise DatabaseError(f"Error adding feed URL: {e}")
    
    def get_feed_urls(self, active_only: bool = True) -> List[Dict[str, Any]]:
        """Get all feed URLs."""
        try:
            feeds_collection = self.db['feed_urls']
            query = {"active": True} if active_only else {}
            
            cursor = feeds_collection.find(query).sort("added_at", DESCENDING)
            feeds = []
            
            for doc in cursor:
                doc["_id"] = str(doc["_id"])
                if "added_at" in doc and doc["added_at"]:
                    doc["added_at"] = doc["added_at"].isoformat()
                if "last_fetched" in doc and doc["last_fetched"]:
                    doc["last_fetched"] = doc["last_fetched"].isoformat()
                feeds.append(doc)
            
            return feeds
            
        except Exception as e:
            raise DatabaseError(f"Error retrieving feed URLs: {e}")
    
    def remove_feed_url(self, url: str) -> bool:
        """Remove a feed URL (mark as inactive)."""
        try:
            feeds_collection = self.db['feed_urls']
            result = feeds_collection.update_one(
                {"url": url},
                {"$set": {"active": False}}
            )
            return result.modified_count > 0
            
        except Exception as e:
            raise DatabaseError(f"Error removing feed URL: {e}")
    
    def remove_feed_with_articles(self, url: str) -> Dict[str, Any]:
        """
        Completely remove a feed and all its articles permanently.
        Returns: {"success": bool, "deleted": {"feed": int, "articles": int}, "message": str}
        """
        try:
            feeds_collection = self.db['feed_urls']
            
            # First, get the feed info for the response message
            feed_doc = feeds_collection.find_one({"url": url})
            if not feed_doc:
                return {
                    "success": False,
                    "message": "Feed not found",
                    "deleted": {"feed": 0, "articles": 0}
                }
            
            feed_title = feed_doc.get("title", url)
            
            # Count articles before deleting them using the source field
            article_count = self.collection.count_documents({"source": feed_title})
            
            # Delete all articles from this feed using the source field
            article_result = self.collection.delete_many({"source": feed_title})
            articles_deleted = article_result.deleted_count
            
            # Delete the feed URL completely
            feed_result = feeds_collection.delete_one({"url": url})
            feed_deleted = feed_result.deleted_count
            
            if feed_deleted > 0:
                message = f"Feed '{feed_title}' removed successfully"
                if articles_deleted > 0:
                    message += f" along with {articles_deleted} articles"
                
                return {
                    "success": True,
                    "message": message,
                    "deleted": {
                        "feed": feed_deleted,
                        "articles": articles_deleted
                    }
                }
            else:
                return {
                    "success": False,
                    "message": "Failed to remove feed",
                    "deleted": {"feed": 0, "articles": 0}
                }
            
        except Exception as e:
            raise DatabaseError(f"Error removing feed with articles: {e}")
    
    def get_feed_article_count(self, url: str) -> int:
        """Get the number of articles for a specific feed using the source field."""
        try:
            feeds_collection = self.db['feed_urls']
            feed_doc = feeds_collection.find_one({"url": url})
            if not feed_doc:
                return 0
            
            feed_title = feed_doc.get("title", url)
            return self.collection.count_documents({"source": feed_title})
        except Exception as e:
            raise DatabaseError(f"Error counting feed articles: {e}")
    
    def update_feed_status(self, url: str, last_fetched: datetime = None, error: str = None) -> bool:
        """Update feed fetch status."""
        try:
            feeds_collection = self.db['feed_urls']
            update_data = {}
            
            if last_fetched:
                update_data["last_fetched"] = last_fetched
                update_data["error_count"] = 0
                update_data["last_error"] = None
            
            if error:
                update_data["last_error"] = error
                update_data["$inc"] = {"error_count": 1}
            
            result = feeds_collection.update_one(
                {"url": url},
                {"$set": update_data} if not error else {"$set": {k: v for k, v in update_data.items() if k != "$inc"}, "$inc": update_data["$inc"]}
            )
            return result.modified_count > 0
            
        except Exception as e:
            raise DatabaseError(f"Error updating feed status: {e}")

    def close_connection(self):
        """Close the database connection."""
        if self.client:
            self.client.close()
            print("Database connection closed")

# Global database instance
db = None

def get_database() -> FeedItemDatabase:
    """Get the global database instance."""
    global db
    if db is None:
        db = FeedItemDatabase()
    return db

def close_database():
    """Close the global database connection."""
    global db
    if db is not None:
        db.close_connection()
        db = None
