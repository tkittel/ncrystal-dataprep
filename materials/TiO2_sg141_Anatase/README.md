# TiO2_sg141_Anatase

## Summary

- **Structure unchanged** (Horn, Schwerdtfeger and Meagher 1972, COD
  9008213, X-ray single crystal at 25C: a=3.7842, c=9.5146 Aa, O z=0.2081).
- **uij added** for both sites (Ti anisotropy 0.12, O 1.13), shapes at
  293K from phonondb (mp-390, PBEsol). They agree with the measured ones
  (Howard et al. 1991). Mean difference of the Bragg cross sections to the
  old file 0.51%.
- **Header**: phase text corrected ("stable at room temperature,
  converting to rutile between 500-1000K" -> metastable at all
  temperatures, transforms to rutile above about 1200K when pure, from
  about 700K with impurities, NIST-JANAF), all authors and the locality
  ("Legenbach" -> Lengenbach) of the reference fixed, COD 7206075 added
  to the compatible entries, dead phonondb address replaced, OCLIMAX
  authors fixed, a note that the VDOS curves are too soft.
- **VDOS curves unchanged** (policy of this batch). They are somewhat too
  soft: msd Ti 0.0064 and O 0.0080 Aa^2 at 293K against Ueq 0.0058 and
  0.0072 (Howard 1991), and the JANAF entropy implies phonon energies
  3-7% higher from 100 to 1000K.
- **Proposed** (`output/TiO2_sg141_Anatase_phonondb.ncmat`, a decision
  for the maintainer): the curves of phonondb mp-390 (PBEsol, NIMS
  repository) computed with phonopy, with the same structure and uij. msd Ti 0.0055, O 0.0075 Aa^2. Entropy within 0.9-3.4%
  in phonon energy (100-1000K).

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
  136, 273 (1972), natural crystal at 25C. Structure used. Uiso Ti
  0.0049, O 0.0078 Aa^2.
- COD 5000223: the same paper, at 300C.
- COD 9015929: C. J. Howard, T. M. Sabine, F. Dickson, Acta Cryst. B 47,
  462 (1991), neutron powder. Its uij are in the order 11 12 13 22 23 33
  but labelled 11 22 33 12 13 23 (`UPSTREAM_ERRORS.md`). `plots.py`
  relabels them (`review.cif_uij_relabelled`). Ueq Ti 0.0058, O 0.0072
  Aa^2.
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

## Structure

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, U11 U22 U33, off-diagonal zero), from
phonopy at 293K, against Howard 1991 (relabelled):

| Site | phonondb | Howard 1991 | Anisotropy |
| --- | --- | --- | --- |
| Ti (4a, -4m2) | 0.00535 0.00535 0.00599 | 0.0052 0.0052 0.0070 | 0.12 |
| O (8e, 2mm.) | 0.01258 0.00399 0.00616 | 0.0117 0.0027 0.0072 | 1.13 |

`compare.check_uij` (d>0.5 Aa, 970 hkl) agrees to 4e-14. With U11 and
U22 of O swapped the deviation is 8.3.

## Dynamics

| | old file | proposed | MP | measured |
| --- | --- | --- | --- | --- |
| msd Ti at 293K [Aa^2] | 0.0064 | 0.0055 | 0.0055 | 0.0058 (Howard), 0.0049 (Horn, Uiso) |
| msd O at 293K [Aa^2] | 0.0080 | 0.0075 | 0.0074 | 0.0072 (Howard), 0.0078 (Horn, Uiso) |
| mean energy Ti, O [meV] | 33.9, 51.3 | 35.8, 52.6 | 35.9, 52.7 | |
| S at 298.15K [J/(K mol atoms)] | 18.33 | 17.48 | | 16.64 (JANAF) |
| phonon energies from S, 100-1000K | +3.0 to +6.8% | +0.9 to +3.4% | | |

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

The old curves (phonondb of 2018 and OCLIMAX) start at 9.7 meV (Ti) and
12.7 meV (O), below which NCrystal extrapolates them as E^2. The curves of the
phonondb entry in the NIMS repository (and the MP curves, almost identical) are stiffer at low
energies, and agree better with the Ueq of Howard and the JANAF entropy,
but are still a little soft (3.4% at 298K). Unlike rutile there are no
measured dispersion curves at hand to justify a scaling, so the proposal
is the plain phonondb curves.

## Validation

No measured total cross sections compared. Old, new and proposed file at
293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity (100 to 500K, where Cp
exceeds Cv of both candidates by more than they differ) and entropy (to
1200K) against NIST-JANAF O-042, of the msd (Ueq) and uij of Ti and O
against Howard et al. 1991 (COD 9015929 relabelled, room temperature
taken as 295K, no uncertainties in the CIF, the X-ray Uiso of Horn et al.
1972 on request), and of the phonon spectra, with the phonondb variant as
an extra data file, and the summary of `results/summary.md`. No heat
capacities below 100K and no measured phonon spectra are in `input/`, so
they are not shown.

## Open issues

- Decision: replace the VDOS curves by the phonondb ones
  (`output/TiO2_sg141_Anatase_phonondb.ncmat`).
- The paper of Horn et al. 1972 was not read: the
  header relies on COD for authors and sample.

## References

- M. Horn, C. F. Schwerdtfeger, E. P. Meagher, Z. Kristallogr. 136, 273
  (1972), https://doi.org/10.1524/zkri.1972.136.3-4.273, COD 9008213.
- C. J. Howard, T. M. Sabine, F. Dickson, Acta Cryst. B 47, 462 (1991),
  https://doi.org/10.1107/S010876819100335X, COD 9015929.
- M. Rezaee, S. M. Mousavi Khoie, K. H. Liu, CrystEngComm 13, 5055 (2011),
  https://doi.org/10.1039/c1ce05185g, COD 7206075.
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  O-042.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-390,
  https://mdr.nims.go.jp/datasets/a241b2c3-70d6-4e0a-9230-952b44c6acf1
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
