# Runtime paths in `code/`

The conversion scripts accept the source and output roots as command-line arguments. Set `PYXDF_PATH` only when `pyxdf` is installed outside the active Python environment.

| file | setting | meaning |
|---|---|---|---|
| `code/convert_bubbles_seeg.py` | arguments 1 and 2 | source recording root and BIDS output root |
| `code/convert_bubbles_seeg.py` | `PYXDF_PATH` | optional directory containing `pyxdf` |
