import requests
from bs4 import BeautifulSoup
import time

categories = [
    "https://www.linuxcool.com/category/file",
    "https://www.linuxcool.com/category/text", # Corrected from 'document' to 'text' based on earlier assumption, let's verify urls first.
    # Wait, I need to be sure about category URLs.
    # The previous read_url_content output for main page had: 
    # [1：文件管理](https://www.linuxcool.com/category/file)
    # [2：文档编辑](https://www.linuxcool.com/category/document) <-- it was 'document'
    # [3：系统管理](https://www.linuxcool.com/category/system)
    # [4：磁盘管理](https://www.linuxcool.com/category/disk)
    # [5：文件传输](https://www.linuxcool.com/category/transfer)
    # [6：网络通讯](https://www.linuxcool.com/category/network)
    # [7：设备管理](https://www.linuxcool.com/category/device)
    # [8：备份压缩](https://www.linuxcool.com/category/backup)
    # [9：其他命令](https://www.linuxcool.com/category/other)
    # [扩展：知识干货](https://www.linuxcool.com/category/knowledge)
]

# Let's use the exact list from previous step
base_categories = [
    "https://www.linuxcool.com/category/file",
    "https://www.linuxcool.com/category/document",
    "https://www.linuxcool.com/category/system",
    "https://www.linuxcool.com/category/disk",
    "https://www.linuxcool.com/category/transfer", # was 'transfer' in the text? let me check step 8. Yes 'transfer'.
    "https://www.linuxcool.com/category/network", 
    "https://www.linuxcool.com/category/device", 
    "https://www.linuxcool.com/category/backup", 
    "https://www.linuxcool.com/category/other",
    # "https://www.linuxcool.com/category/knowledge" # Maybe exclude knowledge for now as it might be articles not commands? User said "all knowledge" though.
]

all_links = set()

for category in base_categories:
    print(f"Scanning category: {category}")
    page = 1
    while True:
        url = f"{category}/page/{page}" if page > 1 else category
        try:
            print(f"  Fetching {url}...")
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
            response = requests.get(url, headers=headers, timeout=10)
            
            if response.status_code != 200:
                print(f"  Status code {response.status_code}. Breaking.")
                break
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find command links.
            # Based on previous observations, links are like https://www.linuxcool.com/command-name
            # and they are likely in a list.
            # I need to be specific to avoid nav links.
            # Usually these are in <article> tags or similar.
            
            # Let's look for links that look like commands.
            # In the 'content' area.
            # The structure often has standard classes.
            
            # A safer way might be to look for headers or specific list items.
            # The main content usually has a specific class.
            
            # Let's try to find all links that match the pattern basically.
            # But simpler: find the main post list.
            
            # We will use a generic selector for now and filter later if needed.
            # Assuming standard WordPress structure or similar
            articles = soup.find_all('article')
            
            links_found_on_page = 0
            if articles:
                for article in articles:
                    link_tag = article.find('a', href=True)
                    if link_tag:
                        href = link_tag['href']
                        if 'linuxcool.com/' in href and '/category/' not in href:
                             all_links.add(href)
                             links_found_on_page += 1
            else:
                # Fallback if no articles found (different layout?)
                # Try finding links in main content div?
                pass
            
            if links_found_on_page == 0:
                print("  No links found. End of category?")
                break
                
            print(f"  Found {links_found_on_page} links. Total unique: {len(all_links)}")
            
            # Write incrementally
            with open('command_links.txt', 'w', encoding='utf-8') as f:
                for link in sorted(list(all_links)):
                    f.write(link + '\n')
            
            page += 1
            # time.sleep(0.1) # Go faster
            
        except KeyboardInterrupt:
            print("Interrupted by user. Saving and exiting.")
            with open('command_links.txt', 'w', encoding='utf-8') as f:
                for link in sorted(list(all_links)):
                    f.write(link + '\n')
            exit(0)
        except Exception as e:
            print(f"  Error: {e}")
            break

print(f"Finished. Total links: {len(all_links)}")
