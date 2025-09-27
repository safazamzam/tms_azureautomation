#!/usr/bin/env python3
"""
Careful emoji removal script that preserves indentation.
Uses specific emoji replacements instead of regex patterns.
"""

import os

def fix_script_carefully(filepath):
    """Remove specific emojis while preserving indentation."""
    
    # Define specific emoji replacements
    emoji_replacements = {
        '✅': '[OK]',
        '❌': '[ERROR]', 
        '📊': '[DATA]',
        '📋': '[STEP]',
        '📅': '[DATE]',
        '📤': '[SEND]',
        '🧪': '[TEST]',
        '⏰': '[TIME]',
        '🔍': '[CHECK]',
        '🎯': '[TARGET]',
        '🚀': '[START]',
        '⚡': '[FAST]',
        '💡': '[INFO]',
        '🌟': '[STAR]',
        '🎉': '[SUCCESS]',
        '🔥': '[HOT]',
        '🤔': '[THINK]'
    }
    
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Replace emojis with text equivalents
        fixed_content = content
        for emoji, replacement in emoji_replacements.items():
            fixed_content = fixed_content.replace(emoji, replacement)
        
        # Create backup
        backup_path = f"{filepath}.safe_backup"
        with open(backup_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        # Write fixed version
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(fixed_content)
        
        print(f"✓ Fixed {filepath} - emojis replaced with text")
        return True
        
    except Exception as e:
        print(f"✗ Error fixing {filepath}: {e}")
        return False

def main():
    """Fix all script files carefully."""
    script_files = [
        'main.py',
        'task2_inbound.py',
        'task3_outbound.py',
        'test_task1.py',
        'test_task2.py', 
        'test_task3.py'
    ]
    
    print("🔧 CAREFUL EMOJI REPLACEMENT TOOL")
    print("=" * 40)
    print("Replacing emojis with text equivalents...")
    print()
    
    success_count = 0
    
    for script_file in script_files:
        if os.path.exists(script_file):
            if fix_script_carefully(script_file):
                success_count += 1
        else:
            print(f"✗ File not found: {script_file}")
    
    print()
    print(f"✓ Successfully fixed {success_count}/{len(script_files)} files")
    print("✓ Emojis replaced with Windows-compatible text")
    
if __name__ == "__main__":
    main()