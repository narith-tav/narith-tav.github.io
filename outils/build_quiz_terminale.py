"""Assemble le moteur du quiz et ses données en une seule page HTML autonome.
Usage : python3 -I build.py index.html quizzes.json sortie.html"""
import json, re, sys
src, data, out = sys.argv[1:4]
html = open(src, encoding="utf-8").read()
d = json.load(open(data, encoding="utf-8"))
def neutre(t):
    for a, b in [("Quiz Maths · M. Alloin", "Quiz Maths Terminale"), ("de M. Alloin", "du prof"),
                 ("à M. Alloin", "au prof")]:
        t = t.replace(a, b)
    t = re.sub(r"(^|<br>|[.!?] |[\"«>] ?)M\. Alloin", r"\1Le prof", t)
    t = t.replace("M. Alloin", "le prof")
    return re.sub(r"\b(Narith|Kenji)\b", "un élève", t)
def walk(x):
    if isinstance(x, str): return neutre(x)
    if isinstance(x, list): return [walk(i) for i in x]
    if isinstance(x, dict):
        return {k: ("Révision de cours" if k == "sources" and isinstance(v, str) and v.startswith("Demande de") else walk(v))
                for k, v in x.items()}
    return x
blob = json.dumps(walk(d), ensure_ascii=False).replace("</", "<\\/")
call = "fetch('quizzes.json',{cache:'no-store'}).then(r=>r.json())"
if html.count(call) != 1: sys.exit("Moteur modifié : appel fetch introuvable")
page = neutre(html).replace(call, "Promise.resolve(QUIZ_DATA)")
i = page.index("<script>")
page = page[:i] + "<script>const QUIZ_DATA=" + blob + ";</script>\n" + page[i:]
for nom in ("M. Alloin", "Kenji", "Narith", "ac-creteil"):
    if nom in page: sys.exit("Nom restant : " + nom)
open(out, "w", encoding="utf-8").write(page)
print(len(d["quizzes"]), "quiz,", len(page.encode()), "octets")
