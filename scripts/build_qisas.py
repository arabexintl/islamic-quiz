"""Build qisas/index.html (unlisted page): inline qisas/stories.json into src/qisas.html."""
import json, pathlib

root = pathlib.Path(__file__).parent.parent
d = json.loads((root / "qisas" / "stories.json").read_text(encoding="utf-8"))
js = "const D = " + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";"
page = (root / "src" / "qisas.html").read_text(encoding="utf-8").replace("/*__DATA__*/", js)
ar = lambda n: "".join("٠١٢٣٤٥٦٧٨٩"[int(c)] for c in str(n))
n, m = len(d["stories"]), sum(len(s["lessons"]) for s in d["stories"])
page = page.replace("/*__DESC__*/", f"عدد القصص: {ar(n)}، وعدد الدروس: {ar(m)}. لكل قصة ودرس مصدره برابط صفحته.")
(root / "qisas" / "index.html").write_text(page, encoding="utf-8")
print(f"Built qisas/index.html: {len(d['stories'])} stories")
