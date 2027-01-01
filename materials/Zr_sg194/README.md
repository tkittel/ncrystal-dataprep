# Zr_sg194

Proposed: a new VDOS, from the force constants that Stassis et al. 1978
fitted to the dispersion they measured at 295K (`output/Zr_sg194.ncmat`).
Until the maintainer decides, `results/Zr_sg194.ncmat` keeps the data
lines of NCrystal 4.4.6 with a new header.

## Summary

Changes of `results/Zr_sg194.ncmat` against Zr_sg194.ncmat of NCrystal
4.4.6: only the header. No effect on cross sections or Bragg edges. The
proposed `output/Zr_sg194.ncmat` has the same structure and header, with
the VDOS of the Born-von Karman model of Stassis et al. 1978 and its
numbers in place of the curve of Crocombette et al. 2015 (see Dynamics:
Born-von Karman model).

- Title with formula, phase, lattice system and space group, phase range
  0 to 1135K (alpha-beta transition, NIST-JANAF Zr-002).
- Structure: one reference, COD 9008523 (Wyckoff 1963, the same entry as
  AMCSD 0011201, which 4.4.6 cited twice). Compatible: mp-131.
- VDOS reference with all authors, and what the curve is: the phonon
  density of states of the embedded atom potential no. 2 of Mendelev and
  Ackland, Phil. Mag. Lett. 87 (2007) 349 (Fig. 1 of Crocombette et al.
  2015).
- The deficit with numbers: Cv 10% above the Cp measured by Skinner and
  Johnston 1951 from 30 to 60K and 5% from 60 to 100K, 2.9% above Cp of
  NIST-JANAF at 100K (both with the electronic part), msd at 293K 6% above
  the Sears and Shelley 1991 model of the dispersion measured by Stassis
  et al. 1978 (where the model of Stassis et al. gives 5%, so the msd does
  not tell the two apart). Why the site is isotropic. Lines within 80 characters.

## Review

Triage found the VDOS too soft, confirmed here:

- Cell and density (6.5063 g/cm3) as COD 9008523. mp-131 same pattern.
- VDOS (1.9 to 22.9 meV, mean 15.3 meV): Cv at 100, 200, 298.15K 19.15,
  23.27, 24.17 J/(K mol), NIST-JANAF Cp 18.62, 23.87, 25.20. Entropy 6.0%
  above JANAF at 100K, 1.2% at 298K. msd B 0.606 Aa^2 at 293.15K against
  0.570 (Sears and Shelley 1991, +6.2%, same ratio from 100 to 1000K).
  Energies 5.5% higher would change the total cross section above the
  Bragg cut-off by at most 0.8% (293K) and 1.4% (600K), below it by -0.7
  to -3%.
- Materials Project: own phonopy run on the mp-131 force constants
  (`scripts/phonons.py`) gives 54 imaginary modes on a 29x29x17 mesh
  (transverse acoustic near Gamma along a*, lowest -0.31 THz), msd
  0.01190 Aa^2 at 293.15K, anisotropy 0.043 (U33 smaller). The triage
  numbers (0.00977, 0.051, "no imaginary modes") are not reproduced.
  Either way softer than the file, not usable.
- No measured uij of Zr found (not in Gopi Krishna and Sirdeshmukh
  1998). No uij.

## Dynamics: heat capacity below 100K

The heat capacity check of the review rested on NIST-JANAF, an evaluation
from 100K. The calorimetry of G. B. Skinner and H. L. Johnston, J. Am.
Chem. Soc. 73 (1951) 4549 (Table I, 54 points from 14 to 298K, Table II
smoothed with the entropy) tests the curves below 100K. Sample with 0.67
mole% Fe (Cp corrected, at most 0.3%), 0.15% C, O not analysed. Only two
points above 60K are more than 0.3% off a smooth curve. The calorie is not
defined in the paper: 4.184 J is used (the defined calorie, which turns
its S(298.16K) = 9.29(4) cal/(K mol) into the 38.87 J/(K mol) of
NIST-JANAF). Table II is within 0.26% of NIST-JANAF in Cp and 0.1% in S at 100
to 298K (NIST-JANAF adopts these data from 200 to 300K, its notes say).

No measured gamma of Zr is held (the low temperature papers that give it
were not open). So Cv is compared with Cp itself, an upper bound of the
lattice part: a Cv above Cp is a lower bound of the error whatever gamma
is. Cp - Cv is negligible below about 100K. Curves: the file and the
phonons of mp-131 (54 imaginary modes, see Review). Mean of Cv/Cp - 1 per
range of the points, entropy against Table II, Debye temperature at 0K
from the E^2 law below the curves (no measured value held: Skinner and
Johnston assumed 242K below 14K):

| VDOS | theta0 | 14-20K | 20-25K | 25-30K | 30-60K | 60-100K | 100-150K | 150-200K | 200-300K | S 25K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NCrystal 4.4.6 (Crocombette et al. 2015) | 278K | -13.6% | -4.7% | +6.2% | +9.9% | +5.0% | +0.8% | -1.6% | -3.6% | -10.0% | +6.4% | +5.9% | +1.2% |
| mp-131 | 124K | +118% | +85% | +70% | +32.7% | +9.4% | +2.3% | -0.9% | -3.3% | +98% | +49% | +22.7% | +7.8% |

Debye temperatures (K) from Cv, and from the measured Cp (electronic part
not removed, which would raise them):

| T [K] | 20.9 | 25.5 | 31.1 | 41.4 | 53.6 | 76.0 | 102.0 |
|---|---|---|---|---|---|---|---|
| Cp (Skinner and Johnston) | 239 | 242 | 247 | 246 | 251 | 252 | 248 |
| NCrystal 4.4.6 | 245 | 239 | 236 | 235 | 235 | 236 | 237 |
| mp-131 | 191 | 197 | 204 | 212 | 218 | 223 | 225 |

![Heat capacity below 300K](results/plots/lowtemp.svg)

- The file is above the measured Cp by 6% from 25 to 30K, 10% from 30 to
  60K and 5% from 60 to 100K, far beyond the stated scatter of the points
  (0.3% above 60K). A harmonic Cv can not exceed Cp, and removing the
  electronic part would enlarge the excess: the curve has too many phonons
  at low energy. Its entropy is 6.4% too high at 50K and 5.9% at 100K.
- Below 25K the file is below Cp (14% from 14 to 20K): its E^2 law below
  the grid (Debye temperature 278K) is stiffer than the rest of the curve.
  Without gamma this range can not be judged: at 15K an electronic part of
  a few mJ/(K^2 mol) times T is about 10% of Cp.
- mp-131 is far too soft below 100K (33% above Cp from 30 to 60K), as its
  imaginary modes suggest. Not usable.
- Above 150K Cv is below Cp, where the electronic part, Cp - Cv and
  anharmonicity add to Cp: not a test.

What these data change: the excess at 100K against NIST-JANAF (2.9%) was
the tail of a larger one, up to 12% at 30 to 35K. The conclusion stands
(the curve is too soft) and is stronger.

## Dynamics: Born-von Karman model of Stassis et al. 1978

C. Stassis, J. Zarestky, D. Arch, O. D. McMasters and B. N. Harmon, Phys.
Rev. B 18 (1978) 2632, measured the phonons of a Zr single crystal (Hf
below 100 ppm) by inelastic neutron scattering at 5.5, 295, 773 and 1007K
(Table I, meV, 93 energies at 295K, 83 distinct modes when energies at
the same wave vector within 0.1 meV are merged) and fitted a sixth-neighbour modified
axially symmetric (MAS) model of DeWames et al. to those at 295K (Table
II, 10^3 dyn/cm). `scripts/bvkmodel.py` builds it with `bvk.hcp_mas`
(positions and the form Phi_ij = K R_i R_j / R^2 + C_B delta_ij as in
Table 3 Zr of Landolt-Boernstein III/13a, p. 177, which lists the same
constants) for the cell of the file and the natural mass, and writes its
VDOS on a 96^3 mesh. The normalisation of K and C_B was checked by the
fit: with it the model is within 2.5% (rms, mean +0.2%) of the 93
energies at 295K, while the other sign of C_B or K scaled as in Sinha
1970 give 47% and over 100%. Zone centre E2g 10.52 meV (measured 10.59),
B1g 19.03 meV (19.07), highest energy 25.2 meV.

Per branch at 295K (rms, `plots/dispersion.svg`): TA, LA, TO, LO along
[00xi] 3.2, 2.2, 2.9, 1.6%, along [xi00] TA(perp) 1.4, TA(par) 1.6, LA
1.9, LO 1.2, TO(perp) 1.1, TO(par) 1.2%, along [xixi0] TA(perp) 2.6,
TA(par) 4.1, LA 3.2, LO 2.0, TO(perp) 2.9, TO(par) 2.4%. At 773 and
1007K the model is 6.3% and 7.5% above the measured energies on average.
Of the seven modes measured at both 5.5K and 295K, three are higher at
5.5K (TA at A 4.9%, E2g 3.9 to 4.4%, LA at A 1.2%), LO along [00xi] at
xi=0.3 0.8% higher, and three lower: LO along [00xi] at xi=0.1 and 0.2
(2.8 and 1.9%) and the B1g mode (5.9 to 8.2%, see the misprint below).

![Dispersion](results/plots/dispersion.svg)

| VDOS | theta0 | 14-20K | 20-25K | 25-30K | 30-60K | 60-100K | 100-150K | 150-200K | 200-300K | S 25K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NCrystal 4.4.6 (Crocombette et al. 2015) | 278K | -13.6% | -4.7% | +6.2% | +9.9% | +5.0% | +0.8% | -1.6% | -3.6% | -10.0% | +6.4% | +5.9% | +1.2% |
| proposed (Stassis et al. 1978) | 273K | -7.5% | -1.9% | +5.2% | +4.3% | +0.9% | -1.3% | -2.6% | -4.1% | -6.2% | +2.7% | +1.7% | -1.1% |
| the same, energies x1.03 (illustration) | 281K | -16.5% | -10.6% | -3.0% | -1.2% | -1.6% | -2.4% | -3.2% | -4.4% | -14.8% | -3.8% | -2.2% | -2.9% |

(Cv/Cp - 1 per range of the points of Skinner and Johnston, entropy
against their Table II, electronic part not removed.) Debye temperatures
from Cv of the proposed curve at 20.9 to 102.0K: 242, 239, 239, 242, 245,
248, 250K (Cp: 239, 242, 247, 246, 251, 252, 248K).

- The model halves the excess over Cp from 30 to 100K (4.3% and 0.9%
  instead of 9.9% and 5.0%) and the entropy excess at 50 and 100K. It is
  still above Cp at every point from 25 to 95K (up to 7.9% at 31.07K, 3.4
  to 3.6% from 41 to 54K, 0.1 to 1.3% from 65 to 95K), which a harmonic Cv
  can not be, and 0.4 to 1.9% below it from 100 to 150K: the model is
  fitted at 295K, and some phonons are stiffer at low temperatures. The
  same curve 3% stiffer, about the stiffening of the TA mode at A and the
  E2g mode measured at 5.5K, is at or below Cp from 28 to 150K (+0.3% at
  31.07K, otherwise 0.1 to 2.6% below). It is shown only to size the
  effect: no low temperature model is held.
- msd at 293.15K: B 0.600 Aa^2 (file 0.606, Sears and Shelley 1991
  0.570). The model of Sears and Shelley has <nu^-2> 0.1045 THz^-2 and
  <nu^2> 17.41 THz^2. Those of the model of Table II are 0.1100 and 16.63
  THz^2 (the latter equal to the trace of the force constants over the
  mass, as it must be), so their moments are about 2.3% stiffer than
  Table II.
- Mean phonon energy 16.11 meV (file 15.31). Cross sections above the
  Bragg cut-off change by under 1% (data/file medians the same within
  0.1% for all EXFOR sets), below it Palevsky 1955 is 11% above at 300K
  (file 10%).
- Materials Project mp-131 stays out (54 imaginary modes).

The model is clearly better than the curve of the file and rests on
measured phonons, but neither passes the heat capacity check (Cv above
the measured Cp from 25 to 95K, beyond the 0.3% scatter of the points), so
no candidate agrees with all measurements. The model is in
`output/Zr_sg194.ncmat` (header with the remaining fault), and the choice
is the maintainer's (`open.json`).

## Sources

COD 9008523 (CC0), mp-131 structure and force constants (CC BY 4.0),
NIST-JANAF Zr-002, EXFOR (see `input/provenance.json`). Tables I and II
of Skinner and Johnston 1951 transcribed in `scripts/fetch.py`
(`input/skinner1951_table*.csv`), rows checked against the page. Tables
I and II of Stassis et al. 1978 transcribed there too
(`input/stassis1978_table*.csv`), Table I checked against the page and
Table II against Table 3 Zr of Landolt-Boernstein III/13a (p. 177),
which agrees in every value. The notes of NIST-JANAF Zr-002 were read
for the sources of its low temperature values.

Misprints: Table I of Stassis et al. gives the zone centre B1g mode at
5.5K as 17.50(62) meV along [00xi] and 17.95(62) meV along [xi00], and
the E2g mode at 295K as 10.59 meV twice and 10.54 meV once. Table 2 of
Landolt-Boernstein III/13a (Zr, THz) gives TO(perp) along [xixi0] at
xi=0 and 1007K as 4.68 THz: Table I of Stassis et al. has 20.10 meV
(4.86 THz), the B1g mode as in the other directions.

## Validation data (`results/datalib/`)

- Total cross sections: Salama et al. 1973 (30468008), Joki et al. 1961
  (11635006, within 3% from 20 meV to 10 eV), Egelstaff 1952 (21144003, 4 to 10% above),
  Rapeanu et al. 1973 (30726002), Koester et al. 1981 and Malik et al.
  1970 on request (within 1.2%, medians of 2 and 4 points). Below the
  Bragg cut-off: Palevsky 1955 (11782006) +11% at 300K, +27% at 120K,
  +42% at 1039K (median against the proposed file, the file of NCrystal
  4.4.6 +10%, +26%, +40%, `plots/xs_cold.svg`). 14225003 (zirconia) stays out.
- Heat capacity and entropy: Skinner and Johnston 1951 (points from 14K,
  entropy of Table II from 25K) and NIST-JANAF Zr-002 from 100K,
  electronic part not removed (no measured gamma held).
- Dispersion: Table I of Stassis et al. 1978 at 295K (shown), 5.5, 773
  and 1007K (on request), and the branches of their model.
- The validation files are written for the proposed file.
- Missing: a measured Debye-Waller factor of Zr.

## Open issues

Whether the VDOS of the model of Stassis et al. 1978 replaces the curve
of the file (proposed, no candidate passes the heat capacity check). Its
remaining fault: fitted at 295K, it is above Cp from 25 to 95K, by up to
7.9% at 31K. No measured gamma and no Debye-Waller factor
of Zr are held. Question in `open.json`.

## References

- G. B. Skinner and H. L. Johnston, "Low temperature heat capacities of
  inorganic solids. VIII. Heat capacity of zirconium from 14 to 300 K",
  J. Am. Chem. Soc. 73 (1951) 4549, https://doi.org/10.1021/ja01154a016
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data Monograph 9 (1998), table Zr-002,
  https://doi.org/10.18434/T42S31
- J.-P. Crocombette, P. Notargiacomo and M.-C. Marinica, J. Phys.:
  Condens. Matter 27 (2015) 165501,
  https://doi.org/10.1088/0953-8984/27/16/165501
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970
- C. Stassis, J. Zarestky, D. Arch, O. D. McMasters and B. N. Harmon,
  "Temperature dependence of the normal vibrational modes of hcp Zr",
  Phys. Rev. B 18 (1978) 2632, https://doi.org/10.1103/PhysRevB.18.2632
- M. I. Mendelev and G. J. Ackland, Phil. Mag. Lett. 87 (2007) 349,
  https://doi.org/10.1080/09500830701191393 (embedded atom potential behind
  the curve of NCrystal 4.4.6)
- R. E. DeWames, T. Wolfram and G. W. Lehman, Phys. Rev. 138 (1965)
  A717, https://doi.org/10.1103/PhysRev.138.A717 (MAS model)
- H. R. Schober and P. H. Dederichs, Landolt-Boernstein III/13a (1981),
  https://doi.org/10.1007/b19988: Zr Tables 2 and 3 (pp. 176-177)
