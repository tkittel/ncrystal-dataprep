# NaBr_sg225_SodiumBromide

## Summary

- **Data file unchanged**: `results/NaBr_sg225_SodiumBromide.ncmat` is the
  file of NCrystal 4.4.6. No error in cell, density or positions was found
  (a=5.97324 Aa agrees with Deshpande 1961 and, after conversion from kX,
  with Ievins et al. 1938 and Ott 1926).
- Header points, not applied (the file is not changed): title spelling
  ("Sodium Bromide"), the OCLIMAX paper is given a third author
  (Kolesnikov) it does not have, the phonondb address no longer resolves,
  the tool name `ncrystal_onlinedb2ncmat` no longer exists, no DOIs, the
  curves start at 4.25 meV without saying so, Br is listed at (0,0,1/2)
  instead of (1/2,1/2,1/2) of the CIF (same Wyckoff orbit 4b, same
  structure). `output/NaBr_sg225_SodiumBromide_header.ncmat` is the file
  with only its header brought up to date (data lines kept as they are),
  for the case that its VDOS is kept.
- **Proposed, not applied**: the VDOS of the rigid-shell model II of Reid,
  Smith and Buyers 1970, fitted to their phonon frequencies measured by
  inelastic neutron scattering at 295 K
  (`output/NaBr_sg225_SodiumBromide.ncmat`, also as
  `output/NaBr_sg225_SodiumBromide_reid.ncmat`). Against the heat
  capacity measured below 20 K (Birch et al. 1979) it is +2 to +7%, the
  file +24 to +101% (its curves start at 4.25 meV, Debye temperature at
  0 K 179 K instead of the measured 224.6 K). **No candidate passes this
  check**: all are above the measured Cp at every point, the shell model
  by more than the 1.5% scatter at all 47 points, as it describes the
  phonons at 295 K (C11 is 20% larger at 4 K than at 295 K, the TO
  frequency 9% higher at 2 K than at 290 K). At 297 K its msd is +11%
  (Na) and -5% (Br) from the single crystal X-ray values of COD 3500146
  (file +29% and +16%), but +28% and +41% from the powder values of
  Geeta Krishna et al. 1998, so the displacements do not decide. The
  entropy of NIST-JANAF implies phonon energies within 2.1% of its own
  from 100 to 298.15 K (+2.1% at 100 K, file +5.1%). The validation page is written for this proposed file as the
  data file.
- Alternative: the VDOS of the phonondb entry mp-22916 (PBEsol,
  with Born charges, `output/NaBr_sg225_SodiumBromide_phonondb.ncmat`):
  +11 to +27% from the low temperature heat capacity, msd +17% (Na) and
  +1% (Br), measured frequencies with an rms deviation of 4.2% (transverse
  acoustic modes 4.9% low on average).
- Also judged: the force constants of the Materials Project (mp-22916,
  pheasy, with Born charges, `output/NaBr_sg225_SodiumBromide_mp.ncmat`):
  shear waves 20% slower than the ultrasonic ones, rms 6% from the
  measured frequencies, +15 to +68% from the low temperature heat
  capacity, msd +21% (Na) and +8% (Br). It loses to the shell model and
  phonondb on all of these. Only the entropy at 298.15 K is closer
  (phonon energies -0.2%, shell model -1.2%, phonondb -1.1%).

## Review of the existing file

The file cites COD 9008677 (Wyckoff, Crystal Structures vol. 1, 1963,
rocksalt structure), a=5.97324 Aa at room temperature, Na at (0,0,0), Br
at (1/2,1/2,1/2). The data file lists Br at (0,0,1/2), an equivalent
position of the same orbit (Bragg cross sections identical). Other
structures:

| Source | a [Aa] |
| --- | --- |
| COD 9008677 (Wyckoff 1963, the file) | 5.97324 |
| COD 9007464 (Deshpande 1961, Acta Cryst. 14, 794), 31.5C | 5.9738 |
| COD 1011315 (Ievins et al. 1938, 5.96095 kX given as Aa) | 5.9730 after conversion |
| COD 1010045 (Ott 1926, 5.962 kX given as Aa) | 5.9740 after conversion |
| COD 3500146 (Chen 2025, single crystal X-ray, 297K) | 5.9134(7) |
| Reid et al. 1970, Table V, 295K (4K) | 5.97324 (5.926) |
| phonondb mp-22916 (PBEsol) | 5.92446 |
| mp-22916 (Materials Project, relaxed structure) | 5.9231 |
| mp-22916, cell of its force constants (pheasy) | 5.9303 |

(1 kX = 1.00202 Aa.) The Bragg cross sections of the kX entries differ by
0.8% from the file as given, and agree once converted. COD 3500146 is 1%
smaller than all others (its density 3.3051 g/cm3, the file 3.2068) and is
used only for its displacements. The Materials Project entry mp-22916 (DFT,
0.8% smaller) has the same structure and stays listed as compatible.

![Structures compared](results/plots/structures.svg)

Header: "Sodium Bromide" is spelt "Sodium bromide" in the agreed titles.
The OCLIMAX reference lists Kolesnikov, who is not an author of
doi:10.1021/acs.jctc.0c00569. The address
phonondb.mtl.kyoto-u.ac.jp no longer resolves: the later calculation of
the same entry is in the NIMS Materials Data Repository. The melting point
1020 K agrees with NIST-JANAF (table Br-027). Density 3.2068 g/cm3
(Reid et al. give 3.204 at 295 K).

## Sources

- COD 9008677, 9007464, 1011315, 1010045, 3500146 (CC0), mp-22916 and its
  force constants (pheasy, CC BY 4.0).
- phonondb mp-22916 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/40b6c9b7-07a5-4426-9133-2ae72cd3f9bb
- NIST-JANAF table Br-027 (NaBr, crystal), per mol of NaBr. Below 300 K it
  rests on the calorimetry of Gardner and Taylor 1964 (US Bureau of Mines
  RI 6435, 7 to 300 K, not read).
- J. S. Reid, T. Smith and W. J. L. Buyers, Phys. Rev. B 1 (1970) 1833,
  doi:10.1103/PhysRevB.1.1833: phonon frequencies at 295 K along the
  symmetry directions (Table I), shell model parameters (Table II), their
  macroscopic predictions (Table III, to check the recalculation),
  measured lattice parameter, elastic constants and density (Table V).
- J. A. Birch, J. G. Collins and G. K. White, Aust. J. Phys. 32 (1979)
  463, doi:10.1071/PH790463: Cp of a single crystal from 2.7 to 19.4 K
  (Table 1(b)), limiting Debye temperature 224.6(10) K. Two points are
  left out of the comparisons and of the validation data: 16.138 K
  (2360.6 mJ/(K mol), below 2413.1 at 16.129 K) and 19.390 K (3856.5,
  below 3946.2 at 19.260 K), 2.6% and 3.1% below a smooth fit of their
  neighbours, beyond the stated scatter of 1.5%. With them the shell
  model would be +10% at 19.4 K.
- V. T. Deshpande, Acta Cryst. 14 (1961) 794: cells of NaBr from 31.5 to
  252C (Table 1, 5.9738 Aa at 31.5C, accuracy 0.0001 Aa, sample dried
  over P2O5 against its hygroscopy) and expansion coefficients (Table 2,
  44.84e-6/K at 30C), read in the original. The COD entry 9007464 has
  the cell of Table 1 at 31.5C.
- P. Geeta Krishna, K. G. Subhadra and D. B. Sirdeshmukh, Acta Cryst. A54
  (1998) 253, doi:10.1107/S0108767397017388: B of Na and Br from X-ray
  powder intensities at 295 K (abstract and Table 1), in
  `input/krishna1998.csv`.
- R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969) 473,
  doi:10.1098/rspa.1969.0021: eps0 (Table 2), TO frequency from infrared
  transmission of thin films (Table 3) and eps_inf (Table 6) of NaBr at 2
  and 290 K, in `input/lowndes1969_nabr.csv`. Their eps_inf at 290 K is
  from refractive indices of the literature, that at 2 K derived from it.
- Y. Shen et al., Phys. Rev. Lett. 125 (2020) 085504: inelastic neutron
  scattering on NaBr from 10 to 300 K. Dispersion in figures only. Their
  Table I gives LO frequencies falling by about 5 to 8% from 10 to 300 K,
  used here only to say that the room temperature phonons are softer.
- Butt et al. 1993 (Acta Cryst. A49, 171), named by the triage as a
  source of Debye-Waller factors, has none for NaBr (Geeta Krishna et al.
  1998 say so too).
- EXFOR: searches for NaBr (`'NABR|NA-BR|SODIUM.?BROM' --process ''`) and
  for Br total cross sections below 100 eV (`'35-BR-0\(N,TOT' --emax 100`)
  found no total cross section of NaBr below 40 eV. Koester et al. 1981
  (21842019, Br, from liquid Br2 and bromide powders) and 1979 (21660017
  and 21660018, Na) give values at 1.26 and 5.19 eV, Egelstaff 1950
  (21376002) liquid bromine from 0.006 to 11 eV. These test only the free
  atom cross sections (see Validation).

## Structure

Kept: rock salt (Fm-3m), a=5.97324 Aa. Both sites are cubic (m-3m), so
their displacements are isotropic (no uij).

## Dynamics

Four candidates:

- the curves of the file (phonondb of 2018 without Born charges, processed
  by K. Ramic with OCLIMAX, grid from 4.25 to 25.25 meV),
- the phonondb entry mp-22916 in the NIMS repository, analysed with phonopy
  (`scripts/phonons.py`, Born charges included, no imaginary modes, also
  without Born charges for comparison),
- the force constants of the Materials Project (mp-22916, pheasy, with
  Born charges, a=5.9303 Aa), analysed with phonopy in the same script (no
  imaginary modes),
- the rigid-shell models I to V of Reid et al. 1970, recalculated with
  `scripts/shellmodel.py` (`ncdataprep.rocksalt`) from the parameters of
  their Table II at a=5.97324 Aa. The recalculation gives the TO and LO
  frequencies and elastic constants of their Table III for model II (4.03
  and 6.01 THz, C11, C12, C44 = 4.55, 0.92, 1.10 x 1e11 dyn/cm2) to the
  printed digits, and those of models I, IV and V within 0.03 THz and
  0.03 x 1e11 dyn/cm2. For model III it gives TO 3.98 and LO 6.01 THz
  against the printed 4.05 and 6.06 (elastic constants within 0.02), a
  difference not traced (it does not affect model II). The deformable-shell
  model II D (one more parameter, S = 4.7) is not recalculated: it is
  practically model II. Model II, which the authors consider the best, is
  used on a 100x100x100 mesh.

| | msd at 293K, file | shell model II | phonondb curves | phonopy (23^3 mesh) | mean energy, file | shell model II | phonondb |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Na | 0.02911 | 0.02492 | 0.02635 | 0.02549 Aa^2 | 17.17 | 17.16 | 17.37 meV |
| Br | 0.02468 | 0.02023 | 0.02149 | 0.02058 Aa^2 | 9.87 | 10.07 | 10.09 meV |

The curves of the Materials Project give 0.02722 (Na) and 0.02291 Aa^2
(Br), mean energies 17.32 and 9.97 meV.

(phonopy on its 23x23x23 mesh undersamples the acoustic modes near Gamma,
so its msd is 3 to 4% below that of the curves, which follow E^2 below
2 meV.) The file has the softest acoustic modes: its curves start at 4.25
meV and NCrystal extends them as E^2 from there, so the heat capacity
below 20 K is up to twice the measured one. Its optical band peaks at 17.5
meV and extends to 25 meV as the LO-TO splitting is missing, the shell
model has the TO peak at 16.9 meV and the LO band to 25 meV.

![VDOS](results/plots/vdos.svg)

## Validation

Heat capacity below 25 K (Birch et al. 1979), as apparent Debye
temperatures and as Cv/Cp - 1:

![Heat capacity below 25 K](results/plots/heatcapacity.svg)

(Two points of Table 1(b) left out, see Sources.)

| Cv/Cp - 1 | 2.7 K | 4.0 K | 10.1 K | 18.1 K | Debye temperature at 1 K |
| --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | +98% | +97% | +60% | +28% | 179 K |
| shell model II | +6% | +6% | +3% | +4% | 221 K |
| phonondb | +26% | +27% | +22% | +14% | 208 K |
| Materials Project | +66% | +65% | +36% | +18% | 190 K |

The elastic constants measured at 4 K (Reid et al., Table V) give 224.4 K,
as Birch et al. find (224.6 K). The shell model, fitted at 295 K, gives
221 K, as its elastic constants are those of the phonons measured at finite
wave vectors, which Reid et al. find nearer to the zero-sound elastic
constants than to the ultrasonic ones. All four candidates are above the
measured Cp at every point, the shell model by +1.6 to +6.9% (more than
the stated scatter of 1.5% at all 47 points), so none agrees with it. The
shell model describes the phonons at 295 K, which are softer than at low
temperatures: C11 is 20% larger at 4 K than at 295 K (Table V), and the
TO frequency of Lowndes and Martin 1969 is 9% higher at 2 K than at
290 K.

Heat capacity and entropy against NIST-JANAF:

![Heat capacity and entropy](results/plots/thermo.svg)

The entropy implies phonon energies +5.1%, +3.1% and +1.1% from those of
the file at 100, 200 and 298.15 K, +2.1%, +0.6% and -1.2% from those of the
shell model, +2.6%, +0.8% and -1.1% from those of phonondb and +3.5%,
+1.6% and -0.2% from those of the Materials Project. The
measurements of Gardner and Taylor 1964 from 7 to 300 K behind the table
would test the range from 20 to 100 K, where the candidates differ most
apart from the lowest temperatures (papers wanted).

Displacements: X-ray diffraction on a single crystal at 297 K (COD
3500146: Uiso Na 0.0228(14), Br 0.0215(6) Aa^2, Mo Ka, 24 reflections, no
extinction correction) and on a powder at 295 K (Geeta Krishna et al. 1998:
B Na 1.55(15), Br 1.14(10) Aa^2, msd 0.0196(19) and 0.0144(13) Aa^2):

![msd](results/plots/msd.svg)

| at 297 K | NCrystal 4.4.6 | shell model II | phonondb |
| --- | --- | --- | --- |
| Na vs COD 3500146 | +29% (4.8 sigma) | +11% (1.7 sigma) | +17% (2.8 sigma) |
| Br vs COD 3500146 | +16% (5.8 sigma) | -5% (1.7 sigma) | +1% (0.5 sigma) |

(Materials Project: Na +21%, 3.4 sigma, Br +8%, 2.8 sigma.)

The powder values are far below all three (Br 33% below the single
crystal). A single crystal refinement without extinction correction
underestimates U, so the single crystal values may be low too.

Phonon dispersion (Table I of Reid et al.) and sound velocities of the
ultrasonic elastic constants at 295 K:

![Dispersion](results/plots/dispersion.svg)

Over the 58 frequencies of Table I the shell model II is off by -0.2% on
average (rms 2.5%, at most -10% for TA at (0.1,0.1,0.1)), phonondb by -0.4%
(rms 4.2%, TA -4.9% and TO +2.0% on average). Modes are named by their
polarisation relative to the wave vector (`scripts/branches.py`), and the
calculated mode of the same name nearest to the measured frequency is
taken. The single TA branch of Table I along (xi,xi,0) matches the one
polarised along [001] in both calculations. Without Born charges phonondb
is off by rms 9%. The Materials Project, with its Born charges but with
shear waves 20% slower than the ultrasonic ones, is off by rms 6% (TA
-8.2% on average). The measured phonons rise more steeply than the
ultrasonic sound velocities (LA along (xi,0,0) by 6%), so both
calculations exceed them: the shell model by +3 to +11%, phonondb by -5
to +9%.

Lowndes and Martin 1969 give the TO frequency at the zone centre (0.5%),
and the LO frequency follows from their dielectric constants by the
Lyddane-Sachs-Teller relation, omega_LO = omega_TO sqrt(eps0/eps_inf)
(about 0.6%). Against the candidates (THz):

| | 290 K | 2 K | shell model II | phonondb | Materials Project | file |
| --- | --- | --- | --- | --- | --- | --- |
| TO | 4.017 | 4.377 | 4.033 (+0.4%, -7.9%) | 4.150 (+3.3%, -5.2%) | 4.107 (+2.2%, -6.2%) | |
| LO (Lyddane-Sachs-Teller) | 6.238 | 6.476 | 6.011 (-3.6%, -7.2%) | 6.137 (-1.6%, -5.2%) | 6.111 (-2.0%, -5.7%) | no LO-TO splitting, top 6.11 (-2.1%, -5.7%) |

(Differences against 290 K, then 2 K.) At 290 K the infrared values agree
with those Reid et al. extrapolate from their neutron data at 295 K (TO
4.04(6), LO 6.22(12) THz). The TO frequency falls by 8.2% from 2 to 290
K, consistent with the softening of the LO modes reported by Shen et al.
The shell model II is closest in TO and 3.6% low in LO (it gives 6.01 THz,
as in Table III of Reid et al.), phonondb 3.3% high in TO, 1.6% low in LO
(its eps_inf, 2.95, is 13% above the 2.60 of Lowndes and Martin). The
curves of the file reach 6.11 THz only because they lack the LO-TO
splitting. The comparison confirms Table I and changes no conclusion.

Total cross sections, with and without Bragg scattering, at 293 and 77 K:

![Total cross sections](results/plots/xs.svg)

Below the Bragg cut-off the candidates are within 0.2% of the file (the
inelastic part is small against the absorption and incoherent parts). The
Bragg cross section near 1 Aa is 19.5% (shell model) and 13.2% (phonondb)
above that of the file at 293 K, 8.0% and 5.5% at 77 K (Materials Project
7.2% and 3.1%), from the smaller
displacements. Epithermal: Koester et al. give 10.02(4) b per NaBr at
1.26 eV and 9.73(5) b at 5.19 eV (Br plus Na), NCrystal 9.81 and 9.28 b.
For Br alone they are +2.8% and +6.9% above the NCrystal free atom value
(bound scattering length and 1/v capture), for Na +0.6% and +0.5%. Br has
resonances from 35.8 eV, so the 1/v capture is not exact at 5 eV.
Egelstaff 1950 (liquid bromine) agrees with the free atom Br within 1% from
0.1 to 3 eV and 2% from 3 to 11 eV. No error in the NCrystal element data
is shown.

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`), for the proposed file
(`output/NaBr_sg225_SodiumBromide.ncmat`, VDOS of the shell model II) as
the data file: plots of the heat capacity against Birch et al. 1979 below
20 K, and with NIST-JANAF Br-027 up to 300 K, of the entropy up to
1000 K, of the msd of Na and Br against the single crystal (COD 3500146)
and powder (Geeta Krishna et al. 1998) X-ray values, of the phonon
spectrum, and of the phonon dispersion (Table I of Reid et al., the
sound velocities of the elastic constants and the TO and LO frequencies
of Lowndes and Martin 1969 at 2 and 290 K, against the branches of the
shell model II, tied to the data file, of phonondb and, on request, of
the Materials Project), with phonondb and the Materials Project as extra
data files, and the summary of `results/summary.md` (written by
`scripts/plots.py`). The file of NCrystal 4.4.6 is not shipped: the
comments and the summary give the numbers of its curves (OCLIMAX,
phonondb input files of 2018) by their source.

## Open issues

See `open.json`: the choice of the VDOS (shell model II proposed, no
candidate within the scatter of the heat capacity below 20 K), the header
update, and the paper of Gardner and Taylor 1964.

## References

- R. W. G. Wyckoff, Crystal Structures vol. 1 (1963), COD 9008677.
- V. T. Deshpande, Acta Cryst. 14 (1961) 794,
  https://doi.org/10.1107/S0365110X61002357, COD 9007464.
- J. S. Reid, T. Smith and W. J. L. Buyers, Phys. Rev. B 1 (1970) 1833,
  https://doi.org/10.1103/PhysRevB.1.1833
- J. A. Birch, J. G. Collins and G. K. White, Aust. J. Phys. 32 (1979)
  463, https://doi.org/10.1071/PH790463
- P. Geeta Krishna, K. G. Subhadra and D. B. Sirdeshmukh, Acta Cryst. A54
  (1998) 253, https://doi.org/10.1107/S0108767397017388
- R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969) 473,
  https://doi.org/10.1098/rspa.1969.0021
- Y. Shen et al., Phys. Rev. Lett. 125 (2020) 085504,
  https://doi.org/10.1103/PhysRevLett.125.085504
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, https://doi.org/10.1021/acs.jctc.0c00569
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- NIST-JANAF Thermochemical Tables, https://doi.org/10.18434/T42S31
