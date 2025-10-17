import hashlib
import json


def hash_content(data):
    if isinstance(data, dict):
        content = json.dumps(data, sort_keys=True)
    else:
        content = str(data)
    return hashlib.sha256(content.encode()).hexdigest()


def has_changed(old_hash, new_hash):
    return old_hash != new_hash