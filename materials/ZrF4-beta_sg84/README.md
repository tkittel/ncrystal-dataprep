# ZrF4-beta_sg84

## Summary

- **Header corrected** (`results/`, data lines unchanged): the file holds
  tetragonal **alpha-ZrF4** (P4_2/m, Papiernik et al. 1982), not beta-ZrF4.
  Alpha is metastable: only monoclinic beta-ZrF4 is stable at ordinary
  temperature and pressure, and alpha turns irreversibly into it when
  heated above about 780K (Papiernik et al. 1982, Laval 2014). The title
  said "Beta Zirconium tetrafluoride (beta-ZrF4 ...)" and the phase range
  "773K to 1180K". Also: full reference, tool name dropped, dead phonondb
  address replaced, OCLIMAX authors fixed, a note that the VDOS curves come
  from an unstable calculation and are much too soft. The file name stays
  (misspelt names are collected in FILE_NAMES.md).
- **Proposed** (`output/ZrF4-beta_sg84.ncmat`, a decision for the
  maintainer): VDOS curves and uij of all sites from the Materials Project
  phonons of mp-561384 (VASP and pheasy, DFT, 2x2x2 supercell, with its Born
  charges and dielectric tensor, no imaginary modes), at the representative
  positions of COD 2108041. msd at 293K: Zr 0.00367, F 0.00931 Aa^2, i.e.
  1.26 and 1.08 times the X-ray Ueq (0.00291, 0.00861 Aa^2), and 1.11 and
  1.03 times the Ueq with the absorption correction the refinement left out
  (estimated, +0.00041 Aa^2). The released curves give 0.00814 and 0.01216
  Aa^2 (2.79 and 1.41 times, 2.45 and 1.35 times with absorption).
- Effect of the proposal at 293.15K: Bragg cross section x1.65 at 0.5 Aa,
  x1.26 at 1 Aa, x1.05 at 2.5 Aa, total cross section -1.8 to -2.6% from 4
  to 12 Aa, within 0.2% below 2.5 Aa.
- Candidate shown as extra data file: phonondb mp-561384 (PBEsol, 1x1x2
  supercell, no Born charges), the force constants of the released curves:
  1.9% imaginary modes (down to -4.2 THz), msd 2.72 (Zr) and 1.43 (F)
  times the Ueq.
- Heat capacity: only measured on monoclinic beta-ZrF4 (Westrum 1965). The
  Materials Project phonons of beta (mp-1194272) exceed it by 32%, 10% and
  5.5% at 20, 50 and 100K: the calculation puts the lowest modes too low,
  so the proposed curves are probably still somewhat too soft. The Zr msd,
  11% above the Ueq corrected for absorption, is in line with this, but
  is no strong evidence on its own (below).

## Review of the existing file

The triage findings were checked:

- Structure: cell (a=7.896, c=7.724 Aa), positions, density (4.6127
  g/cm3) as in COD 2108041, which matches Tableau 1 of Papiernik et al.
  1982 (positions, and Uiso from Beq). The file lists F at other but
  equivalent representatives for F1, F2, F3 and F4 (e.g. .2878 .5594 .1931
  for .7122 .4406 .1931). The proposed file uses the positions of the CIF
  file, as its uij belong to them.
- mp-561384 (cited) is alpha-ZrF4 (a=7.9066, c=7.7282 Aa in its CIF):
  Bragg cross sections 0.88% from the proposed file on average (0.5 to 8
  Aa, isotropic).
- Phase name and range: wrong (above). Papiernik et al. (p. 2347-2348):
  four forms (amorphous, alpha, gamma, beta), only beta stable, the others
  turn into beta when heated above 780K for more or less long. Their alpha
  crystals grew by sublimation of beta in a sealed nickel tube, mixed with
  beta crystals. The 773 to 1180K of the header has no source: 1179K is the
  sublimation point of NIST-JANAF F-144 (of beta).
- Header: the tool name, the short reference, the dead address
  http://phonondb.mtl.kyoto-u.ac.jp/... (the entry is at
  https://mdr.nims.go.jp/datasets/a65b2458-7a6a-4922-8c8d-dcba2bc3e376) and
  the OCLIMAX authors (Kolesnikov is not one) are fixed.
- VDOS: from phonondb mp-561384 (2018) with OCLIMAX. The phonondb
  calculation is unstable (below), and the curves are much too soft: the
  msd of Zr at 293K is 2.79 times the measured Ueq. Their first points do
  not follow E^2 (slope 0.9 for Zr, 0.7 for F, against 2.2 for the
  proposed curves), and 28% (Zr) and 15% (F) of their msd at 293K come from
  below the grid start (1.75 and 2.25 meV), where NCrystal extends them as
  E^2 (proposed curves: 6.1% and 2.4%).
- All sites are anisotropic in both phonon calculations (anisotropy 0.21
  to 1.22 in the Materials Project phonons), but the file gives no uij.

## Sources

- COD 2108041 (CC0): R. Papiernik, D. Mercurio, B. Frit, Acta Cryst. B38
  (1982) 2347, https://doi.org/10.1107/S0567740882008760. Single crystal
  X-ray diffraction (CAD-4, Mo Ka, R = 0.030, anisotropic refinement,
  secondary extinction refined, no absorption correction, muR = 0.6),
  temperature not stated (COD: 293 K). Tableau 1 (positions and Beq)
  transcribed into `input/papiernik1982_table1.csv`. The anisotropic
  parameters were deposited (SUP 36871), not printed. The esd of Beq of
  F1 is printed 0.62(6), the others (1).
- Materials Project mp-561384 (CC BY 4.0): CIF, force constants (pheasy,
  DFT, 2x2x2 supercell, at a=7.8999, c=7.7130 Aa, 0.05% and 0.14% from the
  measured cell), Born charges and dielectric tensor of the same phonon
  document (`fetch.mp_born`). Without them 0.04% of the modes are
  imaginary (down to -0.81 THz), with them none.
- Materials Project mp-1194272 (beta-ZrF4, C2/c, CC BY 4.0): force
  constants, Born charges and dielectric tensor, for the comparison with
  the calorimetry of beta-ZrF4.
- phonondb mp-561384 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/a65b2458-7a6a-4922-8c8d-dcba2bc3e376,
  1x1x2 supercell (7.90 x 7.90 x 15.43 Aa), no Born charges. 1.9% of the
  modes are imaginary on a 21x21x21 mesh, down to -4.2 THz.
- E. F. Westrum, Jr., J. Chem. Eng. Data 10 (1965) 140,
  https://doi.org/10.1021/je60025a021: adiabatic calorimetry of ZrF4 from 6
  to 302 K. Table II (smoothed Cp and S, 10 to 300 K) transcribed into
  `input/westrum1965_table2.csv`. The sample was made by hydrofluorination
  at 700 C and sublimed, and the paper takes it as the monoclinic form
  (ThF4 type): beta-ZrF4.
- NIST-JANAF table F-144 (ZrF4, crystal): follows Westrum 1965 below 300 K
  (Cp 42.091 at 100 K equals Table II), drop calorimetry above. All for
  beta-ZrF4.
- J.-P. Laval, Acta Cryst. C70 (2014) 742,
  https://doi.org/10.1107/S2053229614014338: introduction on the phases
  (beta stable, alpha a metastable high-temperature form kept by
  quenching, gamma a high-pressure form).
- EXFOR (2026-09-08), `ncdataprep exfor` with `--process '' --emax 0`:
  `'ZRF4|ZR-F4|ZR F4|ZIRCONIUM.?FLUOR|ZIRCONIUM TETRAFL|FLUOROZIRCON'`,
  `'40-ZR-CMP'` (only Macklin 1986, 93Zr in ZrO2, resonance region),
  `'9-F-CMP' 'ZR'`, `'FLUORIDE' 'ZIRC'`, `'ZR' 'F4|FLUOR'`: no
  measurement on ZrF4.
- Element data: the free scattering cross section of F of NCrystal, 3.623
  b, against 3.630(16) and 3.646(10) b of Koester et al. 1979 (EXFOR
  21660016, MgF2 powder, 1.26 and 5.19 eV), which include about +0.4% of
  neutron-electron scattering: consistent. Zr was checked in
  materials/Zr_sg194 (EXFOR, within about 1%).
- Not found: inelastic neutron spectra, phonon dispersion or heat capacity
  of alpha-ZrF4 (Crossref, OpenAlex, web searches). A Raman study of
  alpha-ZrF4 exists as a report (Phifer, Gosztola and Angell 1988,
  https://doi.org/10.21236/ADA204008), but its server refuses automated
  downloads. Raman frequencies would test only the zone-centre optical
  modes, which decide nothing on the msd.

## Structure

Unchanged: P4_2/m, a=7.896, c=7.724 Aa (Papiernik et al. 1982), Zr at 8k,
F at 8k (2), 4j (3) and 4i (1).

![Structures compared](results/plots/structures.svg)

**uij** (proposed file): from the Materials Project phonons at 293.15K
(9x9x9 mesh, `scripts/phonons.py`), at the positions of COD 2108041,
symmetrised (`review.symmetrised_uij`, spglib hall number 358) and rounded
to 4 digits. Sites 4j (x,y,0) and 4i (0,1/2,z) have U13 = U23 = 0, Zr and
F at 8k are general positions. Anisotropy (`matutils.anisotropy`):

| Site | Materials Project | phonondb |
| --- | --- | --- |
| Zr (.18264 .31935 .23077) | 0.21 | 0.68 |
| F1 (.7122 .4406 .1931) | 0.81 | 0.62 |
| F2 (.2038 .0635 .2134) | 1.16 | 1.09 |
| F3 (.6943 .1820 0) | 1.22 | 1.16 |
| F4 (.3274 .2922 0) | 0.85 | 0.77 |
| F5 (.0391 .3355 0) | 1.17 | 0.94 |
| F6 (0 1/2 .2974) | 0.92 | 0.80 |

All above `matutils.ANISO_THRESHOLD` (0.05). The uij change the Bragg
cross sections by 0.90% on average (0.5 to 8 Aa, same dynamics), the uij
shapes of phonondb instead by 0.19%. `compare.check_uij` (d>0.5 Aa, 7401
hkl) agrees to 2e-13, with the off-diagonal uij negated the deviation is
5.3. No measured uij were published.

## Dynamics

| | NCrystal 4.4.6 | Materials Project (proposed) | phonondb | measured |
| --- | --- | --- | --- | --- |
| imaginary modes | (phonondb 2018) | none | 1.9%, to -4.2 THz | |
| msd Zr at 293K [Aa^2] | 0.00814 | 0.00367 | 0.00793 | 0.00291(13) |
| msd F at 293K [Aa^2] | 0.01216 | 0.00931 | 0.01231 | 0.00861(20) |
| mean energy Zr, F [meV] | 31.25, 39.10 | 30.84, 39.08 | 31.37, 39.22 | |
| S at 298.15K [J/(K mol ZrF4)] | 106.08 | 105.35 | 105.63 | 104.60 (beta) |
| Cv at 20, 50, 100K [J/(K mol ZrF4)] | 1.783, 13.34, 42.66 | 0.915, 13.01, 43.22 | 1.743, 13.18, 42.42 | 1.180, 12.80, 42.09 (beta) |

(msd and thermal values from the curves in the data files. phonopy on a
9x9x9 mesh gives Zr 0.00354, F 0.00917 Aa^2 for the Materials Project and
0.00891, 0.01320 for phonondb, whose values depend on the mesh and on the
cut-off of its imaginary modes, as it is unstable.
Measured Ueq: Papiernik et al. 1982, F averaged over its six sites by
multiplicity, site values 0.0074 to 0.0106 Aa^2.)

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

The mean energies of the three sets of curves are within 1.7%: they differ
at low energy, where the released and phonondb curves carry the soft and
imaginary modes of the unstable calculation: 9.3% (released) and 9.8%
(phonondb) of the Zr curve lies below 10 meV, 4.6% of the Materials
Project one (F: 1.7, 1.7 and 1.0%). This decides the msd, and so the
Bragg intensities.

**Measured displacements.** One X-ray refinement, at room temperature,
without absorption or thermal diffuse scattering corrections (both lower
refined displacements). The Materials Project curves are 26% (Zr) and 8%
(F) above, the others 172 to 179% (Zr) and 41 to 43% (F) above.

Size of the absorption left out (`absorption()` in `scripts/plots.py`):
the crystal is a regular prism of mean radius 0.14 mm, with mu(Mo Ka) =
44 1/cm, theta from 1 to 40 deg (Papiernik et al. 1982, p. 2348). For a
sphere of that radius the transmission rises from 0.409 to 0.431 over
this range, and the slope of its logarithm against (sin(theta)/lambda)^2
(reflections weighted as uniform in reciprocal space) makes the refined B
low by 0.032 Aa^2, U by 0.00041 Aa^2. Corrected, Ueq is 0.00332 (Zr) and
0.00902 Aa^2 (F). The Materials Project curves are then 11% (Zr) and 3%
(F) above, the others 139 to 145% (Zr) and 35 to 36% (F) above. The
correction for thermal diffuse scattering would shrink the remaining gap
further, so it is within what phonon energies a few percent too low would
give, and does not show on its own that the proposed curves are too soft.
X-ray values of F next to Zr are less reliable than those of Zr, but the
Zr gap between the candidates alone decides.

**Heat capacity.** Westrum 1965 measured beta-ZrF4, which differs from
alpha: the Materials Project phonons give beta a Cv 71%, 31%, 8.1% and
2.7% above alpha at 20, 30, 50 and 100K, and an entropy 3.06 J/(K mol
ZrF4) above at 298.15K. So the calorimetry does not test the alpha curves
directly. It tests the method: the Materials Project phonons of beta are
32%, 17%, 9.7% and 5.5% above the measured Cp at 20, 30, 50 and 100K, and
their entropy implies phonon energies 3.8% too low at 298.15K. If the
calculation of alpha errs alike, its lowest modes are too soft too, in
line with the Zr msd (11% above the Ueq corrected for absorption). The released curves are 51% above the Cp of beta at
20K and 15% at 30K, and the entropy of beta implies phonon energies 46%
above theirs at 20K and 21% at 30K, although alpha has fewer low energy
modes than beta in the calculation: their soft and imaginary modes give
far too many low energy modes.

![Heat capacity and entropy](results/plots/thermo.svg)

Choice for the maintainer: the Materials Project curves (proposed), a
clear improvement on the measured msd, but probably still somewhat soft at
low energy, or the released ones. A correction of the low energies (as for
Cu2O_sg224_Cuprite) would need a measurement on alpha-ZrF4 (heat capacity
below 50 K, or displacements at several temperatures), which was not
found. The per-axis VDOS of each site are in `output/vdos_mp.txt` and
`output/vdos_phonondb.txt`.

## Validation

No measured total cross sections of ZrF4 (EXFOR). Released curves and
proposed file at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`, for `output/ZrF4-beta_sg84.ncmat` as the data file):
plots of the heat capacity (5 to 300 K) and entropy (to 700 K) against
Westrum 1965 and NIST-JANAF F-144 (marked as beta-ZrF4, with the
calculated difference between the forms in the comments), of the msd of
Zr and F against the Ueq of Papiernik et al. 1982, and of the phonon
spectra (no measured data), with the phonondb candidate as an extra data
file, and the summary of `results/summary.md`. Not shown: the comparison
of the Materials Project phonons of beta-ZrF4 with the calorimetry (a
different material, README plot above, numbers in the comments).

## Open issues

- New VDOS and uij (Materials Project): for the maintainer.
- The library has no file for stable monoclinic beta-ZrF4: for the
  maintainer.
- No measurement on alpha-ZrF4 beyond the room temperature X-ray Ueq. A
  low temperature heat capacity or displacements at several temperatures
  of alpha-ZrF4 would settle the low energy part (none found).

## References

- R. Papiernik, D. Mercurio, B. Frit, Acta Cryst. B38 (1982) 2347,
  https://doi.org/10.1107/S0567740882008760, COD 2108041.
- E. F. Westrum, Jr., J. Chem. Eng. Data 10 (1965) 140,
  https://doi.org/10.1021/je60025a021
- J.-P. Laval, Acta Cryst. C70 (2014) 742,
  https://doi.org/10.1107/S2053229614014338
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  F-144, https://doi.org/10.18434/T42S31
- L. Koester, K. Knopf, W. Waschkowski, Z. Phys. A 292 (1979) 95, EXFOR
  21660016.
- Materials Project, mp-561384 and mp-1194272,
  https://www.materialsproject.org/materials/mp-561384
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-561384,
  https://mdr.nims.go.jp/datasets/a65b2458-7a6a-4922-8c8d-dcba2bc3e376
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, https://doi.org/10.1021/acs.jctc.0c00569
