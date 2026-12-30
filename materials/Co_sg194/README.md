# Co_sg194

## Summary

- **New material**: hcp cobalt (alpha-Co, P6_3/mmc), the phase stable
  from 0 to about 700K (NIST-JANAF Co-002), used in steels and alloys and
  as activation foils. There is no file of cobalt in NCrystal 4.4.6. The
  proposed file is `results/Co_sg194.ncmat`.
- **Structure**: cell of Taylor and Floyd 1950 (COD 9010967, a=2.5074,
  c=4.0699 Aa), Co on 2c. COD 9008492 (Wyckoff 1963) agrees within 0.06%
  in volume, mp-54 is the same structure (DFT cell 4% smaller).
- **VDOS**: the Born-von Karman model of Svensson et al. 1979, fitted to
  the phonon dispersion of fcc Co0.92Fe0.08 measured at 297K (force
  constants as tabulated in Landolt-Boernstein III/13a), with the mass of
  Co. The measured dispersion of hcp Co (Wakabayashi et al. 1982) is not
  openly available. No phonons of Co are in phonondb or the Materials
  Project.
- **Own calculation**: harmonic phonons of eight universal machine-learned
  potentials, for hcp and fcc, in the measured cell and in the cell each
  relaxes to. None fits the measurements better than the proposed curve.
  MACE-OMAT-0 in its own cell reproduces the fcc dispersion best (0.9%
  low on average), but is too stiff for hcp at low energies (elastic
  Debye temperature 9% high, entropy at 298K 0.87 J/(K mol) low).
- **Checks of the proposed curve**: Cv against NIST-JANAF Cp less the
  electronic part (gamma = 4.73 mJ/(K^2 mol)): +1.7% at 100K, -0.9%,
  -1.9% and -1.3% at 200, 250 and 298K, entropy at 298K 28.68 against
  28.66 J/(K mol). Elastic Debye temperature 434K against 453K from the
  elastic constants of McSkimin 1955 (-4.1%). Low-temperature Debye
  temperature of Cv 433K against 445K from calorimetry. No candidate
  agrees with all measurements within their uncertainties (see
  Candidates): the proposed one is the best overall, and the choice is in
  `open.json`.
- **msd** at 293.15K 0.00507 Aa^2. No measured value of Co was found.
- **uij**: none (isotropic). Calculated anisotropy only, effect on Bragg
  cross sections 0.02%.
- **Missing**: magnetic scattering (ferromagnet, moment along c): the
  magnetic Bragg intensity exceeds the nuclear one at (100) and is 81% of
  it at (101), but it is under 1% of the total cross section.

## Review of the existing file

None: cobalt is not in the standard library of NCrystal 4.4.6.

## Sources

- COD 9010967: A. Taylor and R. W. Floyd, Acta Cryst. 3 (1950) 285,
  https://doi.org/10.1107/S0365110X50000732, precision lattice parameters
  of hcp Co (AMCSD 0009140), "sample at T < 450 C" in the CIF (the
  measuring temperature is not stated there, the paper is not open).
  **Used** (cell). Its fcc entry, COD 9010968 (a=3.5442 Aa), is the cell
  of the fcc phonon calculations.
- COD 9008492 (Wyckoff 1963), 9012950 (Owen and Madoc Jones 1954, 291K,
  fine-grained sample), 9011615 (Marick 1936): compared.
- mp-54 (CC BY 4.0, ferromagnetic PBE, 1.78 muB per atom): compared,
  compatible. No phonons (neither pheasy nor DFPT), and none for fcc
  mp-102. No phonondb entry.
- NIST-JANAF table Co-002 (crystal): Cp and S from 100K, hcp-fcc
  transition at 700K (0.452 kJ/mol), Curie point 1394K, melting 1768K.
  The table gives no uncertainties ("September 1967").
- Electronic heat capacity coefficient gamma = 4.73 mJ/(K^2 mol) and
  low-temperature Debye temperature 445K, as compiled by C. Kittel,
  Introduction to Solid State Physics (as for Fe and Ni).
- H. J. McSkimin, J. Appl. Phys. 26 (1955) 406,
  https://doi.org/10.1063/1.1722007: elastic constants of a single
  crystal at 25 C and the density 8.836 g/cm3, from the abstract
  (`input/mcskimin1955_elastic.csv`).
- Landolt-Boernstein III/13a (1981), Co, pp. 37-39 (H. R. Schober and P.
  H. Dederichs, https://doi.org/10.1007/10201666_12), held by the
  maintainer: Table 3, the force constants of Svensson et al. 1979 (Can.
  J. Phys. 57, 253, https://doi.org/10.1139/p79-032) for fcc Co0.92Fe0.08
  at 297K (`input/svensson1979_table3.csv`, 12 constants with their
  uncertainties). The 220 component printed "yz" must vanish by symmetry
  and is read as zz. Checked against the frequencies of Table 2: the
  model gives 5.82 and 7.98 THz at X (measured 5.80, 8.1(4)), 3.88 and
  8.44 THz at L (3.87, 8.10(25)). Its hcp section only has the Gamma-A
  modes of Frey et al. 1979 in a figure. No Debye-Waller factor of Co in
  Gopi Krishna and Sirdeshmukh 1998, Butt et al. 1988 or Sears and Shelley
  1991.
- Not open: N. Wakabayashi et al., Phys. Rev. B 25 (1982) 5122 (measured
  dispersion of hcp Co, `open.json`). D. Antonangeli et al., Phys. Rev.
  Lett. 93 (2004) 215505 (inelastic X-ray scattering on hcp Co): the
  repository copy could not be fetched. Lizarraga et al., Sci. Rep. 7
  (2017) 3778 (open): DFT phonons of ferromagnetic hcp Co, in agreement
  with Wakabayashi et al., in figures only.
- EXFOR: searched `27-CO-59` and `27-CO-0`, reaction N,TOT. Used: Salama
  et al. 1973 (30468005, powder, 0.003 to 1.1 eV), Bernstein et al. 1952
  (11745003), Wu et al. 1947 (11751031), Dilg et al. 1973 (20823004 below
  the Bragg cut-off, 20823006 at 1.25 eV), Koester et al. 1973
  (20607004), Knopf and Waschkowski 1997 (22451022).

## Structure

| Source | a, c [Aa] | V [Aa^3/atom] | Density | Bragg, mean diff. to COD 9010967 |
| --- | --- | --- | --- | --- |
| COD 9010967 (Taylor and Floyd 1950), file | 2.5074 4.0699 | 11.080 | 8.832 | |
| COD 9008492 (Wyckoff 1963) | 2.5071 4.0686 | 11.073 | 8.837 | 0.07% |
| COD 9012950 (Owen and Madoc Jones 1954, 291K) | 2.5054 4.0893 | 11.115 | 8.805 | 0.64% |
| COD 9011615 (Marick 1936) | 2.519 4.091 | 11.241 | 8.706 | 2.11% |
| mp-54 (PBE, relaxed) | 2.472 4.021 | 10.640 | 9.197 | 5.28% |

The cell of Taylor and Floyd, a precision measurement, is that of
Wyckoff's compilation within 0.03%, and its density matches the measured
8.836 g/cm3 of McSkimin 1955 within 0.05%. Owen and Madoc Jones measured
a fine-grained sample with a c/a of 1.632, unlike the 1.623 of the
others. The c/a of hcp Co, below the ideal 1.633, and stacking faults
depend on the sample history, and real samples often hold some fcc
cobalt, which no single-phase file describes.

The site 2c (-6m2) allows U11 = U22 = 2 U12 and U33, with U13 = U23 = 0.
No measured values were found. The MACE and SevenNet-MF-ompa potentials
give U_c/U_plane of 1.04 to 1.08 in their own cells (1.07 to 1.12 in the
measured cell, anisotropy 0.036 to 0.117, threshold 0.05). With the shape
of MACE-OMAT-0 (relaxed cell) the Bragg cross section changes by 0.02% on
average (`output/Co_sg194_uij.ncmat`), so the file has none. As the VDOS
comes from fcc phonons, uij from one potential would also mix two
sources.

![Structures compared](results/plots/structures.svg)

### Magnetic scattering

Cobalt is ferromagnetic, with about 1.7 muB per atom along c at room
temperature. NCrystal does not model magnetic scattering. Estimate for
unpolarised neutrons (`scripts/plots.py`): magnetic amplitude p = 2.695
fm/muB x 1.7 muB x f(Q), with the form factor <j0> of Co (Brown,
International Tables C), against b = 2.49 fm, times the orientation
factor 1 - (c.Q)^2 for moments along c. Magnetic over nuclear Bragg
intensity: (100) 1.32, (002) 0, (101) 0.81, (102) 0.25, (110) 0.30, (103)
0.06, (200) 0.16, (112) 0.10, (201) 0.12. In the powder cross section the
magnetic Bragg part is 0.067, 0.150, 0.259, 0.438 and 0.185 barn at 1,
1.5, 2, 3 and 4 Aa (nuclear 0.51, 0.64, 0.72, 0.59, 0.31 barn), 0.2 to
0.6% of the total. The Fe file gives a 2/3 powder average for a cubic
crystal: for hcp Co the factor depends on the reflection, which
diffraction users should note. Spin wave scattering is missing too.

## Dynamics

### Own calculation

`scripts/mlip.py` runs outside the repository environment, in the Python
environments of the LiFePO4 work: torch 2.7.1 (CPU), mace-torch 0.3.17
with chgnet 0.4.2, sevenn 0.13.0, mattersim 1.2.5, all with phonopy
4.16.0 and ase 3.30.0, on one core (17 to 199 CPU seconds per
potential). Potentials: MACE-MP-0 (medium), MACE-MPA-0, MACE-OMAT-0,
CHGNet 0.3.0, SevenNet-0, SevenNet-MF-ompa with its MPA and OMat24 heads,
MatterSim v1 5M. For hcp (cell of COD 9010967) and fcc (a=3.5442 Aa, COD
9010968), in the measured cell and in the cell the potential relaxes to
(symmetry kept, a and c free, BFGS on a Frechet cell filter to forces
below 1e-5 eV/Aa), finite displacements of 0.01 Aa (plus and minus) in
supercells of 4x4x3 (hcp, 96 atoms) and 3x3x3 conventional cells (fcc,
108 atoms), force constants symmetrised. The parameters are saved in
`output/mlip_<model>/`, with the energies at volume scales 0.96 to 1.02
and the versions in `result.json`.

`scripts/phonons.py` (repository environment): for hcp the VDOS (also
per principal axis), msd and uij at 293.15K (`ncdataprep.phonons.analyse`,
mesh 37x37x21, 139x139x75 for the DOS), zone-centre modes, sound
velocities from the branches at 1% of Gamma-M and Gamma-A, the elastic
Debye temperature from the acoustic branches at 0.01 1/Aa in 1000
directions, and branches along Gamma-M, Gamma-K and Gamma-A. For fcc,
the frequencies at 41 points along [00z], [zzz] and [zz0] against those
of the Born-von Karman model of Svensson et al. (with the mass of the
alloy for both), and the msd. Also the VDOS of that model with the mass
of Co (`ncdataprep.bvk`, mesh 64, the curve of the file).

The universal potentials learnt the energies of spin-polarised DFT, so
they describe ferromagnetic Co without a moment of their own. A lost
moment would show as a collapsed volume (as for cementite): the relaxed
volumes are 10.77 to 10.90 Aa^3 per atom, between the 10.64 of
ferromagnetic PBE (mp-54) and the measured 11.08, so all potentials
behave as magnetic. In the measured cell they are under 2.0 to 6.5 GPa
of tension. All but SevenNet-0 find hcp below fcc (MACE-OMAT-0 by 18.7
meV/atom, SevenNet-0 0.7 meV/atom above).

### Candidates

fcc phonons against the Born-von Karman model of the measured fcc
dispersion (mean over 41 points and all branches), and hcp properties.
Measured: elastic Debye temperature 453K (McSkimin 1955), Gamma-A TA 2923
and LA 6366 m/s, Gamma-M TA 2836 and 2923, LA 5895 m/s.

| Potential, cell | fcc vs model | theta_el [K] | msd 293K [Aa^2] | anisotropy | Gamma modes [THz] |
| --- | --- | --- | --- | --- | --- |
| MACE-OMAT-0, relaxed | -0.9% | 494 | 0.00435 | 0.079 | 4.90, 8.40 |
| MACE-OMAT-0, measured | -6.1% | 466 | 0.00492 | 0.117 | 4.57, 7.61 |
| MACE-MPA-0, relaxed | -1.4% | 492 | 0.00482 | 0.036 | 4.53, 7.35 |
| MACE-MPA-0, measured | -6.9% | 468 | 0.00536 | 0.076 | 4.27, 6.74 |
| SevenNet-MF-ompa (OMat24), relaxed | -3.9% | 455 | 0.00480 | 0.064 | 4.46, 8.15 |
| SevenNet-MF-ompa (OMat24), measured | -7.7% | 440 | 0.00518 | 0.099 | 4.28, 7.59 |
| SevenNet-MF-ompa (MPA), relaxed | -4.5% | 465 | 0.00475 | 0.053 | 4.52, 7.88 |
| SevenNet-MF-ompa (MPA), measured | -7.4% | 453 | 0.00504 | 0.092 | 4.37, 7.38 |
| MACE-MP-0, relaxed | -8.4% | 422 | 0.00551 | 0.050 | 4.24, 7.86 |
| MACE-MP-0, measured | -14.9% | 401 | 0.00613 | 0.064 | 4.03, 7.35 |
| MatterSim v1 5M, relaxed | -20.5% | 372 | 0.00719 | 0.116 | 4.14, 5.86 |
| SevenNet-0, relaxed | -23.6% | 366 | 0.00661 | 0.057 | 4.03, 7.95 |
| CHGNet 0.3.0, relaxed | -24.3% | 302 | 0.01293 | 0.331 | 3.27, 6.58 |
| CHGNet 0.3.0, measured | -58.3% | 334 | 0.02888 | 1.203 | 14472 imaginary |
| Born-von Karman model (fcc) | | 434.5 | 0.00506 | | |

Sound velocities of the closest potentials (m/s, difference to McSkimin):
MACE-OMAT-0 relaxed, Gamma-M 2837 (0.0%), 3490 (+19.4%), 6506 (+10.4%),
Gamma-A 2904 (-0.6%), 6467 (+1.6%). SevenNet-MF-ompa (OMat24) relaxed,
Gamma-M 2355 (-17.0%), 3305 (+13.1%), 5972 (+1.3%), Gamma-A 2470
(-15.5%), 6639 (+4.3%). MACE-MPA-0 relaxed, Gamma-M 2971 (+4.7%), 3303
(+13.0%), 6486 (+10.0%), Gamma-A 2952 (+1.0%), 6732 (+5.7%). The
MACE-OMAT-0, MACE-MPA-0 and SevenNet-MF-ompa potentials put the upper TA
along [100] 9 to 19% above the measured one.

Heat capacity and entropy against NIST-JANAF less gamma T (data files of
`output/`, NCrystal, per mol): Cv/(Cp - gamma T) - 1 at 100, 200, 250 and
298K, entropy at 298K (NIST-JANAF less gamma T: 28.66 J/(K mol), the
harmonic value should be about 0.2 lower as Cp exceeds Cv), Debye
temperature of Cv at 5K (calorimetric 445K) and msd at 293.15K.

| Curve | 100K | 200K | 250K | 298K | S(298K) | theta(5K) | msd |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **Born-von Karman model, proposed** | +1.7% | -0.9% | -1.9% | -1.3% | 28.68 | 433 | 0.00507 |
| MACE-OMAT-0, relaxed | -1.6% | -1.7% | -2.4% | -1.7% | 27.79 | 491 | 0.00443 |
| SevenNet-MF-ompa (OMat24), relaxed | +2.9% | -0.4% | -1.6% | -1.0% | 28.80 | 453 | 0.00489 |
| MACE-OMAT-0, measured | +5.7% | +0.5% | -1.0% | -0.6% | 29.35 | 463 | 0.00501 |

The phonopy curves of the other potentials (`output/phonons.json`) give
at 100K: SevenNet-MF-ompa (MPA) relaxed +3.6% (measured cell +7.3%),
MACE-MPA-0 +6.9% (+13.1%), MACE-MP-0 +8.8% (+14.7%), SevenNet-0 +19%
(+27%), MatterSim +26% (+29%), CHGNet +36% (+31%). All curves in the
measured cell exceed Cp at 100K.

The msd of the data files from the potentials are 1.5 to 2% above the
phonopy values, as `review.ncmat_curves` starts their curves at 2 meV
(NCrystal extends them as E^2 below).

For the same potential, hcp is stiffer than fcc: for the MACE and
SevenNet-MF-ompa potentials, hcp lowers the entropy at 298K by 0.55 to
1.56 J/(K mol) and Cv at 100K by 2.5 to 6.6% (fcc Cv 2.6 to 7.1% above
hcp). NIST-JANAF gives 0.65 J/(K mol) for the entropy
of the hcp-fcc transition at 700K. So fcc phonons used for hcp should be
somewhat soft at low energies, as the proposed curve is (theta_el -4%,
Cv +1.7% at 100K).

### Choice

The checks that matter most for neutron work are the total cross section
(absorption and incoherent scattering dominate: another candidate VDOS
changes it by under 0.01%) and the msd (Bragg intensities), for which no
measurement was found. The candidates therefore stand on heat capacity,
entropy and elastic constants:

- Born-von Karman model of fcc Co0.92Fe0.08 (proposed): the only curve
  from measured phonons. Best entropy at 298K and Cp from 200 to 298K, but
  Cv 1.7% above Cp - gamma T at 100K, elastic Debye temperature 4% low.
  JANAF gives no uncertainty for its 100K value: if it is 2%, the curve
  agrees within it.
- MACE-OMAT-0, relaxed: Cv never above Cp, fcc dispersion within 1%, but
  hcp too stiff at low energies (theta_el +9%, theta(5K) +10%, entropy
  -3%). Its msd 0.00443 is probably low.
- SevenNet-MF-ompa (OMat24), relaxed: theta_el and entropy fit, through
  errors of opposite sign (TA velocities 13 to 17% off), Cv 2.9% above Cp
  at 100K.

None agrees with all measurements within their uncertainties. The
proposed curve is the best compromise. The entropy at 298K suggests the
true msd at 293K lies between about 0.0045 and 0.0051 Aa^2. The measured
hcp dispersion of Wakabayashi et al. 1982 would decide: a Born-von Karman
fit to it (with `ncdataprep.bvk` extended to hcp) is the first candidate
once available (`open.json`).

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![hcp branches and sound velocities](results/plots/dispersion.svg)

## Validation

Total cross sections against EXFOR at 293.15K (data over file, median):

| Data | 0 to 4.3 meV | 4.3 to 20 meV | 0.02 to 0.1 eV | 0.1 to 1 eV | 1 to 10 eV |
| --- | --- | --- | --- | --- | --- |
| Dilg et al. 1973 (20823004) | 1.003 | | | | |
| Salama et al. 1973 (30468005, powder) | 1.070 | 1.054 | 1.079 | 1.126 | 1.136 (1 point) |
| Bernstein et al. 1952 (11745003) | | | 1.016 | 1.011 | 0.982 |
| Wu et al. 1947 (11751031) | | | | 1.129 | 1.166 |
| Koester et al. 1973 (20607004) | | | | | 1.074 (1.05 to 1.09) |
| Knopf and Waschkowski 1997 (22451022) | | | | | 1.070 |
| Dilg et al. 1973 (20823006) | | | | | 1.095 |

Absorption (37.18 barn at 0.0253 eV) and incoherent scattering dominate
the total, so the VDOS hardly matters. Below the Bragg cut-off, where
absorption is 95% of the total, Dilg et al. agree within 1.4%. The
precise data of Koester et al. (11.23(4) barn at 1.256 eV, 8.68(5) at
5.19 eV) are 0.56 and 0.69 barn above the file (5.40 barn of free
scattering, 5.28 and 2.60 barn of absorption): they point to a free
scattering cross section near 6.0 barn, or to the energy dependence of
the resonance of Co-59 at 132 eV, which NCrystal does not model. This
concerns the element data of NCrystal, not this file (see the report).

For ncrystal-datalib (`results/datalib/`, written for the proposed file):
total cross sections (Salama, Bernstein, Dilg below the cut-off and
Koester shown, the others on request), heat capacity and entropy against
NIST-JANAF with gamma T removed, the McSkimin sound velocities with the
branches of MACE-OMAT-0 (and SevenNet-MF-ompa on request), and a VDOS plot
without data. Candidate files: MACE-OMAT-0 relaxed (shown), SevenNet-MF-
ompa (OMat24) relaxed and MACE-OMAT-0 in the measured cell (on request).
No msd plot (no measured values).

![Cross sections against EXFOR](results/plots/xs_exfor.svg)

## Limits

- Magnetic Bragg and spin wave scattering missing (see Magnetic
  scattering).
- The VDOS is from fcc phonons of a Co-Fe alloy: the hcp optical modes and
  the anisotropy of hcp phonons are not described.
- Harmonic: no thermal softening. Above room temperature, towards the
  hcp-fcc transition, the heat capacity of the curve falls 1 to 11% below
  Cp - gamma T (300 to 700K), as thermal expansion, anharmonicity and the
  magnetic part grow.
- Stacking faults and fcc fractions of real samples are not modelled.

## Open issues

- The measured dispersion of hcp Co (Wakabayashi et al. 1982) and an
  evaluation of the low-temperature heat capacity would settle the VDOS
  (`open.json`).
- Own DFT phonons (spin-polarised, hcp, ferromagnetic) were not run: on
  this machine only one core was free. They would be one more candidate.
- The force constants of Table 3 of Landolt-Boernstein were transcribed
  here, not in the separate transcription step of the process: 12
  numbers, checked against the measured frequencies of Table 2. A second
  transcription would confirm them.

## References

- A. Taylor and R. W. Floyd, Acta Cryst. 3 (1950) 285,
  https://doi.org/10.1107/S0365110X50000732, COD 9010967, 9010968.
- E. C. Svensson, B. M. Powell, A. D. B. Woods and W. D. Teuchert, Can.
  J. Phys. 57 (1979) 253, https://doi.org/10.1139/p79-032
- H. R. Schober and P. H. Dederichs, Landolt-Boernstein III/13a (1981),
  https://doi.org/10.1007/10201666_12
- H. J. McSkimin, J. Appl. Phys. 26 (1955) 406,
  https://doi.org/10.1063/1.1722007
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th edition (1998),
  table Co-002, https://doi.org/10.18434/T42S31
- C. Kittel, Introduction to Solid State Physics, 8th edition (2005).
- N. Wakabayashi, R. H. Scherm and H. G. Smith, Phys. Rev. B 25 (1982)
  5122, https://doi.org/10.1103/PhysRevB.25.5122 (not used, not open).
- R. Lizarraga et al., Sci. Rep. 7 (2017) 3778,
  https://doi.org/10.1038/s41598-017-03877-5
- Materials Project mp-54, https://www.materialsproject.org/materials/mp-54
- MACE-OMAT-0 and SevenNet-MF-ompa, OMat24 (CC BY 4.0): versions in
  `output/mlip_<model>/result.json`.
