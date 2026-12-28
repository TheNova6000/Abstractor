"""Puts the four pictures and the words into one file, DEMO.html, that works without internet.   python build_demo.py"""
import base64
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "study-guide"))
from show_animals import CLASS, abstract, names, traits, truth  # noqa: E402


def animal_groups():
    """The nine groups as large text, coloured by the real class."""
    out = ""
    for k, leaf in enumerate(sorted(abstract(traits, kind="traits", seed=0).leaves, key=len, reverse=True), 1):
        parts = [f'<span style="color:{CLASS[c][1]}"><b>{CLASS[c][0]}:</b> ' + ", ".join(names[i] for i in leaf.items if truth[i] == c) + "</span>"
                 for c, _ in Counter(truth[i] for i in leaf.items).most_common()]
        out += f"<div class=group><b>Group {k}</b> ({len(leaf)})<br>" + "<br>".join(parts) + "</div>"
    return f"<div class=groups>{out}</div><p class=say>It sees 16 traits such as hair, eggs and milk. It never sees the class; the colours were added afterwards.</p>"


SLIDES = [
    ("Abstractor", None, "<p class=big>Data without labels goes in.<br>Groups inside groups come out,<br>or the answer <b>“nothing here”</b>.</p><p class=flow>data → numbers → tree → luck test → groups</p>"),
    ("What goes in: 300 handwritten digits", "1-digits-input.png", "Each picture is a table of 8 × 8 numbers. The program gets no answers."),
    ("What comes out: five groups", "2-digits-output.png", "Only 5s, only 6s, only 4s, only 0s. The other 179 stay together: no split there beat luck."),
    ("The same program on 101 animals", None, animal_groups()),
    ("The real tree and our tree", "4-animals-trees.png", "Mammals and fish: exact. Birds: all 20, plus the tortoise. Frogs and snakes: mixed."),
    ("What it cannot do", None, "<ul><li>It finds groups. It does not know their names.</li><li>Small groups are hard: 4 amphibians, 5 reptiles.</li><li>The luck copies are random: with digits, 3 of 12 runs found nothing.</li><li>As one flat list, a standard method was better on 3 of 5 kinds of data.</li></ul><p class=note>Method and code were made with the help of an AI assistant (Claude).</p>"),
]
CSS = """*{box-sizing:border-box}body{margin:0;background:#fff;color:#1b2430;font-family:'Segoe UI',sans-serif}
section{display:none;height:100vh;padding:3vh 4vw;flex-direction:column}section.on{display:flex}
h1{margin:0 0 1.5vh;font-size:min(5.2vh,3.4vw);color:#1d4f8c}.pic{flex:1;min-height:0;display:flex;align-items:center;justify-content:center}
.pic img{max-width:100%;max-height:100%;object-fit:contain}.say{font-size:min(3.2vh,2vw);margin:1.5vh 0 2vh}
.words{flex:1;display:flex;flex-direction:column;justify-content:center;font-size:min(4.4vh,2.7vw);line-height:1.6}.big{font-size:min(6vh,3.6vw);line-height:1.4;margin:0 0 5vh}
.groups{columns:3;column-gap:2vw;font-size:min(2.75vh,1.55vw);line-height:1.35}.group{break-inside:avoid;margin:0 0 1.6vh;padding:.8vh .8vw;background:#f5f7fa;border-radius:6px}
.flow{color:#2a6fbb;margin:0}.note{font-size:.7em;color:#5a6675}#n{position:fixed;right:2vw;bottom:1.5vh;color:#5a6675;font-size:2vh}"""
JS = """const s=[...document.querySelectorAll('section')];let i=Math.min(Math.max((+location.hash.slice(1)||1)-1,0),s.length-1);
function show(){s.forEach((x,k)=>x.classList.toggle('on',k===i));document.getElementById('n').textContent=(i+1)+' / '+s.length}
function go(d){i=Math.min(Math.max(i+d,0),s.length-1);show()}
addEventListener('keydown',e=>{if(['ArrowRight',' ','PageDown'].includes(e.key)){e.preventDefault();go(1)}if(['ArrowLeft','PageUp'].includes(e.key)){e.preventDefault();go(-1)}if(e.key==='f')document.documentElement.requestFullscreen()});
addEventListener('click',()=>go(1));show()"""

body = ""
for title, image, words in SLIDES:
    if image:
        data = base64.b64encode((HERE / image).read_bytes()).decode()
        body += f'<section><h1>{title}</h1><div class=pic><img alt="{title}" src="data:image/png;base64,{data}"></div><p class=say>{words}</p></section>'
    else:
        body += f"<section><h1>{title}</h1><div class=words>{words}</div></section>"
(HERE / "DEMO.html").write_text(f"<!doctype html><html lang=en><meta charset=utf-8><title>Abstractor demo</title><style>{CSS}</style>{body}<div id=n></div><script>{JS}</script></html>", encoding="utf-8")
print("wrote DEMO.html")
