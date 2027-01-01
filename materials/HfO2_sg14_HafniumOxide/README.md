# HfO2_sg14_HafniumOxide

## Summary

- **Cell, positions and citation replaced**: the file of NCrystal 4.4.6
  cited Whittle et al. 2006 (COD 1528988), a study of cesium tungstate
  pyrochlores in which HfO2 is a by-phase. Its positions are those of the
  X-ray powder refinement of Hann et al. 1985, with a cell whose b is
  0.26% longer than in other work. `results/HfO2_sg14_HafniumOxide.ncmat`
  has the single-crystal cell of Ruh and Corfield 1970 (COD 9013470):
  a=5.1156, b=5.1722, c=5.2948 Aa, beta=99.18 (P2_1/c, 14:b1), which
  equals Hann's within 0.08%, and the positions of the combined neutron
  and synchrotron X-ray refinement of Pathak et al. 2020 at 295K (O1 0.045
  Aa from Hann's). Density from 10.1034 to 10.1090 g/cm3 (Robie and
  Hemingway 1995: 10.110). Bragg cross sections change by 1.1% on average
  (0.71% from the positions alone).
- **uij added** for all 3 sites (Hf anisotropy 0.13, O1 1.20, O2 0.24),
  shapes at 293K from the PBEsol calculation of phonondb (mp-352).
- **Header**: phase range (to about 2050K, where it turns tetragonal,
  instead of "0 to 1400 K"), note on the absorption of Hf, compatible
  entries, dead phonondb address, tool name and OCLIMAX authors fixed.
- **VDOS of phonondb mp-352 proposed**
  (`output/HfO2_sg14_HafniumOxide.ncmat`): against the heat capacity
  measured by Zhou et al. 2011 (2 to 303K, NIST TRC ThermoML archive), the
  harmonic Cv of the curves of NCrystal 4.4.6 is 27.8%, 11.7% and 3.5%
  above Cp at 20, 50 and 100K, that of phonondb 3.2%, 2.2% and -0.2%
  (accuracy 1% stated by Zhou et al., 1.6 to 2.0% at 95% by NIST TRC). Entropy at 298.15K: phonondb -0.3%,
  NCrystal 4.4.6 +2.8% from Zhou et al. (56.15 J/(K mol)). The adiabatic
  calorimetry of Todd 1953 is 4 to 9% above the Cp of Zhou et al. from 52
  to 296K, and his entropy at 298.16K (59.33 J/(K mol), the value of Robie
  and Hemingway 1995) 5.7% higher: Zhou et al. are preferred (see
  Dynamics). `results/` keeps the curves of
  NCrystal 4.4.6, with a header note that they are too soft at low
  energies, until the maintainer decides.
- **For the maintainer**: the VDOS curves (see Dynamics), and the cell.
  Pathak et al. give a cell with a 0.2% smaller volume than Ruh, Hann and
  Adams (who agree within 0.05%). Ruh's is kept. With Pathak's the Bragg
  cross sections would change by 0.28%. See Structure.

## Review of the existing file

| Source | a, b, c [Aa], beta | V [Aa^3] | Density | Hf-O [Aa] | Bragg, mean diff. to `results/` without uij |
| --- | --- | --- | --- | --- | --- |
| `results/` without uij (Ruh's cell, Pathak's positions) | 5.1156 5.1722 5.2948 99.18 | 138.30 | 10.109 | 2.021-2.236 | |
| COD 1528988 (Whittle et al. 2006), NCrystal 4.4.6 | 5.118 5.1857 5.2841 99.352 | 138.38 | 10.103 | 2.034-2.248 | 0.99% |
| Ruh's cell, Hann's positions | 5.1156 5.1722 5.2948 99.18 | 138.30 | 10.109 | 2.030-2.251 | 0.71% |
| Pathak et al. 2020 (cell and positions) | 5.11447 5.16819 5.29000 99.2109 | 138.03 | 10.129 | 2.020-2.234 | 0.28% |
| COD 9013470 (Ruh and Corfield 1970, single crystal) | 5.1156 5.1722 5.2948 99.18 | 138.30 | 10.109 | 2.032-2.253 | 2.02% |
| Ruh's cell, positions of phonondb | 5.1156 5.1722 5.2948 99.18 | 138.30 | 10.109 | 2.041-2.242 | 0.98% |
| COD 4001331 (Henderson et al. 2007) | 5.1501 5.1852 5.3418 98.948 | 140.91 | 9.922 | 1.981-2.257 | 2.44% |
| mp-352 (relaxed) | 5.0942 5.1506 5.2762 99.559 | 136.52 | 10.241 | 2.030-2.238 | 1.56% |
| phonondb mp-352 (PBEsol) | 5.0773 5.1571 5.2453 99.641 | 135.40 | | | |
| `results/` | 5.1156 5.1722 5.2948 99.18 | 138.30 | 10.109 | 2.021-2.236 | 0.26% |

Hann et al. 1985 (as quoted in Table 1 of Pathak et al. 2020):
a=5.1170, b=5.1754, c=5.2915 Aa, beta=99.216, Hf (0.2755, 0.0397,
0.2080), O1 (0.0742, 0.3316, 0.3467), O2 (0.4487, 0.7581, 0.4801). COD
1528988 has the same positions, so Whittle et al. apparently took them
from the literature and refined only the cell of their by-phase. COD
4001331 is again a by-phase (of Bi2Hf2O7), with a 1.9% larger cell. It
is not listed as compatible.

The phase range "0 to 1400 K" of NCrystal 4.4.6 has no clear basis:
monoclinic HfO2 turns tetragonal at about 2050K on heating (Wang et al.
2006 give an equilibrium temperature of 2052K for the martensitic
transition).

## Sources

- COD 9013470: R. Ruh, P. W. R. Corfield, J. Am. Ceram. Soc. 53, 126
  (1970), single crystal. Cell used. One overall Uiso (0.0057 Aa^2).
- S. Pathak et al., Acta Cryst. C 76, 1034 (2020): Rietveld refinements
  at 295K of synchrotron X-ray (0.5007 Aa) and neutron (1.48 Aa) powder
  data, separately and combined (Table 2). Positions of the combined
  refinement used. Uiso per site, compared. Its cell (from the
  synchrotron data) is compared. Hf occupancy 0.9979(17) (Zr impurity),
  ignored.
- COD 1528988: K. R. Whittle et al., J. Solid State Chem. 179, 512
  (2006). Cited by NCrystal 4.4.6, compared.
- R. E. Hann, P. R. Suitch, J. L. Pentecost, J. Am. Ceram. Soc. 68,
  C-285 (1985): not read, values from Table 1 of
  Pathak et al. 2020 (and Zhao and Vanderbilt 2002). Compared.
- COD 4001331: S. J. Henderson et al., Chem. Mater. 19, 1712 (2007).
  Compared.
- mp-352 (CC BY 4.0): CIF and phonon DOS.
- phonondb mp-352 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/cf4daeab-4022-461b-927b-d8a2b08666d9.
  Mesh 17x17x15, no imaginary modes. Same setting as the CIF entries
  (checked by the positions).
- Robie and Hemingway 1995: S at 298.15K (59.3(4) J/(K mol), from
  Pankratz 1982, the value of Todd 1953) and molar volume (20.82 cm3).
  NIST-JANAF has no HfO2 table.
- S. S. Todd, J. Am. Chem. Soc. 75 (1953) 3035: adiabatic calorimetry of
  339.96 g of HfO2 from the Bureau of Mines (1.66% ZrO2 and 0.37% other
  impurities, results corrected for the ZrO2 with the data of Kelley,
  0.09 to 0.99% of Cp). Cp at 29 points from 52.47 to 296.34K and at
  298.16K from the smooth curve (Table I, p. 3036, cal/(deg mol), 1 cal =
  4.1840 J), and S(298.16K) = 14.18(10) cal/(deg mol) = 59.33(42) J/(K
  mol), of which 0.89 cal (3.72 J) extrapolated from 0 to 51K with D(266/T)
  + E(479/T) + E(794/T) and 13.29 cal (55.61 J) integrated from 51 to
  298.16K (Table II). Transcribed into `input/todd1953_table1_hfo2.csv`
  and `..._table2.csv` (written by `scripts/fetch.py`), rows checked
  against the page. Our integration of his Cp (monotone cubic in ln T,
  from 52.47K with Cp(52.47K) below) gives 55.62 J/(K mol) from 51 to
  298.16K, as printed. No uncertainty of the single points is given.
- Zhou et al. 2011 (ThermoML archive of NIST TRC, `input/zhou2011_thermoml.json`):
  Cp from 1.92 to 302.5K (59 measured points), smoothed Cp, enthalpy and
  entropy from 2 to 298.15K, with uncertainties evaluated by NIST TRC.
  Used, and checked against the publication (Tables 1 and 3). The
  publication states an accuracy of 5% below 20K and 1% above (p. 972),
  S(298.15K) = 56.15(57) J/(K mol), and fits gamma T + B3 T^3 + B5 T^5 to
  Cp below 7.5K (Table 2, p. 971). It also quotes alpha = 4.4e-6/K and
  B = 233.1 GPa at room temperature (p. 972), and compares with the high
  temperature enthalpies of Orr 1953 (p. 971). Other
  measurements searched (Crossref, OpenAlex, the works citing Zhou et
  al.): below 300K only Todd 1953 (see Dynamics). Above 300K
  the high temperature enthalpies of Orr 1953 (not held): the heat
  capacity plot ends with the data of Zhou et al.
- EXFOR: total cross sections of natural Hf metal, Joki et al. 1961
  (11635007, 0.04-3.5 eV) and Moore 1961 (12083004, 0.6 meV-0.14 eV),
  for the absorption. No HfO2 data: searched (all processes, all
  energies) for `HFO2|HF-O2|HAFNI` (210 subentries, Hf isotopes and
  resonances. Vertebny et al. 1975 measured Hf isotopes in oxide form) and
  for `72-HF-CMP` and `8-O-CMP` (none).

## Structure

Ruh's cell with the positions of the combined refinement of Pathak et
al. 2020 (Hf 0.27490 0.04019 0.20838, O1 0.0670 0.3273 0.3428, O2
0.4512 0.7558 0.4840):

![Structures compared](results/plots/structures.svg)

The sets of positions differ mostly for O1 (in Ruh's cell):

| Positions | Hf | O1 | O2 (distance to Pathak's combined, Aa) |
| --- | --- | --- | --- |
| Pathak et al. 2020, neutron only | 0.003 | 0.005 | 0.005 |
| Hann et al. 1985 (X-ray powder) | 0.005 | 0.045 | 0.025 |
| phonondb (PBEsol) | 0.019 | 0.060 | 0.028 |
| Ruh and Corfield 1970 | 0.008 | 0.119 | 0.054 |

Pathak's O positions come from neutron data (uncertainties about 0.002
Aa, against about 0.01 Aa for Hann's X-ray powder data), and its neutron
and combined refinements agree within 0.005 Aa. They are therefore used.
Hann's O1 is off along +a, +b and +c (0.037, 0.022, 0.021 Aa), DFT's
mainly along +b (0.023, 0.054, -0.013 Aa). The DFT offset is in the
direction found for ZrO2 against the neutron data of Howard et al. 1988
(see ZrO2_sg14_Zirconia), but Hann's positions are not the neutron ones
either (O1 0.045 Aa off, DFT 0.060 Aa).

The cell is kept: Ruh's (138.30 Aa^3), Hann's (138.32) and that of the
synchrotron powder data of Adams et al. 1991 (138.36, Table 1 of Pathak
et al.) agree within 0.05% in volume, while Pathak's is 0.2% smaller
(138.03), with a, b, c shorter by 0.02, 0.08 and 0.09%. Pathak et al.
quote 138.00(16) Aa^3 of Al-Khatatbeh et al. 2010 in support, and 138.04
for Ruh and Corfield (whose cell gives 138.30). With Pathak's
cell and positions, the Bragg cross sections would change by 0.28% and
the density by +0.2% (10.129 g/cm3).

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K, as eigenvalues (msd per principal axis):

| Site | msd per axis | Anisotropy |
| --- | --- | --- |
| Hf | 0.00239 0.00251 0.00273 | 0.13 |
| O1 | 0.00300 0.00387 0.00954 | 1.20 |
| O2 | 0.00345 0.00432 0.00441 | 0.24 |

They change the Bragg cross section by 0.26% on average.
`compare.check_uij` (d>0.8 Aa, 513 hkl) agrees to 1e-13. Negating the
off-diagonal uij of O gives deviations of 0.86.

## Dynamics

| | NCrystal 4.4.6 | phonondb curve | phonopy | MP | measured |
| --- | --- | --- | --- | --- | --- |
| msd Hf at 293K [Aa^2] | 0.00296 | 0.00263 | 0.00255 | | 0.0066 (Uiso, 295K) |
| msd O at 293K [Aa^2] | 0.00527 | 0.00485 | 0.00476 | | 0.0087 (mean Uiso, 295K) |
| mean energy Hf, O [meV] | 20.3, 57.3 | 21.1, 58.1 | | | |
| S at 298.15K [J/(K mol HfO2)] | 57.70 | 55.96 | | 56.08 | 56.15 (Zhou), 59.3 (R&H) |

The curves of NCrystal 4.4.6 (phonondb of 2018 and OCLIMAX, by K. Ramic,
grid from 6.75 meV with E^2 below) against the later phonondb entry
(analysed with phonopy, `scripts/phonons.py`, no imaginary modes,
proposed) and the total DOS of the Materials Project:

![VDOS](results/plots/vdos.svg)

### Heat capacity and entropy

Zhou et al. 2011 measured Cp of a commercial powder (99.95%, purity
stated by the supplier) by relaxation calorimetry (PPMS) from 1.92 to
302.5K (59 points), and give smoothed Cp, enthalpy and entropy from 2 to
298.15K. All come from the ThermoML archive of NIST TRC, with expanded
uncertainties (95%) evaluated there: 10% below 20K and 2% above for Cp,
3% for the entropy above 30K. Zhou et al. state an accuracy of 5% below
20K and 1% above (p. 972), and 56.15(57) J/(K mol) for S(298.15K). The
plots and tables use the uncertainties of NIST TRC. The harmonic Cv of the curves against the
measured Cp, Cv/Cp-1 at the measured points with the uncertainty of Cp,
and the entropy against the smoothed one (squares: against Robie and
Hemingway at 298.15K), per mol of atoms:

![Zhou et al. 2011](results/plots/zhou.svg)

| T [K] | Cv/Cp-1, phonondb | NCrystal 4.4.6 | MP | uncertainty | S/S-1, phonondb | NCrystal 4.4.6 | MP | uncertainty |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 | -15.3% | +16.9% | -1.2% | 10.2% | -23.5% | +5.9% | -13.2% | 15.3% |
| 10 | -4.8% | +26.5% | +3.6% | 9.8% | -11.3% | +20.1% | -0.6% | 14.3% |
| 20 | +3.2% | +27.8% | +6.5% | 1.6% | -2.0% | +25.2% | +3.1% | 5.3% |
| 30 | +3.6% | +20.9% | +5.4% | 2.2% | +2.7% | +24.9% | +5.8% | 2.8% |
| 50 | +2.2% | +11.7% | +3.0% | 1.9% | +2.7% | +17.3% | +4.2% | 2.9% |
| 100 | -0.2% | +3.5% | +0.1% | 2.0% | +1.3% | +9.2% | +2.0% | 3.0% |
| 150 | -0.6% | +1.5% | -0.5% | 2.0% | +0.5% | +5.9% | +0.9% | 3.0% |
| 200 | -0.4% | +1.1% | -0.3% | 2.0% | +0.2% | +4.5% | +0.5% | 3.0% |
| 250 | -1.2% | -0.2% | -1.2% | 2.0% | -0.0% | +3.6% | +0.2% | 3.0% |
| 298.15 | -2.4% | -1.7% | -2.4% | 2.0% | -0.3% | +2.8% | -0.1% | 3.0% |

Against the smoothed values (data sets 2 and 4). The mean Cv/Cp-1 over
the measured points:

| Range [K] | points | phonondb | NCrystal 4.4.6 | MP | mean uncertainty |
| --- | --- | --- | --- | --- | --- |
| 1.9-5 | 10 | -25.3% | +3.7% | -16.8% | 11.8% |
| 5-10 | 7 | -10.3% | +21.7% | +1.5% | 10.0% |
| 10-20 | 6 | -1.0% | +27.2% | +4.3% | 10.0% |
| 20-30 | 4 | +3.5% | +25.0% | +6.1% | 2.0% |
| 30-60 | 7 | +2.7% | +14.5% | +3.8% | 2.0% |
| 60-100 | 4 | +0.6% | +6.0% | +1.1% | 2.0% |
| 100-150 | 5 | -0.4% | +2.5% | -0.2% | 2.0% |
| 150-200 | 5 | -0.3% | +1.5% | -0.2% | 2.0% |
| 200-250 | 5 | -0.9% | +0.3% | -0.9% | 2.0% |
| 250-303 | 6 | -1.9% | -1.0% | -1.8% | 2.0% |

The curves of NCrystal 4.4.6 are far too soft at low energies: from 5 to
60K their Cv is 14 to 27% above the measured Cp, five to ten times the
uncertainty of NIST TRC. Their Hf curve starts at 6.75 meV, with 31.4% of
its weight from there to 15 meV against 23.5% for phonondb (5.8% below
10 meV against 5.2%, the E^2 extension included, `print_low_t` of
`scripts/plots.py`).

phonondb is too soft at low energies too, less so: its Cv is +3.5% and
+2.7% above the measured Cp on average from 20 to 30 and 30 to 60K,
beyond the 2% of NIST TRC and about three times the 1% that Zhou et al.
state. The Materials Project DOS is softer still (4 to 6%). Cv from 20 to
60K comes mostly from modes below 5 kT, so the excess is in phonons of
roughly 5 to 25 meV, not in the acoustic limit: the T^3 term of the fit of Zhou et al. gives a Debye
temperature at 0K of 456K, the E^2 extension of the phonondb curves 476K
(NCrystal 4.4.6: 427K). So the acoustic part of phonondb is, if anything,
4% too stiff at the lowest energies, and its Cv is below the measured Cp
below 10K: -25.3% from 1.9 to 5K and -10.3% from 5 to 10K (MP -16.8%
below 5K), beyond the 5% Zhou et al. state. Their fit below 7.5K has a
linear term, gamma = 7.9e-5 J/(K^2 mol HfO2), which they call close to
zero for an insulator (p. 971): it is 25% of Cp at 1.92K, 4.5% at 5.17K
and 1.4% at 9.77K. Against Cp less this term phonondb is still -12.8% and
-7.8% in the same ranges, so most of the deficit is a misfit of the
acoustic slopes, which below about 5K is that of the E^2 extension below
the grid start (2 meV). In absolute terms it is tiny: Cp is below 0.06 J/(K mol HfO2) below 10K.

Cp - Cv = T V (3 alpha)^2 B, with alpha = 4.4e-6/K and B = 233.1 GPa at
room temperature as quoted by Zhou et al. (p. 972), is 0.085, 0.161 and
0.252 J/(K mol HfO2) at 100, 190 and 298.15K, 0.4% of Cp (an upper bound
below room temperature, where alpha is smaller). Zhou et al. give 0.003
J/(K mol) at 190K, which does not follow from their alpha and B (0.018
with alpha in place of 3 alpha). Below 100K Cp - Cv does not matter for
the decision, since a harmonic Cv above the measured Cp is wrong whatever
Cp - Cv is. From about 200K both Cv are below the measured Cp (-2.4% and
-1.7% at 298.15K), more than Cp - Cv (0.4%) explains, and the heat
capacity no longer tells the curves apart (they differ by 0.7% there).

### Entropy at 298.15K: Zhou et al. or Robie and Hemingway

Zhou et al. give S(298.15K) = 56.15 J/(K mol) (+-0.57 in the publication,
1.68 at 95% by NIST TRC). Robie and Hemingway 1995 give 59.3(4), 5.6%
higher, Todd 1953 59.33(42), 5.7% higher. Against Robie and Hemingway the
harmonic entropy of phonondb is
-5.6% and that of NCrystal 4.4.6 -2.7% (phonon energies 5.7% and 2.8% too
high), against Zhou et al. -0.3% and +2.8%. Why the two differ, and which
is better:

- **Sources.** Robie and Hemingway take the value from Pankratz, U.S.
  Bur. Mines Bull. 672 (1982) (their reference 319). It equals that of
  Todd 1953 (59.33), adiabatic calorimetry from 52 to 298K, with the
  part below 51K extrapolated. Todd 1953 was the only low temperature
  measurement before Zhou et al., so Pankratz and Robie and Hemingway are
  not independent of it, and both predate Zhou et al.
- **Zr content.** HfO2 usually holds some ZrO2 (Pathak et al. 2020 refine
  an Hf occupancy of 0.9979(17) for a commercial powder). It can not
  explain the difference: ZrO2 has S(298.15K) = 50.36 J/(K mol)
  (NIST-JANAF), so 1% ZrO2 lowers S by 0.06 to 0.09 J/(K mol), and
  going from 59.3 to 56.15 would need about 35% ZrO2 in Zhou's sample.
  Todd corrected his values for his 1.66% ZrO2 (by 0.09 to 0.99%), and
  uncorrected Zr would lower them, not raise them.
- **Both parts of Todd's entropy are high** (J/(K mol HfO2), from
  `scripts/plots.py`, Zhou et al. interpolated in their smoothed
  entropy):

  | | 0 to 51K | 51 to 298.15K | S(298.15K) |
  | --- | --- | --- | --- |
  | Todd 1953 | 3.72 (extrapolated) | 55.61 | 59.33(42) |
  | Zhou et al. 2011 | 3.26 | 52.89 | 56.15 |
  | phonondb mp-352 (proposed) | 3.34 | 52.61 | 55.96 |
  | NCrystal 4.4.6 | 3.81 | 53.89 | 57.70 |
  | Materials Project mp-352 | 3.39 | 52.69 | 56.08 |

  His Debye and Einstein extrapolation from 0 to 51K gives 14% more than
  Zhou et al. measured there, and his measured part from 51 to 298K is
  5.1% above theirs. So an extrapolation does not explain the
  difference, and his Cp itself is high: on average 8.8% above the
  smoothed Cp of Zhou et al. from 52 to 70K, 4.4 to 6.1% from 70 to
  150K and 4.5 to 5.3% from 150 to 296K (table below), two to four times
  the 2% that NIST TRC gives for Zhou et al. Todd gives no uncertainty of
  his points (his fit functions match them within 1.0% to 200K).
- **Consistency with ZrO2.** The same PBEsol calculation of phonondb gives
  for isostructural ZrO2 an entropy 2.0% above NIST-JANAF (51.35 against
  50.36 J/(K mol), see ZrO2_sg14_Zirconia), and for HfO2 0.3% below Zhou
  et al. and 5.6% below Robie and Hemingway. The ratio S(HfO2)/S(ZrO2) is
  1.090 in phonondb, 1.115 with Zhou et al. and 1.178 with Robie and
  Hemingway. The PBEsol cell of HfO2 is 2.1% below the measured volume,
  that of ZrO2 0.8%, which can make the HfO2 phonons relatively stiffer by
  1 to 3% (for Grueneisen parameters of 1 to 2, an assumption), lowering
  the entropy by 1.3 to 4%. This fits Zhou et al., not a value 5.6% higher.
  The curves made with OCLIMAX agree: +5.3% against NIST-JANAF for ZrO2,
  +2.8% against Zhou et al. for HfO2 (-2.7% against Robie and Hemingway).
- **High temperatures.** Zhou et al. extrapolate the high temperature
  enthalpies of Orr 1953 to 298.15K (p. 971, Fig. 2): Todd's Cp is 1.80%
  above that extrapolation and theirs 2.11% below it. Orr measured the
  same material as Todd. So near room temperature the true Cp may lie
  between the two calorimetries. Orr says nothing below 298K, where the
  entropy comes from, and below 100K phonondb and the Materials Project
  are much closer to Zhou et al. than to Todd.
- **Sample.** Zhou et al. coarsened their powder at 1500C to remove
  adsorbed water (p. 971). Todd does not describe a heat treatment of his
  (the Bureau of Mines material of Orr, p. 3035). Adsorbed water is one
  possible cause of his excess, not shown.
- **Assessments.** NIST-JANAF has no HfO2 table, the OECD-NEA review
  series has no hafnium volume, and the review of Konings et al. 2014 covers
  only lanthanide and actinide oxides. Low et al. 2021 (Calphad) quote both
  values and prefer neither: their quasi-harmonic PBEsol calculation gives
  57.7. The assessment of Park and Jung 2026 (J. Am. Ceram. Soc.) was not
  read.

So Zhou et al. are the better reference: measured down to 2K, with no
extrapolation, a stated purity and published uncertainties, and
consistent with the same calculation for ZrO2. Robie and Hemingway rest on
Todd 1953 alone. Why Todd's Cp is 4 to 9% high is not known (adsorbed
water is possible, see above).

**Heat capacity of Todd 1953.** Cp/Cp(Zhou et al., smoothed) - 1 and the
harmonic Cv of the curves against Todd's Cp, per range of his points
(mean, and range):

| T [K] | points | Todd / Zhou - 1 | uncertainty of Zhou | phonondb | NCrystal 4.4.6 | MP |
| --- | --- | --- | --- | --- | --- | --- |
| 52-70 | 4 | +8.8% (+8.5 to +9.9) | 1.9% | -6.2% | +1.0% | -5.6% |
| 70-95 | 5 | +6.1% (+4.5 to +7.8) | 2.0% | -5.1% | -0.3% | -4.7% |
| 95-150 | 5 | +4.4% (+4.2 to +4.5) | 2.0% | -4.6% | -2.0% | -4.5% |
| 150-200 | 5 | +5.2% (+4.9 to +5.4) | 2.0% | -5.3% | -3.7% | -5.3% |
| 200-250 | 5 | +5.3% (+5.0 to +5.5) | 2.0% | -5.7% | -4.6% | -5.7% |
| 250-296 | 5 | +4.5% (+4.2 to +4.7) | 2.0% | -6.1% | -5.4% | -6.1% |

![Todd 1953](results/plots/todd.svg)

All curves have Cv below Todd's Cp, which is allowed, so Todd rules out
none of them. Below 95K, where Cp - Cv is small, phonondb would be 5 to 6%
too stiff if Todd were right, and is 0.6 to 3% too soft against Zhou et
al. The curves of NCrystal 4.4.6 match Todd within 1% from 52 to 95K, but
they are 14 to 27% above Zhou et al. from 5 to 60K, where Todd has no
data.
Todd's data are on the validation page as a second data set (heat
capacity, and his entropy at 298.16K instead of that of Robie and
Hemingway, which is the same value).

### Displacements

![msd](results/plots/msd.svg)

Measured displacements at 295K are only Uiso from Rietveld refinements of
a strongly absorbing powder (Pathak et al. 2020, Table 2): combined Hf
0.0066(2), O1 0.0099(4), O2 0.0074(3) Aa^2, neutron only Hf 0.0063(21), O1
0.0090(5), O2 0.0073(4) Aa^2. These are 2.5 (Hf) and 1.8 (O) times the msd
of phonondb, 2.2 and 1.6 times those of NCrystal 4.4.6. Their synchrotron
values (Hf 0.0049(7)) and those of earlier X-ray work (Hann: Hf 0.0006, O
0.005-0.010, Ruh: one overall 0.0057 Aa^2) scatter widely, so they do not
decide between the curves. The larger msd of NCrystal 4.4.6 (Hf +13%, O
+9%) come from the low energy modes that the heat capacity shows to be too
soft.

### Choice

phonondb mp-352 is proposed (`output/HfO2_sg14_HafniumOxide.ncmat`): its
heat capacity from 10 to 300K and its entropy up to room temperature agree
with Zhou et al. within about 3%, while the curves of NCrystal 4.4.6 are
14 to 27% above the measured Cp from 5 to 60K, far beyond the
uncertainties. They are better only against the entropy of Robie and
Hemingway, which Zhou et al. contradict. Neither candidate agrees with the
measured heat capacity within its uncertainty: phonondb is +2.7 to +3.5%
from 20 to 60K (accuracy 1% stated by Zhou et al., 2% by NIST TRC), and
-10 to -25% below 10K (5% and 10%), where Cp is tiny. No spliced or
adjusted curve is made: the misfits are small in the quantities that
matter for scattering (msd, cross sections below). The Materials Project DOS (no data file, total only) is close to
phonondb but softer. With phonondb the scattering cross section at
293.15K is 1.1 to 1.3% lower beyond the Bragg cut-off (8 to 12 Aa) and 3
to 5% lower without Bragg scattering at 1 to 2 Aa. The total cross section
of the polycrystal, dominated by the absorption of Hf, changes by less than
0.02%. `results/HfO2_sg14_HafniumOxide.ncmat` keeps the
curves of NCrystal 4.4.6, with a header note that they are too soft, until
the maintainer decides.

## Validation

No measured cross sections of HfO2 (EXFOR). The file of NCrystal 4.4.6,
the same with the quick fix and the proposed file at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Hf absorbs strongly (104.1 barn at 2200 m/s, against 9.9 barn free
scattering). NCrystal's 1/v absorption agrees with the total cross
section of Hf metal of Joki et al. within 4% from 0.04 to 0.1 eV, but the
measured values are 17% higher at 0.2 eV, 29% at 0.3 eV and 52% at 0.4
eV, in the wing of the 1.1 eV resonance of 177Hf. Moore's data are 7-13% below both. The header
notes this. The absorption physics is unchanged.

![Absorption](results/plots/absorption.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed data file as final: plots of the heat
capacity against all 59 measured points of Zhou et al. 2011 (1.92 to
302.5K) and the 29 of Todd 1953 (52 to 296K), of the
entropy against the smoothed entropy of Zhou et al. (5 to 298.15K) and
S(298.16K) of Todd 1953 (59.33(42) J/(K mol), the value Robie and
Hemingway 1995 give), of the msd of Hf and O against the Uiso of Pathak
et al. 2020 at 295K (combined refinement, and the neutron refinement on
request, with uncertainties, O the mean of O1 and O2), and of the phonon
spectra, and the
summary of `results/summary.md`. Not shown: the overall Uiso of Ruh and
Corfield (one constrained value for all atoms), and the total cross
sections of Hf metal (no data of the oxide). No measured Cp above 300K, no
phonon spectra.

## Open issues

- Cell of Ruh and Corfield (used) or of Pathak et al. 2020 (0.2% smaller
  volume), see Structure: for the maintainer.
- Hann et al. 1985 not read. Its positions are taken from COD 1528988 and
  checked against Table 1 of Pathak et al. 2020.
- At 77K and 20K NCrystal warns that the uij shape of O (O1:
  largest/smallest msd 3.17 at 293K) is only reproduced up to 2.77 and
  2.2 by the VDOS of `results/` (2.51 and 2.12 by that of the proposed
  file): the shapes are for 293K. Harmless, as for Y2SiO5.
- VDOS curves of NCrystal 4.4.6 or of phonondb mp-352 (proposed), and
  the entropy reference (Zhou et al. 2011 preferred to Todd 1953 and Robie
  and Hemingway 1995): for the maintainer.
- The Cp of Todd 1953 is 4 to 9% above that of Zhou et al. from 52 to
  296K, and his entropy at 298.16K 5.7%: the cause is not known (adsorbed
  water is possible). Both his extrapolated and his measured part are
  high. At 298.15K the extrapolation of Orr 1953 lies between them.
- phonondb is 2.7 to 3.5% above the measured Cp from 20 to 60K, about
  three times the accuracy stated by Zhou et al. The cause is not known
  (its PBEsol cell, 2.1% below the measured volume, would make the
  phonons stiffer, not softer). Below 10K it is 10 to 25%
  below, beyond their 5%, with its acoustic limit 4% too stiff (Debye
  temperature at 0K 476K against 456K).

## References

- R. Ruh, P. W. R. Corfield, J. Am. Ceram. Soc. 53, 126 (1970),
  https://doi.org/10.1111/j.1151-2916.1970.tb12052.x, COD 9013470.
- R. E. Hann, P. R. Suitch, J. L. Pentecost, J. Am. Ceram. Soc. 68, C-285
  (1985), https://doi.org/10.1111/j.1151-2916.1985.tb11534.x
- X. Zhao, D. Vanderbilt, Phys. Rev. B 65, 233106 (2002),
  https://doi.org/10.1103/PhysRevB.65.233106
- K. R. Whittle et al., J. Solid State Chem. 179, 512 (2006),
  https://doi.org/10.1016/j.jssc.2005.11.011, COD 1528988.
- S. J. Henderson et al., Chem. Mater. 19, 1712 (2007),
  https://doi.org/10.1021/cm062864a, COD 4001331.
- S. Pathak, P. Das, T. Das, G. Mandal, B. Joseph, M. Sahu, S. D. Kaushik,
  V. Siruguri, Acta Cryst. C 76, 1034 (2020),
  https://doi.org/10.1107/S2053229620013960
- D. M. Adams, S. Leonard, D. R. Russell, R. J. Cernik, J. Phys. Chem.
  Solids 52, 1181 (1991), https://doi.org/10.1016/0022-3697(91)90052-2,
  as quoted in Table 1 of Pathak et al. 2020.
- Y. Al-Khatatbeh et al., Phys. Rev. B 82, 144106 (2010),
  https://doi.org/10.1103/PhysRevB.82.144106, as quoted by Pathak et al.
  2020.
- C. Wang, M. Zinkevich, F. Aldinger, J. Am. Ceram. Soc. 89, 3751 (2006),
  https://doi.org/10.1111/j.1551-2916.2006.01286.x
- R. L. Orr, J. Am. Chem. Soc. 75, 1231 (1953),
  https://doi.org/10.1021/ja01101a065, not held, as quoted by Zhou et al.
  2011.
- R. A. Robie, B. S. Hemingway, U.S. Geol. Surv. Bull. 2131 (1995),
  https://doi.org/10.3133/b2131
- L. B. Pankratz, U.S. Bur. Mines Bull. 672 (1982), as cited by Robie and
  Hemingway 1995.
- S. S. Todd, J. Am. Chem. Soc. 75, 3035 (1953),
  https://doi.org/10.1021/ja01108a520
- W. Zhou, Q. Shi, B. F. Woodfield, A. Navrotsky, J. Chem. Thermodyn. 43,
  970 (2011), https://doi.org/10.1016/j.jct.2011.02.002, data from the
  ThermoML archive of NIST TRC.
- J. J. Low, N. H. Paulson, M. D'Mello, M. Stan, Calphad 72, 102210
  (2021), https://doi.org/10.1016/j.calphad.2020.102210
- R. J. M. Konings et al., J. Phys. Chem. Ref. Data 43, 013101 (2014),
  https://doi.org/10.1063/1.4825256
- S. Park, I.-H. Jung, J. Am. Ceram. Soc. 109 (2026),
  https://doi.org/10.1111/jace.71494, not read.
- E. G. Joki, J. E. Evans, R. R. Smith, Nucl. Sci. Eng. 11, 298 (1961),
  https://doi.org/10.13182/NSE61-A26007, EXFOR 11635007.
- W. E. Moore, Bull. Am. Phys. Soc. 6, 70 (1961), EXFOR 12083004.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-352,
  https://mdr.nims.go.jp/datasets/cf4daeab-4022-461b-927b-d8a2b08666d9
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
