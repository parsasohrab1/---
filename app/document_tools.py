"""Bounded OCR and detached demo signature checks. No Iranian PKI trust or legal verification."""
import base64,binascii,io,os,shutil,subprocess,tempfile
from functools import lru_cache
from pathlib import Path
from PIL import Image
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature

@lru_cache(maxsize=1)
def ocr_languages():
    if not shutil.which("tesseract"):return []
    try:
        r=subprocess.run(["tesseract","--list-langs"],capture_output=True,text=True,timeout=5,check=True)
        return r.stdout.splitlines()[1:]
    except (OSError,subprocess.SubprocessError):return []
def capabilities():
    langs=ocr_languages()
    return {"ocr_farsi":"fas" in langs,"languages":langs,"pdf_rasterizer":bool(shutil.which("pdftoppm")),
            "detached_demo_signature":True,"official_pki_trust":False,"demo_trust_configured":bool(os.getenv("NPIP_DEMO_SIGNING_PUBLIC_KEY"))}
def run_ocr(path):
    if "fas" not in ocr_languages():return {"text":"","status":"farsi_language_unavailable","mode":"ocr"}
    try:
        lang="fas+eng" if "eng" in ocr_languages() else "fas"
        r=subprocess.run(["tesseract",str(path),"stdout","-l",lang,"--psm","6"],capture_output=True,text=True,timeout=15,check=True)
        text=r.stdout[:20000]
        return {"text":text,"status":"extracted" if text.strip() else "empty","mode":"ocr"}
    except (OSError,subprocess.SubprocessError):return {"text":"","status":"ocr_failed","mode":"ocr"}
def extract(raw,name):
    suffix=Path(name).suffix.lower()
    if suffix==".txt":
        return {"text":raw.decode("utf-8")[:20000],"status":"extracted","mode":"text"}
    with tempfile.TemporaryDirectory(prefix="napas-doc-") as folder:
        root=Path(folder)
        if suffix in (".png",".jpg",".jpeg"):
            with Image.open(io.BytesIO(raw)) as im:
                if im.format not in ("PNG","JPEG") or im.width*im.height>12_000_000:raise ValueError("Unsupported or oversized image")
                image=root/"page.png";im.convert("RGB").save(image)
            return run_ocr(image)
        if suffix==".pdf" and raw.startswith(b"%PDF-"):
            from pypdf import PdfReader
            reader=PdfReader(io.BytesIO(raw))
            if reader.is_encrypted or len(reader.pages)>30:raise ValueError("Encrypted/long PDF; limit 30 pages")
            texts=[(p.extract_text() or "") for p in reader.pages];text="\n".join(texts)[:20000]
            if text.strip():
                # Mixed pages may still require additional OCR; avoid false complete coverage.
                return {"text":text,"status":"partial_text" if any(not x.strip() for x in texts) else "extracted","mode":"pdf_text"}
            if "fas" not in ocr_languages():return {"text":"","status":"farsi_language_unavailable","mode":"ocr"}
            if not shutil.which("pdftoppm"):return {"text":"","status":"pdf_rasterizer_unavailable","mode":"ocr"}
            pdf=root/"file.pdf";pdf.write_bytes(raw)
            try:
                subprocess.run(["pdftoppm","-f","1","-l",str(min(3,len(reader.pages))),"-scale-to","1800","-png",str(pdf),str(root/"page")],
                               capture_output=True,timeout=20,check=True)
            except (OSError,subprocess.SubprocessError):return {"text":"","status":"rasterization_failed","mode":"ocr"}
            results=[run_ocr(p) for p in sorted(root.glob("page-*.png"))]
            text="\n".join(r["text"] for r in results)[:20000]
            status="partial_ocr" if len(reader.pages)>3 or any(r["status"]!="extracted" for r in results) else "extracted"
            return {"text":text,"status":status if text.strip() else "empty_or_failed","mode":"ocr"}
    raise ValueError("Only UTF-8 TXT, PDF, PNG or JPEG supported")
def verify_demo_signature(raw,signature_b64=None,key_id=None):
    if not signature_b64:return {"status":"not_provided","official_identity_verified":False}
    trusted=os.getenv("NPIP_DEMO_SIGNING_PUBLIC_KEY","")
    if key_id!="DEMO-ED25519" or not trusted:return {"status":"untrusted_key","official_identity_verified":False}
    try:
        key=Ed25519PublicKey.from_public_bytes(base64.b64decode(trusted,validate=True))
        signature=base64.b64decode(signature_b64,validate=True)
        key.verify(signature,raw)
        return {"status":"valid_demo_signature","official_identity_verified":False,"algorithm":"Ed25519"}
    except (ValueError,binascii.Error,InvalidSignature):
        return {"status":"invalid_signature_or_key","official_identity_verified":False}
