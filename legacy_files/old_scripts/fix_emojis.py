#!/usr/bin/env python3
"""
Quick script to remove emojis from test_task2.py to fix Windows encoding issues.
"""

import re

def remove_emojis(text):
    """Remove all emoji characters from text."""
    emoji_pattern = re.compile(
        "["
        "\U0001f600-\U0001f64f"  # emoticons
        "\U0001f300-\U0001f5ff"  # symbols & pictographs
        "\U0001f680-\U0001f6ff"  # transport & map symbols
        "\U0001f1e0-\U0001f1ff"  # flags (iOS)
        "\U00002702-\U000027b0"
        "\U000024c2-\U0001f251"
        "]+", flags=re.UNICODE)
    return emoji_pattern.sub(' ', text).strip()

def fix_file():
    """Remove emojis from test_task2.py."""
    with open('test_task2.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Remove emojis
    fixed_content = remove_emojis(content)
    
    # Clean up extra spaces
    fixed_content = re.sub(r'  +', ' ', fixed_content)
    fixed_content = re.sub(r'^ +', '', fixed_content, flags=re.MULTILINE)
    
    with open('test_task2.py', 'w', encoding='utf-8') as f:
        f.write(fixed_content)
    
    print("✓ Emojis removed from test_task2.py")

if __name__ == "__main__":
    fix_file()