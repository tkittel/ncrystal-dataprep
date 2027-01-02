# Energy dependent atom data (resonances)

Preparation of data and design for energy dependent scattering lengths and
cross sections in NCrystal. The NCrystal code itself is developed in the
NCrystal repository.

Status: the data and the calculation of the curves are ready for review. How
the scattering processes of NCrystal use them is still under discussion.

- [design.md](design.md): goal, what the maintainer has agreed to, work plan
  and open questions.
- [first_findings.md](first_findings.md): results of a first look at
  ENDF/B-VIII.1. Indications only, not design decisions.
- [collection.md](collection.md): the data collection up to 1 keV, size
  against precision.
- [missing_nuclides.md](missing_nuclides.md): published values for nuclides
  missing in the atom database.
- [process_study.md](process_study.md): how resonances can enter the cross
  section tables and Bragg diffraction, and what it costs. Has proposals.
- `data/`: natural abundances of isotopes, as published by IUPAC.
- `scripts/`: the scripts behind the findings.
- `prototype/`: C++ test programs using an installed NCrystal, see below.
- `output/`: what they print.
- `note/`: a short scientific note on the approach (LaTeX), with its figures.

## Running the scripts

They use the `.venv/` of the repository (`ncdataprep setup`) with the
packages in `requirements.txt` added. Run in this order, in `scripts/`:

| Script | Purpose | Needs |
| --- | --- | --- |
| `fetch.py` | download the ENDF files (344 MB, 1.3 GB unpacked). With `--sr88`, Sr88 of ENDF/B-VIII.0 for a figure of the note (another 310 MB) | network |
| `run_njoy.py` | reference cross sections from NJOY | half an hour |
| `first_look.py` | element table, table sizes, accuracy | |
| `collect.py` | describe all nuclides to different precision | 20 minutes, 12 GB memory |
| `collect_summary.py` | size tables from the results | |
| `low_energy_tables.py` | where the tables in ENDF change at low energy without a resonance, and what replacing them changes | |
| `compare_measured.py` | measurements of Na, Sr and Ta, which support replacing these tables, and the excited state of Ta180 | 2 minutes |
| `element_sums.py` | do the isotopes in NCrystal add up to the values of the natural elements | |
| `missing_nuclides.py` | published values for missing nuclides | |
| `bragg_sums.py` | check of the exact Bragg method on a toy crystal | |
| `export_curves.py` | the curves of all nuclides as text files, with separate curves for scattering and b | |
| `export_amplitudes.py` | the same in the final format: one scattering length per spin state, and splines through a few points. With `--check`, their errors | 2 minutes |
| `compare_published.py` | b, absorption and scattering against published values, and W186 as an example of resonances cancelling the rest | `export_amplitudes.py` |
| `check_broadening.py` | the average over the thermal motion against NJOY, at 20, 293.15 and 1200 K | `export_amplitudes.py`, 9 minutes |
| `above_limit.py` | averages and constants above the end of the individual resonances, up to 2 keV | |
| `high_energy_averages.py` | averages of ENDF from 500 eV to 16 MeV | 4 minutes |
| `high_energy.py` | curves with a few points above 1 keV | `high_energy_averages.py`, `collect.py` |
| `write_cpp.py` | the data as C++ files for `prototype/` and NCrystal, with up to 8 elements in each | `export_amplitudes.py`, `high_energy.py` |
| `high_energy_factors.py` | the factors which adjust these curves to NCrystal, and where they reach 1 | `export_amplitudes.py`, `high_energy.py` |
| `check_prototype.py` | the curves and tables of `prototype/` against a separate direct sum over all resonances | `write_cpp.py`, `prototype/` |
| `check_ncrystal.py` | all errors together: the curves of NCrystal against ENDF, for all isotopes, with a list of those above the limits | `write_cpp.py`, `prototype/`, NCrystal with the same data, 1 minute |
| `reference_values.py` | values for the test of the curves in NCrystal, calculated separately in Python | `export_amplitudes.py`, `high_energy.py` |
| `material_costs.py` | extra loading time for all materials of the standard library, relative to NCrystal without resonances. With `check`, the precision | `write_cpp.py`, `prototype/` |
| `load_time.py` | extra loading time in NCrystal itself, for effective temperatures and absorption | `prototype/load_time.cc` built with NCrystal with and without resonances, 2 minutes |
| `check_upper_end.py` | the transition from resonances to these curves in `prototype/` | `write_cpp.py`, `prototype/` |
| `amplitude_format.py` | an alternative data format, one scattering length per spin state | |
| `elastic_split.py` | resonance scattering wrongly counted as elastic | |
| `adjust_incoherent.py` | ways to agree with NCrystal's incoherent cross sections at 2200 m/s | |
| `adjust_absorption.py` | ways to agree with NCrystal's absorption at 2200 m/s, what it comes from, and the largest mismatches | `export_amplitudes.py` |
| `coherent_broadening.py` | Doppler broadening in coherent scattering against the exact result for a harmonic crystal | `export_curves.py` |

The scripts take the reference values at 2200 m/s from the installed NCrystal, which must be 4.4.7 or later: up to 4.4.6, the scattering length of Ca and the incoherent cross section of Xe were different.

`endfres.py` is the shared code, and `points.py` places the points of the splines. Downloads and other large files go to
`build/atomdata_edep/` (git-ignored), or the folder named by
`$ATOMDATA_EDEP_WORKDIR`. No ENDF files are committed.

## Test programs in C++

`prototype/materials.cc` builds the scattering and absorption processes of real materials with energy dependent scattering lengths, and compares them with those of NCrystal. It needs NCrystal with `IsoXSTable` (version 4.4.7 in development, with a `mergeIsoXSTables` which merges sorted lists of energies), installed with CMake to some `$PREFIX`, and the output of `write_cpp.py`:

```bash
g++ -std=c++17 -O2 -I$PREFIX/include -I../build/atomdata_edep/cpp prototype/{cubics,curves,tables,processes,materials}.cc -L$PREFIX/lib -lNCrystal -Wl,-rpath,$PREFIX/lib -o ../build/atomdata_edep/materials
```

`prototype/dump_curves.cc`, for `check_prototype.py` and `check_upper_end.py`, is built in the same way, with `dump_curves` instead of `materials` and without `processes`. `prototype/ncrystal_curves.cc`, for `check_ncrystal.py`, and `prototype/load_time.cc`, for `load_time.py`, only need NCrystal itself. `prototype/plane_sums.cc` needs neither NCrystal nor data.

The files:

- `curves`: data of the nuclides, agreement with NCrystal at 2200 m/s, and a slow direct sum over all resonances as reference.
- `tables`: the fast way to make tables of the curves, and how they continue above the resonances.
- `cubics`: cubics between given energies, and products of tables and factors.
- `processes`: scattering processes with factors, and Bragg diffraction with several terms.

## The note

`note/figures.py` makes the figures of `note/edep_note.tex` (see its description). Then run `pdflatex edep_note` twice.

## For adoption into the main branch

- Nothing outside this folder is changed. The layout list in `AGENTS.md`
  should then get a line about it.
- `ncdataprep check` covers the licence banners and the linting of the
  scripts. The folder is not a material, so the rules for material folders
  do not apply.
- Related: the absorption findings on element data in `STATUS.md`.
