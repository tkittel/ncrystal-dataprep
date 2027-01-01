# AgBr_sg225_SilverBromide

## Summary

- **File unchanged** (`results/AgBr_sg225_SilverBromide.ncmat` is the
  file of NCrystal 4.4.6). The cell, a=5.7745 Aa (Wyckoff 1963, COD
  9008596), is the NBS value at 26C and right. The melting point (705K)
  is right.
- **VDOS too soft**: the curves (phonondb of 2018 and OCLIMAX, by K.
  Ramic) come from the same force constants as phonondb entry mp-23231
  (identical, checked), without the LO-TO splitting and with excess
  weight at low energy. Their msd at 293K, 0.0371 (Ag) and 0.0353 Aa^2
  (Br), are 16 to 22% above phonopy on those force constants, and their
  mass weighted mean B, 2.87 Aa^2, is 34% above the 2.14(6) Aa^2 measured
  by X-ray powder diffraction (Srinivas and Sirdeshmukh 1984). Bragg
  intensities below 1 Aa are 30 to 31% lower than with the proposed
  curves at 293K. Their Debye temperature at low energy (103.8K) is far
  below that of the elastic constants (150.7K at 77K, Barber et al.
  1985). Total cross sections change by at most 0.14%.
- **Proposed, not applied**: the curves of a shell model fitted to the
  phonon frequencies measured at 85 K by Dorner et al. 1976
  (`output/AgBr_sg225_SilverBromide.ncmat`, own calculation). Over the
  137 measured modes its frequencies are off by rms 5.0% (phonondb 7.5%,
  file's force constants 10.6%), its harmonic Cv is within 1.3% (rms) of
  the Cp of Eastman and Milner 1933 from 24 to 60K (file 2.7%, phonondb
  2.7%), and its mass weighted mean B at 293K, 2.13 Aa^2, matches the
  measured 2.14(6). Plus header fixes (title, dead phonondb address,
  OCLIMAX authors, DOIs, tool name, Br at 1/2 1/2 1/2).
- **Alternative** (`output/AgBr_sg225_SilverBromide_phonondb.ncmat`): the
  curves of phonondb mp-23231 with the LO-TO splitting. Mean B 2.42 Aa^2
  (+13%), transverse acoustic branch at L 20% low, transverse acoustic
  sound velocity 15% low.
- **Not a candidate**: the force constants of the Materials Project
  (mp-23231, pheasy, with its Born charges) have a C44 shear wave of 0.62
  km/s, against 1.12 km/s measured, and a mean B of 2.68 Aa^2 (+25%)
  (`output/AgBr_sg225_SilverBromide_mp.ncmat`, README only).
- All harmonic candidates miss the strong anharmonicity of AgBr: the TO
  frequency falls 13% from 2 to 290K and the sound velocities 5 to 18%
  from 77 to 300K. The measured Cp exceeds every harmonic Cv by 5% at room
  temperature and the measured entropy at 298K is 1.8 to 3.0 J/(K mol)
  above theirs.
- **Room temperature dispersion** (Buhrer 1975, 39 modes at 295 K): the
  branches fall by 12.6% on average from 80 K (LO 2.8%). Every candidate
  is 12 to 14% too stiff there (rms 17 to 20%). In the transverse
  acoustic branches, which set the msd, phonondb (+2.6%) and the file's
  force constants (+2.2%) are closest and the shell model furthest
  (+18.3%). A shell model refitted at 295 K gives a mean B of 2.89 Aa^2,
  as high as the file, against the measured 2.14(6): the measured B and
  the room temperature phonons disagree (see Dynamics and `open.json`).
- No measured total cross sections of AgBr exist in EXFOR. The Br element
  data are 1.7% above liquid bromine on average from 3 meV to 0.3 eV
  (0.98 to 1.09 times, Egelstaff and Taylor 1950). Ag agrees
  with silver metal at thermal energies (0.997). Above 0.3 eV NCrystal is
  10% and more low (the 5.19 eV resonance of Ag-109 is missing from the
  1/v absorption, as known from Ag_sg225).

## Review of the existing file

The file cites COD 9008596 (Wyckoff, Crystal Structures vol. 1, 1963),
a=5.7745 Aa. This is the value of the NBS powder pattern (H. E. Swanson,
R. K. Fuyat and G. M. Ugrinic, NBS Circular 539 vol. IV, 1955, p. 46,
https://doi.org/10.6028/NBS.CIRC.539v4, at 26C, density 6.477 g/cm3).

| Source | a [Aa] |
| --- | --- |
| COD 9008596 (Wyckoff 1963, file) | 5.7745 |
| NBS Circular 539 vol. IV, 26C | 5.7745 |
| COD 9011682 (Hull and Keen 1999, 0 GPa, X-ray, diamond anvil cell) | 5.7721(2) |
| COD 1509151 (Takahashi et al. 1987, temperature not stated) | 5.7403 |
| Dorner et al. 1976, 85 K | 5.735 |
| mp-23231 (Materials Project, DFT) | 5.7843 |
| phonondb mp-23231 (PBEsol) | 5.6562 |

Bragg cross sections of COD 9011682 differ from the file by 0.07% on
average, mp-23231 by 0.76%. The melting point of 705K (432C) agrees with
the 701K of Keen et al. 1990. Both sites have m-3m symmetry, so their
displacements are isotropic.

Header problems (fixed in the proposed file):

- the phonondb address (phonondb.mtl.kyoto-u.ac.jp) is dead: the entry
  is at https://mdr.nims.go.jp/datasets/cd5771d6-f15d-4e6c-b843-eb405fd98477
- reference [3] (OCLIMAX, J. Chem. Theory Comput. 16 (2020) 5212) lists
  A. I. Kolesnikov as an author: the paper is by Y. Q. Cheng and A. J.
  Ramirez-Cuesta only (Crossref, doi 10.1021/acs.jctc.0c00569)
- no references have DOIs
- the title capitalisation ("Silver Bromide"), the tool name
  `ncrystal_onlinedb2ncmat`, and Br written at 0 0 1/2 (equivalent, but
  1/2 1/2 1/2 is the usual setting)

The curves: the force constants of the 2018 phonondb files (WMD-group
archive, `input/phonondb_2018_*`) are identical to those of the NIMS
entry (largest difference 0.0, `output/phonons.json`). The 2018
phonopy.conf has no NAC tag, so the file has no LO-TO splitting. On the
same force constants phonopy gives msd at 293K of 0.0319 (Ag) and 0.0298
Aa^2 (Br) without NAC and 0.0309 and 0.0290 with NAC (61^3 mesh), against
0.0371 and 0.0353 of the file. The file has more weight below 3 meV (Ag
0.044 against 0.032, Br 0.028 against 0.015) and its E^2 part below the
grid has a Debye temperature of 103.8K (phonondb 129.8K).

## Sources

Read in full (held, cited by DOI): Dorner, von der Osten and Buhrer 1976
(dispersion at 85 K, Table 1, shell models, Table 2), Buhrer 1975
(dispersion at 80 and 295 K, Tables 1, 2a, 2b and 3), Eastman and Milner
1933 (Cp 24 to 289K, Table III, and S(298)), Barber, Buchanan and Cain
1985 (elastic constants 77 to 300K, Table 1), Srinivas and Sirdeshmukh
1984 (mean B, Tables 1 and 2), Hull and Keen 1999 (Table II), Keen, Hayes
and McGreevy 1990, Roulet et al. 1976. Open: the NBS tables (Wagman et al.
1982, p. 2-160), NBS Circular 539 vol. IV. From existing transcriptions:
Lowndes and Martin 1969 (TO and eps at 2 and 290K) and Butt et al. 1993
(Table 1).

All tables were transcribed independently and checked against the
page images where the transcriber flagged values (`input/*.csv`, with
provenance). One value of Dorner et al. ((1,0.1,0) T1A) has a broken
second digit: read as 0.89 THz (0.88 is possible). Buhrer 1975 Tables
2a and 2b (`input/buhrer1975_table2_agbr.csv`, energies in meV, 92 modes
at 80 K and 39 at 295 K) were transcribed twice independently, both
agree in every value, and rows were checked against the page images.
His branch labels map to those of Dorner et al. by energy and direction
(along Sigma TO1/TA1 are T1O/T1A, TO2/TA2 are T2O/T2A, along Z TO1 is
T2O and TA1 is T1A, the two TA branches being degenerate at W).

Buhrer's shell model (Table 3, `input/buhrer1975_table3_agbr.csv`) is not
used: it has quadrupolar terms of Ag+ (S_G12, S_G15) that
ncdataprep.rocksalt lacks, its alpha1 is 1.36(86) Aa^3, and it was fitted
to 62 of the modes without saying which.

Not usable: Keen et al. 1990 (neutron diffraction 293 to 703K, reverse
Monte Carlo) give Debye-Waller factors only in a figure and only from
490K. Roulet et al. 1976 (proton channelling) fit a Debye model. No
measured phonon spectrum (VDOS) of AgBr was found. EXFOR has no data of
AgBr or any silver halide (searched by formula and name, any reaction).

Errors found in sources:

- Barber et al. 1985 print Bs = (C11+C12)/3 in the text. Their table
  follows (C11+2C12)/3.
- Hull and Keen 1999 (COD 9011682) is X-ray synchrotron powder
  diffraction in a diamond anvil cell (0.4868 Aa, 2theta up to 40 degrees,
  sin(theta)/lambda below 0.70 1/Aa), not neutron diffraction as the
  triage assumed. Its B values (Ag 6.3(4), Br 3.3(3) Aa^2 at 0 GPa, no
  trend with pressure) are 2.6 and 1.8 times the proposed ones and well
  above any harmonic model, probably absorption and the short range of
  sin(theta)/lambda in the cell (and the known Ag disorder, which grows
  only near the melting point).
- Buhrer 1975 Table 2a prints the LO energy at Z, xi = 0.7 (80 K) as
  "12 4": read as 12.4 meV (the decimal point is missing).
- Buhrer 1975 (p. 744) says sixty-two phonons were fitted at 80 K, while
  Table 2a lists 92. Not explained in the text.
- Not a misprint but suspect: Buhrer's longitudinal acoustic energies
  near Gamma disagree with the elastic constants of Barber et al. At 80 K
  Lambda LA at xi = 0.1 is 4.6 meV, 23.8% above the sound velocity line
  of 77 K (3.72 meV), and at 0.15 14.8% above it, while at 295 K the same
  mode is 2.9 meV, 16.0% below the 300 K line (3.45 meV). His 80 K LA
  energies are generally 10 to 14% above those of Dorner et al. at 85 K
  (Lambda LA at 0.1 +26%), probably the resolution correction of p. 747
  applied to the steep branch.

## Structure

![Structures compared](results/plots/structures.svg)

## Dynamics

### Candidates

| | msd Ag 293K | msd Br 293K | mean B [Aa^2] | E^2 Debye T [K] | S(298.15) [J/(K mol)] |
| --- | --- | --- | --- | --- | --- |
| file (NCrystal 4.4.6) | 0.0371 | 0.0353 | 2.87 | 103.8 | 105.36 |
| shell model (proposed) | 0.0300 | 0.0229 | 2.13 | 146.1 | 104.40 |
| phonondb with NAC | 0.0316 | 0.0294 | 2.42 | 129.8 | 104.17 |
| Materials Project (with Born charges) | 0.0347 | 0.0329 | 2.68 | 105.2 | 105.24 |
| measured | | | 2.14(6) | 150.7 (77K) | 107.19(42) |

The VDOS grids of the candidates start at 1 meV: from the default 2 meV
the E^2 extrapolation of NCrystal raises the msd of phonondb by 4%
(0.0325 against 0.0313 Aa^2 for Ag, phonopy extrapolated to an infinite
mesh). The msd of the shell model curves at 293K are 3% above the sum
over its 36^3 mesh, which undersamples the soft acoustic modes.

![VDOS](results/plots/vdos.svg)

### Phonon dispersion

Frequencies against the 137 distinct modes of Table 1 of Dorner et al.
(85 K):

| | all | acoustic | optic | X-W-X |
| --- | --- | --- | --- | --- |
| shell model | +0.1%, rms 5.0% | +1.9%, rms 5.6% | -1.8%, rms 4.3% | -0.5%, rms 3.8% |
| phonondb (NAC) | +1.0%, rms 7.5% | -1.8%, rms 8.1% | +4.2%, rms 6.9% | +4.0%, rms 6.2% |
| phonondb without NAC | +0.0%, rms 10.6% | -1.8%, rms 9.1% | +2.1%, rms 12.1% | +4.0%, rms 6.2% |
| Materials Project | -0.9%, rms 8.1% | -1.7%, rms 10.2% | +0.0%, rms 4.7% | +4.5%, rms 6.2% |

| mode | measured [THz] | shell | phonondb | MP |
| --- | --- | --- | --- | --- |
| TO(Gamma) | 2.51 | -3.8% | +10.0% | +4.8% |
| LO(Gamma) | 4.10 | -6.5% | -5.7% | -7.7% |
| TA(X) | 0.90 | -11.8% | -4.2% | +12.0% |
| TO(X) | 3.36 | -8.8% | +3.4% | +1.3% |
| TA(L) | 1.54 | +16.3% | -20.0% | -13.0% |
| TO(L) | 1.93 | -6.6% | +7.1% | +4.1% |
| LA(W) | 2.19 | -2.8% | +8.0% | +3.5% |

The shell model has no quadrupolar deformability of Ag+ (the 4d
electrons), which Dorner et al. needed for the flat TA branch and the low
TO at L: it misses TA(L) (+16%) and TA(X) (-12%) in opposite directions.
The infrared TO frequency (Lowndes and Martin 1969) is 2.743 THz at 2K
and 2.383 THz at 290K (-13.1%). Neutrons gave 2.51 THz at 85 K. phonondb
is at 2K (+0.6%), 15.8% above room temperature, the shell model 1.3%
above room temperature.

![Dispersion](results/plots/dispersion.svg)

Sound velocities of the elastic constants of Barber et al. (density 6.476
g/cm3):

| | 77K [km/s] | 300K [km/s] | shell | phonondb | MP |
| --- | --- | --- | --- | --- | --- |
| [100] L | 3.288 | 2.944 | 3.488 | 3.452 | 3.335 |
| [100] T | 1.115 | 1.060 | 1.184 | 0.945 | 0.624 |
| [110] L | 3.056 | 2.825 | 3.351 | 3.265 | 3.016 |
| [110] T [1-10] | 1.646 | 1.344 | 1.529 | 1.461 | 1.554 |
| [111] L | 2.975 | 2.785 | 3.305 | 3.202 | 2.902 |
| [111] T | 1.490 | 1.256 | 1.423 | 1.311 | 1.319 |

Against 77K: shell model +3.9% (rms 7.6%), phonondb -4.9% (rms 11.1%), MP
-15.4% (rms 24.1%). The Debye temperature of the elastic constants is
150.7K at 77K and 135.6K at 300K (Srinivas and Sirdeshmukh: 131(2) K from
B at room temperature).

### Room temperature dispersion

Buhrer 1975 measured the dispersion by inelastic neutron scattering at
80 K (92 modes, a0 = 5.735 Aa) and at 295 K (39 modes, a0 = 5.775 Aa,
Table 1), the 295 K points shown as triangles in the figure above. At
80 K they agree with Dorner et al. at 85 K (84 modes at both: mean
+1.5%, rms 6.0%, largest +26.4% for Lambda LA at 0.1). From 80 to 295 K
(36 modes at both) the energies fall by 12.6% on average (rms 15.0%,
largest 37.0%): LA 12.0%, TA 13.3%, TO 14.9% (TO at Gamma 10.7 to 9.4
meV), LO only 2.8%.

Candidates against the measured energies (mean and rms deviation, number
of modes in brackets):

| 295 K | all (39) | LA (11) | TA (12) | LO (4) | TO (12) |
| --- | --- | --- | --- | --- | --- |
| shell model | +13.9%, 18.5% | +13.4%, 16.8% | +18.3%, 24.0% | +2.0%, 2.5% | +14.1%, 16.8% |
| phonondb (NAC) | +14.2%, 19.1% | +15.4%, 18.0% | +2.6%, 6.2% | +4.6%, 4.9% | +27.9%, 29.0% |
| phonondb without NAC | +14.8%, 20.3% | +17.2%, 19.5% | +2.2%, 5.5% | +2.8%, 3.5% | +29.4%, 30.9% |
| Materials Project | +12.1%, 16.9% | +13.0%, 15.8% | +5.4%, 13.9% | +2.5%, 3.0% | +21.2%, 22.4% |
| shell model refitted at 295 K (check) | +1.0%, 11.3% | +7.6%, 11.5% | -2.2%, 15.2% | -5.7%, 5.9% | +0.3%, 7.0% |

| 80 K | all (92) | LA (27) | TA (17) | LO (22) | TO (26) |
| --- | --- | --- | --- | --- | --- |
| shell model | -1.5%, 6.8% | -3.7%, 6.7% | +4.8%, 11.1% | -3.0%, 5.0% | -2.1%, 4.2% |
| phonondb (NAC) | +0.5%, 7.8% | +0.1%, 5.5% | -9.7%, 12.4% | +0.5%, 4.5% | +7.6%, 8.1% |
| phonondb without NAC | -0.1%, 9.8% | +1.1%, 6.3% | -10.0%, 12.8% | -3.7%, 11.6% | +8.4%, 8.9% |
| Materials Project | -1.1%, 6.4% | -1.6%, 6.9% | -5.2%, 9.2% | -2.4%, 5.4% | +3.0%, 4.2% |
| shell model refitted at 295 K (check) | -11.6%, 13.5% | -9.5%, 11.7% | -12.9%, 17.4% | -10.9%, 11.8% | -13.2%, 13.8% |

At 80 K the ranking follows Dorner et al.: the shell model and the
Materials Project best overall, the shell model best in the TO branches.
At 295 K no candidate fits. phonondb and the file's force constants are
too soft at low temperature in the TA branches (-10%) and by that
accident close at room temperature (+2 to +3%), where the shell model,
right at low temperature, is 18% stiff. The softening is real: the
infrared TO falls 13.1% from 2 to 290 K (Lowndes and Martin) and the
sound velocities 5 to 18% from 77 to 300 K (Barber et al.).

Two room temperature checks, neither proposed: the shell model refitted
to the 39 modes at 295 K (A, B, A2, B2 free, the rest fixed: A 12.176,
B -2.119, A2 2.391, B2 -0.793, chi^2 per point 7.0), and the shell
model energies scaled by 0.874 (the mean change of the energies of
Buhrer from 80 to 295 K):

| | msd Ag, Br at 293K [Aa^2] | mean B [Aa^2] | S(298.15K) [J/(K mol)] | Cv/Cp-1 24-60K | Cv/Cp-1 289K |
| --- | --- | --- | --- | --- | --- |
| shell model refitted at 295 K | 0.0384, 0.0341 | 2.89 | 109.96 | +9.8% (rms 11.1%) | -4.8% |
| shell model x0.874 | 0.0392, 0.0300 | 2.78 | 111.04 | +12.4% (rms 13.8%) | -4.7% |
| shell model (proposed) | | 2.13 | 104.40 | (rms 1.3%) | -5.0% |
| file | 0.0371, 0.0353 | 2.87 | 105.36 | (rms 2.7%) | -5.1% |
| measured | | 2.14(6) | 107.19(42) | | |

The refitted model reproduces the 300 K sound velocities (mean -0.3%)
and is 10% soft against Dorner et al. at 85 K. Phonons of room
temperature give a mean B of about 2.8 to 2.9 Aa^2, 30 to 35% above the
X-ray powder value of Srinivas and Sirdeshmukh, which is not corrected for
thermal diffuse scattering, absorption or surface roughness (all of them
lower B). They also overshoot the room temperature entropy by 2.8 to 3.9
J/(K mol) and the Cp at low temperature by 10 to 12%, so they can only
describe room temperature, not the whole range of a single VDOS. The
measured B and the room temperature phonons can not both be right for
a harmonic model: this is left to the maintainer (`open.json`).

### Displacements

![msd at room temperature](results/plots/msd_room.svg)

![msd](results/plots/msd.svg)

Against the mean B of Srinivas and Sirdeshmukh (X-ray powder, room
temperature, mass weighted mean as in their eq. 1, not corrected for
thermal diffuse scattering): shell model -0.5%, phonondb +13.1%, file
+34.0%, MP +25.1%. The recommended values of Butt et al. 1993 (Ag 2.42,
Br 1.89 Aa^2, from the model of Dorner et al.) are close to the shell
model (2.36, 1.81). Hull and Keen 1999 are 2.6 (Ag) and 1.8 (Br) times
the shell model and 2.1 and 1.2 times the file: not used to decide.

### Decision

The shell model is best in every measured quantity that tests a harmonic
VDOS: dispersion (rms 5.0% against 7.5%), Cv from 24 to 60K (rms 1.3%
against 2.7%), the low energy limit (146K against 151K from elastic
constants) and the mean B at room temperature. phonondb is closer to the
300K sound velocities, but its transverse acoustic modes are too soft at
L and in C44. The Materials Project, with its Born charges, has the
closest optic branches (rms 4.7%), but its C44 shear waves are 44% slow
and its mean B 25% high. At room temperature (Buhrer 1975) every
candidate is 12 to 14% stiff, the shell model most in the TA branches
(+18%), and phonons fitted there give a mean B of 2.8 to 2.9 Aa^2, as
high as the file, against the measured 2.14(6). The room temperature
dispersion thus argues against the measured B and for a softer VDOS, but
with no candidate that fits it and with Cv then 10 to 12% above the
measured Cp from 24 to 60 K. Proposal: still the shell model, which
matches the harmonic phonons at low temperature and the measured B (see
`open.json`).

## Validation

Cv per mol of atoms against Cp of Eastman and Milner (divided by 2):

| | 24K | 33K | 42K | 60K | 102K | 200K | 289K | rms 24-60K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| file | +5.9% | +0.0% | -3.7% | -1.6% | -3.5% | -4.9% | -5.1% | 2.7% |
| shell model | +2.6% | +0.5% | -2.4% | -0.4% | -3.0% | -4.8% | -5.0% | 1.3% |
| phonondb | +3.1% | -1.6% | -4.8% | -2.3% | -3.8% | -5.0% | -5.1% | 2.7% |
| MP | +5.5% | +1.1% | -2.4% | -0.7% | -3.1% | -4.8% | -5.1% | 2.2% |

Above 60K all candidates fall behind the measured Cp alike (Cp - Cv,
thermal expansion and anharmonicity: no thermal expansion data was at
hand to separate them). The NBS tables give Cp = 52.38 J/(K mol) at
298.15K (Eastman and Milner 12.375 cal/(K mol) = 51.78 at 289K).
Entropy at 298K: Eastman and Milner 107.19(42), NBS 107.1 J/(K mol),
harmonic file 105.36, shell 104.40, phonondb 104.17, MP 105.24.

![Heat capacity](results/plots/heatcapacity.svg)

Cross sections: at 293K the proposed curves raise Bragg cross sections
against the file by 45% at 0.6 Aa, 42% at 1 Aa, 30% at 1.5 Aa and 19% at
2 Aa (77K: 34, 18, 10, 5%), phonondb by 20, 20, 15, 10%. Total cross
sections of the polycrystal change by -0.14 to +0.13% (Ag absorption
dominates), without Bragg scattering by up to -1.6%.

![Cross sections](results/plots/xs.svg)

![Elements](results/plots/elements.svg)

Validation page (`results/datalib/`): written for the proposed file as
the data file, with heat capacity (Eastman and Milner, NBS), entropy,
msd of Ag and Br (Srinivas and Sirdeshmukh, on request Hull and Keen and
Butt et al. 1993), dispersion (Dorner et al., Lowndes and Martin, Buhrer
1975 at 295 K and on request at 80 K, sound velocities of Barber et al.
at 77 and 300K, branches of the shell model and on request of phonondb)
and the phonondb curves as extra data file.

## Own calculation

`scripts/shellmodel.py` fits a shell model of the form of Cowley et al.
1963 (ncdataprep.rocksalt, dipole approximation, Ewald sums) to the 113
distinct frequencies of Table 1 of Dorner et al. along [xi00], [xixi0]
and [xixixi], weighted by their printed uncertainties, and to eps_inf =
4.68 at 2K (Lowndes and Martin, weighted with 1%). The [1xi0] line
(X-W-X), where longitudinal and transverse polarisations mix, is left out
of the fit and kept as a test (rms 3.8%). Both ions are polarisable, with
nearest neighbour short range forces A, B and Br-Br forces A2, B2, ionic
charge Z, and per ion the polarisability alpha (units of the primitive
cell volume v) and the short range polarisability d, at a=5.7745 Aa (the
parameters absorb the difference to the 85 K cell). Modes are matched to
the published branches by polarisation. The fit gives:

| A | B | A2 | B2 | Z | alpha_Ag [v] | d_Ag | alpha_Br [v] | d_Br |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12.806 | -2.043 | 3.101 | -0.806 | 1.046 | 0.0332 | -0.154 | 0.0972 | 0.263 |

with chi^2 per point 5.2, rms deviation 5.3% (largest +16.3%, TA at L),
eps_inf 4.61. Adding Ag-Ag forces (A1, B1) gives rms 5.2%: not worth two
more parameters. The model of Dorner et al. needs quadrupolar terms on
Ag+ for the remaining misfit: their Table 2 (`input/dorner1976_table2.csv`)
gives for model I (both ions polarisable, SE 0.06 THz) A, B, A2, B2, Z =
11.697, -1.737, 2.364, -0.195, 0.880, alpha 1.996 and 5.027 Aa^3 (0.042
and 0.107 v at their a = 5.735 Aa), d -0.04 and 0.106, with a quadrupolar
deformation constant S(Gamma12+) = 1.054 and a rigid rotation constant
S(Gamma15+) = 0.229 e^2/2v on Ag+. Those terms are not in
`ncdataprep.rocksalt`, so their models are not recalculated. The own fit
has a larger Z (1.046), stiffer Br-Br forces (A2 3.101, B2 -0.806) and
larger short range polarisabilities (d -0.154 and 0.263) in their place. The VDOS per element and the msd come from a
36^3 shifted mesh with a Gaussian broadening of 0.3 meV
(`output/vdos_shellmodel.txt`, `output/shellmodel.json`), and
`scripts/produce.py` writes the proposed file from them. As a check of
room temperature, it also refits A, B, A2 and B2 to the 39 modes of
Buhrer 1975 at 295 K, with his a0 of 5.775 Aa
(`output/shellmodel295_fit.json`, `output/vdos_shellmodel295.txt`, not
used in any file). The script takes a few minutes on one core.

## Open issues

- Take the shell model curves (proposed) or those of phonondb, or keep
  the file: a choice for the maintainer, the default (keep) was taken
  (see `open.json`).
- A single VDOS can not follow the strong softening of AgBr with rising
  temperature (TO -13% from 2 to 290K).
- The room temperature dispersion (Buhrer 1975) asks for a mean B of
  about 2.8 to 2.9 Aa^2, the X-ray powder measurement gives 2.14(6). A
  neutron measurement of B at room temperature would decide which VDOS
  serves NCrystal best at room temperature (`open.json`).
- A measurement of B of each ion (single crystal, neutron) would settle
  the split between Ag and Br, which only models give.

## References

- R. W. G. Wyckoff, Crystal Structures vol. 1 (1963), via COD 9008596.
- H. E. Swanson, R. K. Fuyat and G. M. Ugrinic, NBS Circular 539, vol. IV
  (1955), https://doi.org/10.6028/NBS.CIRC.539v4
- S. Hull and D. A. Keen, Phys. Rev. B 59, 750 (1999),
  https://doi.org/10.1103/PhysRevB.59.750
- A. Togo and I. Tanaka, Scr. Mater. 108, 1 (2015),
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-23231,
  https://mdr.nims.go.jp/datasets/cd5771d6-f15d-4e6c-b843-eb405fd98477
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
- B. Dorner, W. von der Osten and W. Buhrer, J. Phys. C 9, 723 (1976),
  https://doi.org/10.1088/0022-3719/9/5/013
- R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods, Phys.
  Rev. 131, 1030 (1963), https://doi.org/10.1103/PhysRev.131.1030
- R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308, 473 (1969),
  https://doi.org/10.1098/rspa.1969.0021
- E. D. Eastman and R. T. Milner, J. Chem. Phys. 1, 444 (1933),
  https://doi.org/10.1063/1.1749317
- D. D. Wagman et al., J. Phys. Chem. Ref. Data 11, Suppl. 2 (1982),
  https://srd.nist.gov/JPCRD/jpcrdS2Vol11.pdf
- R. Barber, J. R. Buchanan and L. S. Cain, J. Phys. Chem. Solids 46, 249
  (1985), https://doi.org/10.1016/0022-3697(85)90038-1
- K. Srinivas and D. B. Sirdeshmukh, Pramana 23, 595 (1984),
  https://doi.org/10.1007/BF02846681
- N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49, 171 (1993),
  https://doi.org/10.1107/S0108767392006974
- D. A. Keen, W. Hayes and R. L. McGreevy, J. Phys.: Condens. Matter 2,
  2773 (1990), https://doi.org/10.1088/0953-8984/2/12/002
- M. Roulet, H. Huber and C. Jaccard, phys. stat. sol. (a) 35, 97 (1976),
  https://doi.org/10.1002/pssa.2210350111
- W. Buhrer, phys. stat. sol. (b) 68, 739 (1975),
  https://doi.org/10.1002/pssb.2220680235
- P. A. Egelstaff and B. T. Taylor, Nature 166, 825 (1950),
  https://doi.org/10.1038/166825b0 (EXFOR 21376002)
