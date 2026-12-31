# Dy2O3_sg206_DysprosiumOxide

## Summary

- **Cell corrected**: a=10.6706 Aa (Maslen et al. 1996, single crystal
  synchrotron X-ray, 293K) instead of 10.63 Aa. The cited COD 1539592 has
  the cell of the Y1.26Dy0.74O3 sample of the same study. Volume +1.1%,
  density from 8.2502 to 8.1564 g/cm3, Bragg edges 0.38% longer in
  wavelength. Antic et al. give 10.6624(1) Aa for their Dy2O3 (0.08%
  smaller, X-ray powder).
- **Positions** of Maslen et al. 1996 (Table 2): Dy2 (-0.03163,0,1/4), O
  (0.3905,0.1516,0.3802). Those of COD 1539592 give a Dy(8b)-O distance
  0.05 Aa too short. With the cell, Bragg cross sections change by 1.6%
  on average (0.21% against the DFT positions of mp-2345).
- **uij added** for the three sites (shapes from phonondb, mp-2345). The
  measured uij of Maslen et al. have the same signs and similar shapes.
- **Upper limit of the phase** 2223K (C to B transition, Konings et al.
  2014) instead of 2681K (the melting point, 2680K).
- Header rewritten in the style of docs/ncmat_style.md, with notes on the
  absorption of Dy (1/v, resonances) and the missing magnetic scattering.
- VDOS curves unchanged (phonondb agrees within 2% in mean energies).
  Cv agrees within 2.4% from 50 to 350K with the lattice part of Cp
  estimated by Justice et al. 1969 (phonondb 14% low at 25K). Dy msd at
  293K is 22% above the measured Ueq of Maslen et al. (O +4%).

## Review of the existing file

The file cites COD 1539592: B. Antic et al., "The structure
characteristics of the diluted magnetic semiconductor Y2-xDyxO3", Powder
Diffraction 8 (1993) 216, the x=2 member of a series:

| COD | x in Y2-xDyxO3 | a [Aa] |
| --- | --- | --- |
| 1539587 | 0.2 | 10.6122 |
| 1539588 | 0.5 | 10.6199 |
| 1539589 | 0.74 | 10.63 |
| 1539590 | 1.4 | 10.6485 |
| 1539591 | 1.8 | 10.6603 |
| 1539592 (old file) | 2 | 10.63 |

Table I of the paper gives a=10.6624(1) Aa for x=2.00 and 10.6300(3) for
x=0.74 (room temperature, X-ray powder, and 10.6056(4) for x=0 from
neutron powder data): the x=2 entry has the cell of x=0.74
(UPSTREAM_ERRORS.md). Its positions give Dy(8b)-O 2.250 Aa (2.259 at
a=10.6706), as in the paper (Table IV: 2.26(2) Aa, O from X-ray powder
data), where the series and Maslen et al. give 2.298 (below).

Maslen et al. (1996, Acta Cryst. B 52, 414) measured a=10.6706(7) Aa at
293K (abstract) and refined positions and anisotropic uij of a single
crystal (synchrotron X-ray, Table 2). Their structure is not in COD. Its
cell is used rather than that of Antic et al. (0.08% smaller), as it goes
with the positions. The file has their positions. Their distances (Table
3: 8b 2.298(2), 24d 2.254(2), 2.289(2), 2.350(2) Aa) are reproduced within
0.001 Aa. The positions of mp-2345 scaled to this cell differ by 0.007 Aa (Dy2)
and 0.011 Aa (O), and change Bragg cross sections by 0.21% on average. No
other Dy2O3 structure was found in COD.

Phase range: Konings et al. (2014, Table 88) give the C to B transition
of Dy2O3 at 2223(30)K and melting at 2680K. The file had 2681K, the
melting point.

Header: "ncrystal_onlinedb2ncmat" (a tool which no longer exists) and the
dead phonondb address are gone. The authors, journal and DOI are given.

## Sources

- E. N. Maslen, V. A. Streltsov and N. Ishizawa, Acta Cryst. B 52 (1996)
  414, doi:10.1107/S0108768195013371: a of Dy2O3 at 293K (abstract),
  positions and uij (Table 2, uij typed into `scripts/plots.py`),
  distances (Table 3).
- B. Antic, P. Onnerud, D. Rodic and R. Tellgren, Powder Diffr. 8 (1993)
  216, doi:10.1017/S0885715600019394: cells of Y2-xDyxO3 (Table I).
- COD 1539587-1539592 (CC0), mp-2345 (CC BY 4.0, compared).
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- phonondb (A. Togo, PBEsol, CC BY 4.0), mp-2345:
  https://mdr.nims.go.jp/datasets/96fcb480-6949-4c69-bb9f-5f3df69dc851
  The Materials Project has no phonons of mp-2345.
- R. J. M. Konings et al., J. Phys. Chem. Ref. Data 43 (2014) 013101,
  doi:10.1063/1.4825256: Table 88 (Cp fit above 298.15K, S(298.15K)=149.8
  J/(K mol), transition and melting temperatures), typed into
  `scripts/plots.py`.
- B. H. Justice, E. F. Westrum Jr., E. Chang and R. Radebaugh, J. Phys.
  Chem. 73 (1969) 333, doi:10.1021/j100722a010: lattice part of Cp of
  Dy2O3 from 5 to 350K (Table IV, interpolated linearly in Z between the
  measured Gd2O3 and Lu2O3), typed into `scripts/plots.py`.
- EXFOR 21025002 (J. Brunner and F. Widder, Helv. Phys. Acta 37 (1964)
  224, report EIR-123, 1967): total cross section of Dy from 0.01 to 10
  eV, from Dy2O3 powder, corrected for O.
- NIST-JANAF has no table of Dy2O3.

## Structure

### The C-type sesquioxides as a series

Dy2O3, Ho2O3, Tm2O3, Lu2O3 and Y2O3 (bixbyite structure, Ia-3: Ln on 8b
at (1/4,1/4,1/4) and on 24d at (x,0,1/4), O on 48e) were reviewed
together, with one method: measured room temperature cell, positions of a
good refinement or else those of the Materials Project (DFT) scaled to
that cell, uij shapes from phonondb and VDOS kept where phonondb agrees.
Distances from `scripts/plots.py` (Aa):

| Oxide (new files) | a | source of a / positions | Ln(8b)-O | Ln(24d)-O | mean Ln(24d)-O |
| --- | --- | --- | --- | --- | --- |
| Dy2O3 | 10.6706 | Maslen et al. 1996, 293K | 2.2979 | 2.2536, 2.2885, 2.3496 | 2.2972 |
| Ho2O3 | 10.6050 | Maslen et al. 1996, 293K (COD 2101512) | 2.2833 | 2.2439, 2.2694, 2.3374 | 2.2836 |
| Y2O3 | 10.604 | Ferreira et al. 2006, 295K (COD 1513300) | 2.2866 | 2.2425, 2.2733, 2.3279 | 2.2812 |
| Tm2O3 | 10.4908 | Blanusa et al. 2000 (COD 1520870) / mp-1767 | 2.2603 | 2.2229, 2.2412, 2.3134 | 2.2592 |
| Lu2O3 | 10.393 | Zeler et al. 2014, 298K / mp-1427 | 2.2393 | 2.2007, 2.2221, 2.2931 | 2.2387 |

Checks of the method and the series:

- a and the mean Ln-O distance fall smoothly from Dy to Lu (lanthanide
  contraction: 0.066, 0.057 and 0.049 Aa in a per step in atomic number),
  and Y2O3 sits on Ho2O3, as Y3+ and Ho3+ have nearly the same size.
- In the precise refinements, Ln(8b)-O equals the mean Ln(24d)-O within
  0.005 Aa (Dy 2.2979/2.2972, Ho 2.2833/2.2836, Y 2.2866/2.2812, Lu from
  Zeler et al. 2.2392/2.2392). Rejected structures break this: COD 1539592
  (Dy, the old file) 2.2504/2.2985, COD 1520870 (Tm, the old file)
  2.2298/2.2679, COD 7205917 (Y, the old file) 2.3701/2.2755.
- Positions of the Materials Project scaled to the measured cell
  reproduce the refined distances of Ho2O3, Y2O3 and of Lu2O3 (Zeler et
  al.: 2.2392 and 2.1954, 2.2277, 2.2945) within 0.006 Aa, and those of
  Dy2O3 (Maslen et al. 1996) within 0.012 Aa.
- uij from phonondb have the same shapes for all five (anisotropy, as in
  `matutils.anisotropy`: 8b 0.39-0.42, 24d 0.096-0.108, O 0.31-0.32, all
  above the threshold of 0.05), and their orientation is checked with
  independent structure factors (below).
- Maslen et al. 1996 (Acta Cryst. B 52, 414, Table 2) refined anisotropic
  uij of Y2O3, Dy2O3 and Ho2O3 at 293K (synchrotron X-ray, single
  crystals). All their off-diagonal terms have the signs of phonondb, and
  8b is elongated along [111] in both, more so in the measurement (U12/U11
  0.17-0.21 against 0.13-0.14). Used instead of those of phonondb, they
  change Bragg cross sections by 0.02-0.04% on average.
- Their Ueq (8b and 24d weighted 1:3) are below the msd of the files at
  293K for the cations: Y 0.00282, Dy 0.00315, Ho 0.00322 Aa^2, the files
  19%, 22% and 13% above, phonondb 30%, 12% and 8% above. For O (0.00483,
  0.00510, 0.00543 Aa^2) the files are +18%, +4% and -5%, phonondb +10%, +2%
  and -6%. These X-ray Ueq come from a refinement with a goodness of fit of
  7.5-9.2 and small, strongly absorbing crystals, so they may well be low
  for the cations.
- The phonondb calculations (PBEsol, no Born charges) have cells 1.2-1.5%
  below the measured ones (Y2O3 0.6%). Their mean phonon energies of Ln
  (18.1-18.3 meV) and O (50-53 meV) are within 2% of the VDOS curves of
  the Dy, Ho, Lu and Tm files (from the 2018 version of phonondb). Their
  msd at 293K are lower: 7-13% (Ln) and 3-5% (O) as given by phonopy,
  4-10% (Ln) with the phonondb curves in NCrystal (`output/`), mostly from
  the low-energy part. The heat capacity of Lu2O3 (no crystal-field levels,
  Justice et al. 1969) favours the curves of the files: Cv within 2.1% of
  the measured Cp from 25 to 350K (-4.7% at 20K), phonondb -19% at 20K and
  -6.5% at 30K, and S(298.15K) 109.68 J/(K mol) from the file, 108.23 from
  phonondb, 109.96 measured. So do the lattice parts of Cp that Justice et
  al. derive for Dy2O3 and Tm2O3 (and Ho2O3 between Dy2O3 and Er2O3):
  files -8 to -4% at 25K and within 2.4% from 50 to 350K, phonondb 13-14%
  low at 25K.

![Structures compared](results/plots/structures.svg)

The Bragg cross sections of old and new file differ by 1.6% on average
(cell and positions), those of mp-2345 by 2.5% (mostly its cell, 10.594
Aa).

## Dynamics

The VDOS curves (Ramic, phonondb of 2018 with OCLIMAX) are kept. They
agree with the phonondb calculation retrieved in 2026 (`vdos.svg`, mean energies Dy
17.83/18.12 meV, O 50.05/50.30 meV). msd at 293.15K: Dy 0.00384, O
0.00530 Aa^2 (phonondb in NCrystal: 0.00354, 0.00521). Maslen et al.
measured Ueq of 0.00315 (Dy, 8b and 24d weighted 1:3) and 0.00510 Aa^2
(O) at 293K (`msd.svg`): the file is 22% and 4% above, phonondb 12% and 2%.
The heat capacity favours the file (below), so the curves are kept. Antic
et al. give one B=0.24(4) Aa^2 for all atoms (U=0.0030 Aa^2, X-ray
powder).

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

The uij of the three sites are the shapes of the displacements at 293K
from phonondb (phonopy, `scripts/phonons.py`, 4 significant digits), as
for MgF2: only their shapes are used, the magnitudes follow from the VDOS
curves. phonondb has another origin and hand than the setting of the file:
`phonons.match_setting` finds the axis permutation with signs and the
shift that map the sites onto the phonopy cell, and `phonons.analyse`
rotates the displacements back. `check_uij` in `scripts/plots.py`
recomputes all structure factors (d>0.8 Aa) from the listed sites and uij
with the operations of Ia-3 from spglib: they agree with NCrystal to
1e-13, while with the off-diagonal uij of O negated the largest relative
deviation is 0.097. The uij change Bragg cross sections by only
0.04-0.06% on average (`uij.svg`), as the displacements are small and only
moderately anisotropic. The measured uij of Maslen et al. (Table 2) have
the same signs, 8b more elongated along [111] (U12/U11 0.21, phonondb
0.14), 24d slightly more anisotropic (U23/U11 -0.13, phonondb -0.05). With
them instead, Bragg cross sections change by 0.04% on average.

![uij compared](results/plots/uij.svg)

## Validation

Heat capacity and entropy (`thermo.svg`): Cp and S of Dy2O3 include large
contributions of the crystal-field levels of Dy3+, absent from the VDOS.
At 298.15K the measured S is 149.8 J/(K mol) against 113.0 from the file,
Cp 116.27 against Cv 102.32. Justice et al. 1969 (Table IV) estimate the
lattice part of Cp of Dy2O3, interpolated in Z between the measured Cp of
Gd2O3 and Lu2O3 (no crystal-field levels). Cv of the file against it:
-6.0% at 25K, +0.9% at 50K, -0.4% at 100K, -2.1% at 300K (Cp-Cv is about
1% there). phonondb: -13.6%, -2.1%, -1.5%, -2.3%. Lu2O3, measured, agrees
within 2.1% from 25 to 350K and 0.3% in S(298.15K).

![Heat capacity and entropy](results/plots/thermo.svg)

EXFOR (EXFOR of 2026-09-08, `ncdataprep exfor`) has no total cross
sections of the oxide: searches for the compound in target and sample
fields (`'<formula>|<formula with dash>|<name>.?OX'` with `--process ''
--emax 0`) find only element data measured on oxide powders, and the
compound targets `8-O-CMP` and `<Z>-<El>-CMP` give no hits. Such element
data have the contribution of O subtracted, so no validation plot for
ncrystal-datalib is proposed. The element data show how far the 1/v
absorption of NCrystal (994 barn at 2200 m/s) goes (`absorption.svg`): the
measured total cross section of Dy (Brunner and Widder) is 6% below the
1/v absorption plus free scattering of Dy at 25 meV (1018 against 1083
barn), 14% at 0.14 eV and 45% near 1 eV, and far above it in the resonance
peaking at 1.7 eV (2600 barn). The header says so. Magnetic scattering of
Dy3+ is not modelled either. It is not separable from these data.

![Absorption](results/plots/absorption.svg)

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity against the lattice part
estimated by Justice et al. 1969 (5 to 300K, where Cp exceeds the Cv of
both candidates by more than they differ), of the msd (Ueq) of Dy and O
and of the uij of the three sites against Maslen et al. 1996 (293K,
without uncertainties), and of the phonon spectra, with the phonondb
variant (`output/Dy2O3_sg206_DysprosiumOxide_phonondb.ncmat`) as an extra
data file, and the summary of `results/summary.md`. No entropy plot: the
measured entropy includes the crystal-field part. Below 25K both
candidates fall far below the lattice part (-51% and -63% at 10K), as do
those of Lu2O3 against its measured Cp.

## Open issues

- uij shapes from phonondb (used, as for the whole series) or the
  measured ones of Maslen et al. 1996 (Bragg cross sections 0.04% apart).
- Dy msd at 293K is 22% above the X-ray Ueq of Maslen et al., while the
  heat capacity favours the VDOS of the file. Neutron displacements would
  tell.
- COD 1539592 could be reported to COD (UPSTREAM_ERRORS.md).
- The 1/v absorption of Dy overestimates the measured total cross section
  by 6-45% below 1 eV (noted in the header).
