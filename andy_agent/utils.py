# Utility functions (shared)
def ensure_dirs():
    import os
    from config import DATA_FOLDER, VIDEO_OUTPUT_DIR, LOG_DIR
    os.makedirs(DATA_FOLDER, exist_ok=True)
    os.makedirs(VIDEO_OUTPUT_DIR, exist_ok=True)
    os.makedirs(LOG_DIR, exist_ok=True)

def save_json(data, fname):
    import json
    with open(fname, 'w', encoding='utf8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_json(fname):
    import json
    with open(fname, 'r', encoding='utf8') as f:
        return json.load(f)

# Add more helpers as needed
