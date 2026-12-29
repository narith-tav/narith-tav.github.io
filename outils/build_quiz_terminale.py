"""Assemble le moteur du quiz et ses données en une seule page HTML autonome.
Usage : python3 -I build.py index.html quizzes.json sortie.html"""
import json, re, sys
src, data, out = sys.argv[1:4]
html = open(src, encoding="utf-8").read()
d = json.load(open(data, encoding="utf-8"))
NOM = r"M\. [A-ZÉÈ][a-zéèêïç]+"
def neutre(t):
    t = re.sub(r"Quiz Maths · " + NOM, "Quiz Maths Terminale", t)
    t = re.sub(r"\bde " + NOM, "du prof", t)
    t = re.sub(r"\bà " + NOM, "au prof", t)
    t = re.sub(r"(^|<br>|[.!?] |[\"«>] ?)" + NOM, r"\1Le prof", t)
    t = re.sub(NOM, "le prof", t)
    return re.sub(r"'maths-[a-z]+-v1'", "'maths-terminale-v1'", t)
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
reste = re.search(NOM + r"|[\w.-]+@[\w-]+\.[a-z]{2,}", page)
if reste: sys.exit("Donnée personnelle restante : " + reste.group())
open(out, "w", encoding="utf-8").write(page)
print(len(d["quizzes"]), "quiz,", len(page.encode()), "octets")
