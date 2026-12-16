#!/usr/bin/env python3
"""Build one episode into a single HTML file (audio embedded).

Usage: python3 tools/build.py episodes/2026-12-14
Needs in the episode folder: episode.json, expression.html, check.js,
segments.json and narration.mp3 (the last two come from tools/tts.py).
Output: dist/World_Breaking_News_<date>.html
"""
import sys, json, base64, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def js(x):
    return json.dumps(x, ensure_ascii=False).replace("</", "<\\/")


def main(ep_dir):
    d = pathlib.Path(ep_dir)
    ep = json.loads((d / "episode.json").read_text())
    segs = json.loads((d / "segments.json").read_text())
    mp3 = (d / "narration.mp3").read_bytes()
    t = (ROOT / "app" / "template.html").read_text()

    voc = [[v["word"], v["type"], v["definition"], v["french"], v["example"], v["match"]] for v in ep["vocabulary"]]
    head = [[h["section"], h["category"], h["headline"], h["figure"], h["figureLabel"], h["summary"], h.get("sources", [])] for h in ep["headlines"]]
    qz = [[q["question"], q["options"], q["answer"], q["explanation"]] for q in ep["quiz"]]
    gaps = [[g["before"], g["answer"], g["after"]] for g in ep["gapFill"]]
    data = (
        f"const SEC={js(ep['sections'])};\n"
        f"const VOC={js(voc)}.map(v=>{{v[5]=new RegExp(v[5],'i');return v}});\n"
        f"const HEAD={js(head)};\nconst QZ={js(qz)};\nconst GAPS={js(gaps)};\n"
    )
    # sanity checks
    ids = {s["id"] for s in ep["sections"]}
    assert {s["sec"] for s in segs} <= ids, "segments.json uses a section id that is not in episode.json"
    assert all(h[0] in ids for h in head), "a headline points to an unknown section id"
    assert sorted(g[1].lower() for g in gaps) == sorted(w.lower() for w in ep["wordBank"]), "wordBank must contain exactly the gap answers"

    rep = {
        "{{TITLE}}": ep["title"],
        "{{DATE_LABEL}}": ep["dateLabel"],
        "{{DURATION_MIN}}": str(round(segs[-1]["e"] / 60)),
        "{{EXPRESSION_SECTION}}": (d / "expression.html").read_text().strip(),
        "{{EPISODE_DATA}}": data,
        "{{WORD_BANK}}": js(ep["wordBank"]),
        "{{CHECK_JS}}": (d / "check.js").read_text().strip(),
        "{{SEGMENTS}}": js(segs),
        "{{STORE_KEY}}": ep["storeKey"],
        "{{AUDIO_B64}}": base64.b64encode(mp3).decode(),
    }
    for k, v in rep.items():
        assert k in t, k
        t = t.replace(k, v)
    assert not re.search(r"\{\{[A-Z_]+\}\}", t), "a placeholder was not replaced"
    out = ROOT / "dist" / f"World_Breaking_News_{ep['date']}.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(t)
    print(f"built {out} ({len(t)/1e6:.1f} MB, {segs[-1]['e']/60:.1f} min)")


if __name__ == "__main__":
    main(sys.argv[1])
