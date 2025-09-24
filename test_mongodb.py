#!/usr/bin/env python3
"""
Test script to verify MongoDB Atlas connection and basic operations.
Run this script after setting up your MongoDB Atlas credentials in .env file.
"""

import os
from database import get_database, close_database, DatabaseError
from dotenv import load_dotenv

def test_mongodb_connection():
    """Test the MongoDB Atlas connection and basic operations."""
    print("🧪 Testing MongoDB Atlas connection...")
    
    try:
        # Test database connection
        db = get_database()
        print("✅ Successfully connected to MongoDB Atlas!")
        
        # Test adding a sample feed item
        print("\n📝 Testing feed item operations...")
        success = db.add_feed_item(
            title="Test Article - MongoDB Integration",
            link="https://example.com/test-article",
            published="2025-09-23 21:08",
            source="Test Source",
            description="This is a test article to verify MongoDB integration is working correctly.",
            content="Full content of the test article for MongoDB verification.",
            feed_url="https://example.com/test-feed"
        )
        
        if success:
            print("✅ Successfully added test feed item!")
        else:
            print("ℹ️  Test item already exists (this is normal)")
        
        # Test retrieving items
        items = db.get_feed_items(hide_read=False, limit=5)
        print(f"✅ Successfully retrieved {len(items)} items from database")
        
        if items:
            print("\n📄 Sample items from database:")
            for i, item in enumerate(items[:3], 1):
                print(f"  {i}. {item['title']} - {item['source']}")
        
        # Test statistics
        stats = db.get_stats()
        print(f"\n📊 Database statistics:")
        print(f"  Total items: {stats['total']}")
        print(f"  Unread items: {stats['unread']}")
        
        # Test sources
        sources = db.get_sources()
        print(f"\n📡 Available sources: {', '.join(sources)}")
        
        print("\n🎉 All MongoDB tests passed successfully!")
        print("Your RSS reader is now ready to use MongoDB Atlas for persistent storage!")
        
        return True
        
    except DatabaseError as e:
        print(f"❌ Database error: {e}")
        print("\n🔧 Setup instructions:")
        print("1. Create a MongoDB Atlas account at https://cloud.mongodb.com")
        print("2. Create a new cluster (free tier is fine)")
        print("3. Create a database user with read/write permissions")
        print("4. Get your connection string and update the .env file")
        print("5. Replace <username>, <password>, and <cluster-url> in MONGODB_URI")
        return False
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False
    
    finally:
        close_database()

if __name__ == "__main__":
    # Load environment variables
    load_dotenv()
    
    # Check if MongoDB URI is configured
    mongodb_uri = os.getenv('MONGODB_URI')
    if not mongodb_uri or '<username>' in mongodb_uri:
        print("⚠️  MongoDB Atlas connection not configured!")
        print("\n🔧 Setup instructions:")
        print("1. Open the .env file")
        print("2. Replace the MONGODB_URI with your actual MongoDB Atlas connection string")
        print("3. Replace <username>, <password>, and <cluster-url> with your actual values")
        print("4. Save the file and run this test again")
        print("\nExample:")
        print("MONGODB_URI=mongodb+srv://myuser:mypassword@cluster0.abc123.mongodb.net/rss_archive?retryWrites=true&w=majority")
    else:
        test_mongodb_connection()
