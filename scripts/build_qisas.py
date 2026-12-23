"""Build qisas/index.html (unlisted page): inline qisas/stories.json into src/qisas.html."""
import json, pathlib

root = pathlib.Path(__file__).parent.parent
d = json.loads((root / "qisas" / "stories.json").read_text(encoding="utf-8"))
js = "const D = " + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + ";"
page = (root / "src" / "qisas.html").read_text(encoding="utf-8").replace("/*__DATA__*/", js)
(root / "qisas" / "index.html").write_text(page, encoding="utf-8")
print(f"Built qisas/index.html: {len(d['stories'])} stories")
