"""青空文庫のテキストの注記とルビを除き、本文だけにする。

注記の書き方: https://www.aozora.gr.jp/annotation/
"""

import re
import unicodedata

RULE = re.compile(r"^-{20,}\s*$", re.M)  # 冒頭の記号の説明を囲む線
LEGEND = re.compile(r"記号|表記について|入力者注")
FOOTER = re.compile(r"^[ 　=]*(?:底本|定本)(?:・初出)?(?:[：:]|「[^」\n]*」[^\n]*(?:社|店|文庫)[^\n]*$)", re.M)
GAIJI = re.compile(r"※［＃((?:[^［］]|［[^［］]*］)*)］")
MEN_KU_TEN = re.compile(r"(?<![\d-])([12])-(\d{1,2})-(\d{1,2})(?![\d-])")
CODE_POINT = re.compile(r"U\+([0-9A-Fa-f]{4,6})")
NOTE = re.compile(r"［＃(?:(?:[^［］]|［[^［］]*］)*|[^］\n]*)］")
BLANK_LINES = re.compile(r"\A(?:[ 　]*\n)+")
RUBY = re.compile(r"《[^《》\n]*》")
LATIN = re.compile(r"〔([^〔〕]*)〕")
# アクセント分解: https://www.aozora.gr.jp/accent_separation.html
# 「l'amour」「qu'il」のアポストロフィーや、文の区切りの「:」「,」をアクセントとして読まないように、
# 紛らわしい組み合わせは除く
ACCENTS = {"`": "\u0300", "'": "\u0301", "^": "\u0302", "~": "\u0303", ":": "\u0308", "&": "\u030a", ",": "\u0327", "_": "\u0304"}
LIGATURES = {"ae&": "æ", "AE&": "Æ", "oe&": "œ", "OE&": "Œ", "s&": "ß"}
STROKES = dict(zip("dhiloDLO", "đħɨłøĐŁØ"))
ACCENTED = re.compile(
    r"ae&|AE&|oe&|OE&|s&|[dhiloDLO]/(?=[A-Za-z])"
    r"|[A-Za-z][`^~_]|[aAuU]&|(?<![qQ])[aeiouyAEIOUY]'|[aeiouyAEIOUY]:(?=[A-Za-z])|[cstCST],(?=[A-Za-z])"
)
MISSING = "〓"  # 文字コードの分からない外字
# 本文に書かれた記号は外字の注記で表される。注記とルビを除き終えるまで、別の文字に置き換えておく
HIDDEN = {mark: chr(0xF0000 + i) for i, mark in enumerate("《》｜［］※")}
SHOWN = str.maketrans({hidden: mark for mark, hidden in HIDDEN.items()})


def jis_character(plane: int, row: int, cell: int) -> str | None:
    """JIS X 0213 の面区点番号の文字。"""
    body = bytes([row + 0xA0, cell + 0xA0]) if 1 <= row <= 94 and 1 <= cell <= 94 else b""
    try:
        return (b"\x8f" * (plane - 1) + body).decode("euc_jis_2004") or None
    except UnicodeDecodeError:
        return None


def gaiji_character(match: re.Match) -> str:
    note = match[1]
    if code := CODE_POINT.search(note):
        character = chr(int(code[1], 16))
    elif jis := MEN_KU_TEN.search(note):
        character = jis_character(*map(int, jis.groups())) or MISSING
    else:
        character = MISSING
    return HIDDEN.get(character, character)


def accented_character(match: re.Match) -> str:
    parts = match[0]
    if parts in LIGATURES:
        return LIGATURES[parts]
    letter, mark = parts
    return STROKES[letter] if mark == "/" else unicodedata.normalize("NFC", letter + ACCENTS[mark])


def latin_text(match: re.Match) -> str:
    """〔te^te-a`-te^te〕を「tête-à-tête」にする。アクセント分解でない〔〕は、本文の記号なのでそのまま残す。"""
    text, count = ACCENTED.subn(accented_character, match[1])
    return text if count else match[0]


def body_text(text: str) -> str:
    """題名・著者名と記号の説明（冒頭）と、底本などの記載（末尾）を除いた部分。"""
    rules = list(RULE.finditer(text))
    if len(rules) >= 2 and LEGEND.search(text, rules[0].end(), rules[1].start()):
        start = rules[1].end()
    else:
        start = text.find("\n\n") + 1  # 記号の説明が無い作品は、題名と著者名の後に空行がある
    footer = FOOTER.search(text, start)
    return text[start : footer.start() if footer else len(text)]


def plain_text(text: str) -> str:
    body = GAIJI.sub(gaiji_character, body_text(re.sub(r"\r\n?", "\n", text)))
    body = RUBY.sub("", NOTE.sub("", body)).replace("｜", "")
    body = LATIN.sub(latin_text, body)
    body = body.replace("／″＼", "〴〵").replace("／＼", "〳〵")
    return BLANK_LINES.sub("", body.translate(SHOWN)).rstrip()
