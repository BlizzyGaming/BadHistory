"""Dump BlueprintEditorLibrary methods for AnimGraph node creation."""
import unreal as u
from pathlib import Path

text = ",".join([n for n in dir(u.BlueprintEditorLibrary) if not n.startswith("_")])
Path(r"C:\Users\Ayden\OneDrive\Documents\GitHub\BadHistory\MyProject\Saved\bel_dir.txt").write_text(text, encoding="utf8")
u.log("M7BEL len=" + str(len(text)))
for n in dir(u.BlueprintEditorLibrary):
    if any(k in n.lower() for k in ["node", "pin", "graph", "anim", "connect"]):
        u.log("M7BEL " + n)
        fn = getattr(u.BlueprintEditorLibrary, n)
        doc = getattr(fn, "__doc__", None)
        if doc:
            u.log("M7BEL doc " + n + "=" + str(doc)[:300])
