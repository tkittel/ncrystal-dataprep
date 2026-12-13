# Dy2O3_sg206_DysprosiumOxide

## Summary

- **Cell corrected**: a=10.6706 Aa (Maslen et al. 1996, single crystal
  synchrotron X-ray, 293K) instead of 10.63 Aa. The cited COD 1539592 has
  the cell of the Y1.26Dy0.74O3 sample of the same study. Volume +1.1%,
  density from 8.2502 to 8.1564 g/cm3, Bragg edges 0.38% longer in
  wavelength.
- **Positions** of mp-2345 (Materials Project, DFT) in the standard
  setting: Dy2 (-0.0323,0,1/4), O (0.3912,0.1515,0.3794). The refined
  positions of Maslen et al. are not in COD; those of COD 1539592 give a
  Dy(8b)-O distance 0.05 Aa too short.
- **uij added** for the three sites (shapes from phonondb, mp-2345).
- **Upper limit of the phase** 2223K (C to B transition, Konings et al.
  2014) instead of 2681K (the melting point, 2680K).
- Header rewritten in the current style, with notes on the absorption of
  Dy (1/v, resonances) and the missing magnetic scattering.
- VDOS curves unchanged (phonondb agrees within 2% in mean energies).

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

The other members are linear in x, which gives 10.666 at x=2 (and 10.606
at x=0, the cell of Y2O3). Maslen et al. (1996, abstract; Acta Cryst. B
52, 414) measured 10.6706(7) Aa at 293K. The x=2 entry has the value of
x=0.74, probably copied (UPSTREAM_ERRORS.md; the paper itself was not
seen, PAPERS_WANTED.md). Its positions also give Dy(8b)-O 2.250 Aa
(2.259 at a=10.6706), where the series predicts about 2.30 (below).

Maslen et al. also refined the positions and displacements of Dy2O3, but
only their Ho2O3 is in COD. The positions here are therefore those of
mp-2345 scaled to the measured cell, which reproduce the refined
structures of Ho2O3, Y2O3 and Lu2O3 within 0.006 Aa (below). No other
Dy2O3 structure was found in COD.

Phase range: Konings et al. (2014, Table 88) give the C to B transition
of Dy2O3 at 2223(30)K and melting at 2680K. The file had 2681K, the
melting point.

Header: "ncrystal_onlinedb2ncmat" (a tool which no longer exists) and the
dead phonondb address are gone; the authors, journal and DOI are given.

## Sources

- E. N. Maslen, V. A. Streltsov and N. Ishizawa, Acta Cryst. B 52 (1996)
  414, doi:10.1107/S0108768195013371: a of Dy2O3 at 293K (abstract).
- COD 1539587-1539592 (CC0), mp-2345 (CC BY 4.0, positions).
- phonondb (A. Togo, PBEsol, CC BY 4.0), mp-2345:
  https://mdr.nims.go.jp/datasets/96fcb480-6949-4c69-bb9f-5f3df69dc851
  The Materials Project has no phonons of mp-2345.
- R. J. M. Konings et al., J. Phys. Chem. Ref. Data 43 (2014) 013101,
  doi:10.1063/1.4825256: Table 88 (Cp fit above 298.15K, S(298.15K)=149.8
  J/(K mol), transition and melting temperatures), typed into
  `scripts/plots.py`.
- EXFOR 21025002 (J. Brunner and F. Widder, Helv. Phys. Acta 37 (1964)
  224, report EIR-123, 1967): total cross section of Dy from 0.01 to 10
  eV, from Dy2O3 powder, corrected for O.
- NIST-JANAF has no table of Dy2O3.

## Structure

### The C-type sesquioxides as a series

Dy2O3, Ho2O3, Tm2O3, Lu2O3 and Y2O3 (bixbyite structure, Ia-3: Ln on 8b
at (1/4,1/4,1/4) and on 24d at (x,0,1/4), O on 48e) were reviewed
together, with one method: measured room temperature cell; positions of a
good refinement, or else those of the Materials Project (DFT) scaled to
that cell; uij shapes from phonondb; VDOS kept where phonondb agrees.
Distances from `scripts/plots.py` (Aa):

| Oxide (new files) | a | source of a / positions | Ln(8b)-O | Ln(24d)-O | mean Ln(24d)-O |
| --- | --- | --- | --- | --- | --- |
| Dy2O3 | 10.6706 | Maslen et al. 1996, 293K / mp-2345 | 2.2981 | 2.2615, 2.2773, 2.3546 | 2.2978 |
| Ho2O3 | 10.6050 | Maslen et al. 1996, 293K (COD 2101512) | 2.2833 | 2.2439, 2.2694, 2.3374 | 2.2836 |
| Y2O3 | 10.604 | Ferreira et al. 2006, 295K (COD 1513300) | 2.2866 | 2.2425, 2.2733, 2.3279 | 2.2812 |
| Tm2O3 | 10.4908 | Blanusa et al. 2000 (COD 1520870) / mp-1767 | 2.2603 | 2.2229, 2.2412, 2.3134 | 2.2592 |
| Lu2O3 | 10.393 | Zeler et al. 2014, 298K / mp-1427 | 2.2393 | 2.2007, 2.2221, 2.2931 | 2.2387 |

Checks of the method and the series:

- a and the mean Ln-O distance fall smoothly from Dy to Lu (lanthanide
  contraction: 0.066, 0.057 and 0.049 Aa in a per step in atomic number),
  and Y2O3 sits on Ho2O3, as Y3+ and Ho3+ have nearly the same size.
- In the precise refinements, Ln(8b)-O equals the mean Ln(24d)-O within
  0.005 Aa (Ho 2.2833/2.2836, Y 2.2866/2.2812, Lu from Zeler et al.
  2.2392/2.2392). Rejected structures break this: COD 1539592 (Dy, the old
  file) 2.2504/2.2985, COD 1520870 (Tm, the old file) 2.2298/2.2679, COD
  7205917 (Y, the old file) 2.3701/2.2755.
- Positions of the Materials Project scaled to the measured cell
  reproduce the refined distances of Ho2O3, Y2O3 and of Lu2O3 (Zeler et
  al.: 2.2392; 2.1954, 2.2277, 2.2945) within 0.006 Aa.
- uij from phonondb have the same shapes for all five (anisotropy, as in
  `matutils.anisotropy`: 8b 0.39-0.42, 24d 0.096-0.108, O 0.31-0.32, all
  above the threshold of 0.05), and their orientation is checked with
  independent structure factors (below).
- The phonondb calculations (PBEsol, no Born charges) have cells 1.2-1.5%
  below the measured ones (Y2O3 0.6%). Their mean phonon energies of Ln
  (18.1-18.3 meV) and O (50-53 meV) are within 2% of the VDOS curves of
  the Dy, Ho, Lu and Tm files (from the 2018 version of phonondb). Their
  msd at 293K are lower: 7-13% (Ln) and 3-5% (O) as given by phonopy,
  4-10% (Ln) with the phonondb curves in NCrystal (`output/`), mostly from
  the low-energy part. The entropy of Lu2O3 (no crystal-field levels)
  favours the curves of the files: S(298.15K) 109.68 J/(K mol) from the
  file, 108.23 from phonondb, 109.96 measured (Konings et al. 2014).

![Structures compared](results/plots/structures.svg)

The Bragg cross sections of old and new file differ by 1.6% on average
(cell and positions), those of mp-2345 by 2.5% (mostly its cell, 10.594
Aa).

## Dynamics

The VDOS curves (Ramic, phonondb of 2018 with OCLIMAX) are kept. They
agree with the current phonondb calculation (`vdos.svg`; mean energies Dy
17.83/18.12 meV, O 50.05/50.30 meV). msd at 293.15K: Dy 0.00384, O
0.00530 Aa^2 (phonondb in NCrystal: 0.00354, 0.00521). No measured
displacements of Dy2O3 were found.

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

The uij of the three sites are the shapes of the displacements at 293K
from phonondb (phonopy, `scripts/phonons.py`, 4 significant digits), as
for MgF2: only their shapes are used, the magnitudes follow from the VDOS
curves. phonondb has another origin and hand than the setting of the file;
`phonons.match_setting` finds the axis permutation with signs and the
shift that map the sites onto the phonopy cell, and `phonons.analyse`
rotates the displacements back. `check_uij` in `scripts/plots.py`
recomputes all structure factors (d>0.8 Aa) from the listed sites and uij
with the operations of Ia-3 from spglib: they agree with NCrystal to
1e-11, while with the off-diagonal uij of O negated the largest relative
deviation is 0.8 or more. The uij change Bragg cross sections by only
0.04-0.06% on average (`uij.svg`), as the displacements are small and only
moderately anisotropic.

![uij compared](results/plots/uij.svg)

## Validation

Heat capacity and entropy (`thermo.svg`): Cp and S of Dy2O3 include large
contributions of the crystal-field levels of Dy3+, absent from the VDOS.
At 298.15K the measured S is 149.8 J/(K mol) against 113.0 from the file,
Cp 116.27 against Cv 102.32. These data cannot check the VDOS; Lu2O3 (no
crystal-field levels) is the lattice reference of the series and agrees
within 0.3% in S.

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
Dy3+ is not modelled either; it is not separable from these data.

![Absorption](results/plots/absorption.svg)

![Cross sections](results/plots/xs.svg)

Validation data for ncrystal-datalib: the phonondb VDOS curves
(`results/datalib/`).

## Open issues

- Positions from DFT, as the refined ones are not available: Maslen et
  al. 1996 has them (and the displacements), see PAPERS_WANTED.md.
- COD 1539592 could be reported to COD (UPSTREAM_ERRORS.md).
- The 1/v absorption of Dy overestimates the measured total cross section
  by 6-45% below 1 eV (noted in the header).
