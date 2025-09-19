import re, json
import requests
from utils import LLM_API_URL, LLM_API_KEY, DEMO_MODE

PROMPT_TEMPLATE = '''You are a compliance assistant.\n\nWe will provide you with multiple document chunks from different documents. Identify contradictions, overlaps, and suggest unified wording.\n\nInput:\n{context_chunks}\n\nRespond in JSON with keys: findings (list), summary.'''


def call_llm(prompt: str, max_tokens=800):
    if not LLM_API_URL or not LLM_API_KEY:
        return {"raw": "No LLM credentials provided"}
    headers = {"Authorization": f"Bearer {LLM_API_KEY}", "Content-Type": "application/json"}
    payload = {"inputs": prompt, "max_new_tokens": max_tokens}
    r = requests.post(LLM_API_URL, headers=headers, json=payload, timeout=60)
    r.raise_for_status()
    return r.json()


def analyze_chunks(chunks_with_meta: list):
    # Demo-mode rule-based analyzer (no LLM) for offline demos
    if DEMO_MODE:
        findings = []
        texts_by_doc = {}
        time_mentions = {}  # doc_id -> list of (found_text, months)
        for c in chunks_with_meta:
            doc_id = c.get('doc_id', 'unknown')
            text = c.get('text','')
            texts_by_doc.setdefault(doc_id, []).append(text)
            # find time patterns like '3 months', '6 months', '2 years'
            for m in re.finditer(r"(\d+)\s*(months|month|years|year)", text, flags=re.I):
                num = int(m.group(1))
                unit = m.group(2).lower()
                months = num * 12 if 'year' in unit else num
                time_mentions.setdefault(doc_id, []).append((m.group(0), months, text))

        # detect contradictions between docs on month values
        docs = list(time_mentions.keys())
        for i in range(len(docs)):
            for j in range(i+1, len(docs)):
                d1 = docs[i]; d2 = docs[j]
                vals1 = set([t[1] for t in time_mentions[d1]])
                vals2 = set([t[1] for t in time_mentions[d2]])
                if vals1 and vals2 and vals1 != vals2:
                    # list the differing phrases
                    excerpts = []
                    for (ph,m,txt) in time_mentions[d1]:
                        excerpts.append({"doc_id": d1, "phrase": ph, "context": txt[:200]})
                    for (ph,m,txt) in time_mentions[d2]:
                        excerpts.append({"doc_id": d2, "phrase": ph, "context": txt[:200]})
                    findings.append({
                        "type": "DIRECT CONTRADICTION",
                        "docs": [d1,d2],
                        "excerpts": excerpts,
                        "suggestion": "Clarify which interval is authoritative (e.g., adopt the stricter/shorter interval), or add a rule that supersedes others."
                    })
        # duplicates/overlap: identical short sentences
        seen = {}
        for c in chunks_with_meta:
            s = c.get('text','').strip()
            if len(s) < 400 and s:
                seen.setdefault(s, []).append(c.get('doc_id'))
        for text, docs_list in seen.items():
            if len(docs_list) > 1:
                findings.append({
                    "type": "OVERLAP/DUPLICATE",
                    "docs": docs_list,
                    "excerpts": [{"phrase": text[:200]}],
                    "suggestion": "Remove duplicate copies or centralize this policy into a single authoritative document."
                })

        summary = f'Found {len(findings)} issues.'
        return {"findings": findings, "summary": summary}

    # Non-demo: call LLM with prompt
    items = []
    for c in chunks_with_meta:
        items.append(f"DOC:{c.get('doc_id')}\n{c.get('text')}\n---")
    prompt = PROMPT_TEMPLATE.format(context_chunks='\n'.join(items))
    resp = call_llm(prompt)
    # Try to parse
    if isinstance(resp, dict) and 'generated_text' in resp:
        txt = resp['generated_text']
    elif isinstance(resp, list) and resp and isinstance(resp[0], dict) and 'generated_text' in resp[0]:
        txt = resp[0]['generated_text']
    else:
        txt = str(resp)
    import re, json
    m = re.search(r'\{.*\}', txt, re.S)
    if m:
        try:
            return json.loads(m.group(0))
        except Exception:
            return {"raw": txt}
    return {"raw": txt}
