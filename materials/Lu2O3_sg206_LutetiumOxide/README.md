# Lu2O3_sg206_LutetiumOxide

## Summary

- **Room temperature cell**: a=10.393 Aa (Zeler et al. 2014, single
  crystal X-ray at 298K) instead of 10.4786 Aa, the cell at 1123K of the
  cited COD 1548517. Volume -2.4%, density from 9.189 to 9.418 g/cm3,
  Bragg edges 0.82% shorter in wavelength.
- **Positions** of mp-1427 (Materials Project, DFT) in the standard
  setting: Lu2 (-0.0333,0,1/4), O (0.3916,0.1524,0.3798). They reproduce
  the Lu-O distances of Zeler et al. within 0.006 Aa (the paper gives no
  coordinates).
- **uij added** for the three sites (shapes from phonondb, mp-1427).
- Upper limit of the phase 2762K (melting, Konings et al. 2014) instead
  of 2760K.
- Header rewritten as in docs/ncmat_style.md, with a note that the 1/v
  absorption misses the 0.14 eV resonance of Lu-176.
- VDOS curves unchanged: they give S(298.15K)=109.68 J/(K mol), measured
  109.96, and Cv within 2.1% of the measured Cp of Justice et al. 1969
  from 25 to 350K (phonondb -19% at 20K, -6.5% at 30K).

## Review of the existing file

The file cites COD 1548517: A. Pavlik et al., "Structure and thermal
expansion of Lu2O3 and Yb2O3 up to the melting points", J. Nucl. Mater.
495 (2017) 385, doi:10.1016/j.jnucmat.2017.08.031. That entry is one of
the high temperature blocks of the study: a=10.4786 Aa at 1123K (its Uiso
are negative). It is consistent with thermal expansion (1.0e-5/K from
the room temperature cell), not an error of COD, but it is not the
room temperature structure: the file was 2.4% too light.

Room temperature cells: Zeler et al. 2014 (298K) 10.393(2), COD 1537844
(Bommer 1939, positions not refined) 10.396. Zeler et al. also quote
single crystals of Guzik et al. 2014 (10.364(2) and 10.403(2)) and a
sintered ceramic (10.39120(6)), and give 10.4216(9) for a powder of their
own (0.27% above their crystal, not explained). Zeler, Jerzykiewicz and
Zych, "Flux-Aided Synthesis of Lu2O3 and Lu2O3:Eu - Single Crystal
Structure, Morphology Control and Radioluminescence Efficiency", Materials
7 (2014) 7059 (CC BY), refine a single crystal (R1 0.0287) and give the
distances (Table 2) but not the coordinates, which are deposited at FIZ
Karlsruhe (CSD 428012, not obtained) and not in COD. Guzik et al. 2014
refine two single crystals at 298 K and give the coordinates (Table 2):
crystal 1 (micro-pulling-down, yellow, a=10.364(2), R1 0.042) Lu2 x
0.46682(2), O (0.3917(2), 0.1532(2), 0.3799(2)), crystal 2 (laser heated
pedestal growth, colourless, a=10.403(2), R1 0.035) Lu2 x 0.46683(2), O
(0.39134(18), 0.15256(19), 0.38008(17)). In the setting of the file Lu2
is at x-1/2 (-0.03318 and -0.03317). The O coordinates of the two
crystals differ by up to 2.3 esd (y). Distances of all at a=10.393
against those of Zeler et al.:

| | Lu(8b)-O | Lu(24d)-O | rms deviation |
| --- | --- | --- | --- |
| Zeler et al. 2014 | 2.2392(18) | 2.1954(19), 2.2277(19), 2.2945(19) | |
| new file (mp-1427 positions at a=10.393) | 2.2393 | 2.2007, 2.2221, 2.2931 | 0.0039 |
| Guzik et al. 2014, crystal 1 | 2.2369 | 2.1947, 2.2287, 2.2984 | 0.0023 |
| Guzik et al. 2014, crystal 2 | 2.2385 | 2.1983, 2.2265, 2.2915 | 0.0022 |
| COD 1537844 (Bommer 1939) | 2.2333 | 2.2090, 2.2261, 2.2478 | |

Solving for the four coordinates from the four distances gives
(-0.03316, 0.39159, 0.15282, 0.38011), within 0.0005 of mp-1427 (a
second root has x=-0.0424, far from all other C-type oxides, -0.032 to
-0.034). The DFT positions are
used, as derived positions from rounded distances add nothing over them.
The refined positions of Guzik et al. lie within 0.0004 (crystal 2) and
0.0008 (crystal 1) of the DFT positions and of those derived from the
distances of Zeler et al. With the uij of the file kept, those of crystal
2 change the Bragg cross sections by 0.05% on average (0.14% at most),
those of crystal 1 by 0.65% (3.2%). The file keeps the DFT positions until
the maintainer decides (`open.json`).
COD 1537844 has approximate positions (Bragg cross sections 3.4% off on
average) and is not listed as compatible.

Phase range: C-type Lu2O3 is stable up to melting at 2762(15)K (Konings
et al. 2014, Table 88). The file had 2760K.

Header: "ncrystal_onlinedb2ncmat" and the dead phonondb address are gone.

## Sources

- J. Zeler, L. Jerzykiewicz and E. Zych, Materials 7 (2014) 7059,
  doi:10.3390/ma7107059: a at 298K and Lu-O distances (Table 2).
- M. Guzik et al. 2014 (Cryst. Growth Des. 14, 3327,
  doi:10.1021/cg500225v): single crystal X-ray refinements of two crystals
  at 298 K, positions and Ueq (Table 2), and the cells of the crystals, of
  crystal 1 ground and of a transparent ceramic (Table 3: 10.364(2),
  10.403(2), 10.3636(1) and 10.39120(6) Aa, the ceramic within 0.02% of
  the cell of the file). Transcribed in `input/guzik2014_table2.csv` and
  `input/guzik2014_table3.csv`. The authors ascribe the 0.4% difference
  of the two crystals to oxygen vacancies in crystal 1. Table 3 prints
  the volume in cm3 (for Aa^3).
- COD 1548517, 1537844 (CC0), mp-1427 (CC BY 4.0, positions).
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- phonondb (A. Togo, PBEsol, CC BY 4.0), mp-1427:
  https://mdr.nims.go.jp/datasets/11b3d71d-b553-461d-89de-b3c05486374d
- Materials Project phonon DOS of mp-1427 (total only, own cell a=10.238
  Aa), with `mp-api`.
- R. J. M. Konings et al., J. Phys. Chem. Ref. Data 43 (2014) 013101,
  doi:10.1063/1.4825256: Table 88 (Cp fit above 298.15K, S(298.15K)=109.96
  J/(K mol) from the low-temperature calorimetry of Justice et al. 1969,
  melting point), typed into `scripts/plots.py`.
- B. H. Justice, E. F. Westrum Jr., E. Chang and R. Radebaugh, J. Phys.
  Chem. 73 (1969) 333, doi:10.1021/j100722a010: Cp and S of Lu2O3 from 5
  to 350K (Table II, smoothed from adiabatic calorimetry, purity above
  99.97%, error below 0.1% above 30K), typed into `scripts/plots.py`.
- EXFOR 21025004 (J. Brunner and F. Widder, Helv. Phys. Acta 37 (1964)
  224, report EIR-123, 1967) and 30224021 (R. L. Zimmerman, L. Q. Amaral
  and R. Fulfaro, Nucl. Phys. A 95 (1967) 683,
  doi:10.1016/0375-9474(67)90861-5): total cross sections of Lu from
  Lu2O3 powders, with O subtracted. Likewise EXFOR 14018.002-003 (T. E.
  Young 1968, private communication) and 21322.002 (A. H. Baston, J. C.
  Lisle, G. S. G. Tuckey, J. Nucl. Energy A 13 (1960) 35,
  doi:10.1016/s0368-3265(60)80006-0), not plotted.
- R. L. Zimmerman, L. Q. Amaral, R. Fulfaro, M. C. Mattos, M. Abreu and R.
  Stasiulevicius, Nucl. Phys. A 95 (1967) 683: Table 1 (p. 692), thermal
  (0.025 eV) total cross section of Lu, 82(3) barn, with the absorption
  74(3) and nuclear scattering 8(2) barn derived from its energy
  dependence, and the Breit-Wigner parameters of the resonance of Lu-176
  fitted to it (p. 690): E0 0.145(1) eV, total width 63(2) meV, reduced
  neutron width 0.225(5) meV. About 11 barn of the thermal absorption come
  from bound states (p. 691). Transcribed into `input/`
  (`scripts/fetch.py`).
- NIST-JANAF has no table of Lu2O3.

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
- The phonondb calculations (PBEsol, no Born charges) have cells 1.2-1.6%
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

The Bragg cross sections of old and new file differ by 2.6% on average
(mostly the cell).

## Dynamics

The VDOS curves (Ramic, phonondb of 2018 with OCLIMAX) are kept. They
agree with the phonondb calculation on NIMS MDR (`vdos.svg`, mean energies Lu
17.83/18.16 meV, O 53.07/53.33 meV) and with the total DOS of the
Materials Project. msd at 293.15K: Lu 0.00358, O 0.00487 Aa^2 (phonondb
in NCrystal: 0.00321, 0.00471). The measured heat capacity favours the
file (below).

The only measured displacements are the X-ray Ueq of Guzik et al. 2014
at 298 K (Table 2, Lu weighted 1:3 over 8b and 24d):

| Aa^2 at 298 K | Lu | O |
| --- | --- | --- |
| Guzik et al., crystal 2 (R1 0.035) | 0.00403(2) | 0.0060(2) |
| Guzik et al., crystal 1 (R1 0.042) | 0.00477(3) | 0.0064(3) |
| file (kept) | 0.00364 (-9.6%, -23.8%) | 0.00493 (-17.8%, -23.0%) |
| phonondb | 0.00326 (-19.1%, -31.7%) | 0.00476 (-20.6%, -25.6%) |

Both candidates are below both crystals, the file less so, as with the
heat capacity. The ratio of the Ueq of Lu on 8b and 24d is 1.13 (crystal
1) and 1.09 (crystal 2), that of the uij shapes of the file 1.12. The
crystals differ by 19% (Lu) and 7% (O), so the X-ray Ueq hold static
displacements or absorption errors (absorption coefficient about 70/mm)
of that order. A harmonic msd of Lu 10% higher would need phonon energies
about 10% lower, which the heat capacity (within 2.1% from 25 to 350K)
excludes. As for the Ueq of Maslen et al. for the other C-type oxides,
these X-ray values do not argue for other curves.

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
deviation is 0.31. The uij change Bragg cross sections by only
0.04-0.06% on average (`uij.svg`), as the displacements are small and only
moderately anisotropic.

![uij compared](results/plots/uij.svg)

## Validation

Heat capacity and entropy (`thermo.svg`): Lu3+ (4f14) has no
crystal-field levels, so Cp and S are of the lattice. Justice et al. 1969
measured them from 5 to 350K (Table II). Cv of the file against their Cp:
-4.7% at 20K, -0.2% at 25K, +1.4% at 30K, +2.1% at 40-45K, +0.6% at 100K,
-0.5% at 200K, -1.3% at 298.15K, -1.7% at 350K (Cp-Cv of about 1% is
expected near 300K). phonondb: -18.8% at 20K, -6.5% at 30K, -1.5% at 50K,
-0.7% at 100K, -1.6% at 298.15K, so it has too few low-energy modes. At
298.15K the file gives S=109.68 J/(K mol) against 109.96 measured (-0.3%),
phonondb 108.23 (-1.6%). At 1000K, Cv=122.05 against Cp=127.72 of Konings
et al. (dilation and anharmonicity). This is the best check of the VDOS
curves of the whole series.

![Heat capacity and entropy](results/plots/thermo.svg)

EXFOR (EXFOR of 2026-09-08, `ncdataprep exfor`) has no total cross
sections of the oxide: searches for the compound in target and sample
fields (`'<formula>|<formula with dash>|<name>.?OX'` with `--process ''
--emax 0`) find only element data measured on oxide powders, and the
compound targets `8-O-CMP` and `<Z>-<El>-CMP` give no hits. Such element
data have the contribution of O subtracted, so no validation plot for
ncrystal-datalib is proposed. The element data show where the 1/v
absorption of NCrystal (74 barn at 2200 m/s) fails (`absorption.svg`):
measured total cross sections of Lu agree with the 1/v absorption plus
free scattering of Lu at 25 meV (84.6 and 81.7 against 81.1 barn), but the
resonance of Lu-176 at 0.14 eV raises them to 355 barn at 0.144 eV (1/v
absorption: 31 barn), and they fall below the model from 0.3 to 1.3 eV.
The header says so.

Zimmerman et al. (Table 1) agree with the element data of NCrystal at
0.025 eV: absorption 74(3) against 74.4 barn (74 at 2200 m/s), nuclear
scattering 8(2) against 7.15 barn free (7.23 bound), total 82(3) against
81.6. The Lu ion has no magnetic moment, so there is no paramagnetic part
(p. 690).

The resonance is quantified with their parameters (`scripts/plots.py`):
as the neutron width is small against the total width, the absorption
times the neutron velocity follows a Lorentzian of width 63 meV at 0.145
eV, so the absorption is that of 1/v times (1-s) + s L(E)/L(0.0253 eV),
with s the share of the thermal absorption due to the resonance. Fitted to
the two EXFOR sets up to 0.6 eV (with 8 barn of scattering), s is 0.690 and
0.682. The isotope data of NCrystal bound it: Lu-176 gives 0.724 of the
thermal absorption of Lu (abundance 2.59% from the absorption of Lu, Lu-175
and Lu-176), or 0.575 without the 11 barn from bound states. The factor on
the 1/v absorption, with s=0.686:

| E [eV] | 0.001 | 0.005 | 0.01 | 0.0253 | 0.05 | 0.1 | 0.145 | 0.3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| absorption / 1/v | 0.798 | 0.824 | 0.861 | 1 | 1.363 | 3.797 | 10.91 | 0.734 |

Data against this model and against NCrystal (1/v absorption and free
scattering), barn per Lu:

| E [eV] | 21025004 | 30224021 | model | NCrystal |
| --- | --- | --- | --- | --- |
| 0.01 | 113 | 115 | 109 | 125 |
| 0.015 | 96 | 96 | 95 | 103 |
| 0.0253 | 85 | 82 | 82 | 81 |
| 0.06 | 87 | 82 | 85 | 55 |
| 0.1 | 162 | 150 | 149 | 44 |
| 0.144 | 356 | 340 | 346 | 38 |
| 0.2 | 85 | 94 | 85 | 33 |
| 0.3 | 26 | 23 | 24 | 29 |

So even at thermal energies the 1/v law is off: the absorption is 14% below
it at 0.01 eV, 20% below at 1 meV (cold neutrons) and 36% above at 0.05
eV. Averaged over a Maxwellian neutron density at 293.6 K, the absorption
rate is 1.477 times that of 1/v through the 2200 m/s value (Westcott
factor, 1.475 to 1.480 for the two fits). NCrystal absorption of Lu2O3,
with 2 Lu per formula unit, is thus right only near 25 meV.

![Absorption](results/plots/absorption.svg)

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity (10 to 300K, where Cp
exceeds the Cv of both candidates by more than they differ) and entropy (10
to 350K) against Justice et al. 1969 (Table II, without the value at 5K,
below the lowest measurement at 6K), of the displacements of Lu and of O
against the Ueq of Guzik et al. 2014 (crystal 2 shown, crystal 1 on
request), and of the phonon spectra, with the
phonondb variant (`output/Lu2O3_sg206_LutetiumOxide_phonondb.ncmat`) as an
extra data file, and the summary of `results/summary.md`. Below 20K both
candidates fall far below the measured Cp (-44% and -63% at 10K, -25% and
-42% at 15K).

## Open issues

- Positions from DFT: those refined by Guzik et al. 2014 (crystal 2)
  are within 0.0004 of them and change the Bragg cross sections by 0.05%
  on average. Adopt them (`open.json`)?
- The msd of the file are 10 to 24% below the X-ray Ueq of Guzik et al.
  at 298 K, with 19% between the two crystals.
- The 1/v absorption is badly wrong for Lu between 0.05 and 0.3 eV
  (resonance of Lu-176, up to 11 times 1/v at 0.145 eV), and the
  absorption is 14 to 20% below 1/v for cold neutrons (Westcott factor 1.48
  at 293.6 K): only noted in the header. A tabulated absorption would need
  a change in NCrystal. How to word the note is a question in `open.json`.

## References

- R. L. Zimmerman, L. Q. Amaral, R. Fulfaro, M. C. Mattos, M. Abreu and R.
  Stasiulevicius, "Neutron cross sections of Pr, Yb, Lu, Er, Ho and Tm",
  Nucl. Phys. A 95 (1967) 683,
  https://doi.org/10.1016/0375-9474(67)90861-5
- J. Zeler, L. Jerzykiewicz and E. Zych, Materials 7 (2014) 7059,
  https://doi.org/10.3390/ma7107059
- A. Pavlik et al., J. Nucl. Mater. 495 (2017) 385,
  https://doi.org/10.1016/j.jnucmat.2017.08.031, COD 1548517.
- M. Guzik et al., Cryst. Growth Des. 14 (2014) 3327,
  https://doi.org/10.1021/cg500225v
- R. J. M. Konings et al., J. Phys. Chem. Ref. Data 43 (2014) 013101,
  https://doi.org/10.1063/1.4825256
- E. N. Maslen, V. A. Streltsov and N. Ishizawa, Acta Cryst. B 52 (1996)
  414, https://doi.org/10.1107/S0108768195013371
- B. H. Justice, E. F. Westrum Jr., E. Chang and R. Radebaugh, J. Phys.
  Chem. 73 (1969) 333, https://doi.org/10.1021/j100722a010
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-1427,
  https://mdr.nims.go.jp/datasets/11b3d71d-b553-461d-89de-b3c05486374d
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
