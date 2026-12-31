# ZrO2_sg14_Zirconia

## Summary

- **Cell and citation replaced**: the file of NCrystal 4.4.6 cited Whittle
  et al. 2006 (COD 1528984), a study of cesium tungstate pyrochlores in
  which ZrO2 is a by-phase. Its positions are exactly those of the neutron
  refinement of Howard et al. 1988 (COD 9016714), with a slightly
  different cell. The proposed file has Howard's cell and positions and
  cites it: a=5.1505, b=5.2116, c=5.3173 Aa, beta=99.23 (P2_1/c, 14:b1).
  Volume +0.19%, density from 5.8203 to 5.8094 g/cm3. Bragg cross sections
  change by 0.34% on average.
- **uij added** for all 3 sites (Zr anisotropy 0.14, O1 1.24, O2 0.24),
  shapes at 293K from the PBEsol calculation of phonondb (mp-2858).
- **Header**: mineral name, phase range (to about 1440-1480K, was 1443K),
  compatible entries (Suzuki-Muresan et al. 2010 added), dead phonondb
  address, tool name and OCLIMAX authors fixed, note that the VDOS curves
  are too soft at low energies.
- **VDOS of phonondb mp-2858 proposed**
  (`output/ZrO2_sg14_Zirconia.ncmat`): against the heat capacity
  measured by Kelley 1944 (54.3 to 295K, as evaluated in NIST-JANAF), the
  harmonic Cv of the curves of NCrystal 4.4.6 is 13.0% and 9.1% above
  the Cp of Kelley's fit at 54.3 and 80K and 7.7% above that of
  NIST-JANAF at 100K, that of phonondb 2.3%, 2.6% and 2.9%.
  The entropy gained from 54.3 to 298.15K (the measured part) is 4.9% and
  2.2% above that of NIST-JANAF (uncertainty about 0.7%). `results/`
  keeps the curves of NCrystal 4.4.6, with a header note that they are
  too soft at low energies, until the maintainer decides.
- **For the maintainer**: the VDOS curves (see Dynamics).

## Review of the existing file

| Source | a, b, c [Aa], beta | V [Aa^3] | Density | Zr-O [Aa] | Bragg, mean diff. to COD 9016714 |
| --- | --- | --- | --- | --- | --- |
| COD 9016714 (Howard et al. 1988, neutron powder) | 5.1505 5.2116 5.3173 99.23 | 140.88 | 5.809 | 2.052-2.267 | |
| COD 1528984 (Whittle et al. 2006), NCrystal 4.4.6 | 5.1462 5.2082 5.3155 99.249 | 140.62 | 5.820 | 2.051-2.265 | 0.34% |
| COD 2300296 (Suzuki-Muresan et al. 2010, 298K) | 5.1477 5.2096 5.3164 99.215 | 140.73 | 5.816 | 2.037-2.261 | 0.57% |
| COD 9007485 (Smith and Newkirk 1965) | 5.145 5.2075 5.3107 99.23 | 140.49 | | | (refused) |
| mp-2858 (relaxed) | 5.154 5.2281 5.3297 99.437 | 141.67 | 5.777 | 2.056-2.264 | 0.79% |
| phonondb mp-2858 (PBEsol) | 5.1305 5.2157 5.2962 99.578 | 139.73 | | | |
| proposed file | 5.1505 5.2116 5.3173 99.23 | 140.88 | 5.809 | 2.052-2.267 | 0.32% (0.00% without uij) |

The review finding is confirmed: COD 1528984 has the positions of Howard
et al. to all digits, with a cell 0.19% smaller in volume, apparently
refined for a by-phase. Howard's refinement (high resolution neutron
powder data at room temperature) is the primary source, so its cell is
used too. The X-ray cells (Smith and Newkirk 1965, Suzuki-Muresan et al.
2010) and the molar volume of Robie and Hemingway 1995 (21.15 cm3, 140.5
Aa^3) are 0.1-0.3% smaller than Howard's: small, and within the spread
of the measurements. COD 9007485 cannot be loaded (U22 of Zr is
negative, see UPSTREAM_ERRORS.md), so it is not listed as compatible.

The phase range of NCrystal 4.4.6 (0 to 1443K, i.e. 1170C, a common value
for the start of the monoclinic to tetragonal transition on heating) is
close to the 1478K of NIST-JANAF (table O-052). The transition is
martensitic with a wide hysteresis (Wang et al. 2006 give an equilibrium
temperature of 1367K). The header of the proposed file says "about
1440-1480K".

## Sources

- COD 9016714: C. J. Howard, R. J. Hill, B. E. Reichert, Acta Cryst. B
  44, 116 (1988). Neutron powder, room temperature. Cell and positions
  used.
- COD 1528984: K. R. Whittle et al., J. Solid State Chem. 179, 512 (2006).
  File of NCrystal 4.4.6, compared.
- COD 2300296: T. Suzuki-Muresan et al., J. Appl. Cryst. 43, 1092
  (2010), X-ray powder, 298K. Compared.
- COD 9007485: D. K. Smith, H. W. Newkirk, Acta Cryst. 18, 983 (1965).
  Not loadable.
- Y. S. Touloukian, R. K. Kirby, R. E. Taylor and T. Y. R. Lee, Thermal
  Expansion: Nonmetallic Solids, Thermophysical Properties of Matter 13
  (IFI/Plenum, 1977): Table 95R (p. 451), recommended linear expansion of
  polycrystalline ZrO2 from 293 to 1400K only.
- mp-2858 (CC BY 4.0): CIF and phonon DOS.
- phonondb mp-2858 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/3e0ffbae-6aa5-4053-964b-f33279abc6db.
  Mesh 17x15x15, no imaginary modes. Same setting as Howard's (checked by
  the positions).
- NIST-JANAF table O-052 (4th edition, 1998, page 1769, evaluation of
  1965): Cp and S. Its text (read in the PDF of the oxygen volume at
  janaf.nist.gov) says that the values below 298.15K come from the
  adiabatic calorimetry of Kelley 1944 (54.3 to 295K), with the entropy
  at 54.3K (0.5507 cal/(K mol)) from the Debye and Einstein functions
  fitted by Kelley, D(345/T) + E(513/T) + E(861/T), and gives an
  uncertainty of 0.33 J/(K mol) for S(298.15K), none for Cp. Above 298K:
  the enthalpy measurements of Coughlin and King 1950.
- Kelley 1944 (not held, not open): the only measured heat capacity
  below 298K among the data used, through NIST-JANAF (Cp at 100 and
  200K) and the fit it quotes.
- Low temperature heat capacities not held (all paywalled, none in the
  ThermoML archive of NIST TRC, searched by DOI): Nevitt et al. 1990
  (2.75 to 350K), Shirakami et al. 1995 and Tojo et al. 1999 (low
  temperature adiabatic calorimetry). The ThermoML archive has only the high
  temperature calorimetry of Moriya and Navrotsky 2006 (from 970K).
- Inelastic neutron scattering: Li et al. 2015 measured the phonon DOS
  of monoclinic ZrO2 from 300 to 1373K (open access), only in figures.
  Not used.
- EXFOR: searched (all processes, all energies) for
  `ZRO2|ZR-O2|ZIRCONI.?OX|ZIRCONIA|BADDELEYITE` (106 subentries) and
  `40-ZR-CMP` (one, resonances of 93Zr). The thermal total cross sections
  found are for a ZrO2 single crystal (Harvey, EXFOR 13761009 and
  14225003), probably stabilised cubic zirconia (19.6 barn per formula
  unit at 1-5 eV, against 13.8 barn free atom, so the normalisation is
  unclear), and early data (Havens 1947, 12184025, and Dunning 1935, one
  point). None is used for validation.

## Structure

Howard's cell and positions (Zr 0.2754 0.0395 0.2083, O1 0.0700 0.3317
0.3447, O2 0.4496 0.7569 0.4792):

![Structures compared](results/plots/structures.svg)

The positions of phonondb (PBEsol), in Howard's cell, differ from
Howard's by 0.02 (Zr), 0.04 (O1) and 0.01 Aa (O2), which changes the
Bragg cross sections by 0.6%: measured positions are better here.

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K, as eigenvalues (msd per principal axis):

| Site | msd per axis | Anisotropy |
| --- | --- | --- |
| Zr | 0.00272 0.00281 0.00312 | 0.14 |
| O1 | 0.00329 0.00430 0.01095 | 1.24 |
| O2 | 0.00378 0.00468 0.00482 | 0.24 |

They change the Bragg cross section by 0.32% on average.
An independent sum over the sites and uij (d>0.8 Aa, 521 hkl) agrees to
7e-14. Negating the off-diagonal uij of O gives deviations of 1.5.

## Dynamics

| | NCrystal 4.4.6 | phonondb curve | phonopy | MP | measured |
| --- | --- | --- | --- | --- | --- |
| msd Zr at 293K [Aa^2] | 0.00332 | 0.00298 | 0.00288 | | 0.00418 (Howard, Uiso) |
| msd O at 293K [Aa^2] | 0.00598 | 0.00540 | 0.00530 | | 0.00640 (mean of O1, O2) |
| mean energy Zr, O [meV] | 27.8, 53.9 | 28.8, 54.8 | | | |
| S at 298.15K [J/(K mol atoms)] | 17.68 | 17.12 | | 17.13 | 16.79 (JANAF) |

The phonopy column uses a 17x15x15 mesh and is 2 to 3% low: converged it
is 0.00297 (Zr) and 0.00539 (O) Aa^2, so the file is 11 to 12% above.

The curves of NCrystal 4.4.6 (phonondb of 2018 and OCLIMAX, by K. Ramic,
grid from 8.25 meV for Zr and 9.75 meV for O, with E^2 below) against the
later phonondb entry (analysed with phonopy, `scripts/phonons.py`, no
imaginary modes, proposed) and the total DOS of the Materials Project:

![VDOS](results/plots/vdos.svg)

### Heat capacity and entropy

The only measured heat capacity below 298K among the data used is the
adiabatic calorimetry of Kelley 1944 (54.3 to 295K), through NIST-JANAF
O-052: its Cp at 100 and 200K, its entropy (from 54.3K measured, below
extrapolated with Kelley's fit, 2.30 J/(K mol) at 54.3K), and the Debye
and Einstein functions fitted by Kelley, D(345/T) + E(513/T) + E(861/T)
per mol of ZrO2, quoted in its text. The fit is within 0.1% of the Cp of
NIST-JANAF at 100 and 200K and 0.4% below it at 298.15K, so it stands for
the measurements from 54.3 to 100K (how closely it follows the single
measured points is not known: the paper is not held). NIST-JANAF gives
0.33 J/(K mol) (0.7%) as the uncertainty of S(298.15K), none for Cp.
HfO2, the usual impurity of zirconia, has a larger Cp at low temperatures
(Zhou et al. 2011: 7.7 J/(K mol) at 50K, against 5.0 from Kelley's fit
for ZrO2), so an Hf content of Kelley's sample would raise his Cp, not
lower it. The harmonic Cv of the curves against the fit (lines) and
NIST-JANAF (points), and the harmonic entropy against NIST-JANAF (points:
S(T), squares: S(T) - S(54.3K), the measured part), per mol of atoms:

![Kelley 1944](results/plots/kelley.svg)

| T [K] | Cv/Cp-1 against the fit, NCrystal 4.4.6 | phonondb | MP |
| --- | --- | --- | --- |
| 54.3 | +13.0% | +2.3% | +3.0% |
| 60 | +11.9% | +2.4% | +2.9% |
| 70 | +10.2% | +2.5% | +2.8% |
| 80 | +9.1% | +2.6% | +2.8% |
| 100 | +7.5% | +2.8% | +2.8% |
| 150 | +5.3% | +2.7% | +2.7% |
| 200 | +3.7% | +2.1% | +2.0% |
| 250 | +2.6% | +1.5% | +1.4% |
| 295 | +1.9% | +1.1% | +1.0% |

Against NIST-JANAF (NCrystal 4.4.6, phonondb, MP):

| T [K] | Cv/Cp-1 | S/S-1 | (S-S(54.3K))/(S-S(54.3K))-1 |
| --- | --- | --- | --- |
| 100 | +7.7%, +2.9%, +3.0% | +10.1%, +1.1%, +1.8% | +9.2%, +2.4%, +2.6% |
| 200 | +3.8%, +2.2%, +2.1% | +6.9%, +2.2%, +2.4% | +6.4%, +2.6%, +2.7% |
| 298.15 | +1.4%, +0.6%, +0.6% | +5.3%, +2.0%, +2.1% | +4.9%, +2.2%, +2.2% |

The curves of NCrystal 4.4.6 are too soft at low energies: from 54 to
100K their Cv is 7.5 to 13% above the measured Cp, and the excess grows
towards the lowest temperatures measured, as for the curves made the same
way for HfO2 (14 to 27% above the Cp of Zhou et al. 2011 from 5 to 60K,
see HfO2_sg14_HafniumOxide). Since a harmonic Cv can not exceed Cp, these
excesses are lower bounds of the error. For the curves to be right, the
true Cp would have to be 7.5 to 13% above Kelley's from 54 to 100K, and
the true entropy gained from 54.3 to 298.15K, which follows from the
measured Cp alone, 4.9% above, seven times the uncertainty that
NIST-JANAF gives. phonondb is 2 to 3% above the
measured Cp from 54 to 200K and 2.2% above the measured entropy gain,
still beyond that uncertainty: slightly too soft, like phonondb for HfO2
(3% above the Cp of Zhou et al. from 20 to 60K). The Materials Project
DOS is close to phonondb (Cv 0.7% higher at 54.3K). No Cp - Cv correction is
applied: the recommended expansion of Touloukian et al. 1977 (Table 95R,
p. 451) starts at 293K, and no measured bulk modulus of monoclinic ZrO2 is
among the sources read, so Cp - Cv is not estimated.
From 500K on both Cv are below Cp by more than they differ
(thermal expansion and anharmonicity):

![Heat capacity and entropy](results/plots/thermo.svg)

### Displacements

![msd](results/plots/msd.svg)

The Uiso of Howard et al. 1988 (neutron powder, room temperature) are
1.25 (Zr) and 1.06 (O) times the msd of NCrystal 4.4.6, 1.40 and 1.18
times those of phonondb. Uiso from powder data can include static
disorder, and other refinements scatter widely (Suzuki-Muresan et al.
2010, X-ray, COD 2300296: Zr 0.0045(3), O 0.014(2) and 0.017(3) Aa^2,
far above both, and the neutron refinement of Fukui et al. 2019, COD
2108450, below both, see triage.json), so they do not decide between the
curves. The larger
msd of NCrystal 4.4.6 (Zr +11%, O +11%) come from the low energy modes
that the heat capacity shows to be too soft.

### Choice

phonondb mp-2858 is proposed (`output/ZrO2_sg14_Zirconia.ncmat`): its
heat capacity from 54 to 295K and its entropy agree with Kelley 1944
within about 3%, while the curves of NCrystal 4.4.6 are 7.5 to 13% above
the measured Cp from 54 to 100K. Neither agrees with the measurements
within the uncertainty that NIST-JANAF gives for the entropy. No measured
Cp below 54K is among the data used, where the curves of NCrystal 4.4.6
are probably worst (as for HfO2). With phonondb the msd at 293K are 10%
smaller, and the total cross section at 293.15K changes by +0.04% (1 to 2
Aa), -0.5% (4 to 6 Aa) and -2.2% (8 to 12 Aa) for the polycrystal, and
by -11%, -3.4% and -2.3% without Bragg scattering.
`results/ZrO2_sg14_Zirconia.ncmat` keeps the curves of
NCrystal 4.4.6, with a header note that they are too soft, until the
maintainer decides.

## Validation

No usable measured cross sections (see Sources). The file of NCrystal
4.4.6, the same with the quick fix and the proposed file at 293.15 and
77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed data file as final: plots of the
heat capacity (50 to 500K, where Cp exceeds the Cv of both curve sets by
more than they differ) against NIST-JANAF O-052 and the fit of Kelley
1944 (54.3 to 295K, both shown as calculated), of the entropy (50 to
1400K, the monoclinic phase) against NIST-JANAF, of the msd of Zr and O
against the Uiso of Howard et al. 1988 (COD 9016714, 295K, O the mean of
O1 and O2, no uncertainties), and of the phonon spectra, and the summary
of `results/summary.md`. Not shown: measured Cp below 54K and phonon
spectra (none among the data used), the other refinements of Uiso
(scattered, see Dynamics).

## Open issues

- VDOS curves of NCrystal 4.4.6 or of phonondb mp-2858 (proposed): for
  the maintainer.
- No measured Cp below 54K is held, where the curves differ most. Nevitt
  et al. 1990 (2.75 to 350K) or Tojo et al. 1999 would test both there,
  and give an independent check of Kelley 1944, whose own uncertainty and
  measured points are not held either. Not requested: the choice of the
  curves does not depend on them.
- The phonon DOS measured by Li et al. 2015 (inelastic neutron
  scattering, 300K up) is only shown in figures and is not used.
- At 77K and 20K NCrystal warns that the uij shape of O (O1:
  largest/smallest msd 3.32 at 293K) is only reproduced up to 2.93 and
  2.29 by the VDOS of NCrystal 4.4.6 (2.59 at 77K with phonondb): the
  shapes are for 293K. Harmless, as for Y2SiO5.
- How Whittle et al. obtained the ZrO2 structure (not read).

## References

- C. J. Howard, R. J. Hill, B. E. Reichert, Acta Cryst. B 44, 116 (1988),
  https://doi.org/10.1107/S0108768187010279, COD 9016714.
- K. R. Whittle et al., J. Solid State Chem. 179, 512 (2006),
  https://doi.org/10.1016/j.jssc.2005.11.011, COD 1528984.
- D. K. Smith, H. W. Newkirk, Acta Cryst. 18, 983 (1965),
  https://doi.org/10.1107/S0365110X65002402, COD 9007485.
- T. Suzuki-Muresan et al., J. Appl. Cryst. 43, 1092 (2010),
  https://doi.org/10.1107/S0021889810032358, COD 2300296.
- C. Wang, M. Zinkevich, F. Aldinger, J. Am. Ceram. Soc. 89, 3751 (2006),
  https://doi.org/10.1111/j.1551-2916.2006.01286.x
- R. A. Robie, B. S. Hemingway, U.S. Geol. Surv. Bull. 2131 (1995).
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys.
  Chem. Ref. Data, Monograph 9 (1998), table O-052,
  https://doi.org/10.18434/T42S31
- K. K. Kelley, Ind. Eng. Chem. 36, 377 (1944),
  https://doi.org/10.1021/ie50412a022, as evaluated in NIST-JANAF, not
  held.
- J. P. Coughlin, E. G. King, J. Am. Chem. Soc. 72, 2262 (1950), as
  cited by NIST-JANAF.
- M. V. Nevitt, Y. Fang, S.-K. Chan, J. Am. Ceram. Soc. 73, 2502 (1990),
  https://doi.org/10.1111/j.1151-2916.1990.tb07619.x, not held.
- T. Shirakami, T. Tojo, T. Atake, T. Mori, H. Yamamura, Thermochim.
  Acta 267, 415 (1995), https://doi.org/10.1016/0040-6031(95)02499-9,
  not held.
- T. Tojo, T. Atake, T. Mori, H. Yamamura, J. Chem. Thermodyn. 31, 831
  (1999), https://doi.org/10.1006/jcht.1998.0481, not held.
- Y. Moriya, A. Navrotsky, J. Chem. Thermodyn. 38, 211 (2006),
  https://doi.org/10.1016/j.jct.2005.05.002
- W. Zhou, Q. Shi, B. F. Woodfield, A. Navrotsky, J. Chem. Thermodyn. 43,
  970 (2011), https://doi.org/10.1016/j.jct.2011.02.002
- C. W. Li et al., Phys. Rev. B 91, 144302 (2015),
  https://doi.org/10.1103/PhysRevB.91.144302
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-2858,
  https://mdr.nims.go.jp/datasets/3e0ffbae-6aa5-4053-964b-f33279abc6db
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
