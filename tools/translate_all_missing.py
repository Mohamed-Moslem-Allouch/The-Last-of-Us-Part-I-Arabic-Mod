import os
import sys
import json
import time
import re
import struct
import threading
import urllib.parse
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_mod_files import ALL_SPEAKER_SIDS

_thread_local = threading.local()

def get_session():
    if not hasattr(_thread_local, "session"):
        s = requests.Session()
        s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        _thread_local.session = s
    return _thread_local.session

def has_arabic(text: str) -> bool:
    return any('\u0600' <= c <= '\u06ff' or '\ufe70' <= c <= '\ufefc' for c in text)

def read_text_entries(path: str):
    with open(path, 'rb') as f:
        data = f.read()
    count = struct.unpack('<I', data[:4])[0]
    base = 4 + count * 16
    entries = []
    for i in range(count):
        sid, off = struct.unpack('<QQ', data[4+i*16:20+i*16])
        end = data.find(b'\x00', base + off)
        text = data[base+off:end].decode('utf-8', errors='replace')
        entries.append((sid, text))
    return entries

def translate_batch_google(texts: list[str], retries: int = 4) -> list[str]:
    """
    Translates a batch of English strings to Arabic in a single HTTP request using
    a unique separator token, falling back to single-item calls if alignment differs.
    """
    SEP = " ||| "
    # Strip/protect leading |@...| tags and inline tags before joining
    protected_list = []
    tokens_per_item = []
    token_pat = re.compile(r'(<br\s*/?>|<break/>|\r?\n|\\\\|\|[^|]+\||\{[0-9]+\}|\[[A-Za-z0-9_]+\])')

    for text in texts:
        tokens = []
        def repl(m):
            tokens.append(m.group(0))
            return f" XTK{len(tokens)-1}X "
        p = token_pat.sub(repl, text.strip())
        # Normalize spaces
        p = re.sub(r'\s+', ' ', p).strip()
        protected_list.append(p)
        tokens_per_item.append(tokens)

    joined = "\n".join(protected_list)
    session = get_session()

    for attempt in range(retries):
        try:
            url = "https://translate.googleapis.com/translate_a/single"
            params = {
                "client": "gtx",
                "sl": "en",
                "tl": "ar",
                "dt": "t",
                "q": joined,
            }
            r = session.get(url, params=params, timeout=15)
            if r.status_code == 200:
                res = r.json()
                full_ar = "".join(seg[0] for seg in res[0] if seg and seg[0])
                lines = full_ar.split("\n")
                if len(lines) == len(texts):
                    out = []
                    for ar_line, tokens in zip(lines, tokens_per_item):
                        for i, tok in enumerate(tokens):
                            ar_line = re.sub(r'\s*XTK\s*' + str(i) + r'\s*X\s*', f' {tok} ', ar_line, flags=re.IGNORECASE)
                        ar_line = re.sub(r' +', ' ', ar_line).strip()
                        out.append(ar_line)
                    return out
            elif r.status_code == 429:
                time.sleep(1.5 * (attempt + 1))
                continue
        except Exception:
            time.sleep(0.5 * (attempt + 1))

    # Fallback: translate individually with dict-chrome-ex / gtx
    results = []
    for text, p, tokens in zip(texts, protected_list, tokens_per_item):
        ar_line = translate_single(p, tokens, retries=3)
        results.append(ar_line if ar_line else text)
    return results

def translate_single(protected: str, tokens: list[str], retries: int = 3) -> str:
    session = get_session()
    for attempt in range(retries):
        try:
            url = "https://translate.googleapis.com/translate_a/single"
            params = {"client": "gtx", "sl": "en", "tl": "ar", "dt": "t", "q": protected}
            r = session.get(url, params=params, timeout=12)
            if r.status_code == 200:
                res = r.json()
                ar_line = "".join(seg[0] for seg in res[0] if seg and seg[0])
                for i, tok in enumerate(tokens):
                    ar_line = re.sub(r'\s*XTK\s*' + str(i) + r'\s*X\s*', f' {tok} ', ar_line, flags=re.IGNORECASE)
                ar_line = re.sub(r' +', ' ', ar_line).strip()
                if has_arabic(ar_line):
                    return ar_line
            elif r.status_code == 429:
                time.sleep(1.5 * (attempt + 1))
        except Exception:
            time.sleep(0.5 * (attempt + 1))
    return ""

def run_full_translation():
    base_dir = r"c:\Users\SlouMa\Desktop\tlou1"
    ext_dir = os.path.join(base_dir, "extracted")
    sub_cache_path = os.path.join(ext_dir, "arabic_subtitles.json")
    notes_cache_path = os.path.join(ext_dir, "arabic_notes.json")

    with open(sub_cache_path, 'r', encoding='utf-8') as f:
        sub_cache = json.load(f)

    # 1. Collect ALL unique strings across BOTH eng.subtitles AND eng.subtitles-systemic
    all_needed = set()
    for fn in ['eng.subtitles', 'eng.subtitles-systemic']:
        for sid, txt in read_text_entries(os.path.join(ext_dir, 'text2', fn)):
            if sid in ALL_SPEAKER_SIDS:
                continue
            st = txt.strip()
            if not st:
                continue
            cleaned = re.sub(r'\|[^|]+\||<[^>]+>|\{[0-9]+\}|\[[A-Za-z0-9_]+\]', '', st)
            if not re.search(r'[A-Za-z]', cleaned):
                continue
            all_needed.add(st)

    to_translate = []
    for st in sorted(all_needed):
        entry = sub_cache.get(st)
        if not entry or not entry.get('ar') or not has_arabic(entry.get('ar', '')):
            to_translate.append(st)

    print(f"Total unique dialogue lines: {len(all_needed)}")
    print(f"Lines needing translation (missing + failed English): {len(to_translate)}", flush=True)

    # Batch into chunks of ~20 lines (keeping total URL query under ~1500 chars)
    batches = []
    cur_batch = []
    cur_len = 0
    for s in to_translate:
        # Don't batch lines that contain internal newlines (breaks split('\n'))
        if '\n' in s or '\r' in s:
            batches.append([s])
            continue
        if cur_batch and (len(cur_batch) >= 20 or cur_len + len(s) > 1200):
            batches.append(cur_batch)
            cur_batch = []
            cur_len = 0
        cur_batch.append(s)
        cur_len += len(s) + 4
    if cur_batch:
        batches.append(cur_batch)

    print(f"Created {len(batches)} batches for parallel translation...", flush=True)

    if batches:
        t0 = time.time()
        done_batches = 0
        done_lines = 0
        failed_lines = 0

        with ThreadPoolExecutor(max_workers=12) as executor:
            fut_map = {executor.submit(translate_batch_google, b): b for b in batches}
            for fut in as_completed(fut_map):
                batch = fut_map[fut]
                try:
                    ar_list = fut.result()
                    for en_s, ar_s in zip(batch, ar_list):
                        if ar_s and has_arabic(ar_s):
                            sub_cache[en_s] = {'ar': ar_s, 'ar_reshaped': ''}
                            done_lines += 1
                        else:
                            failed_lines += 1
                except Exception as e:
                    failed_lines += len(batch)
                done_batches += 1
                if done_batches % 40 == 0 or done_batches == len(batches):
                    print(f"  Progress: {done_batches}/{len(batches)} batches ({done_lines} translated, {failed_lines} failed) in {time.time()-t0:.1f}s", flush=True)
                    with open(sub_cache_path, 'w', encoding='utf-8') as f:
                        json.dump(sub_cache, f, ensure_ascii=False, indent=2)

        with open(sub_cache_path, 'w', encoding='utf-8') as f:
            json.dump(sub_cache, f, ensure_ascii=False, indent=2)
        print(f"Subtitles translation complete! Translated={done_lines}, Failed={failed_lines}", flush=True)

    # 2. Also fix failed notes in arabic_notes.json!
    with open(notes_cache_path, 'r', encoding='utf-8') as f:
        notes_cache = json.load(f)

    notes_to_fix = []
    for k, v in notes_cache.items():
        en = v.get('en', '').strip()
        ar = v.get('ar', '').strip()
        if en and not has_arabic(ar):
            cleaned = re.sub(r'\|[^|]+\||<[^>]+>|\{[0-9]+\}|\[[A-Za-z0-9_]+\]|\\+', '', en)
            if re.search(r'[A-Za-z]{2,}', cleaned):
                notes_to_fix.append((k, en))

    print(f"\nNotes needing translation in arabic_notes.json: {len(notes_to_fix)}", flush=True)
    if notes_to_fix:
        fixed_notes = 0
        for k, en in notes_to_fix:
            # Handle multi-line / <br> notes by splitting on <br> or \\
            parts = re.split(r'(<br\s*/?>|<break/>|\r?\n|\\\\|\\)', en)
            out_parts = []
            for part in parts:
                if not part.strip() or re.match(r'^(<br\s*/?>|<break/>|\r?\n|\\\\|\\)$', part):
                    out_parts.append(part)
                elif re.search(r'[A-Za-z]', part):
                    ar_p = translate_single(part, [], retries=3)
                    out_parts.append(ar_p if ar_p else part)
                else:
                    out_parts.append(part)
            full_ar = "".join(out_parts)
            if has_arabic(full_ar):
                notes_cache[k]['ar'] = full_ar
                notes_cache[k]['ar_reshaped'] = ''
                fixed_notes += 1
        with open(notes_cache_path, 'w', encoding='utf-8') as f:
            json.dump(notes_cache, f, ensure_ascii=False, indent=2)
        print(f"Fixed {fixed_notes}/{len(notes_to_fix)} notes in arabic_notes.json!", flush=True)

if __name__ == "__main__":
    run_full_translation()
