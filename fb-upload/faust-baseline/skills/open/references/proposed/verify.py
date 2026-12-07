"""Offline integrity check. Not a behavioral test or signature verifier."""
import pathlib,json,hashlib,sys
root=pathlib.Path(__file__).resolve().parent.parent
try:
    inventory=json.loads((root/'proposed/inventory.json').read_text())
    for name, expected in inventory.items():
        path=(root/name).resolve()
        if root not in path.parents: raise ValueError('Unsafe path: '+name)
        data=path.read_bytes()
        if len(data)!=expected['bytes'] or hashlib.sha256(data).hexdigest()!=expected['sha256']: raise ValueError('Mismatch: '+name)
    print('PASS: listed bytes and hashes match. No claim of authenticity or compliance.')
except Exception as exc:
    print('FAIL:',exc); sys.exit(1)
