"""
file_utils.py >>> Async file I/O operations
-------------
Basic file I/O functions for dev phase.
[DEPLOYMENT]: Add async, streaming, validation.
[PRODUCTION]: File sanitization, secure storage.
"""
import os

def list_files(directory):
    return [os.path.join(directory, f) for f in os.listdir(directory)]

def is_file_exists(file_path):
    return os.path.isfile(file_path)
