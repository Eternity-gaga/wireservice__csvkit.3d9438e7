#!/usr/bin/env python


def guess_format(filename):
    """
    Try to guess a file's format based on its extension (or lack thereof).
    """
    # Split the filename into name and extension
    parts = filename.lower().rsplit('.', 1)
    if len(parts) < 2:
        return 'unknown'
    
    extension = parts[1]
    
    # Common file extensions and their formats
    format_map = {
        'txt': 'text',
        'csv': 'csv',
        'json': 'json',
        'xml': 'xml',
        'html': 'html',
        'htm': 'html',
        'jpg': 'jpeg',
        'jpeg': 'jpeg',
        'png': 'png',
        'gif': 'gif',
        'pdf': 'pdf',
        'zip': 'zip',
        'tar': 'tar',
        'gz': 'gzip',
        'py': 'python',
        'js': 'javascript',
        'java': 'java',
        'c': 'c',
        'cpp': 'c++',
        'h': 'header',
        'md': 'markdown'
    }
    
    return format_map.get(extension, 'unknown')
