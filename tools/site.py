#!/usr/bin/env python3
"""Build the website in _site/ : index.html, latest.html, episodes/<date>.html, drafts/<date>.html

Usage:  python3 tools/site.py                      build the website (build_apk.py uses it too)
        python3 tools/site.py --publish latest     change the newest draft to "published", then build
        python3 tools/site.py --publish 2026-12-20
Audio: episodes/<date>/narration.mp3, or the GitHub release ep-<date>, or the ready file in dist/.
Drafts are not in the index and not in the Android app, but everybody who has the link can open them.
"""
import os, re, sys, json, html, shutil, argparse, subprocess, pathlib, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
EPS, DIST, SITE = ROOT / "episodes", ROOT / "dist", ROOT / "_site"
MAX_EPISODES = int(os.environ.get("WBN_MAX_EPISODES") or 90)   # about 8 MB each; GitHub Pages allows 1 GB
read = lambda p: p.read_text(encoding="utf-8")


def repo():
    if os.environ.get("GITHUB_REPOSITORY"):
        return os.environ["GITHUB_REPOSITORY"]
    r = subprocess.run(["git", "remote", "get-url", "origin"], cwd=ROOT, capture_output=True, text=True)
    m = re.search(r"github\.com[:/](.+?/.+?)(?:\.git)?\s*$", r.stdout)
    return m.group(1) if m else None


def episode_html(d, date):
    """Return the path of the built episode, or None if there is no audio."""
    out, mp3 = DIST / f"World_Breaking_News_{date}.html", d / "narration.mp3"
    if not mp3.exists() and not out.exists() and repo():
        url = f"https://github.com/{repo()}/releases/download/ep-{date}/narration.mp3"
        tmp = mp3.with_suffix(".part")
        try:
            with urllib.request.urlopen(url, timeout=120) as r, open(tmp, "wb") as f:
                shutil.copyfileobj(r, f)
            tmp.replace(mp3)
        except Exception as e:
            tmp.unlink(missing_ok=True)
            print(f"::warning::no audio for {date}: {url} ({e})")
    if mp3.exists():
        parts = [d / n for n in ("episode.json", "segments.json", "expression.html", "check.js", "narration.mp3")] + [ROOT / "app" / "template.html"]
        if not out.exists() or any(p.stat().st_mtime > out.stat().st_mtime for p in parts):
            subprocess.run([sys.executable, str(ROOT / "tools" / "build.py"), str(d)], check=True, env={**os.environ, "PYTHONUTF8": "1"})
    return out if out.exists() else None


BAR = ('<div style="background:#111;color:#fff;font:600 14px/1.4 Inter,system-ui,sans-serif;padding:11px max(4vw,16px)">'
       '<a href="../index.html" style="color:#fff;text-decoration:none">‹ All episodes</a>%s</div>')


def page(src, dst, draft):
    t = read(src)
    if draft:
        t = t.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1)
    note = ' <span style="background:#ffb300;color:#111;border-radius:4px;padding:2px 8px;margin-left:10px">Draft: not published yet</span>' if draft else ""
    dst.write_text(t.replace("<body>", "<body>\n" + BAR % note, 1), encoding="utf-8")


CSS = """:root{color-scheme:light dark;--bg:light-dark(#fff,#121214);--ink:light-dark(#141414,#ececee);--mute:light-dark(#5d5f66,#a3a5ad);--line:light-dark(#e4e4e8,#2c2c31);--red:#c8102e;--red2:light-dark(#9e0b23,#7a0a1c);--cat:light-dark(#c8102e,#ff7388)}
*{box-sizing:border-box;min-width:0}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif}
h1,h2{font-family:Archivo,Inter,sans-serif;line-height:1.1;margin:0;text-wrap:balance}a{color:inherit}a:focus-visible{outline:3px solid #ffb300;outline-offset:3px}
.wrap{max-width:1100px;margin:0 auto;padding:0 max(4vw,16px)}
header{background:linear-gradient(180deg,var(--red),var(--red2));color:#fff;padding:22px 0 34px}
.logo{display:flex;align-items:center;gap:10px;font:800 20px Archivo,Inter,sans-serif}.dot{width:12px;height:12px;border-radius:50%;background:#fff;box-shadow:0 0 0 4px #ffffff40}
.date{margin:30px 0 8px;font-weight:600}h1{font-size:clamp(28px,4.6vw,50px);font-weight:800;max-width:20ch}
header ul{margin:18px 0 24px;padding:0;list-style:none;max-width:62ch}header li{padding:7px 0;border-top:1px solid #ffffff40}
.btn{display:inline-flex;align-items:center;min-height:48px;padding:0 22px;border-radius:24px;background:#fff;color:#b00d27;font-weight:700;text-decoration:none}
main.wrap{padding-top:34px;padding-bottom:56px}h2{font-size:26px;font-weight:800;margin-bottom:8px}
.ep{display:grid;grid-template-columns:230px 1fr auto;gap:4px 24px;align-items:baseline;padding:20px 0;border-top:1px solid var(--line);text-decoration:none}
.ep b{font:800 19px/1.25 Archivo,Inter,sans-serif}.ep:hover b{text-decoration:underline;text-decoration-color:var(--red)}
.ep .d{color:var(--cat);font-weight:600;font-size:14px}.ep .m{color:var(--mute);font-size:14px}.ep p{margin:0;color:var(--mute);grid-column:2/-1;max-width:70ch}
footer{border-top:1px solid var(--line);padding:20px 0 40px;color:var(--mute);font-size:14px}
@media(max-width:640px){.ep{grid-template-columns:1fr auto}.ep b,.ep p{grid-column:1/-1}.ep .d{order:-2}.ep .m{order:-1}}"""


def index(eps):
    h = html.escape
    new = eps[0]
    heads = "".join(f"<li>{h(x['headline'])}</li>" for x in new["headlines"][1:])
    rows = "".join(
        f'<a class="ep" href="episodes/{e["date"]}.html"><span class="d">{h(e["dateLabel"])}</span><b>{h(e["headlines"][0]["headline"])}</b>'
        f'<span class="m">{e["min"]} min</span><p>{h(" · ".join(x["headline"] for x in e["headlines"][1:]))}</p></a>' for e in eps[1:])
    older = f"<main class='wrap'><h2>More episodes</h2>{rows}</main>" if rows else ""
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>World Breaking News</title><meta name="description" content="Daily world news in clear and simple English (A2-B1): audio, text, vocabulary and exercises.">
<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@700;800&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>
<header><div class="wrap"><div class="logo"><span class="dot"></span>World Breaking News</div>
<p class="date">{h(new['dateLabel'])} · {new['min']} min · Level A2 – B1</p><h1>{h(new['headlines'][0]['headline'])}</h1>
<ul>{heads}</ul><a class="btn" href="episodes/{new['date']}.html">Listen to this episode</a></div></header>
{older}<footer><div class="wrap">World news in clear and simple English: listen, read, learn new words and practise.</div></footer>
</body></html>
"""


def publish(which):
    files = sorted(EPS.glob("*/episode.json"))
    drafts = [p for p in files if json.loads(read(p)).get("status") == "draft"]
    pick = drafts[-1:] if which == "latest" else [p for p in files if p.parent.name == which]
    if not pick:
        sys.exit("ERROR: there is no draft to publish." if which == "latest" else f"ERROR: there is no episode {which}.")
    ep = json.loads(read(pick[0]))
    ep["status"] = "published"
    pick[0].write_text(json.dumps(ep, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("published:", ep["date"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--publish", metavar="DATE|latest")
    o = ap.parse_args()
    if o.publish:
        publish(o.publish)
    if SITE.exists():
        shutil.rmtree(SITE)
    for n in ("episodes", "drafts"):
        (SITE / n).mkdir(parents=True)
    done, drafts = [], 0
    for d in sorted((p.parent for p in EPS.glob("*/episode.json")), reverse=True):
        ep = json.loads(read(d / "episode.json"))
        draft = ep.get("status", "published") == "draft"      # old episodes have no status: they are published
        if len(done) >= MAX_EPISODES or draft and drafts >= 3:
            continue
        src = episode_html(d, ep["date"])
        if not src:
            print(f"::warning::{ep['date']} is not on the website: no audio")
            continue
        page(src, SITE / ("drafts" if draft else "episodes") / f"{ep['date']}.html", draft)
        if draft:
            drafts += 1
        else:
            ep["min"] = round(json.loads(read(d / "segments.json"))[-1]["e"] / 60)
            done.append(ep)
    if not done:
        sys.exit("ERROR: no published episode with audio. Upload the audio as GitHub releases ep-YYYY-MM-DD (file narration.mp3).")
    (SITE / "index.html").write_text(index(done), encoding="utf-8")
    u = f"episodes/{done[0]['date']}.html"
    (SITE / "latest.html").write_text(f'<!DOCTYPE html><meta charset="utf-8"><title>World Breaking News</title><meta http-equiv="refresh" content="0;url={u}"><a href="{u}">Open the latest episode</a>\n', encoding="utf-8")
    (SITE / ".nojekyll").touch()
    print(f"website ready: {len(done)} episode(s), {drafts} draft(s), {sum(p.stat().st_size for p in SITE.rglob('*') if p.is_file())/1e6:.0f} MB in _site/")


if __name__ == "__main__":
    main()
