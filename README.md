# Decoding continuous goal-directed movement from human brain-wide intracranial recordings.

The original source files (sourcedata/) are not part of this NEMAR copy: they were removed on 2026-12-25. Statements below about sourcedata/ describe earlier versions.

Stereotactic EEG recorded while patients implanted for epilepsy monitoring performed a 3D reaching task: targets
('bubbles') appear in 3D space and the patient moves the hand to reach them; the hand is tracked with a Leap Motion controller.
Used in "Decoding continuous goal-directed movement from human brain-wide intracranial recordings" (Cell Reports 2025,
doi:10.1016/j.celrep.2025.116328): 12 movement kinematics were decoded from low-, mid- and high-frequency sEEG activity with PSID.

Abstract (OSF): "Reaching out your hand is an effortless yet complex behavior that is indispensable in daily life. Neural correlates of reaching behavior have been observed and decoded beyond the motor cortex, but the degree and granularity of movement representation is not fully understood. Here, we decode 12 kinematics of goal-directed reaching behavior from 18 participants implanted with stereotactic-electroencephalography electrodes performing a 3D reaching task. The decoder is able to decode continuous movement kinematics using low, mid and high frequency information in all participants using preferential subspace identification (PSID). Neural correlates of movements are observed throughout the brain, including deeper structures. Switching to a goal-centric references frame enables the decoder to decode hand position, indicating that low-frequency activity is involved in higher-order processing of movements. Our results strengthen the evidence that brain-wide motor-related dynamics can be decoded and may provide opportunities for brain-computer interfaces for individuals with a compromised motor cortex."


## Citation and contact

Maarten C. Ottenhoff, Maxime Verwoert, Sophocles Goulis, Simon Tousseyn, Hans P. van Dijk, Maryam Shanechi, Omid Sani, Pieter Kubben, Christian Herff. "sEEG during 3D goal-directed reaching ('bubbles' task), 18 epilepsy patients (Ottenhoff et al., 2025)". https://osf.io/e23v9/. This deposit is a signal-identical BIDS conversion of that release.

## Source
- OSF project e23v9 (Ottenhoff et al.), DOI `10.17605/osf.io/e23v9`, licence CC-BY-4.0. `data.zip` holds, per participant, the
  Lab Streaming Layer recordings (`session_N/bubbles_k.xdf`) and `electrode_locations.csv`; `data_overview.md` lists hand used
  and handedness per run. Source files are retained in `sourcedata/osf_e23v9/` (with `.xdf` XML `<datetime>` tags coarsened to year-only and workstation `<hostname>` redacted while preserving all stream payloads).
- 18 participants (`sub-01` through `sub-18`), 22 sessions, and 64 recording files total (32 BrainVision sEEG runs at 1024 Hz and 32 Leap Motion `*_physio.tsv.gz` files). EEG is stored as float32 microvolts. Exact total channel counts across the 32 runs are: 56, 60, 66, 84, 90, 103, 106, 111, 115, 118, 126, and 130 (with multiplicities 1, 5, 1, 2, 5, 3, 3, 1, 1, 1, 3, and 6, respectively).

The `sourcedata/osf_e23v9/` directory contains exactly 70 files: `data_overview.md`; 18 `electrode_locations.csv` files; 18 `elec_all_warped.mat` files; 32 `.xdf` recordings; and `sub-16/info.yaml`. Each participant directory `sub-01` through `sub-18` contains its electrode CSV, MAT companion, and one or more `session_N/bubbles_N.xdf` recordings; only `sub-16` additionally contains `info.yaml`.

## Directory layout

```text
.bidsignore, .gitignore, .github/
dataset_description.json, participants.tsv/json, task-bubbles_events.json, space-Other_electrodes.json
README.md, CHANGES, LICENSE
code/                         conversion scripts, helpers, and conversion_report.json
derivatives/neuralreport/     automated signal-QC and metadata summary (README.md, dataset_description.json, report.html, summary.json)
sub-01/ ... sub-18/           BIDS participant/session/ieeg data
sourcedata/osf_e23v9/         70-file OSF source inventory described above
.nemar/metadata.json           NEMAR metadata
```

## Content
- `sub-XX/ses-N/ieeg/*_task-bubbles_run-k_ieeg.*`: BrainVision IEEE float32 in µV, the XDF samples unchanged, written at the
  nominal 1024 Hz (the LSL timestamps are not used to resample; effective rates and timestamp gaps are in code/conversion_report.json
  and stream breaks detected by pyxdf's dejittering (timestamp jump > 1 s or > 500 samples) are listed in events.tsv as `recording_gap`). Channel types: contacts present in the release electrode
  table = SEEG; `EKG+` = ECG; `MKR*` = TRIG; other Micromed channel labels (E*, EE*) = MISC (not in the electrode table).
- `events.tsv`: the 'Bubble' LSL markers (experiment_started, new_target / target_reached with the target index and 3D position,
  experiment_finished), relative to the first EEG sample.
- `*_recording-leapmotion_physio.tsv.gz`: the 30-channel Leap Motion hand-tracking stream ('LeapLSL'), irregularly sampled
  (~44 Hz); the first column is the LSL time relative to the first EEG sample. The stream carries no channel labels; 18 columns
  are named from the authors' analysis code (github.com/mottenhoff/decoding-continuous-goal-directed-movement-from-human-brainwide-
  intracranial-recordings, libs/load.py): stream channels 8-10 = `palm_x/y/z` (the hand position decoded in the paper), 12-14
  thumb, 16-18 index, 20-22 middle, 24-26 ring, 28-30 pinky (x/y/z, mm; index/middle/ring by the Leap Motion finger order);
  channels 1-7, 11, 15, 19, 23, 27 are not used by that code and keep generic `leap_NN` names (Oct 2026).
- Electrodes: `electrode_locations.csv` of the release (x, y, z, FreeSurfer label per contact, PTD where present), written as
  `space-Other`: the release does not state the coordinate space (its MAT companion is named `elec_all_warped.mat`).
- Runs:
- sub-01 ses-1 run-1: 2.8 min, 126 channels (111 sEEG), 21 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-01 ses-1 run-2: 2.5 min, 126 channels (111 sEEG), 21 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-01 ses-1 run-3: 1.5 min, 126 channels (111 sEEG), 21 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-02 ses-1 run-1: 9.7 min, 103 channels (100 sEEG), 98 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-02 ses-1 run-2: 10.4 min, 103 channels (100 sEEG), 94 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-02 ses-2 run-1: 7.2 min, 103 channels (100 sEEG), 383 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-03 ses-1 run-1: 15.3 min, 115 channels (112 sEEG), 100 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-04 ses-1 run-1: 4.9 min, 118 channels (115 sEEG), 305 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-05 ses-1 run-1: 4.1 min, 60 channels (57 sEEG), 299 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-06 ses-1 run-1: 4.3 min, 90 channels (87 sEEG), 87 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-06 ses-1 run-2: 2.9 min, 90 channels (87 sEEG), 65 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-06 ses-2 run-1: 8.9 min, 90 channels (87 sEEG), 140 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-07 ses-1 run-1: 1.7 min, 60 channels (57 sEEG), 63 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-07 ses-1 run-3: 3.0 min, 60 channels (57 sEEG), 271 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-07 ses-1 run-4: 2.4 min, 60 channels (57 sEEG), 263 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-07 ses-2 run-1: 2.3 min, 60 channels (57 sEEG), 277 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-08 ses-1 run-1: 7.7 min, 111 channels (108 sEEG), 363 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-09 ses-1 run-1: 6.1 min, 130 channels (127 sEEG), 308 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-10 ses-1 run-1: 3.8 min, 90 channels (87 sEEG), 281 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-10 ses-1 run-2: 3.6 min, 90 channels (87 sEEG), 283 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-11 ses-1 run-1: 9.4 min, 106 channels (103 sEEG), 349 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-11 ses-1 run-2: 3.6 min, 106 channels (103 sEEG), 325 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-11 ses-1 run-3: 4.7 min, 106 channels (103 sEEG), 314 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-12 ses-1 run-1: 4.8 min, 84 channels (81 sEEG), 303 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-12 ses-1 run-2: 3.6 min, 84 channels (81 sEEG), 287 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-13 ses-1 run-1: 3.4 min, 66 channels (63 sEEG), 319 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-14 ses-1 run-1: 4.5 min, 130 channels (127 sEEG), 309 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-15 ses-1 run-1: 2.9 min, 130 channels (127 sEEG), 289 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-15 ses-2 run-1: 3.1 min, 130 channels (127 sEEG), 282 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-16 ses-1 run-1: 2.6 min, 56 channels (53 sEEG), 295 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-17 ses-1 run-1: 7.3 min, 130 channels (115 sEEG), 299 markers, 0 stream breaks (max timestamp step 0.001 s)
- sub-18 ses-1 run-1: 2.9 min, 130 channels (127 sEEG), 289 markers, 0 stream breaks (max timestamp step 0.001 s)

## Participants
Handedness from the release `data_overview.md`; age and sex are not in the release. Some runs were performed with the
non-dominant hand (see data_overview.md in sourcedata).

## Privacy
Acquisition timestamps in all 22 `*_scans.tsv` files are redacted to `n/a`, and subject labels follow the release labels. All 32 compressed `*_physio.tsv.gz` tables contain purely numeric data (0 non-numeric text hits). All 32 retained OSF `.xdf` source files were scrubbed in place so XML `<datetime>` tags are coarsened to year-only (`2022`–`2024`) and lab workstation `<hostname>` tags are redacted (`redacted`), with zero participant names in stream descriptions or headers.

## Notes
- pyxdf reported "likely XDF file corruption ... scanning forward" for sub-02 session_1 bubbles_1.xdf and recovered the stream; the
  release note for sub-16 says its second session may have problems.

## Licence and ethics status

- This deposit is licensed CC-BY-4.0. The OSF source dataset is identified by DOI `10.17605/osf.io/e23v9`; reuse must retain the attribution and licence notice.
- Ethics approvals recorded in dataset_description.json: Collected under the source study's approval (Maastricht University Medical Center / Epilepsy Center Kempenhaeghe; see the article doi:10.1016/j.celrep.2025.116328).

## Conversion

The BIDS files are a signal-identical conversion of the OSF XDF release. The conversion entry point and helper modules are in `code/`; `code/conversion_report.json` records run-level hashes and checks.

## At a glance

- 18 participants; task: bubbles. The conversion is signal-identical; details are in the Conversion section above.
