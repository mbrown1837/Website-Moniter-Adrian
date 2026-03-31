import sys
import os
import logging

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.website_manager_sqlite import WebsiteManagerSQLite

def add_email_to_all_sites(email_to_add):
    # Setup basic logging to console
    logging.basicConfig(level=logging.INFO, format='%(message)s')
    
    try:
        manager = WebsiteManagerSQLite()
        websites = manager.list_websites()
        
        updated_count = 0
        
        print(f"Found {len(websites)} websites. Checking for {email_to_add}...")
        for s_id, site in websites.items():
            print(f" - Found site: {site.get('name')} ({s_id}) with emails: {site.get('notification_emails')}")
            
        for site_id, website in websites.items():
            emails = website.get('notification_emails', [])
            # Ensure emails is a list (handle potential None or other types if data is messy)
            if emails is None:
                emails = []
            elif not isinstance(emails, list):
                # If it's a string (maybe comma separated), try to parse or wrap it
                if isinstance(emails, str):
                    if ',' in emails:
                        emails = [e.strip() for e in emails.split(',')]
                    else:
                        emails = [emails]
                else:
                    emails = []
            
            if email_to_add not in emails:
                emails.append(email_to_add)
                if manager.update_website(site_id, {'notification_emails': emails}):
                    print(f"Updated {website.get('name')} ({site_id})")
                    updated_count += 1
                else:
                    print(f"Failed to update {website.get('name')} ({site_id})")
            else:
                print(f"Skipping {website.get('name')} - email already present")
                
        print(f"Finished. Updated {updated_count} websites.")
        
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    add_email_to_all_sites("digitalclicsdev@gmail.com")
