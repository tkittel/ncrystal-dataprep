# Na4Si3Al3O12Cl_sg218_Sodalite

## Summary

- **New VDOS curves**: those of the phonondb entry on NIMS MDR (PBEsol,
  phonopy). The curves of the file (phonondb of 2018 with OCLIMAX) have
  too much weight at low energies, from their smearing and a grid starting
  at 4.5 meV: msd at 293K 18-32% larger. The measured displacements (two
  room temperature refinements) agree with the new curves. msd at 293K
  from 0.0194/0.0077/0.0073/0.0128/0.0275 to
  0.0165/0.0060/0.0055/0.0103/0.0226 Aa^2 (Na/Al/Si/O/Cl). A decision for
  the maintainer.
- **uij added** for Na (anisotropy 0.27), Si (0.12) and O (1.03), shapes
  at 293K from the same phonondb calculation. Al (0.033) is below
  `matutils.ANISO_THRESHOLD` and Cl (23) is cubic: no uij (header note).
- Sites listed at the representative positions of COD 9013320 (Al
  (1/4,0,1/2), Si (1/4,1/2,0), O (.1378,.14915,.4391)) instead of
  equivalent ones. Cell and structure unchanged.
- Header: name line with formula and space group, the source with DOI and
  COD entry, COD 9003323 (at 543K) removed from the compatible structures
  and COD 1000028 and 9003318 added, phonondb reference and address.
- No NIST-JANAF table, no EXFOR data.

## Review of the existing file

Confirmed:

- The header cited AMCSD 0006211 and Antao et al. 2008 without DOI or COD
  entry, and had no formula or symmetry line. The data are those of COD
  9013320 (Antao, Hassan, Wang, Lee, Toby, Can. Mineral. 46, 1501 (2008),
  synchrotron powder diffraction, a=8.880679 Aa, room temperature),
  doi:10.3749/canmin.46.5.1501.
- COD 9003323 is the 543K structure of Hassan et al. 2004 (a=8.91423 Aa).
  It is no longer listed, but the 301K one (COD 9003318) is.
- msd 1.2-1.4 times DFT: the file has 1.20-1.38 times the msd of the
  phonondb entry on NIMS MDR (phonopy) at 293K. Replaced (see Dynamics).

## Sources

- COD 9013320, 2101556, 1000028, 1011185, 9003318, 9003323 (CC0),
  mp-23145 structure and phonon DOS (CC BY 4.0, Materials Project).
- phonondb mp-23145 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/c191b6f9-8353-48db-9ec5-ba9d31d89159
- No NIST-JANAF table for sodalite.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''
  --emax 0`): `'SODALITE|NA4'`, `'SODAL|NA-AL-SI|ALUMINOSILICATE|ZEOLITE'`,
  `'11-NA-CMP'`, `'17-CL-CMP'`, `'9-F-CMP'`, `'8-O-CMP'`. None on sodalite.

## Structure

P-43n, Na 8e (x,x,x) x=0.17772, Al 6c (1/4,0,1/2), Si 6d (1/4,1/2,0), O
24i (.1378,.14915,.4391), Cl 2a (0,0,0), a=8.880679 Aa, density 2.2979
g/cm3. Bragg cross sections of the structures compared (CIF files with
their own uij shapes, where given, and the dynamics of the new file):

| Entry | a [Aa] | Mean difference to COD 9013320 |
| --- | --- | --- |
| new file | 8.880679 | 0.75% (uij) |
| COD 2101556 (McMullan et al. 1996, neutron) | 8.882 | 0.80% |
| COD 9003318 (Hassan et al. 2004, 301K) | 8.88696 | 0.90% |
| COD 1000028 (Hassan and Grundy 1984) | 8.875 | 1.03% |
| COD 1011185 (Pauling 1930) | 8.87 | 1.34% |
| mp-23145 (DFT) | 8.8666 | 1.49% |
| COD 9003323 (Hassan et al. 2004, 543K) | 8.91423 | 1.85% |
| old file (VDOS of the file) | 8.880679 | 3.74% |

The old file has the same structure, but it differs through its softer VDOS
curves (larger Debye-Waller factors). All entries but the 543K one are
listed as compatible. Pauling's has rounded positions, but its Al-O (1.76 Aa)
and Si-O (1.58 Aa) distances still identify the sites as in the others
(1.74 and 1.61-1.62 Aa).

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K (`scripts/phonons.py`, mesh 9x9x9, no
imaginary modes, phonondb mapped with `phonons.match_setting`, an
operation of the space group):

| Site | U11 | U22 | U33 | U12 | U13 | U23 | Anisotropy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Na | 0.01622 | = U11 | = U11 | 0.001478 | = U12 | = U12 | 0.27 |
| Si | 0.004882 | 0.005517 | 0.005517 | 0 | 0 | 0 | 0.12 |
| O | 0.0105 | 0.009986 | 0.009571 | 0.004955 | 0.001276 | 0.000549 | 1.03 |

O moves least along the Al...Si direction and most perpendicular to the
Al-O-Si plane, as expected for a bridging O. Na moves most along [111]
(towards the Cl), Si least along x. The anisotropic U of COD 9013320
(powder data) agree for Na and Si, but not for O (largest axis about 45
degrees from the Al...Si direction, smallest msd 0.0014 Aa^2), so the
phonondb shapes are used. The uij change Bragg cross sections by 0.6%:

![uij compared](results/plots/uij.svg)

`check_uij` in `scripts/plots.py` compares the structure factors of
NCrystal (d>0.6 Aa, 5893 hkl) with an independent sum over all atoms with
transformed uij: they agree to 2e-13. Negating the off-diagonal uij of O
gives deviations of up to 9.5.

## Dynamics

The curves of the file (phonondb of 2018 with OCLIMAX, by K. Ramic) have
the same peaks as those of the phonondb entry on NIMS MDR, but start at 4.5
meV with a smeared density, from which NCrystal extrapolates as E^2 down
to 0. Below 5 meV this gives 2.6 times the msd contribution of the
phonondb curves (O: 0.0018 against 0.0007 Aa^2), and more weight also up
to 20 meV:

| | msd at 293K, old file | new file | phonopy | mean energy, old | new |
| --- | --- | --- | --- | --- | --- |
| Na | 0.01940 | 0.01649 | 0.01622 Aa^2 | 20.66 | 21.40 meV |
| Al | 0.00765 | 0.00596 | 0.00573 Aa^2 | 58.50 | 60.05 meV |
| Si | 0.00731 | 0.00554 | 0.00531 Aa^2 | 70.74 | 72.60 meV |
| O | 0.01277 | 0.01027 | 0.01002 Aa^2 | 59.78 | 61.55 meV |
| Cl | 0.02750 | 0.02255 | 0.02224 Aa^2 | 13.98 | 14.78 meV |

![VDOS](results/plots/vdos.svg)

Measured Uiso/Ueq at room temperature:

| | COD 9013320 (Antao et al. 2008) | COD 9003318 (Hassan et al. 2004) | new file | old file |
| --- | --- | --- | --- | --- |
| Na | 0.0181 | 0.0177 | 0.0165 | 0.0194 Aa^2 |
| Al | 0.0049 | 0.0051 | 0.0060 | 0.0077 Aa^2 |
| Si | 0.0048 | 0.0051 | 0.0055 | 0.0073 Aa^2 |
| O | 0.0106 | 0.0024 | 0.0103 | 0.0128 Aa^2 |
| Cl | 0.0247 | 0.0240 | 0.0226 | 0.0275 Aa^2 |

Al, Si and O (Antao) are well below the old file and close to the new
one. Na and Cl lie between the two. (O of COD 9003318 is implausibly
small.) The new curves are used. `output/Na4Si3Al3O12Cl_sg218_Sodalite.ncmat`
has the old curves with the new structure and uij, for comparison.

![msd](results/plots/msd.svg)

## Validation

No heat capacity table and no measured cross sections (EXFOR). Old and
new file at 293.15 and 77K: the inelastic part is a little lower with the
new curves:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the msd of each element against the Ueq and
Uiso of Antao et al. 2008 (room temperature) and Hassan et al. 2004 (301
and 543K, COD 9003318 and 9003323), and of the phonon spectra, and the
summary of `results/summary.md`. Of Hassan et al., O is left out (0.0024
Aa^2 at 301K, below the zero-point motion of O in the curves, 0.0036 Aa^2),
and Al and Si too (the same value for both in each refinement, as if
constrained to be equal). No heat capacity data, so no heat capacity or
entropy plots.

## Open issues

- New VDOS curves, based on the measured displacements only: a decision
  for the maintainer. A heat capacity measurement would confirm it (not
  asked for).
- Other files with curves of the same origin (phonondb of 2018 with
  OCLIMAX, grids starting at a few meV) may have the same low energy
  excess. For YAG, MgAl2O4 and BeF2 it is smaller (msd 8-17% above
  phonopy).

## References

- S. M. Antao, I. Hassan, J. Wang, P. L. Lee, B. H. Toby, Can. Mineral.
  46, 1501 (2008), https://doi.org/10.3749/canmin.46.5.1501
- I. Hassan, S. M. Antao, J. B. Parise, Am. Mineral. 89, 359 (2004),
  https://doi.org/10.2138/am-2004-2-315, COD 9003318 and 9003323.
- R. K. McMullan, S. Ghose, N. Haga, V. Schomaker, Acta Cryst. B 52, 616
  (1996), https://doi.org/10.1107/S0108768196004132, COD 2101556.
- I. Hassan, H. D. Grundy, Acta Cryst. B 40, 6 (1984),
  https://doi.org/10.1107/S0108768184001683, COD 1000028.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-23145,
  https://mdr.nims.go.jp/datasets/c191b6f9-8353-48db-9ec5-ba9d31d89159
