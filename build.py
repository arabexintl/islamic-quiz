"""Build index.html: inline data/*.json question banks into src/app.html."""
import json, pathlib

root = pathlib.Path(__file__).parent
meta = json.loads((root / "data" / "meta.json").read_text(encoding="utf-8"))
classes = []
for f in sorted((root / "data").glob("class-*.json")):
    c = json.loads(f.read_text(encoding="utf-8"))
    for q in c["questions"]:
        assert 2 <= len(q["options"]) <= 4 and 0 <= q["answer"] < len(q["options"]), (f.name, q["q"])
        assert len(set(q["options"])) == len(q["options"]), ("duplicate option", f.name, q["q"])
        assert q.get("explain"), ("missing explanation", f.name, q["q"])
    classes.append(c)
meta["classes"] = classes
meta["games"] = json.loads((root / "data" / "games.json").read_text(encoding="utf-8"))
meta["glossary"] = json.loads((root / "data" / "glossary.json").read_text(encoding="utf-8"))
for c in classes:
    for a in c.get("arabic", []): assert a["ar"] and a["ml"], (c["id"], a)
    for t in c.get("truefalse", []): assert isinstance(t["t"], bool) and (t["t"] or t.get("fix")), (c["id"], t)
data_js = "window.QUIZ_DATA = " + json.dumps(meta, ensure_ascii=False) + ";"
html = (root / "src" / "app.html").read_text(encoding="utf-8").replace("/*__DATA__*/", data_js)
(root / "index.html").write_text(html, encoding="utf-8")
print(f"Built index.html: {len(classes)} classes, {sum(len(c['questions']) for c in classes)} questions")

# Stand-alone course page (for people outside the course): no link into the portal.
join = (root / "src" / "join.html").read_text(encoding="utf-8").replace("/*__LIVE__*/", json.dumps(meta["live"], ensure_ascii=False))
(root / "join").mkdir(exist_ok=True)
(root / "join" / "index.html").write_text(join, encoding="utf-8")
print("Built join/index.html")
