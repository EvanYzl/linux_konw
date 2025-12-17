import requests
from bs4 import BeautifulSoup
import time
import os

input_file = 'command_links.txt'
output_file = 'linux_commands.md'

def html_to_markdown(soup):
    # This is a basic converter. 
    # Title
    h1 = soup.find('h1')
    title = h1.get_text(strip=True).replace(' – Linux命令大全(手册)', '') if h1 else 'Unknown Command'
    
    # Content
    # Use the article tag or main content area
    article = soup.find('article')
    if not article:
        return None
        
    md_lines = []
    md_lines.append(f"# {title}\n")
    
    # We iterate over children of the content div to preserve order
    # The content usually is in a div with class 'entry-content' or similar within article
    content_div = article.find('div', class_='entry-content') or article
    
    for element in content_div.find_all(['p', 'h2', 'h3', 'h4', 'ul', 'ol', 'pre', 'table']):
        if element.name == 'p':
            text = element.get_text(strip=True)
            if text:
                md_lines.append(text + "\n")
        elif element.name in ['h2', 'h3', 'h4']:
            level = int(element.name[1])
            md_lines.append(f"{'#' * (level + 1)} {element.get_text(strip=True)}\n")
        elif element.name == 'ul':
            for li in element.find_all('li'):
                md_lines.append(f"- {li.get_text(strip=True)}")
            md_lines.append("")
        elif element.name == 'ol':
            for i, li in enumerate(element.find_all('li'), 1):
                md_lines.append(f"{i}. {li.get_text(strip=True)}")
            md_lines.append("")
        elif element.name == 'pre':
            # Code blocks
            code = element.get_text(strip=True)
            md_lines.append(f"```\n{code}\n```\n")
        elif element.name == 'table':
            # Simple table to markdown
            md_lines.append("Reference Table:\n")
            rows = element.find_all('tr')
            for row in rows:
                cols = row.find_all(['td', 'th'])
                col_texts = [c.get_text(strip=True) for c in cols]
                md_lines.append(" | ".join(col_texts))
            md_lines.append("")
            
    return "\n".join(md_lines)

links = []
if os.path.exists(input_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        links = [l.strip() for l in f.readlines() if l.strip()]

print(f"Found {len(links)} links to scrape.")

with open(output_file, 'w', encoding='utf-8') as out_f:
    out_f.write("# Linux Command Collection\n\n")
    
    # Process links (limit to first 2000 for now)
    # I will set a limit to avoid timeout in this specific run
    limit = 2000
    count = 0
    
    for link in links:
        if count >= limit:
            break
            
        print(f"Scraping {count+1}/{len(links)}: {link}")
        try:
            # Retry logic
            for attempt in range(3):
                try:
                    resp = requests.get(link, timeout=10, headers={'User-Agent': 'Mozilla/5.0'})
                    if resp.status_code == 200:
                        break
                except:
                    time.sleep(2)
            
            if resp.status_code != 200:
                print(f"Failed to fetch {link}")
                continue
                
            soup = BeautifulSoup(resp.content, 'html.parser')
            markdown = html_to_markdown(soup)
            
            if markdown:
                out_f.write(markdown)
                out_f.write("\n---\n\n")
                out_f.flush() # Ensure write
            else:
                print("Could not find content content.")
                
            count += 1
            # fast scraping? 
            # time.sleep(0.5) 
            
        except Exception as e:
            print(f"Error scraping {link}: {e}")

print("Done.")
