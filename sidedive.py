#!/usr/bin/env python3
"""Turn a PhoneDive checkout into Side Dive. Usage: sidedive.py <checkout>"""
import json, pathlib, re, shutil, sys

here = pathlib.Path(__file__).resolve().parent
ios = pathlib.Path(sys.argv[1]).resolve() / "ios"

# Free sideload: use LocalDevVPN. PhoneDive skips it because both use 10.7.1.1.
p = ios / "PhoneDiveApp" / "PhoneController.swift"
s, n = re.subn(r'if UserVPNLoopbackProbe\.hasOtherVPN\(\), !\(await tunnel\.ownTunnelRuns\(\)\) \{\n\s*shared = await UserVPNLoopbackProbe\.returns\(\)\n\s*\}',
    'for _ in 0..<3 where !shared {\n            shared = await UserVPNLoopbackProbe.returns(timeoutMs: 2000)\n        }', p.read_text())
assert n == 1, "VPN check not found"
p.write_text(s)

# Visible name only: string literals and plists, never code identifiers or licenses.
name = lambda t: re.sub(r'\bPhoneDive\b(?![-./_])', "Side Dive", t)
for folder in ("PhoneDiveApp", "PhoneDiveShared", "PhoneDiveActivity"):
    for f in (ios / folder).rglob("*.swift"):
        t = f.read_text()
        f.write_text(re.sub(r'"(?:[^"\\\n]|\\.)*"', lambda m: name(m[0]), t))
for f in (ios / "PhoneDiveApp").rglob("*.strings"):
    f.write_text(re.sub(r'(=\s*)("(?:[^"\\\n]|\\.)*")', lambda m: m[1] + name(m[2]), f.read_text()))
for f in (ios / "Config").glob("*.plist"):
    f.write_text(name(f.read_text()))

(ios / "Config" / "Local.xcconfig").write_text("PHONEDIVE_BUNDLE_ID = com.ysftb0.sidedive\nPHONEDIVE_TEAM =\n")

icons = list((ios / "PhoneDiveApp").rglob("AppIcon.appiconset"))
assert icons, "AppIcon not found"
for icon in icons:
    for old in icon.glob("*.png"):
        old.unlink()
    for n in ("light", "dark"):
        shutil.copy(here / f"icon-{n}.png", icon / f"icon-{n}.png")
    base = {"idiom": "universal", "platform": "ios", "size": "1024x1024"}
    (icon / "Contents.json").write_text(json.dumps({"images": [
        dict(base, filename="icon-light.png"),
        dict(base, filename="icon-dark.png", appearances=[{"appearance": "luminosity", "value": "dark"}])],
        "info": {"author": "xcode", "version": 1}}))
print("Side Dive applied")
