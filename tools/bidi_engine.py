import re
import textwrap
import arabic_reshaper
from bidi.algorithm import get_display

# Strip harakat/diacritics because Text2 renders glyphs without GPOS mark attachment
# (combining marks with width=0 get misplaced onto adjacent letters after BiDi reversal)
_RESHAPER_CONFIG = {
    'delete_harakat': True,
    'support_ligatures': True,
    'RIAL': True,
    'shift_harakat_position': False
}

_reshaper = arabic_reshaper.ArabicReshaper(configuration=_RESHAPER_CONFIG)

# Invisible Unicode characters that confuse Text2 or BiDi layout
_INVISIBLE_RE = re.compile(r'[\u200b\u200c\u200d\u200e\u200f\u202a-\u202e\u2066-\u2069\ufeff]')

# Leading Naughty Dog control tags like |@28| that MUST stay at index 0
_LEADING_TAG_RE = re.compile(r'^(\s*(?:\|@[^|]+\|\s*)+)')

# Inline protected tokens
_TOKEN_RE = re.compile(r'(\|[^|]+\||<[^>]+>|\{[0-9]+\}|\[[A-Za-z0-9_]+\])')

def has_arabic(text: str) -> bool:
    return any('\u0600' <= c <= '\u06ff' or '\ufe70' <= c <= '\ufefc' for c in text)

def clean_invisible(text: str) -> str:
    text = _INVISIBLE_RE.sub('', text)
    # Replace NBSP with normal space
    text = text.replace('\u00a0', ' ')
    return text

def reshape_line(line: str) -> str:
    """
    Reshapes a single logical line of Arabic into visual LTR order using explicit
    RTL base direction (base_dir='R'), while keeping leading |@...| control tags
    pinned at index 0 and protecting inline game tokens.
    """
    if not line:
        return line
    line = clean_invisible(line)
    if not has_arabic(line):
        return line

    # Keep leading |@...| control tags strictly at the start of the string
    prefix = ''
    m_lead = _LEADING_TAG_RE.match(line)
    if m_lead:
        prefix = m_lead.group(1)
        line = line[len(prefix):]
        if not has_arabic(line):
            return prefix + line

    # Protect remaining inline in-game tokens and XML tags
    tokens = []
    def repl(m):
        tokens.append(m.group(0))
        return f"__TOK{len(tokens)-1}__"

    protected = _TOKEN_RE.sub(repl, line)

    # Reshape Arabic characters to Presentation Forms-B (with harakat removed)
    reshaped = _reshaper.reshape(protected)

    # Apply Unicode BiDi algorithm with explicit RTL base direction!
    # Without base_dir='R', lines starting with quotes, numbers, or tokens get
    # laid out LTR, putting punctuation and clauses in the wrong order.
    bidi_str = get_display(reshaped, base_dir='R')

    # Restore tokens (accounting for possible bidi inversion)
    for i, tok in enumerate(tokens):
        p1 = f"__TOK{i}__"
        p2 = f"__{i}KOT__"
        if p1 in bidi_str:
            bidi_str = bidi_str.replace(p1, tok)
        elif p2 in bidi_str:
            bidi_str = bidi_str.replace(p2, tok)
        else:
            bidi_str = re.sub(r'__\s*TOK' + str(i) + r'\s*__', tok, bidi_str)
            bidi_str = re.sub(r'__\s*' + str(i) + r'\s*KOT__', tok, bidi_str)

    return prefix + bidi_str

def reshape_text(text: str) -> str:
    """
    Reshapes Arabic text, preserving newlines, <br>, and \\ linebreaks.
    """
    if not text or not has_arabic(text):
        return text

    segments = re.split(r'(<br\s*/?>|<break/>|\r?\n|\\\\)', text)
    result = []
    for seg in segments:
        if re.match(r'^(<br\s*/?>|<break/>|\r?\n|\\\\)$', seg):
            result.append(seg)
        else:
            result.append(reshape_line(seg))

    return ''.join(result)

def _wrap_logical_lines(text: str, first_line_chars: int, next_line_chars: int) -> list[str]:
    """
    Wraps logical Arabic text into lines at word boundaries so Line 1 fits
    within first_line_chars (leaving space for the speaker name) and subsequent
    lines fit within next_line_chars.
    """
    words = text.split()
    if not words:
        return []

    lines = []
    cur = []
    cur_len = 0
    limit = first_line_chars

    for w in words:
        add_len = len(w) if not cur else len(w) + 1
        if cur and (cur_len + add_len > limit):
            lines.append(' '.join(cur))
            cur = [w]
            cur_len = len(w)
            limit = next_line_chars
        else:
            cur.append(w)
            cur_len += add_len

    if cur:
        lines.append(' '.join(cur))
    return lines

def wrap_and_reshape_subtitle(text: str, first_line_chars: int = 40, next_line_chars: int = 46, max_utf8_bytes: int = 440) -> str:
    """
    Pre-wraps long Arabic subtitles into short logical lines joined by <br> BEFORE
    applying BiDi reshaping per line.

    Why this is critical:
    1. Prevents the game's LTR auto-wrapper from wrapping a single reversed string
       bottom-to-top ("down to up").
    2. Line 1 is slightly shorter (40 chars) so the speaker tag (" :Joel") inserted
       at the end of Line 1 never overflows onto Line 2.
    3. Keeps total UTF-8 byte length safely under the engine's 512-byte buffer in
       0x141fe6058 (leaving room for the <font color="#...">:Speaker</font> tag)
       to prevent multi-page flashing and truncation.
    """
    if not text:
        return text
    text = clean_invisible(text).strip()
    if not has_arabic(text):
        return text

    # Extract any leading |@...| tag so it stays pinned at index 0
    prefix = ''
    m_lead = _LEADING_TAG_RE.match(text)
    if m_lead:
        prefix = m_lead.group(1)
        text = text[len(prefix):].strip()
        if not has_arabic(text):
            return prefix + text

    # Split on any existing explicit linebreaks first
    raw_segments = re.split(r'(?:<br\s*/?>|<break/>|\r?\n|\\\\)+', text)
    logical_lines = []
    for seg in raw_segments:
        seg = seg.strip()
        if not seg:
            continue
        f_lim = first_line_chars if not logical_lines else next_line_chars
        logical_lines.extend(_wrap_logical_lines(seg, f_lim, next_line_chars))

    if not logical_lines:
        return prefix

    # Reshape each logical line independently -> Line 1 stays on TOP, Line 2 BELOW!
    reshaped_lines = [reshape_line(ln) for ln in logical_lines]
    joined = prefix + '<br>'.join(reshaped_lines)

    # Guard against exceeding the 512-byte UTF-8 stack buffer in 0x141fe6058
    # (allow ~64 bytes headroom for <font color="#FFFFFFFF">:Speaker</font>)
    if len(joined.encode('utf-8')) > max_utf8_bytes:
        # Keep as many complete lines as fit safely within max_utf8_bytes
        kept = []
        cur_bytes = len(prefix.encode('utf-8'))
        for idx, rl in enumerate(reshaped_lines):
            sep_b = 4 if idx > 0 else 0  # len('<br>')
            rl_b = len(rl.encode('utf-8'))
            if cur_bytes + sep_b + rl_b <= max_utf8_bytes:
                kept.append(rl)
                cur_bytes += sep_b + rl_b
            else:
                break
        if kept:
            joined = prefix + '<br>'.join(kept)
        else:
            # Single super-long line: truncate at safe character boundary
            out = prefix
            for ch in reshaped_lines[0]:
                if len((out + ch).encode('utf-8')) > max_utf8_bytes:
                    break
                out += ch
            joined = out

    return joined

def wrap_and_reshape_doc(text: str, max_chars: int = 46) -> str:
    """
    Wraps long document paragraphs into lines of max_chars at word boundaries,
    and applies BiDi reshaping per-line, preserving <br> breaks so that the LTR
    game engine displays the document naturally from top to bottom.
    """
    if not text:
        return text
    text = clean_invisible(text)
    if not has_arabic(text):
        return text

    segments = re.split(r'(<br\s*/?>|<break/>|\r?\n|\\\\|\\)', text)
    result = []
    for seg in segments:
        if re.match(r'^(<br\s*/?>|<break/>|\r?\n|\\\\|\\)$', seg):
            result.append('<br>')
        else:
            seg = seg.strip()
            if not seg:
                continue
            lines = textwrap.wrap(seg, width=max_chars)
            for i, line in enumerate(lines):
                result.append(reshape_line(line))
                if i < len(lines) - 1:
                    result.append('<br>')

    return ''.join(result)
