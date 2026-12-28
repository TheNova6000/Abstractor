"""STUDY-GUIDE.md -> STUDY-GUIDE.pdf, with three figures.   python build_pdf.py
Needs mistune, matplotlib, scikit-learn and Microsoft Edge (which prints the page)."""
import base64
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mistune
import numpy as np
from scipy.cluster.hierarchy import dendrogram, linkage
from sklearn.datasets import load_digits

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from abstractor.machine import beats_luck, highest_split, join, translate_pictures, unit, useful  # noqa: E402

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
BLUE, GREY = "#2a6fbb", "#9aa5b1"
plt.rcParams.update({"font.size": 10, "font.family": "Segoe UI", "axes.spines.top": False, "axes.spines.right": False})


def picture(fig, words):
    out = io.BytesIO()
    fig.savefig(out, format="png", dpi=170, bbox_inches="tight")
    plt.close(fig)
    return f'<figure><img src="data:image/png;base64,{base64.b64encode(out.getvalue()).decode()}"><figcaption>{words}</figcaption></figure>'


def digit():
    P = load_digits().images[0]
    fig, (a, b) = plt.subplots(1, 2, figsize=(5.6, 2.6))
    a.imshow(P, cmap="gray_r"); a.set_title("what we see", fontsize=10)
    b.imshow(P, cmap="gray_r", alpha=.25); b.set_title("what the computer sees", fontsize=10)
    for (r, c), v in np.ndenumerate(P):
        b.text(c, r, int(v), ha="center", va="center", fontsize=8)
    for x in (a, b):
        x.set_xticks([]); x.set_yticks([])
        for side in x.spines.values():
            side.set_visible(True); side.set_color(GREY)
    return picture(fig, "The same picture twice: as ink and as numbers.")


def tree():
    Z = unit(np.array([[1, 1, 0, 0], [1, 1, 0, 1], [0, 0, 1, 0], [0, 0, 1, 1]], float))
    fig, a = plt.subplots(figsize=(5.6, 1.9))
    dendrogram(linkage(Z, "ward"), labels=["dog", "cat", "sparrow", "eagle"], ax=a, color_threshold=0, above_threshold_color=BLUE)
    a.set_ylabel("height h")
    for x, y in ((8, .606), (20, 1.765), (32.5, .765)):
        a.text(x, y + .04, f"{y:.3f}".lstrip("0"), ha="center", fontsize=9)
    a.set_ylim(0, 2.05)
    return picture(fig, "The tree (dendrogram). A higher join means less alike.")


def luck():
    images = load_digits().images[np.random.default_rng(1).choice(1797, 300, replace=False)]
    voices, make = translate_pictures(images, 8)
    items, random = np.arange(300), np.random.default_rng(0)
    real = highest_split(join(useful(voices)))[0]
    copies = [highest_split(join(useful(make(items, random))))[0] for _ in range(19)]
    print("real", round(real, 4), "best copy", round(max(copies), 4))
    fig, a = plt.subplots(figsize=(5.6, 1.7))
    a.scatter(np.array(copies) * 100, np.zeros(19), color=GREY, s=45, alpha=.7)
    a.scatter([real * 100], [0], color=BLUE, s=80)
    a.annotate("19 copies without groups", (np.mean(copies) * 100, 0), (0, 16), textcoords="offset points", ha="center")
    a.annotate("real digits", (real * 100, 0), (0, 16), textcoords="offset points", ha="center", color=BLUE)
    a.set_yticks([]); a.spines["left"].set_visible(False); a.set_ylim(-.4, .7)
    a.set_xlabel("share of the spread explained by the top split, in %")
    return picture(fig, "300 digit pictures: the real split beats all 19 copies.")


def ladder():
    """the two examples of section 15, the same numbers as code/ladder_by_hand.py"""
    g = np.random.default_rng(3); name = np.repeat([0, 1, 0, 1, 0], 24)
    pulse = np.where(name == 1, 140, 70) + g.normal(0, 6, len(name)); walk = 100 + np.cumsum(g.normal(0, 6, len(name)))
    fig, both = plt.subplots(1, 2, figsize=(7.4, 1.9))
    for a, y, one, title in ((both[0], pulse, name, "pulse: 5.59, divide"), (both[1], walk, (walk > np.median(walk)).astype(int), "random walk: .24, one whole")):
        a.plot(y, color=GREY, lw=.8, zorder=1); a.scatter(np.arange(len(y)), y, c=[GREY if o == 0 else BLUE for o in one], s=9, zorder=2)
        a.set_title(title, fontsize=10); a.set_xlabel("step"); a.set_yticks([])
    return picture(fig, "Both can be cut into a grey and a blue part. Only on the left does the border pay for itself.")


CSS = """@page{size:A4;margin:16mm 17mm}body{font:10.3pt/1.45 'Segoe UI',sans-serif;color:#1b2430}
h1{font-size:20pt;color:#1d4f8c;margin:0 0 6pt}h2{font-size:13.5pt;color:#1d4f8c;margin:16pt 0 5pt;border-bottom:1px solid #cfdbe8;padding-bottom:2pt}
h3{font-size:11pt;margin:11pt 0 3pt}h1,h2,h3{break-after:avoid}p,ul,ol{margin:4pt 0 6pt}
table{border-collapse:collapse;margin:6pt 0 9pt;width:100%;font-size:9.6pt}th,td{border-bottom:1px solid #dde5ee;padding:3pt 6pt;text-align:left;vertical-align:top}
th{background:#eef4fa}tr,figure,pre,blockquote{break-inside:avoid}blockquote{margin:6pt 0;padding:4pt 10pt;background:#eef4fa;border-left:3px solid #2a6fbb}blockquote p{margin:0}
pre{background:#f5f7fa;padding:6pt 9pt;font:8.8pt/1.35 Consolas,monospace;white-space:pre-wrap}code{font-family:Consolas,monospace;font-size:92%}
figure{margin:6pt 0;text-align:center}img{max-width:78%}figcaption{font-size:8.8pt;color:#5a6675}"""


def main():
    text = (HERE / "STUDY-GUIDE.md").read_text("utf-8")
    text = re.sub(r"^> \*\*Guide\.\*\*.*\n", "", text, flags=re.M)  # the line for the project's own files
    text = re.sub(r"<!-- figure: digit -->\n```.*?```", "<!-- figure: digit -->", text, flags=re.S)  # the picture shows the numbers too
    body = mistune.create_markdown(escape=False, plugins=["table"])(text)
    for name, make in (("digit", digit), ("tree", tree), ("luck", luck), ("ladder", ladder)):
        assert f"<!-- figure: {name} -->" in body, name
        body = body.replace(f"<!-- figure: {name} -->", make())
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as folder:
        page = Path(folder) / "guide.html"
        page.write_text(f"<!doctype html><meta charset=utf-8><title>Abstractor study guide</title><style>{CSS}</style>{body}", "utf-8")
        subprocess.run([EDGE, "--headless", "--disable-gpu", f"--user-data-dir={folder}/edge", "--no-pdf-header-footer",
                        f"--print-to-pdf={HERE / 'STUDY-GUIDE.pdf'}", page.as_uri()], check=True, capture_output=True, timeout=90)
    print("wrote", HERE / "STUDY-GUIDE.pdf")


if __name__ == "__main__":
    main()
