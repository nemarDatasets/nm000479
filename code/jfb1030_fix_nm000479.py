#!/usr/bin/env python3
"""nm000479 physio column labels, external review by J. Gadonneix (Oct 2026). Deterministic, idempotent; run from the root.
The 30 'LeapLSL' channels carry no labels in the XDF stream description, so they were written as leap_01..leap_30. Source
that labels 18 of them: the authors' analysis code (github.com/mottenhoff/decoding-continuous-goal-directed-movement-from-
human-brainwide-intracranial-recordings, commit 08a89dd, libs/load.py and libs/read_xdf.py): the LeapLSL time_series is used
column for column; LEAP_COMPLETE_HAND_XYZ_IDC = [7,8,9, 11,12,13, 15,16,17, 19,20,21, 23,24,25, 27,28,29] (0-based) reshaped
to (6, 3) = x/y/z triplets, documented as "palm_x, thumb_x, .., pinky_x, palm_y, ..."; the palm triplet (7, 8, 9) is the
hand position decoded in the paper (complete_model 0 in every config); a comment gives the positions in mm. The triplets
between thumb and pinky are taken in the Leap Motion finger order (index, middle, ring). Stream channels 1-7, 11, 15, 19,
23, 27 are not used by the code and stay leap_NN with no unit.
Only the physio.json sidecars change (Columns names, descriptions, units); the .tsv.gz files have no header and are unchanged."""
import glob, json, os

ROOT = os.getcwd(); changed = []
PARTS = ["palm", "thumb", "index", "middle", "ring", "pinky"]
IDX = [7, 8, 9, 11, 12, 13, 15, 16, 17, 19, 20, 21, 23, 24, 25, 27, 28, 29]
NAME = {}
for k, i0 in enumerate(IDX):
    part, ax = PARTS[k // 3], "xyz"[k % 3]
    NAME[i0 + 1] = (f"{part}_{ax}", part, ax)   # stream channel number (1-based) = 0-based index + 1
for p in sorted(glob.glob(f"{ROOT}/sub-*/**/*_recording-leapmotion_physio.json", recursive=True)):
    j = json.load(open(p, encoding="utf-8"))
    cols = j["Columns"]
    assert cols[0] == "time" and len(cols) == 31, (p, len(cols))
    new = {}
    for c in range(1, 31):
        old = cols[c]
        assert old in (f"leap_{c:02d}", NAME.get(c, (None,))[0]), (p, c, old)
        if c in NAME:
            nm, part, ax = NAME[c]
            what = "palm position" if part == "palm" else f"{part} finger position (point of the finger not stated)"
            desc = (f"Leap Motion stream channel {c}: {what}, {ax} coordinate in the Leap Motion frame. Source: the authors' analysis code "
                    "(libs/load.py LEAP_COMPLETE_HAND_XYZ_IDC and leap_to_bubble_space docstring 'palm_x, thumb_x, .., pinky_x'); "
                    + ("the palm triplet is the hand position the paper decodes. " if part == "palm" else "")
                    + ("index/middle/ring follow the Leap Motion finger order between thumb and pinky. " if part in ("index", "middle", "ring") else "")
                    + "Unit mm (Leap Motion coordinates; the authors' code comments give these positions in mm).")
            new[nm] = {"Description": desc, "Units": "mm"}
            cols[c] = nm
        else:
            nm = f"leap_{c:02d}"
            new[nm] = {"Description": f"Leap Motion stream channel {c}: not labelled in the XDF stream and not used by the authors' analysis code; content not documented", "Units": "n/a"}
    out = {}
    for k, v in j.items():
        if k.startswith("leap_") or k in [n for n, _, _ in NAME.values()]:
            continue
        out[k] = v
        if k == "Manufacturer":
            out.update(new)
    out["Columns"] = cols
    out["Description"] = ("Hand-tracking stream of the Leap Motion controller (release stream 'LeapLSL', 30 float channels, no labels in the "
                          "stream); 18 channels named from the authors' analysis code (palm and five finger x/y/z positions), the other 12 "
                          "keep generic leap_NN names")
    txt = json.dumps(out, indent=2, ensure_ascii=False) + "\n"
    if open(p, encoding="utf-8").read() != txt:
        open(p, "w", encoding="utf-8").write(txt); changed.append(os.path.relpath(p, ROOT))

rp = f"{ROOT}/README"; s = open(rp, encoding="utf-8").read(); s0 = s
old = ("Channel labels are those of the XDF stream\n  (generic `leap_NN` where the stream has none).")
new = ("The stream carries no channel labels; 18 columns\n"
       "  are named from the authors' analysis code (github.com/mottenhoff/decoding-continuous-goal-directed-movement-from-human-brainwide-\n"
       "  intracranial-recordings, libs/load.py): stream channels 8-10 = `palm_x/y/z` (the hand position decoded in the paper), 12-14\n"
       "  thumb, 16-18 index, 20-22 middle, 24-26 ring, 28-30 pinky (x/y/z, mm; index/middle/ring by the Leap Motion finger order);\n"
       "  channels 1-7, 11, 15, 19, 23, 27 are not used by that code and keep generic `leap_NN` names (Oct 2026).")
if old in s:
    s = s.replace(old, new)
assert "palm_x/y/z" in s, "README anchor not found"
if s != s0:
    open(rp, "w", encoding="utf-8").write(s); changed.append("README")
cp = f"{ROOT}/CHANGES"; c = open(cp, encoding="utf-8").read()
if "external review by J. Gadonneix" not in c:
    L = c.split("\n"); i = 1
    while i < len(L) and L[i].startswith("  "):
        i += 1
    L.insert(i, "  - (Oct 2026, external review by J. Gadonneix) physio.json: 18 of the 30 Leap Motion columns named (palm/thumb/index/middle/ring/pinky x/y/z, mm) from the authors' analysis code; the other 12 stay leap_NN. Converter code/o5c_D_convert_g162.py aligned.")
    open(cp, "w", encoding="utf-8").write("\n".join(L)); changed.append("CHANGES")
print("CHANGED", len(changed))
