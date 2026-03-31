import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.website_manager_sqlite import WebsiteManager

def fix_db():
    print("Initializing WebsiteManager to fix DB schema...")
    wm = WebsiteManager()
    print("WebsiteManager initialized.")
    
    # Verify table exists
    with wm._get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='manual_check_queue'")
        if cursor.fetchone():
            print("SUCCESS: manual_check_queue table exists.")
        else:
            print("FAILURE: manual_check_queue table does NOT exist.")

if __name__ == "__main__":
    fix_db()
