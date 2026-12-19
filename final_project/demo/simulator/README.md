# demo/simulator: concept simulator (teaching aid)

`geo_openset_simulator.html` is a single self-contained HTML file (158,976 bytes, SHA-256 pinned in
`build_package.py`). Open it by double-clicking, or with any modern browser (File > Open). It
needs no server, no Python and no network: it contains no `http(s)` `src`, `href` or `url()`
reference and works offline. Its text is Turkish (`<html lang="tr">`).

Six tabs (names as in the file): 1. Transponder ve Spektrum (transponder and spectrum), 2. Gömme Uzayı
ve Skorlar (embedding space and unknown scores), 3. Eşik ve Metrikler (threshold and metrics),
4. Grup Bootstrap (grouped bootstrap), 5. Kalibrasyon (ECE) (calibration, expected calibration error),
6. Model ve Parametre Sayacı (model and parameter counter).

What it is: a teaching aid built in this project to illustrate the method of the paper. It uses
toy data and simplified physics (64 MHz sample rate, no IMUX/OMUX filters, simplified carrier
placement). It produces none of the paper's numbers and is not evidence for any claim in the paper
or in this package.

Self-test note: a self-test comparison of its JavaScript functions against the repository's Python
functions (`geosim`, `geoml`) was performed before the file was handed over; its record (number of
tests, script, log) is NOT STATED in this package. The comparison is not repeated by the package and
the file is not part of the audited evidence. The file's provenance is its pinned SHA-256; the source
path recorded in `build_package.py` / `PACKAGE_MAP.md` is a scratch location of the build machine.
