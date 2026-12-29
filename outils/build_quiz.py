"""Fabrique une page de quiz autonome pour le site.
Usage : python3 -I build_quiz.py index.html quizzes.json sortie.html
        python3 -I build_quiz.py index.html - sortie.html   (page sans fichier de données)"""
import json, os, re, sys
src, data, out = sys.argv[1:4]
page = open(src, encoding="utf-8").read()
if data != "-":
    d = json.load(open(data, encoding="utf-8"))
    if not d.get("quizzes"): sys.exit("Aucun quiz dans les données")
    blob = json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    call = "fetch('quizzes.json',{cache:'no-store'}).then(r=>r.json())"
    if page.count(call) != 1: sys.exit("Moteur modifié : appel fetch introuvable")
    page = page.replace(call, "Promise.resolve(QUIZ_DATA)")
    i = page.index("<script>")
    page = page[:i] + "<script>const QUIZ_DATA=" + blob + ";</script>\n" + page[i:]
page = re.sub(r'<meta name="claude:[^>]*>\n?', "", page)
if "<!doctype" not in page[:200].lower():
    page = "<!DOCTYPE html>\n" + page
mail = re.search(r"[\w.-]+@[\w-]+\.[a-z]{2,}", page)
if mail: sys.exit("Adresse mail dans la page : " + mail.group())
os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
open(out, "w", encoding="utf-8").write(page)
print(out, len(page.encode()), "octets")
