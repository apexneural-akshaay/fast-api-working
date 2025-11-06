"""Utility for managing Bootstrap documentation files with Gemini"""

import os
import glob
from google import genai
from typing import Optional, List, Dict, Tuple
from utils.api_keys import get_gemini_key

def get_bootstrap_docs_dir():
    """Get the path to Bootstrap docs directory"""
    current_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    docs_dir = os.path.join(current_dir, 'docs', 'bootstrap')
    return docs_dir

def find_bootstrap_docs() -> List[str]:
    """Find all Bootstrap documentation files"""
    docs_dir = get_bootstrap_docs_dir()
    if not os.path.exists(docs_dir):
        return []
    
    # Look for common documentation file extensions - skip README.md
    patterns = ['*.pdf']  # Only PDF files for Bootstrap docs
    files = []
    for pattern in patterns:
        found_files = glob.glob(os.path.join(docs_dir, pattern))
        # Filter out README.md
        files.extend([f for f in found_files if not os.path.basename(f).lower().startswith('readme')])
        found_files_recursive = glob.glob(os.path.join(docs_dir, '**', pattern), recursive=True)
        files.extend([f for f in found_files_recursive if not os.path.basename(f).lower().startswith('readme')])
    
    return files

def get_existing_bootstrap_files(gemini_client: genai.Client) -> Dict[str, Tuple[str, str]]:
    """List existing files in Gemini and return dict of filename -> (uri, mime_type)"""
    existing_files = {}
    try:
        # List all files in Gemini (returns a Pager which is iterable)
        file_pager = gemini_client.files.list()
        
        for file_obj in file_pager:
            try:
                # Get file name - check multiple possible attributes
                file_name = ""
                if hasattr(file_obj, 'name') and file_obj.name:
                    file_name = file_obj.name.lower()
                elif hasattr(file_obj, 'display_name') and file_obj.display_name:
                    file_name = file_obj.display_name.lower()
                
                # Check if file is a PDF (likely Bootstrap doc) - check both name and MIME type
                is_pdf = file_name.endswith('.pdf') if file_name else False
                is_bootstrap = 'bootstrap' in file_name if file_name else False
                mime_is_pdf = hasattr(file_obj, 'mime_type') and file_obj.mime_type and 'pdf' in file_obj.mime_type.lower()
                
                if is_pdf or is_bootstrap or mime_is_pdf:
                    # Get URI
                    file_uri = file_obj.uri if hasattr(file_obj, 'uri') else str(file_obj)
                    # Get MIME type
                    mime_type = file_obj.mime_type if hasattr(file_obj, 'mime_type') and file_obj.mime_type else 'application/pdf'
                    # Use basename as key for matching
                    key = os.path.basename(file_name) if file_name else os.path.basename(file_uri) if file_uri else file_uri
                    existing_files[key] = (file_uri, mime_type)
            except Exception as e:
                # Skip individual file errors
                continue
    except Exception as e:
        print(f"[WARN] Failed to list existing files: {e}")
        import traceback
        traceback.print_exc()
    
    return existing_files

def upload_bootstrap_docs_to_gemini(gemini_client: genai.Client) -> List[Tuple[str, str]]:
    """Upload Bootstrap documentation files to Gemini and return list of (uri, mime_type) tuples"""
    doc_files = find_bootstrap_docs()
    if not doc_files:
        print("[WARN] No Bootstrap documentation files found in docs/bootstrap/")
        print("[INFO] Please add Bootstrap documentation files (.md, .html, .txt, .pdf) to docs/bootstrap/")
        return []
    
    # Check existing files first
    existing_files = get_existing_bootstrap_files(gemini_client)
    print(f"[LOG] Found {len(existing_files)} existing Bootstrap file(s) in Gemini")
    
    uploaded_files = []
    print(f"[LOG] Found {len(doc_files)} Bootstrap documentation file(s) locally")
    
    # MIME type mapping
    mime_types = {
        '.pdf': 'application/pdf',
        '.md': 'text/markdown',
        '.html': 'text/html',
        '.txt': 'text/plain'
    }
    
    for doc_file in doc_files:
        try:
            file_name = os.path.basename(doc_file)
            file_ext = os.path.splitext(doc_file)[1].lower()
            mime_type = mime_types.get(file_ext, 'application/octet-stream')
            
            # Check if file already exists in Gemini
            if file_name in existing_files:
                uri, existing_mime = existing_files[file_name]
                print(f"[LOG] Bootstrap doc already exists: {file_name} (URI: {uri}, MIME: {existing_mime})")
                uploaded_files.append((uri, existing_mime))
                continue
            
            # Upload file to Gemini if not found
            print(f"[LOG] Uploading Bootstrap doc: {file_name}")
            uploaded_file = gemini_client.files.upload(file=doc_file, config={'mime_type': mime_type})
            # Get actual MIME type from uploaded file
            actual_mime = uploaded_file.mime_type if hasattr(uploaded_file, 'mime_type') else mime_type
            uploaded_files.append((uploaded_file.uri, actual_mime))
            print(f"[LOG] Successfully uploaded: {file_name} (URI: {uploaded_file.uri}, MIME: {actual_mime})")
        except Exception as e:
            print(f"[WARN] Failed to upload {doc_file}: {e}")
            import traceback
            traceback.print_exc()
            continue
    
    return uploaded_files

def get_or_upload_bootstrap_docs(gemini_client: genai.Client) -> List[Tuple[str, str]]:
    """Get existing uploaded Bootstrap docs or upload new ones"""
    # Returns list of (uri, mime_type) tuples
    return upload_bootstrap_docs_to_gemini(gemini_client)

