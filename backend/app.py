import falcon
from falcon import Request, Response
import uuid, os
from utils import UPLOAD_DIR, DEMO_MODE
from extract import extract, extract_text_from_txt_bytes
from chunking import chunk_text
from contradictions import analyze_chunks

class UploadResource:
    def on_post(self, req: Request, resp: Response):
        # Accept multipart form file uploads (field name 'file' multiple times)
        media = req.get_media()
        files = []
        if isinstance(media, list):
            files = media
        else:
            files = [media]

        saved = []
        all_chunks = []
        doc_id_map = {}
        for f in files:
            # Part has filename and stream
            filename = getattr(f, 'filename', None) or f"uploaded_{uuid.uuid4().hex}.bin"
            unique = f"{uuid.uuid4().hex}_{filename}"
            path = os.path.join(UPLOAD_DIR, unique)
            # write bytes
            with open(path, 'wb') as wf:
                wf.write(f.stream.read())
            saved.append(path)
            # For demo: if text-like, extract by decoding; else try extract()
            text_entries = []
            try:
                bts = open(path, 'rb').read()
                # if file extension is .txt or content decodes to readable text, use it
                try:
                    txt = bts.decode('utf-8', errors='ignore').strip()
                    if txt:
                        text_entries = [{"text": line} for line in txt.splitlines() if line.strip()]
                except Exception:
                    text_entries = extract(path)
            except Exception:
                text_entries = extract(path)
            full_text = "\n".join([e.get('text','') for e in text_entries if e.get('text')])
            if not full_text:
                full_text = "(no extractable text)"
            chunks = chunk_text(full_text)
            doc_id = unique
            doc_id_map[doc_id] = filename
            for i, c in enumerate(chunks):
                all_chunks.append({"doc_id": doc_id, "chunk_index": i, "text": c})

        # Keep sample size small for demo
        sample = all_chunks[:60]
        analysis = analyze_chunks(sample)
        resp.media = {"status": "ok", "docs": list(doc_id_map.values()), "analysis": analysis, "demo_mode": DEMO_MODE}

app = falcon.App()
app.add_route('/upload', UploadResource())

if __name__ == '__main__':
    from wsgiref import simple_server
    httpd = simple_server.make_server('0.0.0.0', 8000, app)
    print('Serving on port 8000...')
    httpd.serve_forever()
