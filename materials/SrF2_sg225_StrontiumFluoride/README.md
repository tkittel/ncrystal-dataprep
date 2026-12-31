# SrF2_sg225_StrontiumFluoride

## Summary

- Data unchanged: the data lines are those of the earlier file (cell
  a=5.7996 Aa, positions, density 4.2771 g/cm3, VDOS curves). Hence no
  `nctest_reason`.
- Header: melting point 1750K (NIST-JANAF, was "0 to 1460K"), note on the
  superionic transition from about 1400K, source of the lattice parameter
  (NBS Circular 539), phonondb entry named SrF2 (was "Files for CaO"),
  dead phonondb address replaced, tool name dropped, OCLIMAX reference
  fixed, note that both sites are cubic (no uij).
- VDOS curves checked against the later phonondb entry, NIST-JANAF
  heat capacities and the displacement of Sr measured by Forsyth et al.
  1989: kept.

## Review of the existing file

The review found two header errors, both confirmed:

- "Valid temperatures for this structure are 0 to 1460K": NIST-JANAF
  (table F-102) has the melting point at 1750(2)K, and a diffuse
  (second order, zero enthalpy) transition between 1421 and 1484K,
  attributed to the onset of F mobility (superionic, or Bredig,
  transition). 1460K is apparently that transition, not the end of the
  phase. The fluorite structure stays up to the melting point. The new
  header gives 0 to 1750K and notes the F mobility, which the file does
  not describe. (The review's 1746K is the commonly quoted 1473C.)
- "Files for CaO taken from: .../mp-981.html": mp-981 is SrF2.

The cited COD 9009043 (Wyckoff 1963) has a=5.7996 Aa, the value of the
NBS powder pattern: H. E. Swanson et al., NBS Circular 539 vol. V (1955),
p. 67, a=5.7996 Aa at 26C, density 4.277 g/cm3 (the file has 4.2771). It
is a room temperature cell.

## Sources

- COD 9009043, 9016413 (CC0), mp-981 structure and phonon DOS (CC BY 4.0,
  Materials Project).
- phonondb mp-981 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/6b298c45-92b2-43ae-9ed0-b9cbb3dd23ae
- NIST-JANAF table F-102 (SrF2, crystal and liquid), Cp per mol of SrF2.
  The scanned table (Fourth Edition, 1998) gives the transition and
  melting data above. Cp below 300K is from the adiabatic calorimetry of
  Smith et al. (11 to 300K).
- H. E. Swanson et al., NBS Circular 539 vol. V (1955), p. 67.
- J. B. Forsyth, C. C. Wilson and T. M. Sabine, Acta Cryst. A45 (1989)
  244: Table 1 (B of Sr and F), in `input/forsyth1989_table1.csv`.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''
  --emax 0` unless noted): `'SRF2|SR-F2|SR F2|STRONTIUM.?FLUOR|FLUORITE'`,
  `'38-SR-CMP'`, `'38-SR-0|38-SR-CMP' --process 'N,TOT' --emax 10`. Only
  Sr metal and other Sr compounds: no SrF2 cross sections.

## Structure

Fluorite (Fm-3m), Sr at (0,0,0), F at (1/4,1/4,1/4), a=5.7996 Aa. Both
sites are cubic (m-3m and -43m), so no uij. mp-981 (a=5.7986) agrees
(Bragg cross sections 0.06% apart on average). COD 9016413 (natural
strontiofluorite, a=5.713 Aa, with other cations) is not compatible (6.1%)
and not listed:

![Structures compared](results/plots/structures.svg)

## Dynamics

The VDOS curves of the file (phonondb of 2018 with OCLIMAX, by K. Ramic)
agree with those of the later phonondb entry (NIMS, retrieved
2026-12-13), analysed with phonopy
(`scripts/phonons.py`, mesh 25x25x25, no imaginary modes):

| | msd at 293K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Sr | 0.00702 | 0.00696 | 0.00671 Aa^2 | 17.94 | 18.20 meV |
| F | 0.01019 | 0.01029 | 0.01004 Aa^2 | 30.47 | 30.65 meV |

The phonopy column (mesh 25x25x25) is not converged: extrapolated in
1/mesh (40 to 60) it gives Sr 0.00694, F 0.01027 Aa^2, so the file is
+1.2% (Sr) and -0.8% (F).

![VDOS](results/plots/vdos.svg)

![msd](results/plots/msd.svg)

Measured displacements: Forsyth et al. 1989 (time of flight neutron
diffraction on a single crystal, SXD at ISIS, room temperature, taken as
293K) refined B of Sr = 0.539(30) Aa^2 (Table 1, harmonic refinement N,
kept in the anharmonic one), so a msd B/(8 pi^2) of 0.00683(38) Aa^2.
The file gives 0.00702 Aa^2 (+2.8%), the phonondb curves 0.00696 Aa^2
(+2.0%), both within the 5.6% uncertainty. The refinement used only 16
reflections (hhl with |h|+|k|+|l| = 4n+-1, chosen to see the anharmonicity
of F), corrected for extinction, and B of F was fixed at 0.732 Aa^2
(0.00927 Aa^2), the value of a refinement of a full equatorial data set of
the same instrument (Forsyth and Wilson 1988, a laboratory report "in
preparation", not found). The file is 9.8% and phonondb 11.0% above that
value, which is not used on the validation page, as it is fixed in the
paper read and its source has no uncertainty or details. Both points are
in the plot above (the F value as an open circle). The curves are kept.
`output/SrF2_sg225_StrontiumFluoride_phonondb.ncmat` has the phonondb
curves instead, for comparison.

## Validation

Heat capacity: Cv per mol of atoms against Cp of NIST-JANAF (divided by
3). At 100, 200 and 298K the file is +2.7%, -1.0% and -2.8% off, the
phonondb curves +1.9%, -1.3% and -3.0%. Above, the difference grows with
Cp-Cv, anharmonicity and the F mobility:

![Heat capacity](results/plots/heatcapacity.svg)

No measured cross sections (EXFOR). The file at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity against NIST-JANAF F-102
up to 300K (where Cp - Cv exceeds the differences between the candidates)
and of the entropy up to 1000K (below the rise of Cp towards the
superionic transition), of the msd of Sr against B of Forsyth et al. 1989
at room temperature, and of the phonon spectra, with the phonondb
variant as an extra data file, and the summary of `results/summary.md`.

## Open issues

- Only one measured displacement (Sr at room temperature) and no measured
  cross sections to check the dynamics beyond the heat capacity. The B
  of F of Forsyth and Wilson 1988 (an unpublished laboratory report) is
  known only as quoted by Forsyth et al. 1989.

## References

- R. W. G. Wyckoff, Crystal Structures vol. 1, 2nd ed. (1963), COD 9009043.
- H. E. Swanson et al., NBS Circular 539 vol. V (1955), p. 67.
- J. B. Forsyth, C. C. Wilson and T. M. Sabine, Acta Cryst. A45 (1989) 244,
  https://doi.org/10.1107/S0108767388011353
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data Monograph 9 (1998), table F-102.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-981,
  https://mdr.nims.go.jp/datasets/6b298c45-92b2-43ae-9ed0-b9cbb3dd23ae
