# SiC-beta_sg216_BetaSiliconCarbide

## Summary

- **Lattice parameter**: a=4.3596 Aa at 25C (Sultan et al. 2022, Table 2:
  4.35962, and Taylor and Jones 1960: 4.3596 at 297K) instead of 4.348
  (Braekken 1930, COD 1010995). Density from 3.240 to 3.214 g/cm3, Bragg
  edges 0.27% longer in wavelength (first edge (111) from 5.021 to 5.034
  Aa).
- Header: reference of the cell, names the COD entries as older
  measurements, adds "3C-SiC", replaces the dead phonondb address, drops
  the tool name.
- VDOS curves unchanged, with a header note that they are too soft at
  low energies: their harmonic Cv is 11% above the Cp of NIST-JANAF at
  100K, and 12 to 31% above the Cp of Kelley 1941 (alpha SiC, an
  approximate test) from 54 to 95K. The later phonondb curves are closer
  (8%, and 8 to 23%) and agree with them within 0.6% from 200K: a
  question for the maintainer.
- Measured phonons (Serrano et al. 2002, inelastic X-ray scattering at
  300K, Table I): the transverse acoustic phonons of phonondb at X, K and
  L are 3.9 to 5.8% too low, other modes 1.0% on average. The acoustic peak
  of the VDOS of the file lies 1.1% below that of phonondb. This confirms
  that both sets of curves are too soft at low energies, phonondb a little
  less. Serrano et al. also measured a=4.360(2) Aa, which supports the cell
  of the new file.
- Phase range 0 to 1973K kept, now with a source: beta SiC begins to
  transform to alpha SiC only near 2373K (Baumann 1952).
- No measured total cross sections of SiC were found in EXFOR.

## Review of the existing file

The old file has a=4.348 Aa from Braekken (Z. Kristallogr. 75, 572
(1930), COD 1010995), quoted without uncertainty. The CIF gives 4.348(5).
Like other measurements of that time it is probably in kX units (4.357
Aa), within its uncertainty of the modern value. Modern measurements:

| Source | T | a [Aa] |
| --- | --- | --- |
| COD 1010995 (Braekken 1930, old file) | | 4.348(5) |
| COD 9008856 (Wyckoff 1963) | | 4.348 |
| COD 1011031 (Burdick and Owen 1918) | | 4.358 |
| Taylor and Jones 1960 (via the Ioffe database) | 297K | 4.3596 |
| Sultan et al. 2022, Table 2 (new file) | 25C | 4.35962 |
| Serrano et al. 2002 (text, p. 4361, several Bragg reflections) | room temperature | 4.360(2) |
| mp-8062 (Materials Project) | | 4.3540 |
| phonondb mp-8062 (PBEsol) | | 4.3591 |

The abstract of Sultan et al. has "4.596 Aa" at 25C, a misprint of the
4.35962 in their Table 2 (see UPSTREAM_ERRORS.md). The lattice parameter
of Li and Bradt (J. Mater. Sci. 21 (1986) 4366) as digitised in the NIST
Structural Ceramics Database (4.3577 at 20C, 4.3596 at 1000C) does not fit
their own expansion coefficients (about 0.4% from 20 to 1000C), so it is not
used.

The phase range "0 to 1973K" is kept. 3C-SiC transforms slowly to
hexagonal polytypes at high temperatures: Baumann 1952 found beta SiC
stable up to near 2100C (2373K), where it begins to transform
monotropically and slowly to alpha SiC, rapidly and completely at 2400C
(p. 114, conclusions 5 and 7, and the abstract). So 1973K is a
conservative limit. The old phonondb address no longer resolves.

## Sources

- COD 1010995, 1011031, 9008856 (CC0), mp-8062 structure and phonon DOS
  (CC BY 4.0).
- phonondb mp-8062 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/0c24827c-bfb1-4e50-8312-c054ec2069cb
- NIST-JANAF table C-101 (SiC, beta, cubic), whose Cp from 54 to 296K
  come from the calorimetry of Humphrey et al. 1952 on beta SiC with
  about 1% alpha (C-101 text), and table C-100 (SiC, alpha, hexagonal),
  for the difference between the polytypes. The C-100 text takes the
  data of Kelley 1941 for alpha SiC, in good agreement with Humphrey et
  al. 1952 on alpha SiC, and says that the hexagonal polytypes have not
  been differentiated thermodynamically.
- K. K. Kelley, J. Am. Chem. Soc. 63 (1941) 1137,
  https://doi.org/10.1021/ja01849a072: adiabatic calorimetry of SiC of the
  Norton Company (light green and semitransparent, 99% SiC, 0.6% SiO2,
  220.4 g, p. 1137), 29 points from 54.3 to 294.6K (Table I, p. 1138),
  corrected for the SiO2 (by 3.60% at 54.3K and 0.08% at 295K), average
  error stated as not above 0.5% apart from that correction (p. 1138).
  S(298.16K) = 3.95(4) cal/(K mol), 0.043 of it from a T^3 extrapolation
  below 53.1K (Table II, p. 1139). Defined calorie of 4.1833
  international joules (p. 1137), converted with 4.184 J. The polytype is
  not stated. Tables I and II transcribed into `input/`
  (`scripts/fetch.py`).
- J. Serrano, J. Strempfer, M. Cardona, M. Schwoerer-Bohning, H.
  Requardt, M. Lorenzen, B. Stojetz, P. Pavone and W. J. Choyke, Appl.
  Phys. Lett. 80 (2002) 4360, https://doi.org/10.1063/1.1484241: phonon
  frequencies of a 3C-SiC single crystal at Gamma, X, L and K measured by
  inelastic X-ray scattering at 300K (Table I, p. 4362, values at K
  interpolated between q=0.7 and 0.8 [110]), within 2 cm^-1 (text), and the
  cell a=4.360(2) Aa (p. 4361). Table I transcribed into `input/`
  (`scripts/fetch.py`). The full branches are only in Figs. 1 and 2.
- H. N. Baumann Jr., J. Electrochem. Soc. 99 (1952) 109,
  https://doi.org/10.1149/1.2779671: stability of beta SiC (phase
  range).
- N. M. Sultan et al., "Thermal Expansion of 3C-SiC Obtained from In-Situ
  X-ray Diffraction at High Temperature and First-Principal
  Calculations", Materials 15, 6229 (2022),
  https://doi.org/10.3390/ma15186229 (CC BY 4.0, read in full).
- A. Taylor and R. M. Jones, in "Silicon Carbide - A High Temperature
  Semiconductor", Pergamon (1960), p. 147 (not read, quoted by the Ioffe
  database, https://www.ioffe.ru/SVA/NSM/Semicond/SiC/basic.html).
- EXFOR: searched the JSON for `SIC`, `SI-?C`, `SILICON.?CARBIDE`,
  `CARBORUND`, `CARBID`, and compound targets `14-SI-CMP`, `6-C-CMP`. The
  only SiC entries are of Agnew 1943 (2.8 MeV): no thermal data.

## Structure

Zincblende: Si at (0,0,0), C at (1/4,1/4,1/4). Both sites are -43m, so
the displacements are isotropic (no uij). Only the cell changes:

![Structures compared](results/plots/structures.svg)

## Dynamics

The VDOS curves of the file (phonondb of 2015 and OCLIMAX, by K. Ramic)
agree with the later phonondb entry (NIMS, retrieved 2026-12-13),
analysed here with phonopy
(`scripts/phonons.py`, Born charges included). The C curve of the file
has its optical peaks a little higher:

| | msd at 293K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Si | 0.00262 | 0.00257 | 0.00252 Aa^2 | 57.04 | 56.81 meV |
| C | 0.00320 | 0.00308 | 0.00303 Aa^2 | 89.90 | 89.10 meV |

The phonopy column (Gamma-centred 33^3 mesh) is about 1.5% low:
extrapolated in 1/mesh it gives Si 0.00256, C 0.00307 Aa^2.

The Materials Project DOS (total only) has a mean energy of 72.75 meV,
against 73.47 meV for the mean of the two curves of the file:

![VDOS](results/plots/vdos.svg)

Heat capacity (Cv per mol of atoms) against Cp of NIST-JANAF (C-101,
divided by 2): +11%, +2.7%, +0.4% and +0.1% at 100, 200, 298.15 and 500K
(phonondb curves: +8.0%, +2.9%, +1.0%, +0.5%). Cv cannot exceed Cp, so
both sets of curves have too much weight at low energy. Above, Cp-Cv and
anharmonicity grow. From the JANAF entropy, the phonon energies of the
curves are 1.1-1.4% too low from 200 to 500K:

![Heat capacity](results/plots/heatcapacity.svg)

### Heat capacity of Kelley 1941

Kelley 1941 measured Cp of SiC from 54.3 to 294.6K. The polytype is not
stated, but NIST-JANAF takes these data for alpha SiC (table C-100), in
good agreement with Humphrey et al. 1952 on alpha SiC, so they are only an
approximate test of beta SiC. NIST-JANAF gives Cp of beta SiC 1.6% above
that of alpha SiC at 100K and 0.3% at 200 and 298.15K, and S(298.15K)
0.8% higher (16.610 against 16.485 J/(K mol)). No value below 100K is
given for the difference. Kelley's Cp is 1.7% above that of NIST-JANAF
for alpha SiC at 100K and equal at 200K. The harmonic Cv of the curves
against Kelley's points, per mol of atoms (triangles: Cp of beta SiC
against alpha SiC in NIST-JANAF):

![Kelley 1941](results/plots/kelley.svg)

| T [K] | file (NCrystal 4.4.6) | phonondb |
| --- | --- | --- |
| 54.3 | +30.5% | +22.7% |
| 75.2 | +14.7% | +9.7% |
| 104.6 | +11.0% | +7.9% |
| 155.4 | +5.3% | +4.6% |
| 205.4 | +2.8% | +3.0% |
| 294.6 | +1.3% | +1.9% |

Mean Cv/Cp-1 over the measured points:

| Range [K] | points | file (NCrystal 4.4.6) | phonondb |
| --- | --- | --- | --- |
| 54-70 | 4 | +23.4% | +16.6% |
| 70-100 | 5 | +13.8% | +9.2% |
| 100-150 | 5 | +8.1% | +6.1% |
| 150-200 | 5 | +4.1% | +3.8% |
| 200-295 | 10 | +1.7% | +2.2% |

Entropy at 298.15K against Kelley's 16.53(17) J/(K mol SiC) (3.95(4)
cal): file +4.4%, phonondb +3.8% (against NIST-JANAF for beta SiC,
16.610: +3.9% and +3.3%). Debye temperatures from Cp at 54.3K: measured
1023K, file 936K, phonondb 956K. At 0K (E^2 below the grids): file
1081K, phonondb 1047K. No measured T^3 coefficient or elastic Debye
temperature of SiC is among the sources read.

Both sets of curves have Cv above Cp at every measured point, so both
are too soft at low energies, whatever Cp - Cv is (the excess is a lower
bound of the error). The polytype difference (1.6% at 100K in
NIST-JANAF) and the SiO2 correction (3.6% at 54.3K) are smaller than the
excesses, and act on both sets of curves alike. phonondb is closer from
54 to 150K by 2 to 8 points, and the curves agree within 0.6% from 200K.
The comparison with NIST-JANAF for beta SiC gives the same order at 100K
(+11.3% against +8.0%).

**What Kelley's points change.** Before, the low temperature test rested
on NIST-JANAF for beta SiC, from 100K. Kelley's points extend it to 54K,
on alpha SiC, and show that the excess of Cv over Cp grows to 23% (file)
and 17% (phonondb) below 70K. They confirm the order of the two sets of
curves but cannot decide alone, being of another polytype.

### Phonons measured by Serrano et al. 2002

Inelastic X-ray scattering on a 3C-SiC single crystal at 300K (Table I),
against the phonons of phonondb (phonopy with the Born charges, at Gamma
along [100], frequencies sorted at each point):

| point | mode | IXS [cm^-1] | phonondb [cm^-1] | phonondb/IXS-1 |
| --- | --- | --- | --- | --- |
| Gamma | TO | 793(2) | 786.9 | -0.8% |
| K | TA1 | 368(1) | 346.5 | -5.8% |
| K | TA2 | 450(2) | 439.8 | -2.3% |
| K | LA | 565(2) | 563.0 | -0.4% |
| K | TO1 | 758(2) | 739.5 | -2.4% |
| K | LO | 849(3) | 843.4 | -0.7% |
| X | TA | 373(1) | 357.7 | -4.1% |
| X | LA | 644(6) | 626.7 | -2.7% |
| X | TO | 759(2) | 756.2 | -0.4% |
| L | TA | 265(1) | 254.8 | -3.9% |
| L | LA | 615(2) | 606.2 | -1.4% |
| L | TO | 758(2) | 761.1 | +0.4% |

The lowest transverse acoustic phonons are 4.0% low on average (rms 4.2%,
3.9 to 5.8%), well beyond the errors of 1 cm^-1, the other modes 1.0% (rms
1.4%). The values at K are interpolated by the authors, the others
measured. The curves of the file have no force constants, so only their
VDOS can be compared: the acoustic peak of Si and C together, made by the
flat transverse acoustic branches near X, K and W, lies at 43.5 meV in
the file and 44.0 meV in phonondb, while the measured TA phonons at X and
K are at 46.2 and 45.6 meV. So the file is about 5% too soft there, and
phonondb about 4%:

![Dispersion](results/plots/dispersion.svg)

This is what the heat capacity shows (Cv above Cp up to about 300K, most
below 150K): too little energy in the acoustic modes. It does not change
the order of the candidates. No candidate fits these phonons. Scaling the
low energy part by hand would be a spliced curve (process step 5, a last
resort), not done.

No measured Debye-Waller factors of 3C-SiC were found. The curves are
kept, with a header note that they are too soft at low energies.
`output/SiC-beta_sg216_BetaSiliconCarbide_phonondb.ncmat` has the
phonondb curves instead, for comparison. Its msd at 293K are 2 to 4%
smaller (table above). Whether to use them is a question for the
maintainer (`open.json`).

## Validation

Old and new file at 293.15 and 77K: the Bragg edges move by 0.27%, the
rest is unchanged:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity (to 600K, where Cv falls
below Cp and the candidates differ by less than 0.3%) and entropy (to
1500K) against NIST-JANAF C-101, and of the phonon spectra, with the
phonondb variant as an extra data file, and the summary of
`results/summary.md`. The points of Kelley 1941 are not shown (alpha SiC
according to NIST-JANAF), only quoted in the comment of the heat capacity
plot, as are the phonons of Serrano et al. 2002: a dispersion plot needs
branches of candidates, and the curves of the file have no force constants
(the dispersion of phonondb is in the README plot above).

## Open issues

- The VDOS curves of the file or those of phonondb (`open.json`). Both
  are too soft at low energies.
- Measured heat capacity of beta SiC below 100K (Humphrey et al. 1952,
  54 to 296K, not read: through NIST-JANAF only).
- The measured phonons of Serrano et al. 2002 (Table I) show the
  transverse acoustic phonons of phonondb 4% too low, and the acoustic
  peak of the file 1.1% lower still. No candidate fits them. Measured
  Debye-Waller factors would allow a further check.

## References

- N. M. Sultan et al., Materials 15, 6229 (2022),
  https://doi.org/10.3390/ma15186229
- H. Braekken, Z. Kristallogr. 75, 572 (1930).
- J. Serrano et al., Appl. Phys. Lett. 80, 4360 (2002),
  https://doi.org/10.1063/1.1484241
- K. K. Kelley, J. Am. Chem. Soc. 63, 1137 (1941),
  https://doi.org/10.1021/ja01849a072
- H. N. Baumann Jr., J. Electrochem. Soc. 99, 109 (1952),
  https://doi.org/10.1149/1.2779671
- M. W. Chase, NIST-JANAF Thermochemical Tables, Fourth Edition, J. Phys.
  Chem. Ref. Data, Monograph 9 (1998), tables C-100 and C-101,
  https://doi.org/10.18434/T42S31
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-8062,
  https://mdr.nims.go.jp/datasets/0c24827c-bfb1-4e50-8312-c054ec2069cb
