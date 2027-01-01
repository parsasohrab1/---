import argparse
from pathlib import Path
from app.provenance import import_ocds
parser=argparse.ArgumentParser(description="Import a lawfully acquired public OCDS JSON file; metadata only.")
parser.add_argument("file",type=Path);parser.add_argument("--source-url",required=True);parser.add_argument("--authorization",required=True)
parser.add_argument("--destination",type=Path,default=Path("data/real/local"))
a=parser.parse_args()
print(import_ocds(a.file,a.destination,a.source_url,a.authorization))
