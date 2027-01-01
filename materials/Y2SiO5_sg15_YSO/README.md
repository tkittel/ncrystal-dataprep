# Y2SiO5_sg15_YSO

A quick fix (see `docs/process.md`): cell, positions, uij and header,
with a proposed change of the VDOS curves (`output/Y2SiO5_sg15_YSO.ncmat`,
a decision for the maintainer, see Dynamics).

## Summary

Changes of `results/Y2SiO5_sg15_YSO.ncmat` against Y2SiO5_sg15_YSO.ncmat
of NCrystal 4.4.6:

- **Cell**: the measured cell of Maksimov et al. 1970 (COD 1542007):
  a=14.402, b=6.721, c=10.410 Aa, beta=122.201 (C2/c, 15:b1), instead of
  a DFT cell of mp-3520 (V=890.0 Aa^3), 4.4% too large in volume. Density
  from 4.267 to 4.454 g/cm3 (+4.4%, literature 4.44-4.45), so cross
  sections per volume 4.4% higher. Bragg edges about 1.2% shorter in
  wavelength (first edge, (200), from 12.333 to 12.187 Aa).
- **Positions** from the PBEsol phonon calculation of phonondb (mp-3520),
  rounded to 4 decimals. They agree within 0.033 Aa (rms 0.020) with the
  single crystal X-ray refinement of Leonyuk et al. 1999 (read). Bragg
  cross sections agree with COD 1542007 within 0.56% on average (NCrystal
  4.4.6: 2.76%), with Leonyuk et al. within 0.93%.
- **uij added** for all 8 sites (monoclinic, all sites anisotropic: 0.44 to
  1.51), shapes at 293K from the same phonondb calculation. They change
  Bragg by 0.60% on average.
- **Header**: phase notes (X2 form, metastable below about 1460K), the
  melting point with its source (Brandle et al. 1986), the wrong "also
  compatible" entries replaced by the Materials Project entry, why DFT
  positions are used, the agreement with Leonyuk et al. and their
  misprint, notes on the msd and heat capacity of the VDOS against
  measured ones, dead phonondb address and OCLIMAX authors fixed, seven
  references. The embedded `NCRYSTALMATCFG[dcutoff=0.3]` is left out
  (`docs/ncmat_style.md`): NCrystal then takes dcutoff 0.144 Aa (71251
  hkl families against 14888), so Bragg scattering rises by 4.5% at 0.4
  Aa and 3.3% at 0.5 Aa, with no change at 0.6 Aa and above (proposed
  file: 0.129 Aa, 97293 against 15067 families, +7.8% and +5.3%).
- `results/`: VDOS curves unchanged (same numbers, reformatted by
  `NCMATComposer`). Cross sections per atom off the Bragg edges change
  little (same VDOS, denser cell).
- **Proposed** (`output/Y2SiO5_sg15_YSO.ncmat`, the data file of the
  validation page): the same with VDOS curves made with phonopy from the
  same phonondb calculation, whose msd at 293K are 0 to 11% above the
  X-ray values of Leonyuk et al. (`results/`: 24 to 37%), and whose heat
  capacity is closer to the measured one of Serrano et al. 2026 (30%
  above at 20K, against 80%). The acoustic modes of that calculation are
  unstable near Gamma, and both sets of curves have too much weight below
  about 6 meV: the msd of the proposed curves is probably several per
  cent too large. See Dynamics and `open.json`.

Diff of the data lines against NCrystal 4.4.6: `@CELL` (lengths 14.402
6.721 10.410, beta 122.201, was a DFT cell of 890.0 Aa^3), `@ATOMSITES`
(positions of phonondb rounded to 4 decimals, all 8 sites with uij),
`@DYNINFO` VDOS numbers unchanged in `results/`, replaced by the phonopy
curves in the proposed file.

## Review of the existing file

The structure of the file of NCrystal 4.4.6 was a DFT relaxation of
mp-3520 (V=890.0 Aa^3, density 4.267), listed as compatible with COD
1001838 and COD 1542007.
Neither agrees with it:

| Source | V [Aa^3] | Density | Si-O [Aa] | Y-O shortest | Bragg, mean diff. to COD 1542007 |
| --- | --- | --- | --- | --- | --- |
| COD 1542007 (Maksimov et al. 1970) | 852.7 | 4.454 | 1.623-1.655 | 2.152 | |
| COD 1001838 (Michel et al. 1967) | 885.3 | 4.290 | 1.505-1.726 | 2.062 | 4.16% |
| NCrystal 4.4.6 (mp-3520, DFT) | 890.0 | 4.267 | 1.634-1.663 | 2.224 | 2.76% |
| mp-3520 (Materials Project, DFT) | 858.4 | 4.424 | 1.616-1.646 | 2.207 | 0.88% |
| phonondb mp-3520 (PBEsol) | 847.6 | 4.481 | | | |
| Leonyuk et al. 1999 (Cr:Y2SiO5, X-ray, RT, y(Y1) corrected) | 847.9 | 4.479 | 1.602-1.636 | 2.199 | 0.84% |
| O'Bryan et al. 1988 (powder cell quoted, 25C) | 850.9 | 4.463 | | | |
| `results/` | 852.7 | 4.454 | 1.623-1.657 | 2.198 | 1.09% (0.56% without uij) |

COD 1001838 (R=0.114) has a 3.8% larger cell and implausible Si-O
distances (1.505 and 1.726 Aa). That is likely the paper itself, not an
error of COD, so it is not listed in UPSTREAM_ERRORS.md. It is dropped
from the header. mp-3520 is cited as the Materials Project entry, with
its cell (0.7% larger in volume than the one used).

The phase range 0 to 2343K is kept: Brandle et al. 1986 (read, Table 1)
give a melting point of 2070C (2343K) for Y2SiO5. Sun et al. 2009 quote
1950C from Levin et al. 1969 (not read). The X1 to X2 transition is at
1190C (1463K), as quoted by Leonyuk et al. 1999: the header says that X2
is metastable below about 1460K.

The cell of Maksimov et al. (Kristallografiya, not read, temperature not
stated in COD) is 0.2% larger in volume than the powder cell O'Bryan et
al. 1988 quote for undoped Y2SiO5 at 25C (a=14.3797, b=6.7180,
c=10.4077 Aa, beta=122.19, from their ref. 1), and 0.56% larger than that
of Leonyuk et al. 1999 (Cr-doped, a=14.371(3), b=10.388(3), c=6.710(4) Aa,
gamma=122.17(4) in B2/b, V=848(1) Aa^3). It is kept.

## Sources

- COD 1542007: B. A. Maksimov, V. V. Ilyukhin, Yu. A. Kharitonov, N. V.
  Belov, Kristallografiya 15, 926 (1970), in setting I2/a (a=10.41,
  b=6.721, c=12.49 Aa, beta=102.65). Cell used.
- COD 1001838: Michel et al., C. R. Acad. Sci. Paris B 264, 397 (1967).
  Compared only.
- Z. Sun, M. Li, Y. Zhou, J. Eur. Ceram. Soc. 29, 551 (2009): Cp of a
  sintered polycrystal (98% dense, 3 mol% LiYO2 added), laser flash
  against graphite, about 470 to 1170K. The points are only in Fig. 4.
  The fit Eq. (4), Cp = 177.48 + 29.68e-3 T - 59.2e5 T^-2 J/(mol K)
  (`input/sun2009_eq4.csv`), is compared. No uncertainties given.
- H. Cong et al., J. Appl. Cryst. 42 (2009) 284,
  https://doi.org/10.1107/S0021889809004269 (read, a study of Lu2SiO5):
  its Table 5 lists Y2SiO5 values compiled from O'Bryan et al. 1988
  (expansion 1.1, 7.35/7.5 and 9.5e-6/K along [100], [010] and [001]) and
  Sun et al. 2009 (heat capacity 120 J/(K mol) at room temperature, the
  value of the fit of Sun et al. at 298 K, 119.7), with the density
  4.543 g/cm3. Nothing new, not used.
- F. Davi and D. Rinaldi, IEEE Trans. Nucl. Sci. 59 (2012) 2106,
  https://doi.org/10.1109/TNS.2012.2185512 (read, a study of LYSO): nine
  elastic moduli of Y2SiO5 quoted from a handbook (Weber), not measured
  by them. They look mislabelled: the shear constant C1212 (187 GPa) is
  above C1111 (65.8 GPa), and the signs of three are left open. A
  monoclinic crystal has 13 constants, so no sound velocities or Debye
  temperature follow from them: not used.
- A. Mirzai, A. Ahadi, S. Melin, P. A. T. Olsson, Mech. Mater. 154,
  103739 (2021): DFT (PBE) cell, 3.3% too large, no positions. Its Table
  2 quotes the cell of O'Bryan et al. 1988 rounded (V=848.65 Aa^3).
- H. M. O'Bryan, P. K. Gallagher and G. W. Berkstresser, J. Am. Ceram.
  Soc. 71 (1988) C42, https://doi.org/10.1111/j.1151-2916.1988.tb05779.x
  (read): powder cell of undoped Y2SiO5 (quoted from their ref. 1),
  thermal expansion from 25 to 700C (volume about 17e-6/K).
- N. I. Leonyuk et al., Cryst. Res. Technol. 34 (1999) 1175,
  https://doi.org/10.1002/(SICI)1521-4079(199911)34:9<1175::AID-CRAT1175>3.0.CO;2-2
  (read): single crystal X-ray refinement of Cr:Y2SiO5 at room
  temperature (MoKa, 1300 reflections, R=4.77%, absorption mu=283/cm on
  a sphere of r=0.15 mm), Tables 4 to 6 (cell, positions and Beq,
  distances), transcribed as printed into `input/leonyuk1999_table4.csv`
  and `input/leonyuk1999_table5.csv` (written by `scripts/fetch.py`) and
  checked against the page image. Two misprints in Table 5, fixed by
  `scripts/plots.py` (UPSTREAM_ERRORS.md): y of Y1 is
  printed .3458, but .03458 gives the distances of Table 6 (all 16 of
  Y1, Y2 and Si within 0.001 Aa) and matches the DFT position within
  0.014 Aa. The Beq column lost its leading decimal points (39 for 0.39
  Aa^2, 7 for 0.7 Aa^2).
- C. D. Brandle, A. J. Valentino and G. W. Berkstresser, J. Cryst.
  Growth 79 (1986) 308, https://doi.org/10.1016/0022-0248(86)90454-9
  (read): melting point 2070C (Table 1).
- K. A. Denault et al., ACS Appl. Mater. Interfaces 7 (2015) 7264,
  https://doi.org/10.1021/acsami.5b00445 (read, the accepted manuscript):
  undoped Y2SiO5 refined in the X2 model (I2/a) from synchrotron X-ray
  and neutron powder data at 300K and neutron data at 15K, and Cp from
  1.8 to 20K. The cells, positions and Uiso are only in the supporting
  information (not held), Cp only in Fig. 5. Printed are Debye
  temperatures (Table 3): 500K from the Rietveld Uiso at 15K, 419K from
  Cp fitted from 3 to 8K, which they call less reliable because of an
  anomaly (a peak of Cp/T^3 at 3 to 6K), and 513K from DFT. Their
  neutron Uiso would test the msd better than the X-ray Beq of Leonyuk
  et al. (Cr-doped crystal, mu r = 4.2).
- D. Serrano, T. Klein, C. Marcenat, P. Goldner, M. T. Hartman, B. Fang,
  Y. Le Coq and S. Seidelin, Phys. Rev. Applied 25 (2026) 044032,
  https://doi.org/10.1103/vj7j-jp9y (read, arXiv 2504.21422v3): specific
  heat of a 31 mg Czochralski crystal of
  Eu(0.1%):Y2SiO5 from 2 to 250K (relaxation calorimetry, PPMS), and
  from 0.38 to 2.4K (AC calorimetry). The 2 to 250K values are only in
  Fig. 2 (data from the authors on request). **Digitised**: the figure is
  vector graphics, so `scripts/serrano_fig2.py` (run by `fetch.py`)
  converts page 2 of the arXiv PDF to SVG, takes the centres of the 360
  markers of the main panel (the 23 smaller ones of the inset repeat
  some on other axes) and maps them with the log axes, calibrated on the
  major ticks and checked on the minor ones (within 0.002 decades). No
  reading by eye, and no loss beyond the precision of the drawing.
  Result in `input/serrano2026_fig2.txt` (T, cv in uJ/(g K)), converted
  with M=285.89 g/mol. Check: at 2.0 to 2.4K the points agree within 3%
  with their fit of the low temperature data (beta=306 nJ/(g K^4) and
  higher terms, given in the text).
- mp-3520 (CC BY 4.0), CIF and phonon DOS (pheasy).
- phonondb mp-3520 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/941d3c98-49cb-4c0f-84f0-6d7b6292752b.
  Supercell 1x2x1 of the conventional cell (128 atoms, 14.4 x 13.4 x
  10.4 Aa), no Born charges (no LO-TO splitting). Its acoustic branches
  are unstable near Gamma (see Dynamics). On the 15x15x9 mesh of the
  msd, 8 modes are imaginary (lowest -0.224 THz) and left out.
- phonondb of 2018-04-17, the files of mp-3520 as archived by the WMD
  group (https://github.com/WMD-group/phonondb, CC BY 4.0), from which
  the curves of NCrystal 4.4.6 were made.
- EXFOR: no data. Searched for Y2SiO5, YSO, yttrium silicate,
  orthosilicate, Y and Si compound targets (only SiC and Er2O3 found).

## Structure

The Maksimov cell with the phonondb positions. The 15:b1 setting (C 1 2/c
1) is that of NCrystal 4.4.6. Its positions in the Maksimov cell would
also do (0.76%), but give too short Si-O distances (mean 1.624 Aa). The
phonondb positions give 1.642, Maksimov et al. 1.635, Leonyuk et al.
1.618 Aa.

Positions against Leonyuk et al. 1999 (B2/b converted to C2/c by x,
1/2-z, y, which is a, -c, b and an origin shift): Y1 0.014, Y2 0.018, Si
0.008, O 0.010 to 0.033 Aa apart (their O2, O3, O5 are O3, O5, O2 here).
With the measured positions in the Maksimov cell, Bragg changes by 0.52%
on average (0.93% with their cell too). The DFT positions are used, as
the uij belong to them, the positions of Maksimov et al. (COD 1542007)
have three decimals and no R factor or displacements, and those of
Leonyuk et al. are of a Cr-doped crystal with a misprint:


![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K, as eigenvalues (msd per principal axis):

| Site | msd per axis | Anisotropy |
| --- | --- | --- |
| Y1 | 0.00424 0.00496 0.00705 | 0.52 |
| Y2 | 0.00408 0.00501 0.00883 | 0.80 |
| Si | 0.00359 0.00512 0.00571 | 0.44 |
| O1 | 0.00487 0.00634 0.00847 | 0.55 |
| O2 | 0.00444 0.00774 0.02119 | 1.51 |
| O3 | 0.00489 0.00850 0.01038 | 0.69 |
| O4 | 0.00575 0.00759 0.01634 | 1.07 |
| O5 | 0.00445 0.00804 0.01380 | 1.07 |

The uij change the Bragg cross section by 0.60% on average:

![uij compared](results/plots/uij.svg)

They belong to the listed positions: `compare.check_uij` (structure
factors of NCrystal against a sum over all 64 atoms with the uij
transformed by the operations of spglib, d>0.8 Aa, 1514 hkl) agrees to
1.5e-13. Negating the off-diagonal uij of O gives deviations of 5.4.

## Dynamics

The curves of NCrystal 4.4.6 were made by K. Ramic with OCLIMAX from the
phonondb files of mp-3520 of its version of 2018-04-17. Those files, as
archived by the WMD group (`input/`, provenance), have the same cell
(847.59 Aa^3) and force constants as the entry of phonondb at NIMS:
phonopy gives the same msd and Cv from both (relative differences below
1e-13, `output/phonons.json`), and their VASP input has GGA = PS, so the
calculation is PBEsol, not PBE, and not for the 890 Aa^3 cell of the
structure of that file. The curves made with phonopy (proposed) have
nearly the same shape as those made with OCLIMAX, but less weight below
about 15 meV, so the differences come from the processing:

| | msd at 293K, OCLIMAX | phonopy curve | phonopy | mean energy, OCLIMAX | phonopy |
| --- | --- | --- | --- | --- | --- |
| Y | 0.00701 | 0.00569 | 0.00569 Aa^2 | 22.17 | 23.30 meV |
| Si | 0.00598 | 0.00481 | 0.00481 Aa^2 | 70.21 | 71.68 meV |
| O | 0.01072 | 0.00883 | 0.00885 Aa^2 | 54.65 | 55.90 meV |

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

The Beq of Leonyuk et al. 1999 (X-ray, room temperature) as msd:

| msd at 293K [Aa^2] | OCLIMAX | phonopy | Leonyuk et al. (sites) | mean |
| --- | --- | --- | --- | --- |
| Y | 0.00701 | 0.00569 | 0.00494(13), 0.00532(25) | 0.00513 |
| Si | 0.00598 | 0.00481 | 0.00481(63) | 0.00481 |
| O | 0.01072 | 0.00883 | 0.0046(16), 0.0089(25), 0.0076(13), 0.0089(13), 0.0101(25) | 0.00800 |

The OCLIMAX curves are 37, 24 and 34% above, the phonopy curves 11, 0
and 10%. X-ray Beq can be low from absorption corrections (here mu r =
4.2) and the crystal is Cr-doped, but the difference is large. No
neutron spectra of Y2SiO5 were found.

Heat capacity: Serrano et al. 2026 from 2 to 250K (traced from their
Fig. 2, see Sources) and the fit of Sun et al. 2009 from 473 to 1173K:

![Heat capacity](results/plots/heatcapacity.svg)

| Cv/Cp - 1 | 5K | 10K | 20K | 32K | 44K | 69K | 105K | 150K | 250K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OCLIMAX | +268% | +200% | +80% | +40% | +26% | +14% | +8.4% | +5.1% | +3.0% |
| phonopy (proposed) | +120% | +82% | +30% | +13% | +8.3% | +4.4% | +2.8% | +1.7% | +1.5% |

A harmonic Cv can not exceed Cp. Both sets of curves do below 250K, the
OCLIMAX curves by more. Below about 20K the values depend on the lowest
points of the curves and on the E^2 law below 2 meV, where the
calculation is at fault (below). Against the fit of Sun et al., both
are 4% above Cp at 473K (Cp must exceed Cv, so the low end of the data
is doubtful), within 0.2% at 673K, and 3 and 5.5% below at 873 and 1073K
(Cp - Cv and anharmonicity), within 0.5% of each other.

**Low energy part.** The phonondb calculation (PBEsol, supercell 1x2x1
of the conventional cell, 128 atoms) has unstable acoustic modes near
Gamma (`scripts/plots.py`, phonopy on the force constants, which obey
the acoustic sum rule): the lowest branch is imaginary at wave vectors
up to 0.015 1/Aa (2pi not included) in 84 to 98 of 300 random
directions, and in 30 at 0.02 1/Aa. Along b* it is -0.069 THz at 0.002
1/Aa, -0.28 THz at 0.01 and -0.30 THz at 0.015, then 0.13 THz at 0.02
and 0.86 THz at 0.03. The imaginary part is linear in the wave vector,
so the elastic constants of the calculation are wrong, probably from the
small supercell. The curves have too much weight at low energy:

- Debye temperature at 0K of the proposed curves (E^2 law below their
  first point, 2 meV) 392K, against 562K from the T^3 term of Serrano et
  al. (beta = 306(5) nJ/(g K^4), fitted from 0.38 to 2.4K, their p. 4):
  at 1 meV the VDOS is 2.95 times that of this T^3 law. Cv is 143% above
  the measured Cp at 2K, 120% at 5K, 82% at 10K.
- Part of the msd at 293K below 2 meV (E^2 law only): 8.1% (Y), 8.7%
  (Si), 5.3% (O), below 4 meV 15%, 16% and 10%.
- An estimate of the effect, not a fix: all curves scaled down below 4
  or 6 meV (by 0.42 or 0.45, then renormalised) to give the measured Cp
  at 5K. Below 4 meV, Cv is then 2% above Cp at 2K but still 36% above
  at 10K and 24% at 20K, below 6 meV 10% at 2K, 7% at 10K, 13% at 20K
  and 6% at 44K. The msd at 293K falls by 8 to 12% (Y), 9 to 13% (Si)
  and 5.5 to 8% (O), so the proposed curves would be 2% below to 2%
  above Leonyuk et al. for Y, 9 to 13% below for Si and 1 to 4% above
  for O.

So the msd of the proposed curves is probably several per cent too
large, for the same reason as the heat capacity at low temperature. The
total VDOS of the Materials Project (pheasy, coarse bins) is no better
at low energy: Cv 257% above Cp at 5K, 139% at 10K, 49% at 20K. No
curve held is free of this defect: it would take an own
calculation with a larger supercell, or curves spliced to the measured
T^3 law (question in `open.json`).

So the phonopy curves are closer to both independent measurements (the
X-ray displacements and the heat capacity) and are proposed:
`output/Y2SiO5_sg15_YSO.ncmat`, the data file of the validation page,
with the OCLIMAX curves as an extra data file
(`output/Y2SiO5_sg15_YSO_oclimax.ncmat`, the same as `results/`). No
candidate agrees with the heat capacity within its uncertainties below
100K. The MP (pheasy) total VDOS is shown as a third calculation.

## Validation

On the validation page (`results/datalib/`), written for the proposed
file:

- heat capacity from 2 to 250K of Serrano et al. 2026 (traced from
  their figure), per mol of Y2SiO5 (divide_by 8).
- heat capacity: the fit of Sun et al. 2009 (Eq. 4, 473 to 1173K,
  values of a fit, shown as calculated), per mol of Y2SiO5 (divide_by
  8).
- msd of Y and Si, and of O, against the Beq of the sites of Leonyuk et
  al. 1999 (two plots).
- the VDOS (no measured spectrum).
- the OCLIMAX curves as an extra data file.

Missing: neutron cross sections (none in EXFOR), any measured phonon
spectrum.

Files of NCrystal 4.4.6 and the proposed file at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

## Open issues

- VDOS curves made with OCLIMAX (`results/`) or with phonopy (proposed),
  question in `open.json`. Both have a Cv above the measured Cp below
  250K, and both come from a calculation with unstable acoustic modes
  near Gamma (Dynamics).
- The neutron Uiso of undoped Y2SiO5 at 300 and 15K of Denault et al.
  2015 are in their supporting information, which is not held.
- The heat capacity of Serrano et al. is traced from a figure (question
  in `open.json`). Their table could be asked from the authors.
- The file name uses an acronym (see FILE_NAMES.md).
- At 20K NCrystal warns that the uij shape of O (O2: largest/smallest msd
  4.78 at 293K) is only reproduced up to 4.07 by the VDOS: the shapes are
  for 293K. Harmless, as for MgD2.

## References

- B. A. Maksimov, V. V. Ilyukhin, Yu. A. Kharitonov, N. V. Belov,
  Kristallografiya 15, 926 (1970), COD 1542007.
- N. I. Leonyuk et al., Cryst. Res. Technol. 34 (1999) 1175,
  https://doi.org/10.1002/(SICI)1521-4079(199911)34:9<1175::AID-CRAT1175>3.0.CO;2-2
- C. D. Brandle, A. J. Valentino, G. W. Berkstresser, J. Cryst. Growth
  79 (1986) 308, https://doi.org/10.1016/0022-0248(86)90454-9
- Z. Sun, M. Li, Y. Zhou, J. Eur. Ceram. Soc. 29, 551 (2009),
  https://doi.org/10.1016/j.jeurceramsoc.2008.07.026
- A. Mirzai, A. Ahadi, S. Melin, P. A. T. Olsson, Mech. Mater. 154,
  103739 (2021), https://doi.org/10.1016/j.mechmat.2020.103739
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-3520,
  https://mdr.nims.go.jp/datasets/941d3c98-49cb-4c0f-84f0-6d7b6292752b,
  and its version of 2018-04-17 as archived at
  https://github.com/WMD-group/phonondb
- D. Serrano et al., Phys. Rev. Applied 25 (2026) 044032,
  https://doi.org/10.1103/vj7j-jp9y
- H. M. O'Bryan, P. K. Gallagher, G. W. Berkstresser, J. Am. Ceram. Soc.
  71 (1988) C42, https://doi.org/10.1111/j.1151-2916.1988.tb05779.x
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
