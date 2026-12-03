"""Refuse to silently apply this frozen analysis to a different data snapshot."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
def verify_sources():
    spec=json.loads((HERE/'sources.json').read_text(encoding='utf-8'))
    for item in spec['inputs']:
        path=ROOT/item['path']
        data=path.read_bytes()
        digest=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        if digest!=item['git_blob_sha']:
            raise ValueError(f"Source snapshot mismatch: {item['path']} (expected {item['git_blob_sha']}, got {digest})")
    return spec['source_commit']

