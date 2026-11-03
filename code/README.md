# Conversion code

## Shipped helpers and provenance (close-out, 3 Nov 2026)

Conversion scripts: `code/o5c_D_convert_g162.py`.

Files added in this commit, copied byte-identically from the campaign harness (no code was edited; origin paths: `W` = `/voyager/ceph/groups/sdp190/bpinto/ieeg-nemar-20261005` on Voyager, `P` = `projects/ieeg-nemar-handoff` in the campaign workspace):

| file | origin | sha256 | why |
|---|---|---|---|
| `code/b3w10_common.py` | `P/harness/b3w10_common.py` | `115e4bb03978f1fa7a97b825afc652a170021593e55cb3d78224b0ef396fd672` | imported by `code/o5c_D_convert_g162.py` |
| `code/b3w3_common.py` | `P/harness/b3w3_common.py` | `0a9fdd096b1bb57695b05a87f91678058fdc04f922a555bf503b054a118ace0d` | imported by `code/b3w10_common.py` |

The helper copies are the harness versions as of 3 Nov 2026. A helper may have been edited after this dataset was converted; the dataset files, not a re-run, are the reference.

Third-party Python packages imported (not shipped): `h5py`, `mne`, `numpy`, pyxdf (PyPI), `scipy`. Every other import resolves to the Python standard library or to a file in this `code/` folder.

The scripts contain absolute paths of the conversion environment; `PATHS.md` lists each one and what to use instead. The scripts themselves are unchanged.
