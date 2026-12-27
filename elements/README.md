# Element data

Evidence for the element data of NCrystal
(`ncrystal_core/src/atomdb/NCAtomDB.cc`) where it differs from Sears 1992,
or where a change is considered: one folder per element, with a README
(decision, values, sources and open points), the scripts making its plots,
their data, and the plots.

Run a script with `./.venv/bin/python3 elements/<El>/<script>.py`. It writes
its plot next to itself. Curves use explicit `atomdb` cfg strings, so they do
not depend on the element data of the installed NCrystal. Papers are not
stored here.

| Element | Decided | Changed |
| --- | --- | --- |
| [Al](Al/README.md) | values of Sears 1992 kept | no |
| [Be](Be/README.md) | absorption 8.3 mb | yes |
| [Ca](Ca/README.md) | values of Sears 1992 (b 4.70 fm), not 5.795 fm | yes, against NCrystal 4.4.6 |
| [He](He/README.md) | b 3.0982 fm | yes |
| [Xe](Xe/README.md) | incoherent cross section 1.30 b | yes |

The full reports on Al, Ca and Xe of December 2026 are in
`proposals/element_data/`.
