# BaO_sg225_BariumOxide

## Summary

- **Lattice parameter changed** in `results/BaO_sg225_BariumOxide.ncmat`
  from 5.523 to 5.5391 Aa (density 6.0450 to 5.9925 g/cm3, -0.9%). The
  file took 5.523 Aa from Wyckoff (1963, COD 9008599), 0.29% below three
  precise room temperature values: Zollweg (1955) 5.53912(13) Aa at 25C
  (powder of stoichiometric BaO, two cameras, 5.53915(13) with the
  second), Vidal-Valat et al. (1978) 5.539(3) Aa at 293K (single crystal),
  and NBS Monograph 25 sec. 9, 5.5393 Aa at 25C (as quoted by Vetter and
  Bartels 1973, not held). 5.523 Aa is close to the 5.5240 Aa that Zollweg
  extrapolates to 0K. Bragg cross sections change by 1.15% on average
  (0.5 to 6 Aa), total cross sections at 293K by at most 0.4% (0.5 to 8
  Aa, away from the Bragg edges, which move by 0.29%). This is a quick fix as for LiH and ZnO, and can be reverted by
  setting `a` in `scripts/produce.py` back to 5.523 (see `open.json`).
- **Header updated** in `results/`: phase range 0 to 2286K (NIST-JANAF,
  the file said 2196K), structure reference with title and journal,
  OCLIMAX reference without Kolesnikov (not an author) and with its DOI,
  phonondb address replaced by the version of 2018 and its entry in the
  NIMS Materials Data Repository (the Kyoto address is dead), the missing
  non-analytic term and the start of the curves at 5.25 meV, the zone
  centre phonons of the calculation against those measured by neutrons,
  msd of the curves against X-ray diffraction, the heat capacity against
  Gmelin (1969), no uij on the cubic sites. O written at 1/2,1/2,1/2
  (0,0,1/2 is the same orbit). VDOS curves of `results/` unchanged.
- **New VDOS proposed** in `output/BaO_sg225_BariumOxide.ncmat` (question
  in `open.json`): a shell model fitted to the 99 phonons measured by
  Chang et al. (1975) and the elastic constants of Vetter and Bartels
  (1973), `scripts/shellmodel.py`. It reproduces the measured phonons to
  0.14 THz rms, where phonondb (PBEsol) is off by 0.63 THz and puts the
  transverse optical phonons at the zone centre 33% too low, and the
  measured heat capacity within 0.7% from 100 to 200K, where the curves of
  NCrystal 4.4.6 are 4.6% and 1.2% above it. Its weak points: its
  displacements at 293K are 15% (Ba) and 18% (O) below the X-ray values of
  Vidal-Valat et al. (1978), and its entropy at 298.15K is 3.5% below
  NIST-JANAF (2.5 to 2.9% with the entropy of thermal expansion), nearly
  all from below 50K, where the heat capacity measured on a pressed
  powder is far above that of every calculation.
- **No candidate agrees with all measurements** within their
  uncertainties, as docs/process.md asks of a proposal: the shell model
  and the DFT calculations are 9 to 18% below the X-ray displacements
  (2.5% uncertainty), the curves of NCrystal 4.4.6 6% above (Ba) and
  below (O), and all are 11 to 42% below Gmelin's Cp at 10 to 20K
  (accuracy 0.5%, the calculations 33 to 42%). The curves of NCrystal 4.4.6
  and of the DFT calculations are also 3.1 to 6.2% above Cp from 50 to
  100K, where a harmonic Cv must lie below it. The shell model is
  proposed because it fits the phonons measured on single crystals and
  Cp from 50 to 290K, and the two other measurements are set aside: the
  low temperature Cp of the powder disagrees with the elastic constants
  and the neutron phonons of single crystals (below), and the X-ray
  displacement of Ba would need phonons 7.6% softer than the shell model,
  which is on average 1.9% softer than the transverse acoustic phonons
  measured by neutrons at the same temperature. Neither reason is a proof:
  the maintainer decides (`open.json`).
- **Debye temperature at 0K settled**: the 232(0.5)K of Gmelin (1969),
  from Cp of a pressed powder at 1.2 to 4.2K, disagrees with 291(24)K
  from the elastic constants of a single crystal at room temperature
  (Vetter and Bartels 1973), 310K with the constants extrapolated to 0K
  with their measured temperature derivatives, and the acoustic phonons
  of Chang et al. near the zone centre are faster still. All calculations
  give 286 to 304K. The low temperature excess of Gmelin's Cp is not from
  the phonons of the crystal, and the agreement of the curves of NCrystal
  4.4.6 at 2K (231K) comes from the E^2 extension below 5.25 meV, which
  puts too many Ba phonons there.
- No total cross section of BaO is in EXFOR, and no measured phonon
  spectrum (VDOS) was found.

## Review of the existing file

- Header: "Structure converted with ncrystal_onlinedb2ncmat from"
  Wyckoff 1963, COD 9008599 (AMCSD 0011277), a=5.523 Aa, no temperature.
  Compatible: COD 1011362 (Gerlach 1922, a=5.496(20)), COD 5910030
  (Wyckoff 1931, a=5.50), mp-1342. Kept, all rock salt BaO. A COD search
  for Ba and O finds no other rock salt BaO (the other entries are BaO2,
  BaO1.x and a P4/nmm phase, COD 1527735).
- "exists from 0 to 2196K": NIST-JANAF gives T_fus = 2286(15)K. Fixed.
- phonondb address http://phonondb.mtl.kyoto-u.ac.jp/ph20180417/d001/mp-1342.html
  is dead: replaced by the NIMS MDR entry
  (https://mdr.nims.go.jp/datasets/0ffa73a5-793e-4941-be48-cb69d52f141e),
  with the version of 2018 named.
- OCLIMAX reference lists Kolesnikov, who is not an author, and has a line
  of 81 characters: fixed.
- Element data of NCrystal for Ba (b = 5.07 fm, sigma_inc = 0.15 b,
  sigma_abs = 1.1 b) and O agree with Sears (1992).
- Density 6.0450 g/cm3 (5.523 Aa), against the X-ray density of 5.992
  g/cm3 that Vetter and Bartels quote for 25C. 5.5391 Aa gives 5.9925.
- VDOS curves: PBEsol force constants of phonondb mp-1342 without the
  non-analytic term, processed by OCLIMAX, from 5.25 meV. That
  calculation gives TO(Gamma) = 2.91 THz, 33% below the 4.32(6) THz
  measured by Chang et al. (1975). The OCLIMAX curve of Ba is too high at
  low energies: VDOS/E^2 of 7.25e5 1/eV^3 below 5.25 meV (where NCrystal
  extends it as E^2), against 4.0e5 at 3 meV with phonopy from the same
  force constants, and the part of <coth(E/2kT)/E> at 293K from below 8
  meV is 407 1/eV against 281. So the msd of Ba at 293K is 0.0106 Aa^2 in
  the file against 0.0090 with phonopy (dense mesh limit), +18%.

## Sources

- Structure: R. J. Zollweg, Phys. Rev. 100 (1955) 671,
  doi:10.1103/PhysRev.100.671: a = 5.53912(13) Aa at 25C (text, p. 671),
  5.5240 Aa extrapolated to 0K, linear expansion 12.8(9)e-6/K from 200 to
  400K. Excess Ba (coloured crystals) lowers a. Confirmed by Vidal-Valat
  et al. (1978), 5.539(3) Aa (Table 1). COD entries and the relaxed
  structure of mp-1342 (a = 5.5808 Aa) in `input/`.
- Phonons, calculated: phonondb mp-1342 (PBEsol, Born charges 2.787,
  eps_inf 4.453, 2x2x2 conventional supercell, relaxed a = 5.5337 Aa, A.
  Togo, NIMS MDR, CC-BY-4.0), with phonopy in `scripts/phonons.py`, with
  and without the non-analytic term. The force constants of the Materials
  Project for mp-1342 (pheasy, Born charges 2.778, eps_inf 4.384, a =
  5.5329 Aa), also with phonopy, with the non-analytic term. No imaginary modes in either.
- Phonons, measured: S. S. Chang, C. W. Tompson, E. Gurmen, L. D.
  Muhlestein, J. Phys. Chem. Solids 36 (1975) 769,
  doi:10.1016/0022-3697(75)90100-6. 99 phonons at room temperature along
  [100], [110] and [111] (Table 1, triple-axis spectrometer, crystals of
  about 1 cm3, uncertainties twice the standard deviation of the fitted
  peaks, three LA phonons along [110] from constant energy scans without
  uncertainty), TO(Gamma) 4.32(6) and LO(Gamma) 13.02(3) THz. At 80K
  TO(Gamma) is 6% lower, TO(X) 5%, LO(X) 3% and LO(Gamma) 2%, TA(X) and
  TO(L) unchanged (text, p. 772): the optical modes soften on cooling,
  which a fit to the room temperature phonons does not describe. Their
  15 parameter shell model (Table 2) and three body model (Table 3) are
  not in the form of `ncdataprep.rocksalt`: with the 11 parameters of
  Table 2 that it takes, it gives imaginary modes. Their VDOS (Fig. 2) is
  only a figure. Table 1 transcribed into `input/chang1975_table1.csv`,
  Table 4 (elastic constants, column I those of Vetter and Bartels, II
  and III of their models) into `input/chang1975_table4.csv`. Along
  [110] Chang et al. label the branches TA, TA1, TO and TO1: TA ends at
  the LA(X) frequency (4.11 THz), so TA and TO are polarised along [001]
  and TA1 and TO1 along [1-10]. The fit tries both assignments and keeps
  this one (lower chi^2).
- Heat capacity: E. Gmelin, Z. Naturforsch. A 24 (1969) 1794,
  doi:10.1515/zna-1969-1120, Cp of pressed BaO powder (0.3149 mol) from
  1.2 to 300K, smoothed table (BaO column, accuracy better than 0.5%),
  Debye temperature at 0K 232(0.5)K (text and abstract), in
  `input/gmelin1969_cp.csv`. The captions of the two tables are swapped
  on the page. Three rows are misprints and left out: 4K is printed
  "1 936" without decimal point (above the values at 5 to 10K), 130K
  35 980 is 300 below the mean of 120 and 140K where the table is smooth
  within 30, and 300K 47 500 is 810 above 290K (steps of 300 to 360 from
  250 to 290K, NIST-JANAF 47 329 at 300K). A second independent
  transcription of the table agrees in every value. The entropy at
  273.15K is 65.9(0.1) in the table and 66.9 in the abstract. E. Gmelin, Z.
  Naturforsch. A 25 (1970) 887, doi:10.1515/zna-1970-0614: moments of
  the spectrum derived from Cp (not used).
- Heat capacity and entropy: NIST-JANAF table Ba-034. Per its text, Cp
  from 1.4 to 310K is from Gmelin (1969), with several misprints of his
  table corrected and the values above 240K smoothed again, and
  S(298.15K) = 72.069(0.38) J/(K mol). Above 300K from enthalpy
  measurements (Lander, 391 to 1299K).
- Displacements: G. Vidal-Valat, J. P. Vidal, K. Kurki-Suonio, Acta Cryst.
  A 34 (1978) 594, doi:10.1107/S0567739478001254, X-ray diffraction (Mo
  Ka) on a single crystal of BaO at 293K, B(Ba) = 0.79(2) and B(O) =
  1.19(3) Aa^2 corrected for thermal diffuse scattering (Table 2), a =
  5.539(3) Aa (Table 1), in `input/vidalvalat1978.csv`. Not corrected for
  extinction (1 to 2% in the first reflections, p. 596: an analysis with
  it corrected gave no significant change), strong absorption (mu =
  214.8 1/cm), B varies by 5 to 7% with the cut-off of the reflections
  used, as random oscillations around constant values (p. 596). R. K. Singh and S. P. Sanyal, phys. stat. sol. (b) 114 (1982) 637,
  doi:10.1002/pssb.2221140241, is a calculation (three body shell model).
- Elastic constants: V. H. Vetter, R. A. Bartels, J. Phys. Chem. Solids
  34 (1973) 1448, doi:10.1016/S0022-3697(73)80046-0, ultrasonic pulse
  echo, 25C (Table 1): C'11 = (C11+C12+2C44)/2 = 108(6), C44 = 34(4),
  C' = (C11-C12)/2 = 38(5), Bs = 61(7) GPa, and their temperature
  derivatives, in `input/vetter1973_table1.csv`. So C11 = 111.7 and C12 =
  35.7 GPa.
- Total cross sections: none for BaO in EXFOR. Searched for `\bBAO\b`
  (12634047, Dunning 1935, Maxwellian spectrum, and MeV inelastic data
  14521068, 31816105, 31816106, 31816213, 41188002), `BARIUM.?OXIDE`,
  `\bBA-O\b`, `8-O-CMP BA`, `56-BA-CMP` (13729002, BaCO3 above 12.7 eV),
  `BA.?O\b` (18 entries, all MeV or BaCO3) and `56-BA-0 OXID` (40680049,
  40680051, MeV). So no `total_xs` plot.
- Not checked (would add detail, not decide): C. T. Anderson, J. Am.
  Chem. Soc. 57 (1935) 429 (Cp 56 to 299K, used by NIST-JANAF only as a
  comparison), K.-O. Park and J. M. Sivertsen, Phys. Lett. A 55 (1975) 62
  (elastic constants of annealed crystals), Z. P. Chang and E. K. Graham,
  J. Phys. Chem. Solids 38 (1977) 1355 (elastic properties of rock salt
  oxides).

## Structure

Rock salt, Ba at 0,0,0 and O at 1/2,1/2,1/2, a = 5.5391 Aa (Zollweg 1955,
25C, rounded to 4 decimals). Bragg cross sections (`structures.svg`):
COD 9008599 (and the file of NCrystal 4.4.6) differ by 1.15% on average
from 0.5 to 6 Aa, COD 1011362 by 3.3%, COD 5910030 by 3.0% (both a = 5.50
Aa or less, early measurements) and the relaxed mp-1342 by 3.6%. Both
sites are m-3m, so no uij.

## Dynamics

### Candidates

- NCrystal 4.4.6 (in `results/`, with the cell fix): OCLIMAX, phonondb of
  2018 without Born charges, from 5.25 meV.
- Shell model, proposed (`output/BaO_sg225_BariumOxide.ncmat`,
  `scripts/shellmodel.py`): `ncdataprep.rocksalt` at a = 5.5391 Aa, short
  range forces between the shells of nearest neighbours (A, B) and of O
  second neighbours (A2, B2), ionic charge Z, polarisabilities alpha and
  short range polarisabilities d of both ions (9 free parameters), fitted
  to the 99 phonons of Chang et al. (sigma half the printed uncertainty,
  with 0.03 THz added in quadrature, 0.1 THz for the constant energy
  scans) and to the 7 sound velocities of the elastic constants of Vetter
  and Bartels. Fit: A = 31.7(1.1), B = -5.19(26), A2 = -1.57(36), B2 =
  0.284(63), Z = 1.910(39), alpha1 = 0.0369(39), d1 = -0.023(31),
  alpha2 = 0.0527(49), d2 = 0.404(30) (units of rocksalt.py, errors
  scaled by sqrt(chi^2/dof) = 2.7), chi^2/dof = 7.4, rms deviation 0.141
  THz, at most 0.51 THz (LO along [110] at xi = 0.9). Elastic constants of
  the model C11 = 114.7, C12 = 44.8, C44 = 36.8 GPa. Two other variants
  were fitted: Ba-Ba second neighbours instead of O-O (chi^2/dof 8.5,
  rms 0.158 THz) and both (7.39, 0.140 THz, 11 parameters, not
  significantly better). Their msd of Ba at 300K are 0.00842 and 0.00839
  Aa^2 against 0.00860 for the model kept (2% model spread), their
  TO(Gamma) 4.51 and 4.47 THz. VDOS on a Gamma-centred 100^3 mesh reduced
  by the cubic symmetry, gaussian of 0.3 meV, curves from 2 meV. The
  spread of the msd at 293K over 40 parameter sets drawn from the
  covariance of the fit is 1.2% (Ba) and 1.0% (O). The Debye temperature
  of the elastic constants of the model is 294K, that of the data file at
  2K 286K: at 2 meV the VDOS/E^2 of the curves is 8% above the elastic
  limit. Most of it is dispersion of the acoustic branches: with a
  140^3 mesh and a gaussian of 0.15 meV it is still 7% (288K). The msd at
  293K of the mode sum of the model, extrapolated in 1/n from the meshes
  40^3 to 140^3, is 0.00846 (Ba) and 0.01237 Aa^2 (O), so the curves
  with their E^2 extension give 1.0% (Ba) and 0.1% (O) more, less than
  the spread of the fit.
- phonondb (`output/BaO_sg225_BariumOxide_phonondb.ncmat`): phonopy with
  the non-analytic term, 25^3 mesh, curves from 2 meV. msd at 293K with
  NCrystal Ba 0.00913, O 0.01356 Aa^2, phonopy dense mesh limit 0.00904
  and 0.01357 (meshes 31, 45 and 61, linear in 1/n).
- Materials Project (`output/BaO_sg225_BariumOxide_mp.ncmat`): phonopy
  from the pheasy force constants with the non-analytic term from its Born
  charges, 25^3 mesh, curves from 2 meV.
- phonondb without the non-analytic term (VDOS plot only): mean energies
  Ba 11.79, O 27.46 meV, against 11.50 and 27.27 meV for NCrystal 4.4.6.

![VDOS](results/plots/vdos.svg)

The shell model has its O spectrum higher (mean energy 29.58 meV,
against 27.3 to 28.0 meV for the calculations), with a sharp peak at 25.5
meV from the flat transverse optical branches that the measurements show
at 5 to 6.5 THz, and Ba slightly higher (12.34 meV against 11.5 to 11.8).

### Against the measurements

All numbers from `scripts/plots.py`. Cv/Cp-1 against Gmelin (1969), msd
against Vidal-Valat et al. (1978), sound velocities against those of
Vetter and Bartels (1973), rms of the measured phonons of Chang et al.
(1975) against the nearest calculated branch.

| | NCrystal 4.4.6 | shell model (proposed) | Materials Project | phonondb | measured |
|---|---|---|---|---|---|
| TO(Gamma) [THz] | 2.91 | 4.48 (+3.7%) | 2.99 (-31%) | 2.91 (-33%) | 4.32(6) |
| LO(Gamma) [THz] | - | 12.91 (-0.8%) | 11.71 (-10%) | 11.64 (-11%) | 13.02(3) |
| phonons, rms [THz] | - | 0.13 | 0.55 | 0.63 | 99 phonons |
| sound velocities | - | -4.0 to +5.0% | +7.7 to +13.3% | +2.1 to +13.5% | 2.38 to 4.32 km/s |
| Cv/Cp-1, 10K | -11% | -42% | -36% | -35% | Gmelin |
| Cv/Cp-1, 20K | -24% | -40% | -33% | -34% | |
| Cv/Cp-1, 50K | +6.2% | -3.1% | +3.1% | +3.7% | |
| Cv/Cp-1, 100K | +4.6% | -0.1% | +3.3% | +3.8% | |
| Cv/Cp-1, 200K | +1.2% | -0.7% | +0.6% | +0.8% | |
| Cv/Cp-1, 290K | +0.4% | -0.6% | +0.1% | +0.2% | (Cp-Cv)/Cp 1.4% |
| S/S-1, 298.15K | +1.5% | -3.5% | -0.4% | -0.1% | NIST-JANAF |
| same, with S of Cp-Cv | +2.1 to +2.4% | -2.9 to -2.5% | +0.2 to +0.6% | +0.5 to +0.9% | |
| S - S(Gmelin), 50K [J/(K mol)] | -0.64 | -2.06 | -1.36 | -1.33 | |
| S - S(Gmelin), 290K [J/(K mol)] | +1.19 | -2.38 | -0.15 | +0.09 | 70.64 |
| Theta at 2K [K] | 231 | 286 | 304 | 290 | 232(0.5) Gmelin, 291(24) elastic |
| msd Ba, 293K [Aa^2] | 0.0106 (+6%) | 0.0085 (-15%) | 0.0091 (-9%) | 0.0091 (-9%) | 0.0100(3) |
| msd O, 293K [Aa^2] | 0.0141 (-6%) | 0.0124 (-18%) | 0.0130 (-13%) | 0.0136 (-10%) | 0.0151(4) |

![dispersion](results/plots/dispersion.svg)

![heat capacity](results/plots/heatcapacity.svg)

- **Dispersion**: the shell model follows all branches (rms 0.14 THz
  matched by polarisation). The DFT calculations have the transverse
  optical branches too low by 1.4 THz at Gamma and 1.1 THz at X, the
  longitudinal ones 1.3 to 1.4 THz too low at the zone centre, and their
  LA branches too steep (sound velocities up to 13.5% and 13.3% too
  high).
  The acoustic phonons of Chang et al. nearest to the zone centre move
  faster than the sound of the elastic constants: frequency over wave
  vector TA[100] +12.8% (xi = 0.2), LA[100] +4.6% (0.2), TA[111] +12.5%
  (0.1), LA[111] +1.0% (0.1). These are lower limits of the slope at
  Gamma, so C44 from neutrons would be at least 27% above the 34(4) GPa
  of Vetter and Bartels. Small q triple-axis data can be biased by the
  resolution, so the fit takes both, and its transverse sound velocities
  fall between them (C44 = 36.8 GPa).
- **Heat capacity**: from 50 to 290K the shell model is the closest to
  Gmelin (within 3.1%, and within 0.7% from 100K), and, as a harmonic Cv,
  should lie below Cp by (Cp-Cv)/Cp = 0.7% at 100K (an upper limit) to
  1.4% at 290K (from the expansion coefficient of Zollweg 1955, Bs of
  Vetter and Bartels and the molar volume). The DFT calculations are
  3.3 to 3.8% above Cp at 100K, against an expected Cv slightly below:
  their transverse optical phonons are too soft. The NCrystal 4.4.6
  curves are +4.6%.
- **Debye temperature**: Gmelin's Cp gives an apparent Debye temperature
  of 227K at 5K, 210K at 10K and 188K at 20K (`heatcapacity.svg`,
  bottom panel), all calculations 286 to 304K at 2K and the elastic
  constants 291(24)K at room temperature and 310K extrapolated linearly
  to 0K (the derivatives fall to zero at low temperatures, so an upper
  limit). From 50K up the apparent Debye temperature of Gmelin's Cp
  follows that of the shell model. The low temperature excess of the
  powder is beyond the uncertainties of the elastic constants (2.5
  standard deviations at room temperature), the neutron phonons point
  the other way, and BaO is very hygroscopic (Gmelin reports a low
  temperature excess for CaO samples kept in air). So it is taken as not
  from the phonons of the crystal, and Theta(2K) does not decide between
  the candidates.
- **Entropy**: the shell model is 2.38 J/(K mol BaO) below the entropy of
  Gmelin's Cp at 290K (70.64 J/(K mol), with the Debye law of 232K below
  5K), 2.06 of it from below 50K, where the powder's Cp is far above all
  calculations. NIST-JANAF takes its Cp below 300K from Gmelin, so it
  carries the same low temperature excess. The DFT calculations match
  NIST-JANAF at 298.15K because their Cv excess from 50 to 200K (too soft
  optical modes) makes up for the deficit below 50K. The harmonic entropy
  lacks the entropy of the thermal expansion term Cp - Cv, 0.41 J/(K mol
  BaO) at 298.15K with the expansion scaled with Cp (Grueneisen) and 0.69
  with a constant expansion (an upper limit): with it, the shell model is
  2.9 to 2.5% below NIST-JANAF, phonondb 0.5 to 0.9% above, the Materials
  Project 0.2 to 0.6%. The table above compares harmonic entropies, the
  heat capacity comparisons take Cp - Cv into account.
- **Displacements**: all calculations are below the X-ray values, the
  shell model most (-15% Ba, -18% O). Its spread over the fit (1.2%), the
  model variants (2%) and the processing of its curves (1.0% for Ba) do
  not cover this, nor does its 0.7 to 1.4% stiffness against Cp above
  100K. The X-ray B values vary by 5 to 7% with the reflections used
  (random oscillations, p. 596), and come from a strongly absorbing
  crystal. Extinction (1 to 2%) was not corrected, which if anything
  lowers B, and Vidal-Valat et al. found no significant change with it
  corrected, so it does not explain the gap. The neutron phonons do
  argue against the X-ray value of Ba: the transverse acoustic phonons,
  which carry most of its displacements, are measured 1.9% above the
  shell model on average (33 phonons, TA[100] -10% to +5%, TA[111] -16%
  to +4%, TA[110] -5% to +4%, model against measured, the largest
  deviations nearest to the zone centre), while a Ba displacement 17%
  above the shell model needs phonons 7.6% softer than it. This is the
  main weak point of the proposal. No other measurement of the
  displacements in BaO was found (OpenAlex searches find only Vidal-Valat
  et al. and the calculation of Singh and Sanyal 1982).

![msd](results/plots/msd.svg)

Total cross sections (`xs.svg`) against the file of NCrystal 4.4.6 at
293K, 0.5 to 8 Aa, on a grid of 0.1 Aa (away from the Bragg edges, which
the cell fix moves by 0.29%): shell model -1.7% to +0.4% (-9.6% to -1.4% without
Bragg scattering), phonondb -0.7% to 0.0% (-5.0% to -0.3%), Materials
Project -0.8% to +0.1% (-6.4% to -0.6%). At 20K within 0.5% with Bragg
scattering.

## Validation

`results/datalib/` (copied to ncrystal-datalib): the validation file is
written for the proposed `output/BaO_sg225_BariumOxide.ncmat` as the data
file, with phonondb and the Materials Project as extra data files.

- heat capacity: Gmelin (1969), 5 to 290K (4, 130 and 300K left out as
  misprints), and NIST-JANAF from 100K, plotted up to 230K, above which
  (Cp-Cv)/Cp exceeds the spread of the candidates.
- entropy: NIST-JANAF, 100 to 2200K. No other measured entropy.
- displacements of Ba and of O: Vidal-Valat et al. (1978), 293K only. No
  other temperature or study found.
- phonon spectrum: no measurement found (no_data_reason).
- dispersion: the 99 phonons of Chang et al. (1975) at room temperature
  (constant energy scans as their own series), the sound velocities of
  Vetter and Bartels (1973) at room temperature, and the branches of the
  shell model, phonondb and the Materials Project, each tied to its data
  file. No dispersion at other temperatures in numbers (the 80K points of
  Chang et al. are only described in the text).
- no total cross section plot: none in EXFOR.

Plots in `results/plots/`: `structures.svg`, `vdos.svg`,
`heatcapacity.svg` (with apparent Debye temperatures), `thermo.svg`,
`msd.svg`, `xs.svg`, `dispersion.svg`.

## Upstream errors

- COD 9008599 (Wyckoff 1963, BaO, via AMCSD 0011277): a = 5.523 Aa, 0.29%
  below room temperature measurements (Zollweg 1955: 5.53912(13) Aa at
  25C, Vidal-Valat et al. 1978: 5.539(3), NBS Monograph 25 sec. 9: 5.5393).
  Read as kX it would be 5.534 Aa, still 0.09% low. The book was not
  checked. (In UPSTREAM_ERRORS.md.)

## Open issues

- New VDOS (shell model) for the maintainer to decide, see `open.json`.
- The displacements of the shell model are 15 to 18% below the only
  measured ones (X-ray, Vidal-Valat et al. 1978). A second measurement
  would decide whether the X-ray values or the model are off, but none
  was found, so no paper is requested.
- The optical modes soften on cooling (Chang et al., 80K), which a fit to
  room temperature phonons does not describe: at low temperatures the
  optical modes of the shell model are a few per cent too high.

## References

- R. J. Zollweg, Phys. Rev. 100 (1955) 671, doi:10.1103/PhysRev.100.671.
- S. S. Chang, C. W. Tompson, E. Gurmen, L. D. Muhlestein, J. Phys. Chem.
  Solids 36 (1975) 769, doi:10.1016/0022-3697(75)90100-6.
- E. Gmelin, Z. Naturforsch. A 24 (1969) 1794, doi:10.1515/zna-1969-1120.
- E. Gmelin, Z. Naturforsch. A 25 (1970) 887, doi:10.1515/zna-1970-0614.
- G. Vidal-Valat, J. P. Vidal, K. Kurki-Suonio, Acta Cryst. A 34 (1978)
  594, doi:10.1107/S0567739478001254.
- V. H. Vetter, R. A. Bartels, J. Phys. Chem. Solids 34 (1973) 1448,
  doi:10.1016/S0022-3697(73)80046-0.
- R. K. Singh, S. P. Sanyal, phys. stat. sol. (b) 114 (1982) 637,
  doi:10.1002/pssb.2221140241.
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed., J. Phys. Chem.
  Ref. Data Monograph 9 (1998), table Ba-034, doi:10.18434/T42S31.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  doi:10.1016/j.scriptamat.2015.07.021 (phonondb, phonopy).
- A. Togo, J. Phys. Soc. Jpn. 92 (2023) 012001, doi:10.7566/JPSJ.92.012001
  (phonondb, phonopy).
- A. Jain et al., APL Mater. 1 (2013) 011002, doi:10.1063/1.4812323
  (Materials Project).
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, doi:10.1021/acs.jctc.0c00569 (OCLIMAX).
- V. F. Sears, Neutron News 3 (1992) 26, doi:10.1080/10448639208218770.
