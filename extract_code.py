import json
import os

log_path = r'C:\Users\adith\.gemini\antigravity\brain\e4e0ad39-f364-4aaa-b422-a908215d9c2f\.system_generated\logs\overview.txt'
output_path = r'd:\Digital twin in healthcare\index.html'

try:
    with open(log_path, 'r', encoding='utf-8') as f:
        first_line = f.readline()
        data = json.loads(first_line)
        content = data.get('content', '')
        
        # The content has <USER_REQUEST>\n...HTML...\n</USER_REQUEST>
        start_tag = '<USER_REQUEST>\n'
        end_tag = '\n</USER_REQUEST>'
        
        start_idx = content.find(start_tag)
        end_idx = content.find(end_tag)
        
        if start_idx != -1 and end_idx != -1:
            html_code = content[start_idx + len(start_tag):end_idx]
            with open(output_path, 'w', encoding='utf-8') as out:
                out.write(html_code)
            print(f"Successfully extracted HTML to {output_path}")
        else:
            # Maybe it doesn't have the tags? Let's just try to find <!DOCTYPE html>
            html_start = content.find('<!DOCTYPE html>')
            if html_start != -1:
                html_code = content[html_start:]
                # Try to find end of html if possible, but for now just write it
                with open(output_path, 'w', encoding='utf-8') as out:
                    out.write(html_code)
                print(f"Extracted HTML starting from <!DOCTYPE html> to {output_path}")
            else:
                print("Could not find HTML content in the log line.")
except Exception as e:
    print(f"Error: {e}")
