# TiO2_sg141_Anatase

## Summary

- **Structure unchanged** (Horn, Schwerdtfeger and Meagher 1972, COD
  9008213, X-ray single crystal at 25C: a=3.7842, c=9.5146 Aa, O z=0.2081).
- **uij added** for both sites (Ti anisotropy 0.12, O 1.13), shapes at
  293K from phonondb (mp-390, PBEsol). For O the shape is close to the
  measured one (Howard et al. 1991, anisotropy 1.25), for Ti the measured
  one is more elongated along c (0.31). The Ti shape comes partly from 4
  slightly imaginary modes of phonondb: the stable Materials Project
  phonons give U33 below U11. Mean difference of the Bragg cross sections
  to the old file 0.51%.
- **Header**: phase text corrected ("stable at room temperature,
  converting to rutile between 500-1000K" -> metastable at all
  temperatures, transforms to rutile above about 1200K when pure, from
  about 700K with impurities, NIST-JANAF), all authors and the locality
  (Binntal, Wallis, as in the paper) of the reference fixed, COD 7206075 added
  to the compatible entries, dead phonondb address replaced, OCLIMAX
  authors fixed, a note that the VDOS curves are too soft.
- **VDOS curves unchanged** (a new VDOS is a decision for the
  maintainer). They are too soft: their harmonic Cv is 27% above the Cp
  measured by Shomate 1947 from 52 to 70K and 4% from 250 to 300K, the
  entropy at 298.15K 10% above.
  msd Ti 0.0065 and O 0.0080 Aa^2 at 295K against Ueq 0.0058(2) and
  0.0072(2) (Howard 1991).
- **Proposed** (`output/TiO2_sg141_Anatase.ncmat`, a decision for the
  maintainer): the curves of phonondb mp-390 (PBEsol, NIMS repository)
  computed with phonopy, with the same structure and uij. msd Ti 0.0055,
  O 0.0076 Aa^2 at 295K (-1.1 and +1.9 esd). Still too soft, by half as
  much: Cv 13% above Cp from 52 to 70K, 2% from 250 to 300K, entropy 5%
  above, msd 5 to 29% above the X-ray values of Horn et al. 1972 from 573
  to 1073K (NCrystal 4.4.6: 12 to 51%).

## Review of the existing file

| Source | a, c [Aa] | V [Aa^3] | Density | Ti-O [Aa] | Bragg, mean diff. to COD 9008213 |
| --- | --- | --- | --- | --- | --- |
| COD 9008213 (Horn 1972, X-ray, 25C), old file | 3.7842 9.5146 | 136.25 | 3.8935 | 1.934-1.980 | |
| COD 9015929 (Howard 1991, neutron powder) | 3.7845 9.5143 | 136.27 | 3.8930 | 1.934-1.980 | 0.59% (uij fixed) |
| COD 7206075 (Rezaee 2011, X-ray powder) | 3.785 9.5196 | 136.38 | 3.8898 | 1.930-2.001 | 0.44% |
| COD 5000223 (Horn 1972, 300C) | 3.7892 9.537 | 136.93 | 3.8741 | 1.937-1.983 | 0.85% |
| mp-390 (relaxed) | 3.7825 9.615 | 137.57 | 3.8562 | 1.936-1.992 | 1.56% |
| phonondb mp-390 (PBEsol) | | | | | |
| new file | 3.7842 9.5146 | 136.25 | 3.8935 | 1.934-1.980 | 0.51% (uij) |

The room temperature refinements agree within 0.1% in volume, so the
structure is kept. Howard 1991 agrees as well, but its uij columns are
mixed up in COD (as for rutile, `UPSTREAM_ERRORS.md`), so it can not be
listed. mp-390 (c +1.1%) stays listed, as it was.

Review finding, checked: the phase text was wrong. NIST-JANAF (table
O-042, notes) has anatase metastable with respect to rutile at all
temperatures. The transformation is slow and irreversible, above about
1200K for pure anatase, as low as about 700K with impurities.

## Sources

- COD 9008213: M. Horn, C. F. Schwerdtfeger, E. P. Meagher, Z. Kristallogr.
  136, 273 (1972), natural crystal at 25C. Structure used. The paper
  (p. 274) gives the locality as Binntal, Wallis, Switzerland, with no
  quarry: "Lengenbach quarry, Binnatal" is COD's. X-ray single crystal,
  Mo Ka, 56 reflections, absorption and extinction corrected, at 25, 300,
  600 and 800C (accurate to 5C, p. 275). Table 2 (p. 276) gives the
  isotropic equivalents B of the anisotropic displacements with esds,
  transcribed into `scripts/fetch.py` (`input/horn1972_table2.csv`): Ueq
  = B/(8 pi^2) Ti 0.0049(8), 0.0081(7), 0.0131(8), 0.0168(10), O
  0.0078(11), 0.0120(11), 0.0188(13), 0.0237(17) Aa^2 at 298 to 1073K.
  Table 3 gives the same as rms along the principal axes.
- COD 5000223: the same paper, at 300C.
- COD 9015929: C. J. Howard, T. M. Sabine, F. Dickson, Acta Cryst. B 47,
  462 (1991), neutron powder. Its uij are in the order 11 12 13 22 23 33
  but labelled 11 22 33 12 13 23 (`UPSTREAM_ERRORS.md`). `plots.py`
  relabels them (`review.cif_uij_relabelled`) and checks that they equal
  Table 4 of the paper (p. 466). Table 4 gives the esds, transcribed into
  `scripts/fetch.py` (`input/howard1991_table4.csv`): Ti U11 5.2(3), U33
  7.0(4), O U11 11.7(4), U22 2.7(3), U33 7.2(3) 1e-3 Aa^2, so Ueq Ti
  0.0058(2), O 0.0072(2) Aa^2 (room temperature, 295K in Table 5).
- J. K. Burdett, T. Hughbanks, G. J. Miller, J. W. Richardson, J. V. Smith,
  J. Am. Chem. Soc. 109, 3639 (1987): neutron time-of-flight powder
  diffraction at 15 and 295K, Table II(b) (p. 3641), transcribed into
  `scripts/fetch.py` (`input/burdett1987_table2_anatase.csv`). Ueq of O
  0.0035(1) Aa^2 at 15K and 0.0070(1) at 295K. Ti was constrained
  isotropic (by mistake, Howard et al. 1991, Table 4 footnote), 0.0009(1)
  at 15K and 0.0038(2) at 295K: left out, as a constrained value, and as
  the 15K value is half the zero-point msd of either curve (0.0017 and
  0.0019 Aa^2).
- COD 7206075: M. Rezaee, S. M. Mousavi Khoie, K. H. Liu, CrystEngComm 13,
  5055 (2011), X-ray powder.
- mp-390 (CC BY 4.0): CIF, and force constants (pheasy) with the Born
  effective charges and electronic dielectric tensor of the same phonon
  document (`mp-390_born.json`, applied by `phonons.load_mp`), retrieved
  on 2026-12-30: stable (no imaginary modes on 23x23x31), msd Ti 0.0055,
  O 0.0074 Aa^2 at 293K. The LO-TO splitting raises the highest mode at
  Gamma from 77.1 to 104.8 meV (LO along a, phonondb 104.5 meV). The
  Materials Project recalculated the phonons: the force constants
  retrieved on 2026-12-13 (used without Born charges) gave msd Ti 0.0055,
  O 0.0076 Aa^2 and mean energies 35.8 and 52.6 meV. Those of 2026-12-30
  without the Born charges have 12 slightly imaginary modes on 23x23x23
  (to -0.29 THz).
- phonondb mp-390 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/a241b2c3-70d6-4e0a-9230-952b44c6acf1.
  Mesh 23x23x31, 4 slightly imaginary modes (lowest -0.23 THz). The
  phonopy msd is not converged with the mesh (Ti 0.0058, O 0.0078 Aa^2 at
  47x47x61), and U33 of Ti grows with it: the Ti uij shape (U33 > U11)
  comes partly from the imaginary modes, while mp-390 gives U33 < U11.
- NIST-JANAF table O-042 (anatase): Cp and S, and the notes on the phase.
- C. H. Shomate, J. Am. Chem. Soc. 69, 218 (1947): Cp of anatase by
  adiabatic calorimetry, 29 points from 52.5 to 295.8K (Table I, p. 218),
  and S(298.16K) = 11.93(7) cal/(K mol) (Table II, p. 219, of which 0.50
  extrapolated below 52K). Sample (p. 218): precipitated from dissolved
  titanium metal, heated at 400C and 550C in vacuo, 99.3% TiO2, 82.29 g,
  results corrected for 0.3% water. Defined
  calorie of 4.1833 international joules (Mueller and Rossini 1944), the
  4.1840 J of King, J. Phys. Chem. 59, 218 (1955), so 1 cal = 4.184 J
  here. Precision 0.3% (p. 219). Transcribed into `scripts/fetch.py`
  (`input/shomate1947_table1_anatase.csv`, `_table2_anatase.csv`). The
  entropy, 49.92(29) J/(K mol), equals that of NIST-JANAF O-042 at
  298.15K.

## Structure

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, U11 U22 U33, off-diagonal zero), from
phonopy at 293K, against Howard 1991 (Table 4):

| Site | phonondb | Howard 1991 | Anisotropy phonondb, Howard |
| --- | --- | --- | --- |
| Ti (4a, -4m2) | 0.00535 0.00535 0.00599 | 0.0052(3) 0.0052(3) 0.0070(4) | 0.12, 0.31 |
| O (8e, 2mm.) | 0.01258 0.00399 0.00616 | 0.0117(4) 0.0027(3) 0.0072(3) | 1.13, 1.25 |

For O the shape is close to the measured one, though U22 scaled to the
msd of the proposal at 295K is 0.0040, 48% above the measured 0.0027(3).
For Ti the measured U33 exceeds U11 by more (anisotropy 0.31 against
0.12), and the sign of the phonondb shape rests partly on its 4 imaginary
modes: the stable Materials Project phonons of mp-390 give U11 = U22 =
0.00558, U33 = 0.00519 Aa^2 (phonopy, 23x23x31, with the Born charges),
the opposite sign. The measured sign supports that of phonondb.

`compare.check_uij` (d>0.5 Aa, 970 hkl) agrees to 4e-14. With U11 and
U22 of O swapped the deviation is 8.3.

## Dynamics

| | old file | proposed | MP | measured |
| --- | --- | --- | --- | --- |
| msd Ti at 293K [Aa^2] | 0.0064 | 0.0055 | 0.0055 | |
| msd O at 293K [Aa^2] | 0.0080 | 0.0075 | 0.0074 | |
| share of the msd at 293K below the grid (E^2), Ti, O | 33%, 20% | 6%, 4% | | |
| mean energy Ti, O [meV] | 33.9, 51.3 | 35.8, 52.6 | 35.9, 52.7 | |
| S at 298.15K [J/(K mol atoms)] | 18.33 | 17.48 | 17.43 | 16.64(10) (Shomate), 16.64 (JANAF) |
| phonon energies from S, 100-1000K | +5.2 to +11.8% | +0.9 to +5.4% | | |
| Debye temperature at 0K [K] | 470 | 483 | | |
| Debye temperature of Cv at 52.5K [K] | 474 | 497 | 498 | 527 (Cp, Shomate) |

Harmonic Cv against the Cp of Shomate 1947 (mean of Cv/Cp-1 over the
measured points, per range, precision of Cp 0.3%):

| Range [K] | 52-70 | 70-100 | 100-150 | 150-200 | 200-250 | 250-300 |
| --- | --- | --- | --- | --- | --- | --- |
| old file | +26.9% | +18.1% | +10.6% | +7.5% | +5.6% | +3.6% |
| proposed | +13.1% | +8.4% | +5.0% | +4.2% | +3.3% | +2.0% |
| MP (mp-390) | +12.3% | +7.8% | +4.6% | +3.9% | +3.1% | +1.9% |

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![Heat capacity against Shomate 1947](results/plots/shomate.svg)

Measured displacements (Ueq, Aa^2) against the msd of the curves at the
same temperature (esds of the publications, in units of the last digit):

| Source, T | Ti measured | old file | proposed | O measured | old file | proposed |
| --- | --- | --- | --- | --- | --- | --- |
| Burdett 1987, 15K | (0.0009, constrained) | 0.0019 | 0.0017 | 0.00347(8) | +0% | -3% (-1.3 esd) |
| Howard 1991, 295K | 0.0058(2) | +12% (+2.8 esd) | -4% (-1.1 esd) | 0.0072(2) | +12% (+4.3 esd) | +5% (+1.9 esd) |
| Burdett 1987, 295K | (0.0038, constrained) | | | 0.0070(1) | +14% (+8.1 esd) | +8% (+4.3 esd) |
| Horn 1972, 298K | 0.0049(8) | +32% | +13% | 0.0078(11) | +4% | -2% |
| Horn 1972, 573K | 0.0081(7) | +51% | +29% | 0.0120(11) | +20% | +13% |
| Horn 1972, 873K | 0.0131(8) | +41% | +20% | 0.0188(13) | +16% | +8% |
| Horn 1972, 1073K | 0.0168(10) | +35% (+6.0 esd) | +15% (+2.5 esd) | 0.0237(17) | +12% (+1.7 esd) | +5% (+0.7 esd) |

![msd](results/plots/msd.svg)

The proposal is nearer to every measured Ueq from room temperature up, by
about a factor of two, and within 2 esd of the neutron values of Howard
1991. At 15K both curves give the zero-point O msd of Burdett 1987
(within 1.3 esd). The two neutron refinements at 295K differ by 2.4%
for O (0.0072(2) and 0.0070(1)), and the Ti of Burdett 1987 is far below
that of Howard 1991 (constrained isotropic). Horn 1972 (X-ray, 56
reflections) gives lower Ti values than the neutron data at room
temperature, but its rise from 298 to 1073K (Ti 0.0118, O 0.0159 Aa^2) is
the only measurement of the temperature dependence: the proposal rises by
0.0137 and 0.0172, NCrystal 4.4.6 by 0.0161 and 0.0185. Thermal expansion
and anharmonicity usually raise the msd above the harmonic one at high
temperature, so curves above the measured values at 1073K are too soft, as
the heat capacity shows.

The old curves (phonondb of 2018 and OCLIMAX) start at 9.75 meV (Ti) and
12.75 meV (O), below which NCrystal extrapolates them as E^2: that part
carries 33% (Ti) and 20% (O) of their msd at 293K, against 6% and 4% for
the proposal (grid from 2 meV). The curves of
the phonondb entry in the NIMS repository (and the MP curves, almost
identical) are stiffer at low energies, and agree better with the Ueq of
Howard and the measured entropy, but are still too soft.

The heat capacity of Shomate 1947 makes this firm. Cp - Cv (thermal
expansion) is not known for anatase here, but it is positive, so Cv above
Cp is an error of the curves whatever its size, and the excesses (2 to 13%
for the proposal, 4 to 27% for the old curves, against a precision of
0.3%) are lower bounds. The NIST-JANAF entropy equals that of Shomate at
298.15K. The measured Debye temperature at 52.5K (527K)
is 6% above that of the proposal. No heat capacity below 52K is at hand,
so the Debye temperature at 0K is not measured. Unlike rutile there are
no measured dispersion curves at hand to justify a scaling, so the
proposal is the plain phonondb curves, the better of the two by a factor
of two in Cv/Cp-1 over the whole range.

## Validation

No measured total cross sections compared. Old, new and proposed file at
293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed file as final: plots of the heat
capacity (to 500K, where Cp of NIST-JANAF exceeds Cv of both candidates
by more than they differ) against Shomate 1947 and NIST-JANAF O-042, of
the entropy (to 1200K) against Shomate 1947 at 298.16K and NIST-JANAF, of
the msd (Ueq, to 1200K) of Ti and O against Howard et al. 1991 (Table 4
with esds, 295K), Burdett et al. 1987 (O only, 15 and 295K) and Horn et
al. 1972 (Table 2, 298 to 1073K), of the uij of Ti and O against Howard
et al. 1991, and of the phonon spectra, and the summary of
`results/summary.md`. The curves made with OCLIMAX are
mentioned in the comments only. No heat capacities below 52K and no
measured phonon spectra are in `input/`, so they are not shown.

## Open issues

- Decision: replace the VDOS curves by the phonondb ones
  (`output/TiO2_sg141_Anatase.ncmat`). Both are too soft against Shomate
  1947, the proposal by half as much.
- Heat capacity of anatase below 52K is not at hand. Smith et al. 2009
  (Am. Mineral. 94, 236, https://doi.org/10.2138/am.2009.3050) measured it
  from 0.5K (abstract), and is requested: the candidates differ most there
  (Cv at 20K 0.164 and 0.129 J/(K mol atoms) for the old and proposed
  curves, 27% apart), and it would test the Debye temperature at 0K and
  the 4% of Shomate's entropy extrapolated below 52K.
- COD 9008213 gives the locality as "Lengenbach quarry, Binnatal", the
  paper as Binntal, Wallis (a candidate for `UPSTREAM_ERRORS.md`).

## References

- M. Horn, C. F. Schwerdtfeger, E. P. Meagher, Z. Kristallogr. 136, 273
  (1972), https://doi.org/10.1524/zkri.1972.136.3-4.273, COD 9008213.
- C. J. Howard, T. M. Sabine, F. Dickson, Acta Cryst. B 47, 462 (1991),
  https://doi.org/10.1107/S010876819100335X, COD 9015929.
- J. K. Burdett, T. Hughbanks, G. J. Miller, J. W. Richardson, J. V. Smith,
  J. Am. Chem. Soc. 109, 3639 (1987),
  https://doi.org/10.1021/ja00246a021
- M. Rezaee, S. M. Mousavi Khoie, K. H. Liu, CrystEngComm 13, 5055 (2011),
  https://doi.org/10.1039/c1ce05185g, COD 7206075.
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  O-042.
- C. H. Shomate, Heat capacities at low temperatures of titanium dioxide
  (rutile and anatase), J. Am. Chem. Soc. 69, 218 (1947),
  https://doi.org/10.1021/ja01194a008
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-390,
  https://mdr.nims.go.jp/datasets/a241b2c3-70d6-4e0a-9230-952b44c6acf1
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
