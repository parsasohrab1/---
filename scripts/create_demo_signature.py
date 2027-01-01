"""Generate a private key in memory; output public demo trust anchor and detached signature only."""
import argparse,base64,json
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
p=argparse.ArgumentParser();p.add_argument("document",type=Path,help="Synthetic document");a=p.parse_args()
private=Ed25519PrivateKey.generate()
print(json.dumps({"key_id":"DEMO-ED25519","NPIP_DEMO_SIGNING_PUBLIC_KEY":base64.b64encode(private.public_key().public_bytes_raw()).decode(),
                  "signature_b64":base64.b64encode(private.sign(a.document.read_bytes())).decode(),"official_identity_verified":False},indent=2))
