#!/usr/bin/env python3
"""
Windows-compatible emoji removal script for all automation files.
Removes Unicode emojis that cause encoding issues on Windows PowerShell.
"""

import re
import os
from pathlib import Path

def remove_emojis(text):
    """Remove all emoji characters from text."""
    # Comprehensive emoji pattern
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"  # emoticons
        "\U0001F300-\U0001F5FF"  # symbols & pictographs  
        "\U0001F680-\U0001F6FF"  # transport & map symbols
        "\U0001F1E0-\U0001F1FF"  # flags (iOS)
        "\U00002700-\U000027BF"  # dingbats
        "\U0001F900-\U0001F9FF"  # supplemental symbols
        "\U00002600-\U000026FF"  # miscellaneous symbols
        "\U0001F018-\U0001F270"  # various symbols
        "]+", 
        flags=re.UNICODE
    )
    return emoji_pattern.sub('', text)

def fix_script_file(filepath):
    """Remove emojis from a Python script file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Remove emojis
        fixed_content = remove_emojis(content)
        
        # Clean up any double spaces that might result
        fixed_content = re.sub(r'  +', ' ', fixed_content)
        
        # Write the fixed content
        backup_path = f"{filepath}.backup"
        
        # Create backup
        with open(backup_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Write fixed version  
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(fixed_content)
        
        print(f"✓ Fixed {filepath} (backup saved as {backup_path})")
        return True
        
    except Exception as e:
        print(f"✗ Error fixing {filepath}: {e}")
        return False

def main():
    """Fix all main script files."""
    script_files = [
        'main.py',
        'task2_inbound.py', 
        'task3_outbound.py'
    ]
    
    print("🔧 EMOJI REMOVAL TOOL FOR WINDOWS COMPATIBILITY")
    print("=" * 55)
    print("Removing Unicode emojis from automation scripts...")
    print()
    
    success_count = 0
    
    for script_file in script_files:
        if os.path.exists(script_file):
            if fix_script_file(script_file):
                success_count += 1
        else:
            print(f"✗ File not found: {script_file}")
    
    print()
    print(f"✓ Successfully fixed {success_count}/{len(script_files)} files")
    print("✓ Backup files created with .backup extension")
    print("✓ Scripts should now run without Unicode errors on Windows!")

if __name__ == "__main__":
    main()