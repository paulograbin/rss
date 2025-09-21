#!/usr/bin/env python3
"""
RSS Reader Application
A simple GUI application to read multiple RSS feeds and manage read status.
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import feedparser
import requests
from datetime import datetime
from urllib.parse import urlparse
import threading
import webbrowser
import json
import os
import hashlib


class FeedItem:
    """Represents a single RSS feed item."""
    
    def __init__(self, title, link, published, source, description=""):
        self.title = title
        self.link = link
        self.published = published
        self.source = source
        self.description = description
        self.is_read = False
        self.id = self.generate_unique_id()  # Unique identifier
    
    def generate_unique_id(self):
        """Generate a unique identifier for this feed item."""
        # Create a hash based on link and title for uniqueness
        content = f"{self.link}_{self.title}_{self.source}"
        return hashlib.md5(content.encode('utf-8')).hexdigest()


class RSSReader:
    """Main RSS Reader application class."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("RSS Feed Reader")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)
        
        # Configure modern styling
        self.setup_styles()
        
        # Data storage
        self.feeds = []  # List of feed URLs
        self.feed_items = []  # List of FeedItem objects
        self.filtered_items = []  # Items currently displayed
        self.storage_file = "rss_reader_data.json"  # Storage file for persistence
        
        # Load saved read status
        self.load_read_status()
        
        self.setup_ui()
        
        # Bind window close event to save data
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.update_display()
    
    def save_read_status(self):
        """Save the read status of all items to a JSON file."""
        try:
            # Create a dictionary of read items (item_id: is_read)
            read_status = {}
            for item in self.feed_items:
                read_status[item.id] = item.is_read
            
            # Save to JSON file
            with open(self.storage_file, 'w', encoding='utf-8') as f:
                json.dump(read_status, f, indent=2)
                
        except Exception as e:
            print(f"Error saving read status: {e}")
    
    def load_read_status(self):
        """Load the saved read status from JSON file."""
        try:
            if os.path.exists(self.storage_file):
                with open(self.storage_file, 'r', encoding='utf-8') as f:
                    self.saved_read_status = json.load(f)
            else:
                self.saved_read_status = {}
        except Exception as e:
            print(f"Error loading read status: {e}")
            self.saved_read_status = {}
    
    def apply_saved_read_status(self):
        """Apply the saved read status to newly loaded items."""
        for item in self.feed_items:
            if item.id in self.saved_read_status:
                item.is_read = self.saved_read_status[item.id]
    
    def on_closing(self):
        """Handle window closing event - save data before closing."""
        self.save_read_status()
        self.root.destroy()
    
    def setup_styles(self):
        """Set up modern styling for the application."""
        style = ttk.Style()
        
        # Configure modern theme
        style.theme_use('clam')
        
        # Modern color palette
        bg_color = '#f8f9fa'
        primary_color = '#007bff'
        secondary_color = '#6c757d'
        success_color = '#28a745'
        text_color = '#212529'
        border_color = '#dee2e6'
        
        # Configure styles
        style.configure('Modern.TFrame', background=bg_color)
        style.configure('Modern.TLabel', background=bg_color, foreground=text_color, font=('Segoe UI', 9))
        style.configure('Modern.TButton', font=('Segoe UI', 9, 'bold'))
        style.configure('Modern.TEntry', fieldbackground='white', borderwidth=1, relief='solid')
        style.configure('Modern.TCheckbutton', background=bg_color, foreground=text_color, font=('Segoe UI', 9))
        
        # Header styles
        style.configure('Header.TLabel', background=bg_color, foreground=text_color, 
                       font=('Segoe UI', 11, 'bold'))
        style.configure('SubHeader.TLabel', background=bg_color, foreground=secondary_color, 
                       font=('Segoe UI', 9))
        
        # Status bar style
        style.configure('Status.TLabel', background=border_color, foreground=text_color, 
                       font=('Segoe UI', 8), relief='sunken', borderwidth=1)
        
        # Configure root background
        self.root.configure(bg=bg_color)
        
    def setup_ui(self):
        """Set up the user interface."""
        # Main frame with modern styling
        main_frame = ttk.Frame(self.root, style='Modern.TFrame', padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # Title header
        title_label = ttk.Label(main_frame, text="📰 RSS Feed Reader", 
                               style='Header.TLabel', font=('Segoe UI', 16, 'bold'))
        title_label.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 20))
        
        # Feed management section
        feed_frame = ttk.LabelFrame(main_frame, text="🔗 Feed Management", 
                                   style='Modern.TFrame', padding="15")
        feed_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        feed_frame.columnconfigure(1, weight=1)
        
        ttk.Label(feed_frame, text="Feed URL:", style='Modern.TLabel').grid(row=0, column=0, padx=(0, 10), sticky=tk.W)
        
        self.feed_url_var = tk.StringVar()
        self.feed_entry = ttk.Entry(feed_frame, textvariable=self.feed_url_var, 
                                   style='Modern.TEntry', font=('Segoe UI', 10), width=60)
        self.feed_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        self.feed_entry.bind('<Return>', lambda e: self.add_feed())
        
        # Button frame for better layout
        button_frame = ttk.Frame(feed_frame, style='Modern.TFrame')
        button_frame.grid(row=0, column=2, padx=(10, 0))
        
        self.add_feed_btn = ttk.Button(button_frame, text="➕ Add Feed", 
                                      style='Modern.TButton', command=self.add_feed)
        self.add_feed_btn.grid(row=0, column=0, padx=(0, 5))
        
        self.refresh_btn = ttk.Button(button_frame, text="🔄 Refresh All", 
                                     style='Modern.TButton', command=self.refresh_all_feeds)
        self.refresh_btn.grid(row=0, column=1)
        
        # Filter and stats section
        filter_frame = ttk.Frame(main_frame, style='Modern.TFrame')
        filter_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        filter_frame.columnconfigure(3, weight=1)
        
        self.hide_read_var = tk.BooleanVar(value=True)
        self.hide_read_cb = ttk.Checkbutton(filter_frame, text="👁️ Hide read items", 
                                          style='Modern.TCheckbutton',
                                          variable=self.hide_read_var,
                                          command=self.update_display)
        self.hide_read_cb.grid(row=0, column=0, padx=(0, 30), sticky=tk.W)
        
        # Stats frame with better styling
        stats_frame = ttk.Frame(filter_frame, style='Modern.TFrame')
        stats_frame.grid(row=0, column=1, sticky=tk.E)
        
        ttk.Label(stats_frame, text="📊 Total:", style='SubHeader.TLabel').grid(row=0, column=0, padx=(0, 5))
        self.total_label = ttk.Label(stats_frame, text="0", style='Header.TLabel')
        self.total_label.grid(row=0, column=1, padx=(0, 20))
        
        ttk.Label(stats_frame, text="📬 Unread:", style='SubHeader.TLabel').grid(row=0, column=2, padx=(0, 5))
        self.unread_label = ttk.Label(stats_frame, text="0", style='Header.TLabel')
        self.unread_label.grid(row=0, column=3)
        
        # Feed items display with modern styling
        tree_frame = ttk.Frame(main_frame, style='Modern.TFrame')
        tree_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_frame.columnconfigure(0, weight=1)
        tree_frame.rowconfigure(0, weight=1)
        
        # Create treeview with modern styling
        self.tree = ttk.Treeview(tree_frame, columns=('source', 'title', 'published', 'status'), 
                                show='headings', height=20)
        
        # Configure columns with better widths
        self.tree.heading('source', text='📡 Source')
        self.tree.heading('title', text='📄 Title')
        self.tree.heading('published', text='📅 Published')
        self.tree.heading('status', text='📋 Status')
        
        self.tree.column('source', width=150, minwidth=100)
        self.tree.column('title', width=500, minwidth=300)
        self.tree.column('published', width=160, minwidth=120)
        self.tree.column('status', width=100, minwidth=80)
        
        # Configure tree styling
        style = ttk.Style()
        style.configure("Treeview", font=('Segoe UI', 9), rowheight=25)
        style.configure("Treeview.Heading", font=('Segoe UI', 10, 'bold'))
        
        # Modern scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Grid layout
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Modern context menu
        self.context_menu = tk.Menu(self.root, tearoff=0, font=('Segoe UI', 9))
        self.context_menu.add_command(label="✅ Mark as Read", command=self.mark_selected_as_read)
        self.context_menu.add_command(label="📖 Mark as Unread", command=self.mark_selected_as_unread)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="🌐 Open Link", command=self.open_selected_link)
        
        # Bind events
        self.tree.bind('<Button-3>', self.show_context_menu)  # Right click
        self.tree.bind('<Double-1>', self.on_item_double_click)  # Double click
        
        # Modern status bar
        self.status_var = tk.StringVar(value="🚀 Ready - MacMagazine feed will load automatically")
        status_bar = ttk.Label(main_frame, textvariable=self.status_var, 
                              style='Status.TLabel', padding="10")
        status_bar.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(15, 0))
        
    def add_feed(self):
        """Add a new RSS feed."""
        url = self.feed_url_var.get().strip()
        if not url:
            messagebox.showwarning("Warning", "Please enter a feed URL.")
            return
            
        if url in self.feeds:
            messagebox.showinfo("Info", "This feed is already added.")
            return
            
        # Validate URL format
        parsed = urlparse(url)
        if not parsed.scheme or not parsed.netloc:
            messagebox.showerror("Error", "Please enter a valid URL.")
            return
            
        self.status_var.set(f"Adding feed: {url}")
        self.add_feed_btn.config(state='disabled')
        
        # Add feed in a separate thread to avoid blocking UI
        thread = threading.Thread(target=self._add_feed_worker, args=(url,))
        thread.daemon = True
        thread.start()
        
    def _add_feed_worker(self, url):
        """Worker method to add feed in background thread."""
        try:
            # Fetch and parse the feed
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            feed = feedparser.parse(response.content)
            
            if feed.bozo and not feed.entries:
                raise Exception("Invalid RSS feed or no entries found")
                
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
                
                item = FeedItem(title, link, published, source_name, description)
                
                # Check if item already exists
                if not any(existing.id == item.id for existing in self.feed_items):
                    new_items.append(item)
                    
            self.feed_items.extend(new_items)
            
            # Update UI in main thread
            self.root.after(0, self._add_feed_complete, url, len(new_items))
            
        except Exception as e:
            self.root.after(0, self._add_feed_error, url, str(e))
            
    def _add_feed_complete(self, url, item_count):
        """Complete feed addition in main thread."""
        self.feed_url_var.set('')
        self.add_feed_btn.config(state='normal')
        self.status_var.set(f"Added feed: {url} ({item_count} items)")
        self.apply_saved_read_status()  # Apply saved read status to new items
        self.update_display()
        
    def _add_feed_error(self, url, error):
        """Handle feed addition error in main thread."""
        self.add_feed_btn.config(state='normal')
        self.status_var.set("Ready")
        messagebox.showerror("Error", f"Failed to add feed:\n{error}")
        
    def refresh_all_feeds(self):
        """Refresh all added feeds."""
        if not self.feeds:
            messagebox.showinfo("Info", "No feeds to refresh.")
            return
            
        self.status_var.set("Refreshing all feeds...")
        self.refresh_btn.config(state='disabled')
        
        thread = threading.Thread(target=self._refresh_all_worker)
        thread.daemon = True
        thread.start()
        
    def _refresh_all_worker(self):
        """Worker method to refresh all feeds."""
        total_new = 0
        
        for url in self.feeds[:]:  # Copy list to avoid modification during iteration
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
                    
                    item = FeedItem(title, link, published, source_name, description)
                    
                    # Check if item already exists
                    if not any(existing.id == item.id for existing in self.feed_items):
                        self.feed_items.append(item)
                        total_new += 1
                        
            except Exception as e:
                print(f"Error refreshing {url}: {e}")
                
        self.root.after(0, self._refresh_complete, total_new)
        
    def _refresh_complete(self, new_count):
        """Complete refresh in main thread."""
        self.refresh_btn.config(state='normal')
        self.status_var.set(f"Refresh complete. {new_count} new items.")
        self.apply_saved_read_status()  # Apply saved read status to new items
        self.update_display()
        
    def update_display(self):
        """Update the treeview display."""
        # Clear current items
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Filter items based on read status
        if self.hide_read_var.get():
            self.filtered_items = [item for item in self.feed_items if not item.is_read]
        else:
            self.filtered_items = self.feed_items[:]
            
        # Sort by published date (newest first)
        self.filtered_items.sort(key=lambda x: x.published, reverse=True)
        
        # Add items to treeview
        for item in self.filtered_items:
            status = "Read" if item.is_read else "Unread"
            tags = ('read',) if item.is_read else ('unread',)
            
            self.tree.insert('', 'end', values=(item.source, item.title, item.published, status), tags=tags)
            
        # Configure tag styles with modern colors
        self.tree.tag_configure('read', foreground='#6c757d', font=('Segoe UI', 9))
        self.tree.tag_configure('unread', foreground='#212529', font=('Segoe UI', 9, 'bold'))
        
        # Update counters
        total_items = len(self.feed_items)
        unread_items = len([item for item in self.feed_items if not item.is_read])
        
        self.total_label.config(text=str(total_items))
        self.unread_label.config(text=str(unread_items))
        
    def show_context_menu(self, event):
        """Show context menu on right click."""
        # Select the item under cursor
        item_id = self.tree.identify_row(event.y)
        if item_id:
            self.tree.selection_set(item_id)
            self.context_menu.post(event.x_root, event.y_root)
            
    def get_selected_item(self):
        """Get the currently selected feed item."""
        selection = self.tree.selection()
        if not selection:
            return None
            
        item_index = self.tree.index(selection[0])
        if 0 <= item_index < len(self.filtered_items):
            return self.filtered_items[item_index]
        return None
        
    def mark_selected_as_read(self):
        """Mark selected item as read."""
        item = self.get_selected_item()
        if item:
            item.is_read = True
            self.save_read_status()  # Save immediately
            self.update_display()
            
    def mark_selected_as_unread(self):
        """Mark selected item as unread."""
        item = self.get_selected_item()
        if item:
            item.is_read = False
            self.save_read_status()  # Save immediately
            self.update_display()
            
    def open_selected_link(self):
        """Open the link of the selected item in browser."""
        item = self.get_selected_item()
        if item and item.link:
            webbrowser.open(item.link)
            
    def on_item_double_click(self, event):
        """Handle double click on item - mark as read and open link."""
        item = self.get_selected_item()
        if item:
            item.is_read = True
            self.save_read_status()  # Save immediately
            self.update_display()
            if item.link:
                webbrowser.open(item.link)


def main():
    """Main function to run the application."""
    root = tk.Tk()
    app = RSSReader(root)
    
    # Default feeds to load on startup
    default_feeds = [
        "https://macmagazine.com.br/feed/",  # MacMagazine RSS
    ]
    
    # Add default feeds automatically
    for feed_url in default_feeds:
        app.feed_url_var.set(feed_url)
        app.add_feed()
    
    root.mainloop()


if __name__ == "__main__":
    main()
