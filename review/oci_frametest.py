# Harness helper: test candidate question frames with the engine's own draft check.
import sys, json
sys.path.insert(0, "/home/user/vidya-open")
import vidya.translate as T
eng = T.Engine("oci_Latn"); pt = T.PackTranslator(eng, True)
c = [("What does “water” mean?", x) for x in sys.argv[1:]]
for (s, f), o in zip(c, pt._check_draft(c)):
    print(f, "|", {k: o[k] for k in ("ok", "t1", "t2", "pure", "chrf", "bi") if k in o}, "| back:", eng.cache["bt"].get(f))
