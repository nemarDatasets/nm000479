"""o5c lane D: src-generic-162 (OSF e23v9, Ottenhoff et al. 2025 Cell Reports, CC-BY-4.0): LSL/XDF recordings of 18 sEEG
patients doing the 3D 'bubbles' reaching task -> BIDS-iEEG. Per XDF: Micromed 'EEG' stream (1024 Hz, float32 µV) ->
BrainVision IEEE float32 (samples unchanged, nominal rate), 'Bubble' marker stream -> events.tsv, 'LeapLSL' hand
coordinates (30 ch, irregular ~44 Hz) -> recording-leapmotion physio.tsv.gz with a time column. Electrodes from the
release electrode_locations.csv (coords + FreeSurfer labels; space not stated -> space-Other). XDFs byte-identical in sourcedata/.
Usage: PYTHONPATH=<pylib with pyxdf> python o5c_D_convert_g162.py <record root (…/src-generic-162)> <bids out>"""
import csv, glob, gzip, json, os, re, shutil, sys
import numpy as np
sys.path.insert(0, os.path.join(os.environ.get('R', '/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005'), 'work', 'o5c_D', 'pylib'))
import pyxdf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from b3w10_common import wtsv, wjson, write_run, sha256_file

ROOT, OUT = sys.argv[1], sys.argv[2]
D = os.path.join(ROOT, "_x", "data.zip.d")
REP = {"runs": [], "subjects": {}, "warnings": []}
os.makedirs(OUT, exist_ok=True)
# hand / handedness per run from files/data_overview.md (rows are in subject/session/run order)
ov = []
for line in open(os.path.join(ROOT, "files", "data_overview.md")):
    p = [x.strip() for x in line.strip().strip("|").split("|")]
    if len(p) == 4 and p[0].startswith("sub-"):
        ov.append(p)
handed = {}
for sub, ses, hand, hd in ov:
    handed.setdefault(sub, set()).add(hd)


def read_elec(sub):
    p = os.path.join(D, sub, "electrode_locations.csv")
    rows = list(csv.DictReader(open(p)))
    return rows


def parse_marker(s):
    """'<idx>;<kind>;[x y z]' | '<idx>;<kind>' | '<kind>;<payload...>' | '<kind>' -> (kind, idx, xyz, value)"""
    s = str(s).strip()
    tok = s.split(";")
    idx = None; kind = tok[0]; payload = tok[1:]
    if len(tok) >= 2 and re.fullmatch(r"\d+", tok[0]) and re.fullmatch(r"[A-Za-z_]+", tok[1]):
        idx = int(tok[0]); kind = tok[1]; payload = tok[2:]
    xyz = None
    if payload and payload[0].strip().startswith("["):
        m = re.match(r"^\[([^\]]*)\]$", payload[0].strip())
        if m:
            try:
                xyz = [float(v) for v in re.split(r"[,\s]+", m.group(1).strip()) if v]
                payload = payload[1:]
            except ValueError:
                xyz = None
    value = ",".join(p.strip() for p in payload) if payload else "n/a"
    kind = re.sub(r"[^A-Za-z0-9_]", "_", kind) or "marker"
    return kind, idx, xyz, value


subs = sorted(d for d in os.listdir(D) if d.startswith("sub-"))
run_counter = {}
for sub in subs:
    el = read_elec(sub)
    enames = {r["electrode_name_1"] for r in el}
    REP["subjects"][sub] = {"n_electrodes": len(el), "runs": 0}
    xdfs = sorted(glob.glob(os.path.join(D, sub, "session_*", "bubbles_*.xdf")), key=lambda p: (int(p.split("session_")[1].split("/")[0]), int(re.findall(r"bubbles_(\d+)", p)[0])))
    for xp in xdfs:
        ses = "ses-" + xp.split("session_")[1].split(os.sep)[0]
        run = int(re.findall(r"bubbles_(\d+)\.xdf", xp)[0])
        stem = f"{sub}_{ses}_task-bubbles_run-{run}"
        od = os.path.join(OUT, sub, ses, "ieeg"); os.makedirs(od, exist_ok=True)
        streams, header = pyxdf.load_xdf(xp, dejitter_timestamps=True, synchronize_clocks=True)
        eeg = [s for s in streams if s["info"]["type"][0] == "EEG"]
        mk = [s for s in streams if s["info"]["type"][0] == "Markers"]
        leap = [s for s in streams if s["info"]["type"][0] == "Coordinates"]
        assert len(eeg) == 1, (xp, [s["info"]["type"][0] for s in streams])
        e = eeg[0]
        X = np.asarray(e["time_series"], dtype=np.float32)
        ts = np.asarray(e["time_stamps"], dtype=np.float64)
        sf = float(e["info"]["nominal_srate"][0])
        chs = e["info"]["desc"][0]["channels"][0]["channel"]
        names = [c["label"][0] for c in chs]
        units = [c.get("unit", ["microvolts"])[0] for c in chs]
        assert len(names) == X.shape[1]
        units_bv = ["µV" if u.lower() in ("microvolts", "uv", "µv") else u for u in units]
        types = []
        for n in names:
            if n in enames:
                types.append("SEEG")
            elif n.upper().startswith("EKG") or n.upper().startswith("ECG"):
                types.append("ECG")
            elif n.upper().startswith("MKR"):
                types.append("TRIG")
            else:
                types.append("MISC")
        t0 = ts[0]
        dts = np.diff(ts)
        segs = e["info"].get("segments") or [(0, len(ts) - 1)]
        gaps = np.array([int(b) for (a, b) in segs[:-1]], dtype=int)  # last index of each segment but the final one
        # events from markers
        rows = []; markers = []
        for s in mk:
            for t, v in zip(s["time_stamps"], s["time_series"]):
                raw = v[0] if isinstance(v, (list, np.ndarray)) else v
                kind, idx, xyz, value = parse_marker(raw)
                on = float(t - t0)
                rows.append([round(on, 6), 0.0, kind, idx if idx is not None else "n/a",
                             xyz[0] if xyz else "n/a", xyz[1] if xyz else "n/a", xyz[2] if xyz else "n/a", value, str(raw).replace("\t", " ")[:200], int(round(on * sf))])
                markers.append(("Stimulus", kind + ("" if idx is None else f"_{idx}"), int(round(on * sf)), 1))
        for g in gaps:
            on = float(ts[g] - t0); du = float(ts[g + 1] - ts[g] - 1.0 / sf)
            rows.append([round(on, 6), round(du, 6), "recording_gap", "n/a", "n/a", "n/a", "n/a", "n/a", "n/a", int(round(on * sf))])
        rows.sort(key=lambda r: r[0])
        ch_extra = [{"low_cutoff": "n/a", "high_cutoff": "n/a", "reference": "n/a", "group": re.sub(r"\d+$", "", n) if types[i] == "SEEG" else "n/a",
                     "status": "good", "description": ("sEEG contact (release electrode table)" if types[i] == "SEEG" else "not in the release electrode table (Micromed channel label as recorded)")} for i, n in enumerate(names)]
        sidecar = {"TaskName": "bubbles", "TaskDescription": "3D goal-directed reaching ('bubbles'): the participant moves the hand to reach targets (bubbles) presented in 3D; hand position tracked with a Leap Motion controller (release: Ottenhoff et al. 2025, Cell Reports)",
                   "Manufacturer": "Micromed", "ManufacturersModelName": "n/a", "PowerLineFrequency": 50, "SoftwareFilters": "n/a", "HardwareFilters": "n/a",
                   "iEEGReference": "n/a", "ElectrodeManufacturer": "n/a", "ElectricalStimulation": False,
                   "InstitutionName": "Maastricht University / Maastricht University Medical Center (Epilepsy Center Kempenhaeghe), release authors",
                   "RecordingType": "continuous",
                   "SamplingFrequency": sf,
                   "iEEGElectrodeGroups": "Channel name = shaft label + contact number (release electrode_locations.csv); EKG+ = ECG, MKR* = Micromed marker inputs; other labels (E*, EE*) are Micromed amplifier channels not in the electrode table",
                   "Notes": f"Source: LSL/XDF stream 'Micromed' (nominal {sf:g} Hz, effective {e['info'].get('effective_srate', 'n/a')}); samples written unchanged at the nominal rate; LSL timestamps dejittered by pyxdf (clock offsets applied); {len(gaps)} stream breaks (pyxdf segments: timestamp jump > 1 s or > 500 samples) are listed in events.tsv as recording_gap. XDF header datetime reduced to year-month in scans.tsv."}
        r = write_run(od, stem, X, sf, names, units_bv, types, sidecar, ch_extra=ch_extra, markers=markers[:5000],
                      comment=f"o5c_D_convert_g162.py: {os.path.relpath(xp, ROOT)} Micromed stream, IEEE float32")
        wtsv(os.path.join(od, f"{stem}_events.tsv"), ["onset", "duration", "trial_type", "target_index", "target_x", "target_y", "target_z", "value", "marker", "sample"], rows)
        # Leap Motion physio
        leap_info = None
        if leap:
            L = leap[0]; LX = np.asarray(L["time_series"], dtype=np.float32); lt = np.asarray(L["time_stamps"], dtype=np.float64) - t0
            try:
                lch = L["info"]["desc"][0]["channels"][0]["channel"]; lnames = [c["label"][0] for c in lch]
            except Exception:
                lnames = [f"leap_{i+1:02d}" for i in range(LX.shape[1])]
                # jfb1030 (Oct 2026, external review by J. Gadonneix): 18 channels named from the authors' analysis code
                # (libs/load.py LEAP_COMPLETE_HAND_XYZ_IDC, 0-based 7-9 palm, 11-13 thumb, ... 27-29 pinky); the final sidecar
                # text and units are written by code/jfb1030_fix_nm000479.py (run it on the output tree).
                _P = ["palm", "thumb", "index", "middle", "ring", "pinky"]
                _I = [7, 8, 9, 11, 12, 13, 15, 16, 17, 19, 20, 21, 23, 24, 25, 27, 28, 29]
                _N = {i0: f"{_P[k // 3]}_{'xyz'[k % 3]}" for k, i0 in enumerate(_I)}
                lnames = [_N.get(i, n) for i, n in enumerate(lnames)]
            med = float(np.median(np.diff(lt))) if len(lt) > 1 else float("nan")
            pp = os.path.join(od, f"{stem}_recording-leapmotion_physio.tsv.gz")
            with gzip.open(pp, "wt") as f:
                for i in range(LX.shape[0]):
                    f.write("\t".join([f"{lt[i]:.6f}"] + [f"{v:.4f}" for v in LX[i]]) + "\n")
            wjson(os.path.join(od, f"{stem}_recording-leapmotion_physio.json"), {
                "SamplingFrequency": round(1.0 / med, 3) if med == med and med > 0 else "n/a",
                "StartTime": round(float(lt[0]), 6) if len(lt) else 0.0,
                "Columns": ["time"] + lnames,
                "PhysioType": "generic",
                "Manufacturer": "Leap Motion (LSL stream 'LeapLSL', 30 float channels)",
                **{n: {"Description": f"Leap Motion stream channel {i+1} (label from the XDF stream description, or generic)", "Units": "n/a"} for i, n in enumerate(lnames)},
                "time": {"Description": "LSL timestamp of each Leap Motion sample relative to the first Micromed EEG sample (s); the stream is irregular (median interval %.4f s, max %.3f s), so use this column rather than SamplingFrequency" % (med, float(np.max(np.diff(lt))) if len(lt) > 1 else 0)},
                "Description": "Hand-tracking coordinates streamed by the Leap Motion controller (release stream 'LeapLSL'); channel labels as in the XDF stream description (generic leap_NN when the stream carries none)"})
            leap_info = {"n": int(LX.shape[0]), "median_dt": med, "n_channels": int(LX.shape[1]), "labels_in_stream": lnames[0] != "leap_01"}
        dt = header.get("info", {}).get("datetime", [None])[0]
        acq = "n/a"
        if dt:
            acq = dt[:7] + "-01T00:00:00"
        run_counter.setdefault((sub, ses), []).append([f"ieeg/{stem}_ieeg.vhdr", acq])
        REP["runs"].append({"sub": sub, "ses": ses, "run": run, "xdf": os.path.relpath(xp, ROOT), "xdf_sha256": sha256_file(xp), "n_samples": int(X.shape[0]), "n_channels": int(X.shape[1]),
                            "sfreq": sf, "effective_srate": e["info"].get("effective_srate"), "duration_s": X.shape[0] / sf, "n_markers": sum(len(s["time_stamps"]) for s in mk), "n_gaps": int(len(gaps)),
                            "max_gap_s": float(dts.max()) if len(dts) else 0, "n_segments": len(segs), "types": {t: types.count(t) for t in set(types)}, "leap": leap_info, "roundtrip_ok": r["roundtrip_ok"], "float32_err": r["float32_max_abs_err"]})
        REP["subjects"][sub]["runs"] += 1
        print(stem, X.shape, "gaps", len(gaps), "markers", REP["runs"][-1]["n_markers"], flush=True)
    # electrodes (once per subject): release csv; space not stated
    ecols = list(el[0].keys())
    has_ptd = "PTD" in ecols
    erows = []
    for rw in el:
        erows.append([rw["electrode_name_1"], rw["coord_x"], rw["coord_y"], rw["coord_z"], "n/a", re.sub(r"\d+$", "", rw["electrode_name_1"]),
                      "L" if rw["electrode_name_1"].startswith("L") else ("R" if rw["electrode_name_1"].startswith("R") else "n/a"), rw.get("type", "n/a"), rw.get("location", "n/a"), rw.get("PTD", "n/a") if has_ptd else "n/a"])
    for ses in sorted({r["ses"] for r in REP["runs"] if r["sub"] == sub}):
        sd = os.path.join(OUT, sub, ses, "ieeg")
        wtsv(os.path.join(sd, f"{sub}_{ses}_space-Other_electrodes.tsv"), ["name", "x", "y", "z", "size", "group", "hemisphere", "type", "freesurfer_label", "ptd"], erows)
        wjson(os.path.join(sd, f"{sub}_{ses}_space-Other_coordsystem.json"), {"iEEGCoordinateSystem": "Other", "iEEGCoordinateUnits": "mm",
              "iEEGCoordinateSystemDescription": "Coordinates as released in electrode_locations.csv (coord_x/y/z) with a FreeSurfer label per contact (Destrieux cortical 'ctx_?h_*' and aseg subcortical names). The release does not state the coordinate space; the companion file is named elec_all_warped.mat, which suggests a template-warped space, but this is not asserted here (space-Other). Units assumed mm from the value range.",
              "iEEGCoordinateProcessingDescription": "Release electrode table (contact coordinates and FreeSurfer parcellation labels); no processing here."})
    for (s_, ses), rows_ in run_counter.items():
        if s_ == sub:
            wtsv(os.path.join(OUT, sub, ses, f"{sub}_{ses}_scans.tsv"), ["filename", "acq_time"], rows_)
wjson(os.path.join(OUT, "task-bubbles_events.json"), {
    "trial_type": {"Description": "Marker kind from the 'Bubble' LSL stream (second token of '<index>;<kind>;...' markers, first token otherwise) or recording_gap",
                   "Levels": {"experiment_started": "start of the run", "new_target": "a new target bubble appears", "target_reached": "the hand reached the target",
                              "on_target": "hand enters the target", "off_target": "hand leaves the target", "experiment_finished": "end of the run",
                              "screen_dimensions": "screen size marker (value = width,height)",
                              "cursor_reset_start": "cursor reset begins", "cursor_reset_end": "cursor reset ends",
                              "xt": "task-software calibration marker 'xt' (meaning not documented in the release; payload in value)", "yt": "task-software calibration marker 'yt' (payload in value)", "zt": "task-software calibration marker 'zt' (payload in value)",
                              "skip": "task-software marker 'skip' (payload in value)", "recording_gap": "Micromed LSL stream break (pyxdf segment boundary); samples are written contiguously, the gap is not padded"}},
    "target_index": {"Description": "Target number within the run (first token of the marker), n/a otherwise"},
    "target_x": {"Description": "Target position, first coordinate (marker payload '[x y z]', units as released)"},
    "target_y": {"Description": "Target position, second coordinate"}, "target_z": {"Description": "Target position, third coordinate"},
    "value": {"Description": "Remaining marker payload tokens joined by ',' (e.g. screen width,height), n/a if none"},
    "marker": {"Description": "The LSL marker string as recorded"},
    "sample": {"Description": "Onset in samples at the nominal rate"}})
wjson(os.path.join(OUT, "space-Other_electrodes.json"), {"group": {"Description": "Shaft label (contact name without the number)"}, "hemisphere": {"Description": "L/R from the shaft label"}, "type": {"Description": "Release 'type' column (depth)"},
      "freesurfer_label": {"Description": "Release 'location' column: FreeSurfer parcellation label of the contact (Destrieux cortical atlas ctx_lh_/ctx_rh_ names, aseg subcortical names, 'Unknown')"}, "ptd": {"Description": "Release 'PTD' column (proximal tissue density, grey-matter proximity index in [-1, 1]) where released, else n/a"}})
wtsv(os.path.join(OUT, "participants.tsv"), ["participant_id", "age", "sex", "handedness", "group"],
     [[s, "n/a", "n/a", (lambda hs: "n/a" if not hs or hs == {"?"} else ("ambidextrous" if len(hs - {"?"}) > 1 else list(hs - {"?"})[0]))(handed.get(s)), "epilepsy"] for s in subs])
wjson(os.path.join(OUT, "participants.json"), {"age": {"Description": "Not given in the release", "Units": "year"}, "sex": {"Description": "Not given in the release"},
      "handedness": {"Description": "Release data_overview.md 'handedness' column ('?' -> n/a)", "Levels": {"left": "left", "right": "right"}}, "group": {"Description": "Epilepsy patients implanted with sEEG electrodes for clinical monitoring (release abstract)"}})
# sourcedata: XDFs + release text files, byte-identical
SD = os.path.join(OUT, "sourcedata", "osf_e23v9")
for dp, dn, fn in os.walk(D):
    for f in fn:
        dst = os.path.join(SD, os.path.relpath(dp, D), f); os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(os.path.join(dp, f), dst)
shutil.copyfile(os.path.join(ROOT, "files", "data_overview.md"), os.path.join(SD, "data_overview.md"))
for extra in glob.glob(os.path.join(ROOT, "files", "*.yaml")) + glob.glob(os.path.join(ROOT, "files", "*.md")):
    shutil.copyfile(extra, os.path.join(SD, os.path.basename(extra)))
os.makedirs(os.path.join(OUT, "code"), exist_ok=True)
wjson(os.path.join(OUT, "code", "conversion_report.json"), REP)
shutil.copyfile(os.path.abspath(__file__), os.path.join(OUT, "code", os.path.basename(__file__)))
print(json.dumps({"n_runs": len(REP["runs"]), "hours": sum(r["duration_s"] for r in REP["runs"]) / 3600, "all_roundtrip": all(r["roundtrip_ok"] for r in REP["runs"])}))
print("CONVERT_DONE")
