import json
import re

input_file = 'linux_commands.md'
output_file = 'commands.json'

commands = []

try:
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split by the separator we used
    raw_entries = content.split('\n---\n\n')

    for entry in raw_entries:
        if not entry.strip():
            continue
            
        # Parse Title
        title_match = re.search(r'^#\s+(.+)', entry, re.MULTILINE)
        if title_match:
            title = title_match.group(1).strip()
        else:
            continue # Skip if no title found

        # Parse Description (first paragraph after title)
        # We'll look for the first non-header line after the title
        lines = entry.split('\n')
        description = ""
        for i, line in enumerate(lines):
            if line.startswith('# '): # The title line
                continue
            if line.strip(): # First non-empty line
                description = line.strip()
                # If it's a link or empty, maybe take next. 
                # Our scraper puts the title then the content. 
                # Usually the first paragraph is the description.
                # Let's clean it up a bit (remove markdown links if any)
                break
        
        # Fallback description if it looks like a link or is too short?
        # Actually, let's just keep the raw text.
        
        commands.append({
            'title': title,
            'description': description[:200] + '...' if len(description) > 200 else description,
            'content': entry
        })

    print(f"Parsed {len(commands)} commands.")

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(commands, f, ensure_ascii=False, indent=2)

    print(f"Saved to {output_file}")

except Exception as e:
    print(f"Error: {e}")
