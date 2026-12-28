"""Turn saved Claude Docs reads of «قصص أبي بكر الصديق» into qisas/stories.json.

The doc is longer than one read, so pass every saved read, in order (they may overlap):
    python3 scripts/import_qisas.py FULL_READ TAIL_READ LAST_READ ...
"""
import html, json, pathlib, re, sys

AR = "٠١٢٣٤٥٦٧٨٩"
num = lambda s: int("".join(str(AR.index(c)) for c in s))
NO_LESSON = "لم أقف فيما قرأت على من نص على فائدة لهذا الخبر"


def load(path):
    raw = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if isinstance(raw, list):
        raw = json.loads(raw[0]["text"])
    return raw["data"]["xml"]


def runs(x):
    """Text runs of a paragraph: plain str, {'b': bold} or {'t': label, 'u': link}. Neighbours of a kind are joined."""
    out = []
    for body in re.findall(r"<text[^>]*>(.*?)</text>", x, re.S):
        link = re.search(r"<link href='([^']+)'", body)
        t = html.unescape(re.sub(r"<[^>]+>", "", body))
        if link:
            u = html.unescape(link.group(1))
            if out and isinstance(out[-1], dict) and out[-1].get("u") == u:
                out[-1]["t"] += t
            else:
                out.append({"t": t, "u": u})
        elif "<bold>" in body:
            if out and isinstance(out[-1], dict) and "b" in out[-1]:
                out[-1]["b"] += t
            else:
                out.append({"b": t})
        elif out and isinstance(out[-1], str):
            out[-1] += t
        else:
            out.append(t)
    return out


def blocks(xml):
    """Top-level blocks: (id, kind, value)."""
    pat = r"<list id='(?P<l>[^']+)'.*?</list>|<table id='(?P<t>[^']+)'.*?</table>|<paragraph id='(?P<p>[^']+)'(?P<a>[^>]*)>(?P<x>.*?)</paragraph>"
    for m in re.finditer(pat, xml, re.S):
        if m["l"]:
            yield m["l"], "list", [runs(i) for i in re.findall(r"<listItem.*?</listItem>", m[0], re.S)]
        elif m["t"]:
            rows = re.findall(r"<row .*?</row>", m[0], re.S)
            yield m["t"], "table", [["".join(plain(r) for r in runs(c)) for c in re.findall(r"<cell .*?</cell>", r, re.S)] for r in rows]
        else:
            h = re.search(r"heading='(\d)'", m["a"])
            yield m["p"], "h" + h[1] if h else "p", runs(m["x"])


plain = lambda r: r if isinstance(r, str) else r.get("b") or r["t"]
text = lambda rs: "".join(map(plain, rs)).strip()


def body(rs):
    """Drop the bold label at the start and trim."""
    rs = rs[1:]
    if rs and isinstance(rs[0], str):
        rs[0] = rs[0].lstrip()
    return [r for r in rs if r]


seen, all_blocks = set(), []
for f in sys.argv[1:]:
    for b in blocks(load(f)):
        key = b[0].split(".")[-1]
        if key not in seen:
            seen.add(key)
            all_blocks.append(b)

out = {"sections": [], "stories": [], "warnings": [], "topics": [], "about": []}
part, story, last = "", None, ""
for _, kind, v in all_blocks:
    if kind == "h2":
        part, story, last = text(v), None, ""
        if re.match("(أول|ثاني|ثالث|رابع|خامس|سادس|سابع|ثامن)", part):
            out["sections"].append(part.split(": ", 1)[1])
        continue
    if kind == "h3":
        last = text(v)
        m = re.match(rf"([{AR}]+)\. (.+)", last)
        if m:
            story = {"n": num(m[1]), "title": m[2], "sec": len(out["sections"]) - 1, "story": [], "source": [], "lessons": []}
            out["stories"].append(story)
        elif part == "المقدمة":
            out["about"].append({"h": last, "items": []})
        continue
    if story:
        label = plain(v[0]) if kind == "p" else ""
        if label.startswith("القصة"):
            story["story"] = body(v)
        elif label.startswith("المصدر"):
            story["source"] = body(v)
        elif label.startswith("الدروس"):
            rest = body(v)
            if rest and text(rest).rstrip(".") != NO_LESSON:
                story["note"] = rest
        elif kind == "p":
            story["note"] = story.get("note", []) + v
        elif kind == "list":
            for li in v:
                assert isinstance(li[0], dict) and "b" in li[0], li
                story["lessons"].append({"by": li[0]["b"].strip().rstrip(":"), "x": body(li)})
        else:
            sys.exit(f"unknown block in story {story['n']}: {v}")
    elif part.startswith("تاسع") and kind == "list":
        out["warnings"] = [{"t": li[0]["b"].strip().rstrip(":"), "x": body(li)} for li in v]
    elif part.startswith("عاشر") and kind == "table" and last == "بحسب الموضوع":
        out["topics"] = [{"t": r[0], "n": [num(x) for x in r[1].split("، ")]} for r in v[1:]]
    elif part == "المقدمة" and out["about"]:
        out["about"][-1]["items"] += [{"row": r} for r in v] if kind == "table" else [{"li": x} for x in v] if kind == "list" else [{"p": v}]

ns = [s["n"] for s in out["stories"]]
assert ns == list(range(1, len(ns) + 1)), "story numbers are not continuous"
for s in out["stories"]:
    assert s["story"] and s["source"], ("missing part", s["n"])
assert out["topics"] and out["warnings"] and all(1 <= n <= len(ns) for t in out["topics"] for n in t["n"])
dst = pathlib.Path(__file__).parent.parent / "qisas" / "stories.json"
dst.parent.mkdir(exist_ok=True)
dst.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(ns), "stories,", sum(len(s["lessons"]) for s in out["stories"]), "lessons,", sum(not s["lessons"] for s in out["stories"]), "without a lesson")
