# Ho2O3_sg206_HolmiumOxide

## Summary

- Structure unchanged: Maslen et al. 1996 (COD 2101512, single crystal
  synchrotron X-ray, 293K, a=10.6050 Aa), the best refinement of the C-type
  oxides in COD.
- **uij added** for the three sites: shapes of the displacements at 293K
  from phonondb (PBEsol phonons of mp-812). The measured uij of Maslen et
  al. (not in COD) have the same signs and similar shapes.
- **Upper limit of the phase** 2538K (C to B transition, Konings et al.
  2014) instead of 2688K (about the melting point, 2686K).
- Header: drops COD 1541744 from the compatible entries (its Ho-O
  distances are off by up to 0.05 Aa) and the stray "other" after the
  addresses, replaces the dead phonondb address, adds a note that the
  paramagnetic scattering of Ho3+ is not included.
- VDOS curves unchanged (phonondb agrees within 2% in mean energies).
  Cv agrees within 2.3% from 50 to 350K with the lattice part of Cp of
  Justice et al. 1969 for Dy2O3 and Er2O3, interpolated to Ho2O3 (phonondb
  13% low at 25K). Ho msd at 293K is 13% above the measured Ueq of Maslen
  et al. (O -5%).

## Review of the existing file

The file cites COD 2101512: E. N. Maslen, V. A. Streltsov and N. Ishizawa,
"A synchrotron X-ray study of the electron density in C-type rare earth
oxides", Acta Cryst. B 52 (1996) 414. The entry has a=10.6050(10) Aa at
293K (the abstract gives 10.606(2)), Ho1 at (1/4,1/4,1/4), Ho2 at
(-0.03199,0,1/4) and O at (0.3908,0.1516,0.3798). The file has the same
structure in another setting. The positions are those of the
synchrotron data (Table 2 of the paper), the cell that of the Mo Ka data
(text, from 40 reflections), the abstract has the synchrotron cell. It
agrees with the series of C-type oxides (below), so it is kept.

The "also compatible" list had COD 1541744 and 2106880, each followed by a
stray "other", and mp-812:

| Entry | a [Aa] | Ho(8b)-O | Ho(24d)-O | Bragg, mean abs. difference |
| --- | --- | --- | --- | --- |
| COD 2101512 (Maslen et al. 1996), new file | 10.6050 | 2.2833 | 2.2439, 2.2694, 2.3374 | |
| COD 2106880 (Bartos et al. 1993) | 10.58 | 2.2848 | 2.2230, 2.2824, 2.3241 | 0.99% |
| COD 1541744 (Fert 1962) | 10.606 | 2.2765 | 2.2037, 2.3177, 2.3380 | 1.33% |
| mp-812 (DFT) | 10.524 | 2.2675 | 2.2290, 2.2461, 2.3238 | 2.59% |

COD 2106880 (positions from perturbed angular correlation, a=10.58) and
mp-812 are kept. COD 1541744 has Ho(24d)-O distances 0.04-0.05 Aa off and
is dropped. The Bragg differences come mostly from the cells.

Phase range: Konings et al. (2014, Table 88) give the C to B transition
of Ho2O3 at 2538(30)K and melting at 2686K. The file had 2688K.

The phonondb address (phonondb.mtl.kyoto-u.ac.jp) no longer resolves: it
is replaced by the later version of the entry in the NIMS Materials Data
Repository.

## Sources

- E. N. Maslen, V. A. Streltsov and N. Ishizawa, Acta Cryst. B 52 (1996)
  414, doi:10.1107/S0108768195013371: positions and uij at 293K (Table 2,
  uij typed into `scripts/plots.py`), distances (Table 3).
- COD 2101512, 2106880, 1541744 (CC0), mp-812 (CC BY 4.0).
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- phonondb (A. Togo, PBEsol, CC BY 4.0), mp-812:
  https://mdr.nims.go.jp/datasets/df12e7a7-fa60-4966-bf06-1ea723de215f
- Materials Project phonon DOS of mp-812 (total only, own cell a=10.483
  Aa), with `mp-api`.
- R. J. M. Konings et al., "The thermodynamic properties of the f-elements
  and their compounds. Part 2. The lanthanide and actinide oxides", J.
  Phys. Chem. Ref. Data 43 (2014) 013101, doi:10.1063/1.4825256: Table 88
  (Cp fit above 298.15K, S(298.15K)=156.38 J/(K mol), transition and
  melting temperatures), typed into `scripts/plots.py`.
- B. H. Justice, E. F. Westrum Jr., E. Chang and R. Radebaugh, J. Phys.
  Chem. 73 (1969) 333, doi:10.1021/j100722a010: lattice part of Cp of
  Dy2O3 and Er2O3 from 5 to 350K (Table IV, interpolated linearly in Z
  between the measured Gd2O3 and Lu2O3), typed into `scripts/plots.py`.
  Their mean is used for Ho2O3, as in that interpolation.
- EXFOR 30224006 (R. L. Zimmerman, L. Q. Amaral and R. Fulfaro, Nucl.
  Phys. A 95 (1967) 683, doi:10.1016/0375-9474(67)90861-5) and 12123002
  (R. Schermer, private communication, 1964): total cross sections of Ho
  from Ho2O3 powders, with O subtracted.
- R. L. Zimmerman, L. Q. Amaral, R. Fulfaro, M. C. Mattos, M. Abreu and R.
  Stasiulevicius, Nucl. Phys. A 95 (1967) 683,
  https://doi.org/10.1016/0375-9474(67)90861-5: Table 1 (p. 692), thermal
  (0.025 eV) total cross section and the absorption and nuclear scattering
  derived from its energy dependence from 0.001 to 1 eV, per Ho (O
  subtracted), transcribed into `input/` (`scripts/fetch.py`). Ho: total
  98(2), absorption 60(2), scattering 10(2) barn. The text (pp. 687-688)
  takes the paramagnetic scattering as 68 barn towards low energies and
  splits the thermal absorption into 23(2) barn from positive resonances and
  37(2) barn from bound states. The scattering includes interference with
  resonance scattering, so it is not necessarily the potential scattering
  (p. 691).
- NIST-JANAF has no table of Ho2O3.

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
  al.: 8b 2.2392, 24d 2.1954, 2.2277, 2.2945) within 0.006 Aa, and those of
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

## Dynamics

The VDOS curves (Ramic, phonondb of 2018 with OCLIMAX) are kept. They
agree with the phonondb calculation on NIMS MDR (`vdos.svg`, mean energies Ho
17.87/18.13 meV, O 50.63/50.88 meV) and with the total DOS of the
Materials Project. msd at 293.15K: Ho 0.00363, O 0.00517 Aa^2 (phonondb
in NCrystal: 0.00347, 0.00511). Maslen et al. measured Ueq of 0.00322 (Ho,
8b and 24d weighted 1:3) and 0.00543 Aa^2 (O) at 293K (`msd.svg`): the
file is 13% above and 5% below, phonondb 8% above and 6% below. The heat
capacity favours the file (below), so the curves are kept.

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
deviation is 0.23. The uij change Bragg cross sections by only
0.04-0.06% on average (`uij.svg`), as the displacements are small and only
moderately anisotropic. The measured uij of Maslen et al. (Table 2) have
the same signs, 8b more elongated along [111] (U12/U11 0.17, phonondb
0.14), 24d slightly more anisotropic (U23/U11 -0.12, phonondb -0.05). With
them instead, Bragg cross sections change by 0.04% on average.

![uij compared](results/plots/uij.svg)

## Validation

Heat capacity and entropy (`thermo.svg`): Cp and S of Ho2O3 include large
contributions of the crystal-field levels of Ho3+, absent from the VDOS.
At 298.15K the measured S is 156.38 J/(K mol) against 112.1 from the file
(the difference, 44 J/(K mol), is below 2R ln 17 = 47 J/(K mol) for the
17 levels of Ho3+), Cp 114.98 against Cv 101.95. Justice et al. 1969
(Table IV) estimate the lattice part of Cp of Dy2O3 and Er2O3,
interpolated in Z between the measured Cp of Gd2O3 and Lu2O3 (no
crystal-field levels). Against their mean, for Ho2O3, Cv of the file is
-7.5% at 25K, +0.6% at 50K, -0.4% at 100K, -1.9% at 300K (Cp-Cv is about
1% there). phonondb: -13.0%, -2.0%, -1.4%, -2.1%. Lu2O3, measured, agrees
within 2.1% from 25 to 350K and 0.3% in S(298.15K).

![Heat capacity and entropy](results/plots/thermo.svg)

EXFOR (EXFOR of 2026-09-08, `ncdataprep exfor`) has no total cross
sections of the oxide: searches for the compound in target and sample
fields (`'<formula>|<formula with dash>|<name>.?OX'` with `--process ''
--emax 0`) find only element data measured on oxide powders, and the
compound targets `8-O-CMP` and `<Z>-<El>-CMP` give no hits. Such element
data have the contribution of O subtracted, so no validation plot for
ncrystal-datalib is proposed. The element data do show what the file lacks
(`absorption.svg`): measured cross sections of Ho exceed the 1/v
absorption plus the free scattering cross section of Ho by 25-29 barn at
25 meV (98 and 102 barn against 73), decreasing to 1-6 barn at 0.3-1 eV.
This is the paramagnetic scattering of Ho3+, which Zimmerman et al.
include in their analysis and NCrystal does not model. Absorption of Ho
(64.7 barn at 2200 m/s) is close to 1/v up to 1 eV.

Zimmerman et al. (Table 1) split their thermal total cross section of Ho
into its parts. At 0.025 eV, per Ho:

| | Zimmerman et al. 1967 | NCrystal (element data) |
| --- | --- | --- |
| total | 98(2) | 73.4 (1/v absorption + free scattering) |
| absorption | 60(2) | 65.1 (64.7 at 2200 m/s, 1/v) |
| nuclear scattering | 10(2) | 8.32 free, 8.42 bound |
| paramagnetic (total less the two) | 28(3) | not modelled |

So the excess over NCrystal, 25 barn, is paramagnetic scattering of 28(3)
barn (68 barn towards long wavelengths, falling at shorter wavelengths
with the magnetic form factor, pp. 684-686), partly offset by an
absorption of NCrystal 8.5% (5 barn) above that of Zimmerman et al. They
note that the 64 barn of absorption and 13 barn of scattering used by
Bernstein et al. contributed to the lower paramagnetic cross section of
that study (p. 692). The scattering differs by 1.7 barn, within 1 error.

![Absorption](results/plots/absorption.svg)

Total cross sections of the old and new file (`xs.svg`) differ only by
the uij.

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity against the lattice parts
of Dy2O3 and Er2O3 estimated by Justice et al. 1969 (5 to 300K, where Cp
exceeds the Cv of both candidates by more than they differ, compared with
their mean), of the msd (Ueq) of Ho and O and of the uij of the three sites
against Maslen et al. 1996 (293K, without uncertainties), and of the phonon
spectra, with the phonondb variant
(`output/Ho2O3_sg206_HolmiumOxide_phonondb.ncmat`) as an extra data file,
and the summary of `results/summary.md`. No entropy plot: the measured
entropy includes the crystal-field part. Below 25K both candidates fall far
below the lattice part (-59% and -63% at 10K), as do those of Lu2O3
against its measured Cp.

## Open issues

- Paramagnetic scattering of Ho3+ (28(3) barn per Ho at 0.025 eV according
  to Zimmerman et al. 1967) is not in NCrystal: only noted in the header.
  How to word the note, and whether to quote the absorption of Zimmerman et
  al. (60(2) barn against 64.7 of NCrystal), is a question for the
  maintainer (`open.json`).
- uij shapes from phonondb (used, as for the whole series) or the
  measured ones of Maslen et al. 1996 (Bragg cross sections 0.04% apart).
- Ho msd at 293K is 13% above the X-ray Ueq of Maslen et al., while the
  heat capacity favours the VDOS of the file.

## References

- E. N. Maslen, V. A. Streltsov and N. Ishizawa, Acta Cryst. B 52 (1996)
  414, https://doi.org/10.1107/S0108768195013371
- R. J. M. Konings et al., J. Phys. Chem. Ref. Data 43 (2014) 013101,
  https://doi.org/10.1063/1.4825256
- B. H. Justice, E. F. Westrum Jr., E. Chang and R. Radebaugh, J. Phys.
  Chem. 73 (1969) 333, https://doi.org/10.1021/j100722a010
- R. L. Zimmerman, L. Q. Amaral, R. Fulfaro, M. C. Mattos, M. Abreu and R.
  Stasiulevicius, "Neutron cross sections of Pr, Yb, Lu, Er, Ho and Tm",
  Nucl. Phys. A 95 (1967) 683,
  https://doi.org/10.1016/0375-9474(67)90861-5
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
