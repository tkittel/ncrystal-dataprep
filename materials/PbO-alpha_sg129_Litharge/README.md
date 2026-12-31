# PbO-alpha_sg129_Litharge

## Summary

- **Structure replaced**: the file of NCrystal 4.4.6 had the cell and
  positions of Leciejewicz 1961 (COD 2310434, a=3.96, c=5.01 Aa).
  `results/` has the X-ray powder refinement of Boher et al. 1985 at
  295K (COD 9012701, measured in the furnace): a=3.9744, c=5.0219 Aa, Pb z=0.2356, moved from the origin
  choice 1 of the CIF to the origin choice 2 of NCrystal 4.4.6 (129:2, used
  as an example of a setting by tests/scripts/ncmat2hkl2.py). Volume +1.0%, density
  from 9.4358 to 9.3453 g/cm3, Bragg cross sections 0.94% different on
  average.
- **uij added** for both sites (Pb anisotropy 0.06, O 0.74, O displaced
  most along c), shapes at 293K from phonondb (mp-19921, PBEsol).
- **Header**: phase range corrected (stable up to 762K, NIST-JANAF, and
  slightly distorted below 208K), mp-19921 dropped from the
  compatible entries (c 4.7% longer), COD 9012700 and 9012697 added, dead
  phonondb address, tool name and OCLIMAX authors fixed, a note on the
  VDOS curves.
- **VDOS curves unchanged** (policy of this batch). Their msd at 293K is
  too large (Pb 0.0236, O 0.0276 Aa^2, against 0.0185 and 0.0236 from
  neutron diffraction), as NCrystal extrapolates them from 1.5 meV to too
  many modes below 2 meV.
- **Proposed** (`output/PbO-alpha_sg129_Litharge_phonondb.ncmat`, a
  decision for the maintainer): the curves of phonondb at NIMS, not
  scaled. Nearly the same curves above 2 meV, msd Pb 0.0178, O 0.0208 Aa^2, and entropy
  closer to JANAF (2.6% instead of 5.5% in phonon energy at 298K). The
  heat capacity measured by King 1958 from 53 to 296K confirms it: Cv of
  phonondb within 0.5% of Cp from 53 to 100K, the curves of NCrystal 4.4.6
  1 to 2% above (too soft).
- **Header**: the structure source is now called an X-ray powder
  refinement (was "single crystal X-ray").

## Review of the existing file

| Source | a, c [Aa] | V [Aa^3] | Density | Pb-O [Aa] | Bragg, mean diff. to COD 9012701 |
| --- | --- | --- | --- | --- | --- |
| COD 9012701 (Boher 1985, X-ray powder, furnace, 295K) | 3.9744 5.0219 | 79.33 | 9.345 | 2.313 | |
| COD 9012700 (Boher 1985, X-ray in cryostat, 295K) | 3.9744 5.0220 | 79.33 | 9.345 | 2.312 | 0.05% |
| COD 9012697 (Boher 1985, neutron, 300K, Cmma setting) | 3.9777 5.0259 | 79.52 | 9.322 | 2.312 | 0.29% |
| COD 2310434 (Leciejewicz 1961, neutron), NCrystal 4.4.6 | 3.96 5.01 | 78.57 | 9.436 | 2.309 | 0.94% |
| mp-19921 (relaxed) | 3.9995 5.2598 | 84.14 | 8.811 | 2.326 | 3.47% |
| phonondb mp-19921 (PBEsol) | 3.9890 5.0528 | 80.40 | | | |
| `results/` | 3.9744 5.0219 | 79.33 | 9.345 | 2.313 | 0.28% (0.00% without uij) |

The review finding is confirmed: the 1961 cell is 0.36% (a) and 0.24%
(c) smaller than all three refinements of Boher et al., which agree
within 0.1%. The refinement of COD 9012701 is used: X-ray powder
diffraction at 295K in the furnace ("295 four" in Table I of Boher et
al., p. 345, "four" being French for furnace, not a four-circle
diffractometer), with 23 integrated intensities. The earlier README and
header called it a single crystal refinement: Boher et al. measured a
powder (p. 344). The CIF has origin choice 1 (O at 0,0,0), the file keeps the
origin choice 2 of NCrystal 4.4.6 (positions shifted by 1/4,-1/4,0). The
DFT cell of mp-19921 is far too long along c (lone pair layers), so it
is no longer listed.

The header of NCrystal 4.4.6 said the phase transforms into beta-PbO "around
763-873K". NIST-JANAF (table O-005) has the red (alpha) to yellow (beta)
transition at 762K. Below 208K alpha-PbO is slightly distorted
(incommensurately modulated, from the title of Moreau et al. 1989, and Boher
et al. 1985 describe a ferroelastic transition). The header says so, the
file describes the tetragonal phase. Risold et al. 1998 is kept as
reference.

Review findings, checked: the msd of Pb in NCrystal 4.4.6 (0.0236 Aa^2) is
1.37 times the phonopy value of phonondb (0.0172) and 1.27 times the
neutron Ueq of Boher et al. (0.0185). The isotropic B of the X-ray
refinements (Uiso Pb 0.0152, O 0.0101 in the CIF) were fixed, not refined
(Boher et al., p. 345), so they are not compared.

## Sources

- COD 9012701, 9012700, 9012697: P. Boher, P. Garnier, J. R. Gavarri, A.
  W. Hewat, J. Solid State Chem. 57, 343 (1985), read. Structure from
  9012701 (X-ray powder, 295K, Table I). Displacements: neutron powder
  (300K, COD 9012697) Ueq Pb 0.0185, O 0.0236 Aa^2 (Pb nearly isotropic, O
  U33 0.0342 against U11 0.0184). Table II (p. 346) also has the neutron
  B at 2, 30 and 77K, not yet used. The X-ray B were fixed (p. 345).
- E. G. King, J. Am. Chem. Soc. 80 (1958) 2400: Table I (Cp of red PbO,
  29 points from 53.40 to 296.27K, cal/(K mol PbO), defined calorie 4.1840
  J, p. 2400) and Table II (entropies, p. 2401), in
  `input/king1958_table*_red.csv`, written by `scripts/fetch.py`. The
  sample (407.98 g, from PbO2 heated in vacuo) held a small amount of
  yellow PbO. No uncertainty of Cp is printed.
- COD 2310434: J. Leciejewicz, Acta Cryst. 14, 1304 (1961),
  https://doi.org/10.1107/S0365110X61003892. NCrystal 4.4.6.
- mp-19921 (CC BY 4.0): CIF. The Materials Project has no phonons for it.
- phonondb mp-19921 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/f4723f6f-8050-49d9-909c-68196ed68b1b.
  Mesh 21x21x17. A TA branch along [110] is imaginary (lowest -0.04 THz),
  so the msd does not converge with the mesh: with freq_min 0.05 THz,
  meshes 24 to 40 give Pb 0.0172-0.0175 and O 0.0200-0.0204 Aa^2.
- NIST-JANAF table O-005 (red PbO): Cp and S, transition at 762K.
- J. Moreau, J. M. Kiat, P. Garnier, G. Calvarin, Phys. Rev. B 39, 10296
  (1989), "Incommensurate phase in lead monoxide alpha-PbO below 208 K":
  title only.
- EXFOR: no PbO data. Searched (all processes) for
  `PBO|PB-O|LEAD.?OX|LITHARGE` and `82-PB-CMP`.

## Structure

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K:

| Site | U11=U22, U33 (U12=U13=U23=0) | Anisotropy | Measured (Boher, neutron, 300K) |
| --- | --- | --- | --- |
| Pb (2c, 4mm) | 0.01759, 0.01654 | 0.06 | 0.0187, 0.0180 |
| O (2a, -4m2) | 0.01515, 0.02994 | 0.74 | 0.0184, 0.0342 |

The shapes agree with the neutron values. `compare.check_uij` (d>0.5 Aa,
1202 hkl) agrees to 4e-14. With U11 and U33 of O swapped the deviation is
6.

## Dynamics

| | NCrystal 4.4.6 | proposed (phonondb) | measured |
| --- | --- | --- | --- |
| msd Pb at 293K [Aa^2] | 0.0236 | 0.0178 | 0.0185 (neutron, 300K) |
| msd O at 293K [Aa^2] | 0.0276 | 0.0208 | 0.0236 (neutron, 300K) |
| mean energy Pb, O [meV] | 10.9, 41.8 | 11.3, 42.3 | |
| S at 298.15K [J/(K mol atoms)] | 34.53 | 33.80 | 33.16 (JANAF), 32.64(42) (King) |
| S(298.15K) - S(51K) [J/(K mol atoms)] | 27.25 | 27.01 | 27.43 (King) |
| Debye temperature at 0K | 94K | 117K | |
| phonon energies from S, 100/298/700K | +8.8/+5.5/-2.8% | +6.4/+2.6/-5.8% | |

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

The curves of NCrystal 4.4.6 and those of phonondb at NIMS are nearly the
same above 2 meV. Those of NCrystal 4.4.6 start at 1.5 meV with a density that NCrystal
extrapolates as E^2 to twice as many modes below 2 meV as phonondb has,
which gives the large msd. The phonondb curves agree with the neutron
displacements within 12% and with the entropy within 3% near room
temperature. The entropy implies phonon energies that fall by 12% from
100 to 700K, and Cv is 11 to 14% below Cp from 500 to 700K: strong
anharmonicity, which no harmonic curve can follow. The proposed file has
the phonondb curves unscaled.

### Heat capacity from 53 to 296K

King 1958 measured Cp of red PbO by adiabatic calorimetry (29 points,
Table I, converted with the defined calorie of 4.1840 J stated there, per
mol of PbO divided by 2). Mean Cv/Cp - 1 over the points in each range
(lo <= T < hi):

| VDOS | 53-75K | 75-100K | 100-150K | 150-200K | 200-300K |
| --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 (`results/`) | +1.8% | +0.9% | -0.1% | -1.2% | -2.4% |
| phonondb (proposed) | -0.0% | -0.5% | -1.1% | -1.8% | -2.8% |

![King 1958](results/plots/king.svg)

Cp - Cv is small below 100K, and it grows to a few per cent at room
temperature (thermal expansion, the anharmonicity seen above). Below 100K
the phonondb curves agree with Cp within 0.5%, those of NCrystal 4.4.6
are 1 to 2% above it (2.1% at 53K): their extension below 1.5 meV adds
too many low energy modes. The same comparison in entropy: from 51 to
298.15K the harmonic entropy of the curves is -0.7% (NCrystal 4.4.6) and
-1.5% (phonondb) from that measured by King, but their total at 298.15K
is +5.8% and +3.6% from his 15.6(2) cal/(K mol), so the difference lies
below 51K, where King extrapolated with a Debye plus Einstein function
(2.48 cal/(K mol)). Without measured heat capacities below 51K the
entropy at 298.15K does not test the curves (NIST-JANAF is 1.6% above
King there). The heat capacity
from 53K supports the proposal, beyond the differences of the two curves
(1.8% at 53 to 75K), though King gives no uncertainty. The earlier
validation had no heat capacity below 100K.

## Validation

No measured cross sections (EXFOR). The files of NCrystal 4.4.6,
`results/` and `output/` (proposed) at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity (100 to 300K: from 200K Cp
exceeds Cv of both candidates by more than they differ) and entropy (to
762K) against NIST-JANAF O-005 and King 1958 (Cp from 53K, entropy at
298.15K), of the msd (Ueq) and uij of Pb and O
against the neutron refinement of Boher et al. 1985 at 300K (COD 9012697,
no uncertainties in the CIF), and of
the phonon spectra, with the phonondb variant as an extra data file, and
the summary of `results/summary.md`. No heat capacities below 51K and no
measured phonon spectra are in `input/`, so they are not shown.

## Open issues

- Decision: replace the VDOS curves by those of phonondb at NIMS
  (`output/PbO-alpha_sg129_Litharge_phonondb.ncmat`, question in
  `open.json`).
- The neutron B of Boher et al. 1985 at 2, 30 and 77K (Table II, p. 346)
  are not yet transcribed: a test of the curves at low temperature.
- No measured heat capacity of red PbO below 51K, where the curves hold
  most of their excess entropy.

## References

- P. Boher, P. Garnier, J. R. Gavarri, A. W. Hewat, J. Solid State Chem.
  57, 343 (1985), https://doi.org/10.1016/0022-4596(85)90197-5, COD
  9012701.
- E. G. King, J. Am. Chem. Soc. 80 (1958) 2400,
  https://doi.org/10.1021/ja01543a014
- J. Leciejewicz, Acta Cryst. 14, 1304 (1961),
  https://doi.org/10.1107/S0365110X61003892, COD 2310434.
- J. Moreau, J. M. Kiat, P. Garnier, G. Calvarin, Phys. Rev. B 39, 10296
  (1989), https://doi.org/10.1103/PhysRevB.39.10296
- D. Risold, J.-I. Nagata, R. O. Suzuki, J. Phase Equilib. 19, 213
  (1998), https://doi.org/10.1361/105497198770342238
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  O-005.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-19921,
  https://mdr.nims.go.jp/datasets/f4723f6f-8050-49d9-909c-68196ed68b1b
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
