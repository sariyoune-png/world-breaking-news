#!/usr/bin/env python3
"""Build the Android app (APK) with all published episodes inside. Works offline on the phone.

Usage:   py tools/build_apk.py          (Windows)   |   python3 tools/build_apk.py   (Mac/Linux)
Output:  dist/WorldBreakingNews.apk

Needs the Android SDK that comes with Android Studio (Settings > Languages & Frameworks > Android SDK):
  - "SDK Platforms": one Android platform (any recent one, e.g. Android 14 / API 34)
  - "SDK Tools": Android SDK Build-Tools
And a JDK: the one inside Android Studio is found automatically.
The app is signed with android/wbn.keystore. KEEP THIS FILE: with another key, the phone refuses the update.
Each build gets a bigger versionCode (YYYYMMDDHH), so it installs over the old app and keeps the learner's progress.
"""
import os, sys, re, glob, shutil, zipfile, subprocess, pathlib, datetime as dt

ROOT = pathlib.Path(__file__).resolve().parent.parent
AND = ROOT / "android"
WORK = ROOT / "build" / "apk"
OUT = ROOT / "dist" / "WorldBreakingNews.apk"
KS, KS_ALIAS = AND / "wbn.keystore", "wbn"
KS_PROPS = AND / "keystore.properties"   # local only, never uploaded (see .gitignore)
WIN = os.name == "nt"


def keystore_password():
    """The key password lives in android/keystore.properties (line: password=...)
    or in the WBN_KS_PASS environment variable, never in the code (the repository is public)."""
    if os.environ.get("WBN_KS_PASS"):
        return os.environ["WBN_KS_PASS"]
    if KS_PROPS.exists():
        for line in KS_PROPS.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("password="):
                return line.split("=", 1)[1].strip()
    sys.exit("ERROR: no keystore password. Put the line  password=...  in android/keystore.properties")


def die(msg):
    sys.exit("ERROR: " + msg)


def version_key(p):
    return [int(x) if x.isdigit() else 0 for x in re.split(r"[.\-_]", pathlib.Path(p).name)]


def find_sdk():
    cands = [os.environ.get("ANDROID_HOME"), os.environ.get("ANDROID_SDK_ROOT")]
    if WIN:
        cands.append(os.path.join(os.environ.get("LOCALAPPDATA", ""), "Android", "Sdk"))
    else:
        cands += [os.path.expanduser("~/Library/Android/sdk"), os.path.expanduser("~/Android/Sdk"), "/usr/lib/android-sdk"]
    for c in cands:
        if c and os.path.isdir(os.path.join(c, "platforms")):
            return pathlib.Path(c)
    die("Android SDK not found. Open Android Studio > Settings > Android SDK and install a platform and the Build-Tools.")


def tool(sdk, names):
    bts = sorted(glob.glob(str(sdk / "build-tools" / "*")), key=version_key, reverse=True)
    for bt in bts:
        for n in names:
            for ext in ([".exe", ".bat", ""] if WIN else [""]):
                p = pathlib.Path(bt) / (n + ext)
                if p.exists():
                    return str(p)
    for n in names:  # tools on the PATH (Linux packages)
        p = shutil.which(n)
        if p:
            return p
    die(f"{names[0]} not found. Install 'Android SDK Build-Tools' in Android Studio (SDK Manager > SDK Tools).")


def java_tool(name):
    p = shutil.which(name)
    if p:
        return p
    homes = [os.environ.get("JAVA_HOME")]
    if WIN:
        homes += glob.glob(r"C:\Program Files\Android\Android Studio*\jbr") + glob.glob(r"C:\Program Files\Android\Android Studio*\jre")
    else:
        homes += ["/Applications/Android Studio.app/Contents/jbr/Contents/Home"]
    for h in homes:
        if h:
            q = pathlib.Path(h) / "bin" / (name + (".exe" if WIN else ""))
            if q.exists():
                return str(q)
    die(f"{name} not found. Install Android Studio (it contains a JDK) or set JAVA_HOME.")


def run(cmd, cwd=None):
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout, r.stderr)
        die("command failed: " + " ".join(map(str, cmd[:3])) + " …")
    return r


def main():
    # 1. the website (index + published episodes) becomes the app content
    subprocess.run([sys.executable, str(ROOT / "tools" / "site.py")], check=True)
    site = ROOT / "_site"
    sdk = find_sdk()
    plats = sorted(glob.glob(str(sdk / "platforms" / "android-*")), key=version_key, reverse=True)
    jar = next((pathlib.Path(p) / "android.jar" for p in plats if (pathlib.Path(p) / "android.jar").exists()), None) or die("no android.jar")
    aapt = tool(sdk, ["aapt"])
    dexer = tool(sdk, ["d8", "dalvik-exchange", "dx"])
    zipalign, apksigner = tool(sdk, ["zipalign"]), tool(sdk, ["apksigner"])
    javac = java_tool("javac")
    # d8.bat and apksigner.bat need JAVA_HOME: use the JDK that has this javac (e.g. Android Studio's jbr)
    os.environ.setdefault("JAVA_HOME", str(pathlib.Path(javac).resolve().parent.parent))
    print("SDK:", sdk, "| android.jar:", jar.parent.name)

    if WORK.exists():
        shutil.rmtree(WORK)
    gen, obj, assets = WORK / "gen", WORK / "obj", WORK / "assets"
    for d in (gen, obj, assets):
        d.mkdir(parents=True)
    shutil.copy(site / "index.html", assets / "index.html")
    shutil.copy(site / "latest.html", assets / "latest.html")
    shutil.copytree(site / "episodes", assets / "episodes")
    n = len(list((assets / "episodes").glob("*.html")))

    # 2. manifest with a new version number
    code = int(dt.datetime.now().strftime("%y%m%d%H"))
    man = (AND / "AndroidManifest.xml").read_text()
    man = re.sub(r'android:versionCode="\d+"', f'android:versionCode="{code}"', man)
    man = re.sub(r'android:versionName="[^"]*"', f'android:versionName="{dt.date.today():%Y.%m.%d}"', man)
    (WORK / "AndroidManifest.xml").write_text(man)

    # 3. resources -> R.java, Java -> classes -> classes.dex
    run([aapt, "package", "-f", "-m", "-J", gen, "-M", WORK / "AndroidManifest.xml", "-S", AND / "res", "-I", jar])
    srcs = [str(p) for p in (AND / "src").rglob("*.java")] + [str(p) for p in gen.rglob("*.java")]
    run([javac, "-nowarn", "-source", "8", "-target", "8", "-encoding", "UTF-8", "-classpath", jar, "-d", obj] + srcs)
    classes = [str(p) for p in obj.rglob("*.class")]
    if "d8" in pathlib.Path(dexer).name:
        run([dexer, "--lib", jar, "--min-api", "21", "--output", WORK] + classes)
    else:
        run([dexer, "--dex", f"--output={WORK / 'classes.dex'}", obj])

    # 4. package, add the code, align, sign
    unsigned = WORK / "unsigned.apk"
    run([aapt, "package", "-f", "-M", WORK / "AndroidManifest.xml", "-S", AND / "res", "-A", assets, "-I", jar, "-F", unsigned])
    with zipfile.ZipFile(unsigned, "a") as z:
        z.write(WORK / "classes.dex", "classes.dex")
    aligned = WORK / "aligned.apk"
    run([zipalign, "-f", "-p", "4", unsigned, aligned])
    OUT.parent.mkdir(exist_ok=True)
    if not KS.exists():
        die("android/wbn.keystore is missing. Without the same key, phones refuse the update.")
    KS_PASS = keystore_password()
    run([apksigner, "sign", "--ks", KS, "--ks-pass", f"pass:{KS_PASS}", "--key-pass", f"pass:{KS_PASS}",
         "--ks-key-alias", KS_ALIAS, "--out", OUT, aligned])
    run([apksigner, "verify", OUT])
    print(f"APK ready: {OUT} ({OUT.stat().st_size/1e6:.1f} MB, {n} episodes, version {code})")


if __name__ == "__main__":
    main()
