# Conversion code

## Shipped conversion code

Conversion script: `code/convert_bubbles_seeg.py`.

The helper modules are:

| file | purpose |
|---|---|---|---|
| `code/conversion_helpers.py` | BrainVision writing and conversion utilities |
| `code/bids_helpers.py` | BIDS tables, JSON, BrainVision headers, and privacy helpers |
| `code/fix_nm000479_metadata.py` | idempotent Leap Motion physio-sidecar metadata fixer |

The helper modules support the conversion workflow used when this dataset was converted; the dataset files, not a re-run, are the reference.

Third-party Python packages imported (not shipped): `h5py`, `mne`, `numpy`, pyxdf (PyPI), `scipy`. Every other import resolves to the Python standard library or to a file in this `code/` folder.

`PATHS.md` documents the runtime arguments and optional environment setting.
