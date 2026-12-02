"""Keep this dated analysis tied to its archived Git source bytes."""
from pathlib import Path
import json, hashlib

def verify_sources():
    here=Path(__file__).resolve().parent
    repo=here.parents[3]
    for source in json.loads((here/'source_files.json').read_text()):
        path=repo/source['path']
        data=path.read_bytes()
        actual=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        if actual!=source['blob_sha']:
            raise ValueError(f"Input changed since the frozen snapshot: {path}. Use the recorded source commit or create a new analysis snapshot.")

if __name__=='__main__':
    verify_sources()
    print('All seven input files match their archived Git blobs.')
