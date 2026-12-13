from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parent
entries=json.loads((root/'provenance/manifest.json').read_text(encoding='utf-8'))
for e in entries:
    p=root/e['path']
    assert p.is_file(),e['path']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'],e['path']
print('Verified',len(entries),'files')
