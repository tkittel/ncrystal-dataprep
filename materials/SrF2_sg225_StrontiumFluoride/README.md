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
  heat capacities, the heat capacity measured from 2 to 40K by Collocott
  and Collins 1983 and the displacements measured by Forsyth et al. 1989
  (Sr) and Cooper and Rouse 1971 (Sr and F): kept, with a header note that they are too soft at low energies
  (Cv 4 to 14% above Cp from 14 to 40K). The phonondb curves are 10% too
  soft from 2 to 30K. Neither is clearly better: question in `open.json`.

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
- M. J. Cooper and K. D. Rouse, Acta Cryst. A27 (1971) 622: Table 12
  (p. 628, SrF2 column), neutron diffraction on single crystals at room
  temperature refined with anharmonic temperature factors, B of Sr
  0.567(11) and of F 0.846(13) Aa^2, with the potential coefficients, in
  `input/cooper1971_table12_srf2.csv`. The sd of alpha_M is printed 0.11
  in Table 8 (p. 626) and 0.011 in Table 12.
- S. J. Collocott and J. G. Collins, J. Phys. C: Solid State Phys. 16
  (1983) 6179: Table 1 (smoothed Cp of SrF2, 2 to 40K), Table 2
  (coefficients of its polynomial) and the Debye temperatures at 0K of the
  text (p. 6180), in `input/collocott1983_*_srf2.csv`. The transcribed
  tables (Forsyth et al. and Cooper and Rouse too) are written by
  `scripts/fetch.py`.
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
in the plot above (the F value as an open circle).

Cooper and Rouse 1971 (neutron diffraction on a sphere and a cylinder of
SrF2 at room temperature, taken as 293K, refined with anharmonic
temperature factors, Table 12) give B of Sr 0.567(11) and of F 0.846(13)
Aa^2, msd 0.00718(14) and 0.01071(16) Aa^2. The file is 2.3% (Sr) and
5.0% (F) below them, the phonondb curves 3.1% and 4.0%. Their B of Sr
agrees with that of Forsyth et al. within the uncertainties (5% apart),
their B of F is 16% above the value Forsyth et al. fixed. The harmonic
part of the refined temperature factor still holds the thermal expansion
of the lattice, which the harmonic curves lack (for BaF2 the values of
Cooper et al. 1968 at 293K are 3% above harmonic curves that agree with
the recommended values of Butt et al. 1993), so curves a few per cent
below these values at room temperature are expected. Despite their excess
heat capacity from 14 to 40K, neither set of curves has too large
displacements at room temperature. The curves are kept.
`output/SrF2_sg225_StrontiumFluoride_phonondb.ncmat` has the phonondb
curves instead, for comparison.

### Heat capacity below 40K

Collocott and Collins 1983 measured Cp of optical quality single crystals
(Harshaw Chemicals, 43.439 g) from 1.7 to 40K by adiabatic heat pulse
calorimetry, with an overall inaccuracy below 0.5% (p. 6180). The measured
points are only in figures. Their Table 1 gives smoothed values from 2 to
40K from a seven-term polynomial (Table 2, rms deviation of the points
0.53%), per mol of SrF2 (divided by 3 here). Their Debye temperature at 0K
is 381.7(1.0)K per mol of atoms (379.1K from the elastic constants of
Gerlich 1964). Table 1 agrees with the polynomial within its rounding,
except 0.0550 J/(K mol) at 8K (polynomial 0.05478, 0.4%). From 25 to 40K
the Debye temperature of the smoothed values rises from 353 to 361K and
falls back to 359K, a wiggle of the polynomial near the end of its range
(the figures show the points only up to 20K). Smith et al., the
calorimetry behind NIST-JANAF below 300K, agree within about 2% above 30K
but are about 25% higher at 11K (Collocott and Collins, p. 6180).

![Collocott and Collins 1983](results/plots/collocott.svg)

theta0: Debye temperature at 0K of the curves as NCrystal extends them
(E^2 below their first point), from Cv/T^3 at 1K. Cv: mean of Cv/Cp - 1
over the rows of Table 1 in each range (ends included). S: harmonic
entropy against that of the rows (T^3 law below 2K,
`compare.entropy_of_cp`):

| VDOS | theta0 | Cv 2-5K | 5-10K | 10-20K | 20-30K | 30-40K | S 10K | S 20K | S 40K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| measured | 381.7(1.0)K | | | | | | | | |
| NCrystal 4.4.6 (`results/`) | 379.2K | +1.8% | +0.7% | +5.4% | +12.4% | +9.8% | +0.6% | +6.1% | +10.6% |
| phonondb (`output/`) | 369.8K | +9.9% | +10.0% | +11.1% | +10.3% | +6.2% | +10.1% | +11.1% | +8.3% |

Cp - Cv is negligible below 40K (it goes as T beta^2, and the expansion
coefficient beta falls like Cv at low temperatures), so a Cv above Cp
means too many low energy modes. Both curves are too soft, far beyond the
0.5% of the measurements. The curves of NCrystal 4.4.6 start at 7.25 meV:
below about 12K their Cv comes from the E^2 extension below that point,
whose Debye temperature (379K) happens to be close to the measured one,
while from 14 to 40K they are 4 to 14% above Cp. The phonondb curves (from
2 meV, at a cell 0.6% below the measured one) are 10% above Cp from 2 to
30K: their acoustic branches are too soft. At 100K both are still above
the Cp of NIST-JANAF (+2.7% and +1.9%, see Validation). So the curves of
NCrystal 4.4.6 are better below 12K, those of phonondb by 1 to 4% from 20
to 40K and by 0.8% at 100K, and their msd at 293K differ by 1%. Neither is
clearly better: the curves of NCrystal 4.4.6 are kept, with a header note
on their heat capacity, and the choice is a question in `open.json`. The
earlier conclusion that the curves agree with the heat capacity rested on
NIST-JANAF from 100K only.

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
and from 2 to 40K against the smoothed Cp of Collocott and Collins 1983,
and of the entropy up to 1000K (below the rise of Cp towards the
superionic transition), of the msd of Sr against B of Forsyth et al. 1989
and of Cooper and Rouse 1971 and of F against Cooper and Rouse, at room
temperature, and of the phonon spectra, with the phonondb
variant as an extra data file, and the summary of `results/summary.md`.

## Open issues

- VDOS curves of NCrystal 4.4.6 or of phonondb (question in `open.json`):
  both are too soft below 40K and at 100K, neither is clearly better.

- Measured displacements only at room temperature, and no measured cross
  sections to check the dynamics beyond the heat capacity. The B of F of
  Forsyth and Wilson 1988 (an unpublished laboratory report) is known only
  as quoted by Forsyth et al. 1989.

## References

- R. W. G. Wyckoff, Crystal Structures vol. 1, 2nd ed. (1963), COD 9009043.
- H. E. Swanson et al., NBS Circular 539 vol. V (1955), p. 67.
- J. B. Forsyth, C. C. Wilson and T. M. Sabine, Acta Cryst. A45 (1989) 244,
  https://doi.org/10.1107/S0108767388011353
- M. J. Cooper and K. D. Rouse, Acta Cryst. A27 (1971) 622,
  https://doi.org/10.1107/S0567739471001360
- S. J. Collocott and J. G. Collins, J. Phys. C: Solid State Phys. 16
  (1983) 6179, https://doi.org/10.1088/0022-3719/16/32/010
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data Monograph 9 (1998), table F-102.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-981,
  https://mdr.nims.go.jp/datasets/6b298c45-92b2-43ae-9ed0-b9cbb3dd23ae
