"""Page-level veto for experimental changes to already recognized Chinese text.

A positive decision freezes both the second reading and the column permutation.
Do not treat the absence of a veto as proof that names or amounts are correct.
"""

import re
import unicodedata

_HEADERS = (
    "姓名",
    "姓名欄",
    "戶名",
    "户名",
    "名冊",
    "名册",
    "名單",
    "名单",
    "捐款",
    "捐資",
    "捐资",
    "捐銀",
    "捐银",
    "金額",
    "金额",
    "實收",
    "实收",
    "簽名",
    "签名",
    "合計",
    "合计",
    "單價",
    "单价",
    "總額",
    "总额",
    "登記表",
    "登记表",
    "經手人",
    "经手人",
    "收據",
    "收据",
)
_MONEY = re.compile(
    r"[零〇○一二三四五六七八九十百千萬万億亿兩两廿卅壹貳贰貮參叁叄肆伍陸陆柒捌玖拾佰仟]"
    r"(?:元|圓|圆|角|銀|钱|錢|貫|贯|兩|两)"
)
_FINANCIAL = frozenset("壹貳贰貮叁叄肆伍陸陆柒捌玖拾佰仟")


def _han(c):
    return unicodedata.name(c, "").startswith(
        ("CJK UNIFIED IDEOGRAPH-", "CJK COMPATIBILITY IDEOGRAPH-")
    )


def proteger(row) -> bool:
    """Check the retained and rejected Small literals, never the references."""
    if row.get("profile") == "table" or row.get("reason") == "crossing_rules":
        return True
    grid = row.get("grid") or {}
    if (
        grid.get("crossings", 0) >= 9
        and min(grid.get("rows", 0), grid.get("columns", 0)) >= 3
    ):
        return True
    visible = row.get("lines", row.get("text", ""))
    if isinstance(visible, str):
        visible = visible.splitlines()
    # Use retained lines only for proportions. Rejected fragments are often empty
    # or punctuation, but can be the only remaining evidence of a currency.
    lines = ["".join(t.split()) for t in visible if t and t.strip()]
    if not lines:
        return True
    rejected = (row.get("pre") or {}).get("texts", ())
    for text in [*lines, *rejected]:
        literal = "".join(text.split())
        if any(c.isdecimal() or unicodedata.category(c) == "Sc" for c in literal):
            return True
        if _MONEY.search(literal) or any(marker in literal for marker in _HEADERS):
            return True
        if sum(c in _FINANCIAL for c in literal) >= 2:
            return True
    names = sum(2 <= len(t) <= 4 and all(map(_han, t)) for t in lines)
    numbers = sum(len(t) <= 10 and any(c.isnumeric() for c in t) for t in lines)
    return names * 2 >= len(lines) or (numbers >= 3 and numbers * 2 >= len(lines))
