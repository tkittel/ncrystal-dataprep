# NaCl_sg225_SodiumChloride

## Summary

- **Data file unchanged**: `results/NaCl_sg225_SodiumChloride.ncmat` is the
  file of NCrystal 4.4.6. No error in cell, density or positions was found
  (a=5.6401 Aa at 25C, Walker et al. 2004, agrees with Wyckoff 1963,
  Wang and Reeber 1996 at 300 K and Mettler et al. 2023 at 295 K).
- Header points, not applied (the file is not changed): the title has a
  double space, "Sodium Chloride" instead of the agreed "Sodium chloride
  (NaCl, halite, cubic, SG-225 / Fm-3m)", and the sample text of the CIF in
  the quoted title. The phase range ends at 1000 K (NaCl melts at
  1073.8 K). The structure reference has no journal and DOI. The OCLIMAX
  paper is given a third author (Kolesnikov) it does not have, its line is
  longer than 80 characters, the phonondb address no longer resolves, the
  tool name `ncrystal_onlinedb2ncmat` no longer exists, the curves start at
  6.1 meV without saying so, and Cl is listed at (0,0,1/2) instead of
  (1/2,1/2,1/2) of the CIF (same Wyckoff orbit 4b).
  `output/NaCl_sg225_SodiumChloride_header.ncmat` is the file with only
  its header brought up to date, for the case that its VDOS is kept.
- **Proposed, not applied**: the VDOS of the shell model II of Schmunk
  and Winder 1970, fitted by them to the phonons measured at 300 K and
  recalculated from their parameters
  (`output/NaCl_sg225_SodiumChloride.ncmat`). Its msd at
  293 K is -2% (Na) and -3% (Cl) from the values recommended by Butt et
  al. 1993 (file +9% and +13%), its entropy at 298.15 K -0.1% from Archer
  1992 (file +0.8%). Its heat capacity matches the measured one below 6 K
  (-1.2 to +1.4%), but from 8 to 40 K its harmonic Cv is +6.6 to +10.9%
  above the measured Cp, 7 to 11 standard errors, which a harmonic Cv can
  not be (file +42 to +69% below 20 K). Its Debye temperature at 0 K, 314
  K, equals the calorimetric one by coincidence: fitted at 300 K, the
  model has elastic constants which give 316 K, between the 306 K of
  those at room temperature and the 322 K of those measured at 4.2 K. It gives the 9
  frequencies measured at Gamma, X and L at 300 K, to which it was
  fitted, with an rms deviation of 2.0%. The validation page is written
  for this proposed file as the data file.
- **No candidate passes all checks.** The shell model II and phonondb fail
  the heat capacity below 40 K (Cv above Cp by up to 11% and 29%), the
  shell model 2 of Raunio and Rolandson fails the msd at 293 K (-9% and
  -6% from Butt et al.) and lies 5 to 7% below the heat capacity under 6
  K. The shell model II is proposed as the best near room temperature,
  where the material is mostly used.
- Also judged: the phonondb entry mp-22862 (PBEsol, with Born charges,
  `output/NaCl_sg225_SodiumChloride_phonondb.ncmat`): msd +1% and +4%,
  entropy at 298.15 K -0.1%, equal at room temperature, but its transverse
  acoustic phonons are 6% below those measured at 80 K, so its heat
  capacity is +19 to +29% from the measured one below 20 K, and it gives
  the frequencies at 300 K with 4.0% rms (the shell model II 2.0%, a fit
  to them).
- Alternative for cryogenic use: the shell model 2 of Raunio and Rolandson
  1970, fitted to the phonons measured at 80 K and recalculated from their
  parameters (`output/NaCl_sg225_SodiumChloride_raunio.ncmat`). Its heat capacity is
  within 3% of the measured one from 8 to 100 K (-7 to -5% below 6 K), its
  entropy within 0.6% of Archer 1992 up to 100 K, but its msd at 293 K are
  -9% (Na) and -6% (Cl) from Butt et al.: the measured phonons soften by
  2.6% on average from 80 to 300 K, which a single VDOS cannot follow.
- Also judged: the force constants of the Materials Project (mp-22862,
  pheasy, with Born charges, `output/NaCl_sg225_SodiumChloride_mp.ncmat`):
  -7 to +14% from the heat capacity below 20 K, 3.4% rms from the
  frequencies at 80 K, but msd -6% (Na) and 0% (Cl) from Butt et al. at
  293 K (-10% and -12% from Mettler et al.).
- Findings outside the file: the NCrystal element data of Cl give 8% more
  than the free Cl cross section measured at 5.19 eV (Koester et al.
  1977) and 25% more than chlorine of Brugger et al. 1956 from 10 to 70 eV
  (scattering kept constant, while it falls towards the Cl-35 resonance).
  That is why NCrystal is 5.9% above the NaCl powder of Koester et al.
  1979 at 5.19 eV (1.4% at 1.26 eV). Na agrees with Koester et al. within
  0.6%. COD 9006388 (Wang and Reeber 1996) gives 100 K for a cell
  (5.8447 Aa) which belongs to 1000 K in that series (COD 9006374 to
  9006387 run from 300 to 950 K): probably a typing error in COD.

## Review of the existing file

The file cites COD 9003308 (Walker et al. 2004, Am. Mineral. 89, 204,
doi:10.2138/am-2004-0124, checked on Crossref), a=5.6401 Aa at 25C, Na at
(0,0,0), Cl at (0,0,1/2), an equivalent position of the orbit 4b of the
CIF's (1/2,1/2,1/2). Other structures:

| Source | a [Aa] |
| --- | --- |
| COD 9003308 (Walker et al. 2004, the file), 25C | 5.6401 |
| COD 9008678 (Wyckoff 1963) | 5.6406 |
| COD 9006374 (Wang and Reeber 1996), 300 K | 5.6379 |
| COD 7132177 (Mettler et al. 2023, single crystal X-ray), 295 K | 5.6357(3) |
| COD 1000041 (Abrahams and Bernstein 1965) | 5.62 |
| COD 2108652 (Tsirelson and Stash 2020), "193 K" | 5.6035(5) |
| phonondb mp-22862 (PBEsol) | 5.59956 |
| mp-22862 (Materials Project, relaxed structure) | 5.5881 |
| mp-22862, cell of its force constants (pheasy) | 5.60566 |
| Raunio and Rolandson 1970 (2 r0, 80 K) | 5.60 |

The Bragg cross sections of the structures with the dynamics of the
proposed file agree within 0.43% (Wyckoff 0.01%, Wang and Reeber 0.36%,
Mettler 0.43%) from 0.5 to 6 Aa, Abrahams and Bernstein (a rounded to
5.62) 1.40%, mp-22862 (0.9% smaller cell) 3.65%. The file itself differs
by 3.3% from the proposed one, all from its larger msd.

![Structures compared](results/plots/structures.svg)

Density 2.1636 g/cm3 (the CIF gives 2.164). Melting point 1073.8 K
(NIST-JANAF Cl-053 and Archer 1992). The phonondb address
`phonondb.mtl.kyoto-u.ac.jp/ph20180417/d022/mp-22862.html` no longer
resolves. The files of that release (WMD group archive) hold the same
force constants as the NIMS entry: the largest difference is 0
(`scripts/phonons.py`), and the conf file has no BORN tag, so the curves
of the file have no LO-TO splitting. The triage found them shifted by
about half a grid step and broadened below 8 meV (OCLIMAX processing).

## Sources

- COD 9003308, 9008678, 9006374, 1000041, 7132177, 2108652 (CC0),
  mp-22862 and its force constants (pheasy, CC BY 4.0).
- phonondb mp-22862 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/73f13b8a-e94f-433c-8457-02c6a9ddfaac,
  and its files of 2018-04-17 as archived by the WMD group.
- NIST-JANAF table Cl-053 (NaCl, crystal), per mol of NaCl.
- D. G. Archer, J. Phys. Chem. Ref. Data 21 (1992) 1,
  doi:10.1063/1.555913 (free at
  https://srd.nist.gov/jpcrdreprint/1.555913.pdf): the measured heat
  capacities of Morrison and Patterson 1956 (Trans. Faraday Soc. 52, 764,
  93 points from 2.95 to 266.5 K, adiabatic calorimetry) with Archer's
  standard errors (Table 2a, the 8 points from 242 K marked as left out
  of his fit, without an error), and Cp, S of the spline fit from 20 K to the melting point
  (Table 4). Clusius et al. 1949 is not used (Archer excludes it below
  20 K, where it is 13% above Morrison and Patterson).
- G. Raunio, L. Almqvist and R. Stedman, Phys. Rev. 178 (1969) 1496,
  doi:10.1103/PhysRev.178.1496: phonon frequencies at 80 K along [100],
  [110], [111] (Table I, about 0.5%), zone boundary phonons at 300 K and
  80 K and the zone centre at 80 K (Table II), the point W at 80 K (Table
  III). Along [110] T1 is polarised in the scattering plane (along [001])
  and T2 across it (along [1-10]). The two transverse acoustic branches
  then have the order of C44 and (C11-C12)/2, which confirms the reading.
- G. Raunio and S. Rolandson, Phys. Rev. B 2 (1970) 2098,
  doi:10.1103/PhysRevB.2.2098, and the erratum Phys. Rev. B 6 (1972) 2511
  (A11 and A22, B11 and B22 exchanged in the tables): shell model
  parameters fitted to the frequencies of 1969 (Table I, r0 printed for
  model 1 only and used for all three). On the labels see Own
  calculation.
- N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171,
  doi:10.1107/S0108767392006974: recommended B of Na and Cl at room
  temperature (293 K), the weighted mean of ten measurements (Table 1).
- M. Merisalo and T. Paakkari, Acta Cryst. 23 (1967) 1107,
  doi:10.1107/S0365110X67004384: B at 300 K from X-ray powder intensities
  corrected for thermal diffuse scattering (Table 2, which also lists five
  earlier values: Abrahams and Bernstein 1965 1.64 and 1.33, Levy et al.
  1963 neutron 1.63 and 1.42, and older X-ray values from 1.25 down to
  1.00 Aa^2). Their B at 78 and 202 K are in Fig. 1 only (not used).
- M. Mettler et al., Chem. Commun. 59 (2023) 12739, COD 7132177: Uiso at
  295 K (single crystal X-ray, extinction refined, R = 0.010).
- V. Tsirelson and A. Stash, Acta Cryst. B76 (2020), COD 2108652: Uiso Na
  0.00920(2), Cl 0.00757(1) Aa^2, given at 193 K with a=5.6035 Aa
  (cell measured at "293 K"). The proposed file gives these values at 108
  and 114 K, and the cell fits about 130 K, so the temperature is not
  known: not used.
- R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969) 473,
  doi:10.1098/rspa.1969.0021: TO frequency (178 and 164 cm^-1), eps0 and
  eps_inf at 2 and 290 K (Tables 1 to 3), and the Szigeti charge e*/e
  (Table 7: 0.76 at 2 K, 0.77 at 290 K). The Lyddane-Sachs-Teller
  relation gives LO 271.1 and 261.0 cm^-1. The Szigeti charge gives the
  Born charge e*(eps_inf+2)/3 = 1.102 (2 K) and 1.111 (290 K), against
  1.089 of phonondb.
- R. E. Schmunk and D. R. Winder, J. Phys. Chem. Solids 31 (1970) 131,
  doi:10.1016/0022-3697(70)90294-5: phonon frequencies at Gamma, X and L
  at 300 K by inelastic neutron scattering (Table 1, 9 modes, L TO not
  given), the parameters of their rigid ion model I and shell models II
  and III fitted to the dispersion at 300 K (Table 2), and the room
  temperature elastic constants they fitted to (averages of five sets,
  C11, C12, C44 = 4.94(5), 1.28(5), 1.280(11) x 1e11 dyn/cm^2, p. 136).
  Their dispersion curves are in a figure only (not used). The models
  were fitted to the dispersion, the elastic constants and the high
  frequency dielectric constant, model II with reduced weight on the
  elastic constants (p. 136). The authors prefer model III (14
  parameters), which also fits the elastic constants and from which they
  calculate the frequency distribution, and state that models II and III
  differ very little along the symmetry directions (p. 137). Model III
  needs the three extra parameters of Cochran et al. for PbTe, which
  `ncdataprep.rocksalt` does not take, so model II is the one
  recalculated.
- R. Q. Fugate and D. E. Schuele, J. Phys. Chem. Solids 27 (1966) 493,
  doi:10.1016/0022-3697(66)90191-0: lattice constant, density and
  expansion at 295, 77.3 and 4.2 K (Table 1, a = 5.6393 Aa at 295 K),
  sound velocities and adiabatic elastic constants measured by ultrasound
  along [110] at 77.3 and 4.2 K (Table 2, absolute uncertainty no more
  than 0.5%), and earlier values at 4.2 K (Table 3).
- EXFOR: searches for NaCl (`'NACL\b|NA-CL\b|SODIUM.?CHLOR|ROCK.?SALT|
  HALITE'`, also with `--process '' --emax 10`), `'17-CL-CMP'`,
  `'11-NA-CMP'`, Cl and Na total cross sections below 20 eV. No thermal
  total cross section of a NaCl crystal or powder is in EXFOR (one
  Maxwellian point of Dunning 1935, 12634017). Koester et al. 1979
  (21660012 NaCl powder, 21660017 Na from it) and 1977 (20759002 Cl)
  measured at 1.26 and 5.19 eV. Brugger et al. 1956 (11317003, chlorine,
  0.03 to 72 eV) and Joki et al. 1955 (11443002, Na metal, 0.02 to 10.6
  eV) test the element data.
- A. Togo et al., J. Phys.: Condens. Matter 34 (2022) 365401
  (doi:10.1088/1361-648X/ac7b01, open access): LO phonons of NaCl at
  300 K by inelastic X-ray scattering, in figures only (not used).

## Structure

Kept: rock salt (Fm-3m), a=5.6401 Aa. Both sites are cubic (m-3m), so
their displacements are isotropic (no uij). The proposed file lists Cl at
(1/2,1/2,1/2) as in the CIF.

## Dynamics

Five candidates:

- the curves of the file (phonondb of 2018 without Born charges, processed
  by K. Ramic with OCLIMAX, grids from 6.10 meV (Cl) and 6.40 meV (Na) to
  29.1 meV),
- the phonondb entry mp-22862 in the NIMS repository, analysed with phonopy
  (`scripts/phonons.py`, Born charges included, 49^3 mesh for the msd,
  117^3 for the DOS, no imaginary modes, also without Born charges for
  comparison): Z* = 1.089, eps_inf = 2.565 (measured 2.35 at 2 K), TO 5.053
  THz and LO 7.675 THz at its cell,
- the force constants of the Materials Project (mp-22862, pheasy, with
  Born charges, a=5.60566 Aa, TO 5.029 and LO 7.663 THz), analysed in the
  same script (no imaginary modes),
- the shell models 1 to 3 of Raunio and Rolandson 1970, recalculated with
  `scripts/shellmodel.py` (`ncdataprep.rocksalt`), see Own calculation,
- the shell model II of Schmunk and Winder 1970 (300 K), recalculated in
  the same script at the cell of Fugate and Schuele at 295 K (a = 5.6393
  Aa): TO 4.946 and LO 7.703 THz.

| | msd at 293 K, file | phonondb | shell model 2 | Materials Project | shell model II (proposed) | mean energy, file | phonondb | shell model 2 | Materials Project | shell model II |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Na | 0.02384 | 0.02202 | 0.01988 | 0.02057 | 0.02138 Aa^2 | 18.68 | 18.83 | 19.38 | 19.04 | 18.53 meV |
| Cl | 0.02023 | 0.01853 | 0.01672 | 0.01787 | 0.01741 Aa^2 | 16.43 | 16.61 | 17.15 | 16.51 | 16.72 meV |

(msd from NCrystal for the curves. phonopy gives 0.02164 and 0.01816 for
phonondb on its Gamma-centred 49^3 mesh, 2% below the NCrystal values of
the curves: the mesh sum leaves out Gamma and samples the small wave
vectors around it, where the 1/E^2 weight is largest, too coarsely, so
it converges from below (Na 0.02136, 0.02155, 0.02164 and 0.02172
Aa^2 on 25^3, 37^3, 49^3 and 65^3 meshes, 0.0220 extrapolated linearly
in 1/n from the last two, Cl 0.0185, within 0.4% of the curves).) The
mean energies differ by 3% at most, but the low energies set the msd and the heat capacity below 40 K:
the Debye temperature at 1 K is 266 K for the file, 295 K for phonondb,
321 K for the Materials Project, 320 K for the shell model 2 and 314 K
for the shell model II, against 314 K measured at 2.95 K. For the shell
model II this is a coincidence: fitted at 300 K, with reduced weight on
the elastic constants, its elastic constants (C11, C12, C44 = 51.4,
11.6, 13.7 GPa) give 316 K, above the 306 K of the room temperature
averages it was fitted to and below the 322 K of those at 4.2 K. The
elastic
constants of Fugate and Schuele give 322.0 K at 4.2 K and 320.7 K at
77.3 K (Christoffel average over directions), 2.5% above the calorimetric
value (their c11 and c12 at 4.2 K are 1.8% and 6% above those of Lewis et
al., Table 3).

![VDOS](results/plots/vdos.svg)

### Phonon dispersion

78 frequencies at 80 K (Tables I and III, and the zone centre of Table II)
and 7 at the zone boundary at 300 K (Table II), against the calculations
at their own cells (phonondb at a=5.5996 Aa, close to the 80 K cell):

| | rms at 80 K | mean at 80 K | TA (100, 111) | T1A [001] | T2A [1-10] | LA | TO | LO | rms at 300 K | mean at 300 K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| phonondb | 4.6% | -4.0% | -6.2% | -8.0% | -5.0% | -3.9% | -2.5% | -3.0% | 3.5% | -1.4% |
| shell model 2 | 1.3% | -0.5% | +0.1% | -0.8% | -1.2% | -0.2% | -0.7% | -0.8% | 2.4% | +2.0% |
| Materials Project | 3.4% | -3.1% | -2.5% | -4.8% | -3.8% | -3.7% | -2.4% | -3.0% | 2.4% | -1.0% |
| phonondb without Born charges (as the file) | 8.1% | -5.2% | -6.8% | -8.0% | -7.9% | -2.7% | -1.2% | -10.4% | 3.5% | -1.4% |
| shell model II (Schmunk and Winder, proposed) | 4.4% | -3.7% | -2.1% | -0.5% | -5.0% | -3.1% | -5.1% | -3.7% | 2.2% | -1.5% |

Against the 9 frequencies of Schmunk and Winder at 300 K (THz, calculated
and deviation):

| | Gamma TO | Gamma LO | X LO | X TO | X LA | X TA | L LO | L LA | L TA | rms | mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| measured | 4.90(10) | 7.85(20) | 5.46(12) | 5.22(10) | 4.28(8) | 2.60(7) | 6.77(20) | 5.22(10) | 3.53(8) | | |
| shell model II (proposed, fitted) | 4.95 | 7.70 | 5.36 | 5.10 | 4.26 | 2.54 | 6.53 | 5.22 | 3.46 | 2.0% | -1.5% |
| phonondb | 5.05 | 7.68 | 5.63 | 5.30 | 4.03 | 2.39 | 6.50 | 5.17 | 3.49 | 4.0% | -1.6% |
| shell model 2 | 5.12 | 7.79 | 5.71 | 5.38 | 4.28 | 2.57 | 6.73 | 5.32 | 3.58 | 2.5% | +1.4% |
| Materials Project | 5.03 | 7.66 | 5.59 | 5.28 | 4.09 | 2.46 | 6.52 | 5.13 | 3.46 | 3.1% | -1.5% |
| phonondb without Born charges | 5.05 | 5.05 | 5.63 | 5.30 | 4.03 | 2.39 | 6.50 | 5.17 | 3.49 | 12.5% | -5.3% |

Sound velocities (km/s) from the elastic constants of Fugate and Schuele
(77.3 K, with their density) and of Schmunk and Winder (room temperature,
with the density at 295 K of Fugate and Schuele), against the candidates:

| | [100] L | [100] T | [110] L | [110] T [1-10] | [110] T [001] | [111] L | [111] T |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Fugate and Schuele, 77.3 K | 5.095 | 2.457 | 4.661 | 3.205 | 2.457 | 4.507 | 2.976 |
| Schmunk and Winder, room temperature | 4.777 | 2.432 | 4.504 | 2.908 | 2.432 | 4.409 | 2.758 |
| shell model II (proposed) | 4.869 | 2.513 | 4.566 | 3.032 | 2.519 | 4.465 | 2.869 |
| phonondb | 5.014 | 2.224 | 4.543 | 3.077 | 2.229 | 4.378 | 2.821 |
| shell model 2 | 5.153 | 2.463 | 4.706 | 3.239 | 2.468 | 4.551 | 3.003 |
| Materials Project | 5.074 | 2.496 | 4.599 | 3.295 | 2.501 | 4.432 | 3.052 |

The proposed model is within +1.3 to +4.3% of the room temperature sound
velocities and -4.4 to +2.5% of those at 77.3 K. phonondb has shear
waves along [100] and [110] [001] 8.5% below the room temperature values
and 9.5% below those at 77.3 K, the shell model 2 is within 1.1% of
those at 77.3 K (to which it was not fitted).

From 80 to 300 K the zone boundary frequencies of Table II fall by up to
3.8% (2.6% on average, LA at X rises by 0.7%). The TO frequency of
Lowndes and Martin falls by 7.9% from 2 to 290 K (178 to 164 cm^-1). The
phonondb TO (168.5 cm^-1) is 2.8% above the 290 K value and its LO
(256.0 cm^-1) 2.0% below it, and they are 2.3% and 3.2% below the neutron
values at 80 K. The proposed shell model II gives TO 165.0 cm^-1 (+0.6%
from 290 K). The Materials Project has stiffer shear waves than phonondb,
which explains its better low temperature heat capacity.

![Dispersion](results/plots/dispersion.svg)

## Validation

### Heat capacity below 40 K

Morrison and Patterson (Archer 1992, Table 2a). The measured Cp implies a
Debye temperature of 314 K at 2.95 K. Cp - Cv is negligible here.

| Cv/Cp - 1 | 2.95 K | 4.76 K | 10.29 K | 15.30 K | 19.97 K | 30.08 K | 39.67 K |
| --- | --- | --- | --- | --- | --- | --- | --- |
| file | +64.4% | +64.5% | +65.0% | +54.2% | +41.5% | +22.2% | +13.6% |
| shell model II (proposed) | +0.5% | +1.0% | +7.3% | +9.2% | +9.8% | +9.7% | +8.7% |
| phonondb | +21.7% | +21.7% | +27.5% | +26.7% | +22.6% | +14.6% | +10.1% |
| shell model 2 | -5.4% | -4.9% | +0.4% | +1.3% | +1.3% | +1.1% | +1.0% |
| Materials Project | -5.6% | -4.9% | +5.5% | +11.7% | +13.1% | +10.8% | +8.3% |

![Heat capacity](results/plots/heatcapacity.svg)

### Heat capacity and entropy

Against Archer 1992 (Table 4), Cv/Cp - 1 and S/S - 1:

| | 20 K | 40 K | 60 K | 100 K | 200 K | 298.15 K | 1000 K |
| --- | --- | --- | --- | --- | --- | --- | --- |
| file | +41.1%, +52.3% | +12.2%, +24.2% | +4.9%, +13.7% | +1.3%, +7.1% | -3.0%, +2.5% | -4.6%, +0.8% | -24.8%, -5.1% |
| shell model II (proposed) | +9.6%, +8.4% | +7.5%, +8.8% | +4.2%, +6.8% | +1.3%, +4.3% | -3.0%, +1.2% | -4.6%, -0.1% | -24.8%, -5.6% |
| phonondb | +22.4%, +25.0% | +8.8%, +14.7% | +3.8%, +9.0% | +0.8%, +4.8% | -3.1%, +1.3% | -4.7%, -0.1% | -24.8%, -5.6% |
| shell model 2 | +1.1%, +0.5% | -0.1%, +0.5% | -0.8%, -0.1% | -1.1%, -0.6% | -3.6%, -1.7% | -4.9%, -2.4% | -24.8%, -6.8% |
| Materials Project | +12.8%, +10.0% | +7.1%, +9.7% | +3.2%, +6.6% | +0.7%, +3.7% | -3.1%, +0.8% | -4.7%, -0.5% | -24.8%, -5.8% |

Against NIST-JANAF the entropy implies phonon energies +5.5% (file),
+3.9% (phonondb), +0.1% (shell model 2), +3.1% (Materials Project) and
+3.4% (shell model II) from those of the curves at 100 K, +1.6%, +0.2%,
-3.2%, -0.4% and +0.2% at 298.15 K. The proposed shell model II is too
soft from 8 to 60 K (Cv up to +11% above the measured Cp, 7 to 11
standard errors from 8 to 40 K), as a model fitted at 300 K is expected
to be, but less so than phonondb. A harmonic Cv above Cp is wrong
whatever Cp - Cv is, so the shell model II fails this check. The shell
model 2 passes it from 8 to 40 K (within 2.6%, at most 2.6 standard
errors) but is 5 to 7% below Cp under 6 K and fails the msd at 293 K
(Displacements). No candidate passes both.
Above 300 K Cp exceeds the harmonic Cv of all candidates alike (thermal
expansion of NaCl, Cp - Cv about 5% at 298 K).

![Thermodynamics](results/plots/thermo.svg)

### Displacements

| | Na | Cl | file | phonondb | shell model 2 | Materials Project | shell model II (proposed) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Butt et al. 1993, recommended, 293 K | 0.02178 | 0.01786 | +9.4%, +13.3% | +1.1%, +3.8% | -8.7%, -6.4% | -5.6%, 0.0% | -1.9%, -2.5% |
| Mettler et al. 2023, single crystal, 295 K | 0.0231(5) | 0.0204(4) | +3.9%, -0.2% | -4.0%, -8.6% | -13.4%, -17.5% | -10.4%, -11.9% | -6.9%, -14.1% |
| Merisalo and Paakkari 1967, powder (TDS corrected), 300 K | 0.0233 | 0.0182 | +4.6%, +13.5% | -3.4%, +3.9% | -12.8%, -6.2% | -9.8%, +0.2% | -6.2%, -2.4% |

(Measured msd in Aa^2, deviations Na, Cl.) The measurements spread by
about 7% (Na) and 14% (Cl). The ratio B(Na)/B(Cl) of Mettler et al. (1.13)
is far from those of the other two (1.22 and 1.28) and of the
calculations (1.15 to 1.19). Butt et al. combine ten measurements, so they
weigh most here. At 77 K the proposed file gives 0.00749 and 0.00581
Aa^2, phonondb 0.00765 and 0.00611, the shell model 2 0.00708 and
0.00563.

![msd](results/plots/msd.svg)

### Cross sections

Total cross sections of the proposed file and the file of NCrystal 4.4.6
differ by less than 0.1% from 1 to 10 Aa at 293 and 77 K, as the
absorption of Cl dominates. The scattering cross section alone differs
by -1.1% (at 6.5 Aa) to +0.5% (at 3.2 Aa) at 293 K, and by -0.4% to
+0.2% at 77 K. The Bragg cross section from 0.9 to 1.1 Aa is 13.6% higher
at 293 K (5.1% at 77 K), from the smaller msd (phonondb +8.0%, shell
model 2 +17.8%, Materials Project +11.8%).

![Total cross sections](results/plots/xs.svg)

Koester et al. 1979, NaCl powder: 23.40(7) b at 1.26 eV and 20.10(4) b at
5.19 eV per NaCl. NCrystal (file and proposed alike) gives 23.73 and
21.29 b, +1.4% and +5.9%. For the elements, Koester et al. give Na 3.10
and 3.05 b (NCrystal free atom -0.6% and -0.2%) and Cl 20.24 and 16.90 b
(NCrystal +2.0% and +8.0%). Brugger et al. 1956 (chlorine) agree with
NCrystal Cl within 1.5% on average below 10 eV (scatter 0.93 to 1.10),
and NCrystal is 25% above them from 10 to 70 eV. Joki et al. 1955 (Na metal) are 7%
above NCrystal Na from 0.02 to 10 eV, while Koester et al. agree within
0.6%: the old metal data are taken as less reliable.

![Element data](results/plots/elements.svg)

### Validation page

`results/datalib/` holds the page for the proposed file
(`validation/NaCl_sg225_SodiumChloride.toml`, written by
`scripts/plots.py`, with the summary of `results/summary.md`),
phonondb, the shell model 2 and the Materials Project as extra data
files, and the literature data. Plots on the page:

- heat capacity below 40 K: Morrison and Patterson, 2.95 to 40 K (via
  Archer 1992),
- heat capacity to 300 K: Morrison and Patterson (to 266.5 K, the 8
  points from 242 K, which Archer left out of his fit, as a second series
  without errors) and Archer 1992 Table 4 (calculated),
- entropy: Archer 1992 Table 4, 20 K to the melting point,
- msd of Na and of Cl: Butt et al. 1993 (293 K), Mettler et al. 2023 (295
  K), Merisalo and Paakkari 1967 (300 K). Missing: any measurement below
  room temperature (Merisalo and Paakkari 78 and 202 K in a figure only),
- phonon spectrum: no measured data,
- dispersion: Raunio et al. 1969 (80 K, zone boundary at 300 K),
  Schmunk and Winder 1970 (Gamma, X and L at 300 K), Lowndes and Martin
  TO (2 and 290 K), with the branches of the shell model II, phonondb,
  the shell model 2 and the Materials Project (on request), and the sound
  velocities of the elastic constants of Fugate and Schuele at 77.3 K (on
  request). Missing: the full dispersion at room temperature (Schmunk and
  Winder in a figure only). The W point (Table III) is not on a plotted
  direction (README table only),
- total cross section: Koester et al. 1979 at 1.26 and 5.19 eV. Missing:
  any thermal measurement on NaCl.

## Own calculation

`scripts/shellmodel.py` recalculates the shell models 1 to 3 of Raunio and
Rolandson 1970 (form of Cowley et al. 1963, as `ncdataprep.rocksalt`
takes it) from their Table I with the erratum applied. Their table has no
B12: the equilibrium of the lattice gives B12 = -(2/3) alpha_M Z^2 - 2
(B11 + B22) (alpha_M = 1.74756, Coulomb and short-range forces in balance
at r0), and B'' adds to it in the equations of motion. Checks:

- with the erratum, models 1 and 2 give the 78 frequencies at 80 K with
  standard errors of 0.037 and 0.039 x 1e13 rad/s, the published SE
  being 0.035 and 0.034 (SE as defined on p. 2099, the sum of squares
  divided by N - K, with K = 9 and 11 parameters), without the erratum
  0.113 and 0.106,
- model 3 gives 0.142 against the published 0.039 (0.146 without the
  erratum: its second neighbour constants, A = -0.058 and B = 0.009
  e^2/2v, are small, so the exchange hardly changes it). Not traced, it
  does not affect model 2,
- model 2: TO 5.117 and LO 7.789 THz at Gamma (measured at 80 K 5.173
  and 7.926), elastic constants C11, C12, C44 = 58.8, 12.4, 13.5 GPa.

Labels of the ions. The 1970 paper designates the positive ion (Na) by
(1) and the negative ion (Cl) by (2) (p. 2098), and states that model 1
has second neighbour forces between positive ions only and model 3
between negative ions only (p. 2099). Table I as printed agrees with that
sentence (model 1: A11, B11, model 3: A22, B22). The erratum, applied as
written, moves the constants of model 1 to Cl-Cl and those of model 3 to
Na-Na, which contradicts the sentence. `ncdataprep.rocksalt` and
`scripts/shellmodel.py` keep the paper's labels (1 = Na: mass of Na,
alpha1 = 0.18 and d1 = -0.031, the small polarisability of the cation),
so the two cannot both hold here. The frequencies decide: with the large
constant A = 0.56 e^2/2v on Na-Na (as printed) the standard errors of
models 1 and 2 are 0.113 and 0.106, on Cl-Cl (erratum) 0.037 and 0.039,
close to the published 0.035 and 0.034. The exchange of the erratum therefore applies to
the sentence on p. 2099 as well (model 1: Cl-Cl only, model 3: Na-Na
only). This also fits the physics: the overlap of the large Cl ions at
the second neighbour distance (3.99 Aa) is the expected second neighbour
force, and A22 = 0.56 e^2/2v is the only sizeable second neighbour
constant of models 1 and 2.

Model 2 (the one the authors used for their frequency spectrum) is
sampled on a Gamma-centred 100^3 mesh reduced by the cubic symmetry
(Gaussian broadening 0.2 meV), with the E^2 law below 2 meV in the data
file. Its msd at 300 K from the mesh sums are 0.02016 (Na) and 0.01694
(Cl) Aa^2.

The shell model II of Schmunk and Winder (Table 2) uses the notation of
Cowley et al. 1963 with A', B' between the positive ions (Na) and A'', B''
between the negative ions (Cl), polarisabilities in units of v. With
that assignment the script gives C11, C12, C44 = 5.14, 1.16, 1.37 x 1e11
dyn/cm^2, the printed 5.149, 1.164, 1.371 (model I: 5.01, 1.16, 1.25
against 5.021, 1.164, 1.250). Exchanging the second neighbour
constants of the ions changes the elastic constants by at most 0.1%, so
they do not decide the assignment. The zone boundary does: as printed,
X LO 5.36 and L LA 5.22 THz, with the ions exchanged 5.98 and 4.60 THz,
against 5.46(12) and 5.22(10) measured at 300 K (their Table 1). B12 is
printed (B = -0.971), so no equilibrium condition is applied. The cell is that of Fugate and Schuele
at 295 K. Mesh, broadening and E^2 extension as for model 2.

## Open issues

See `open.json`: the choice of the VDOS (shell model II of Schmunk and
Winder proposed, phonondb and the shell model 2 of Raunio and Rolandson
as alternatives), the header update if the VDOS is kept, and the paper of
Gluyas 1967 (room temperature elastic constants, in part covered by the
averages of Schmunk and Winder).

## References

- D. Walker et al., Am. Mineral. 89 (2004) 204,
  https://doi.org/10.2138/am-2004-0124, COD 9003308.
- R. W. G. Wyckoff, Crystal Structures vol. 1 (1963), COD 9008678.
- D. G. Archer, J. Phys. Chem. Ref. Data 21 (1992) 1,
  https://doi.org/10.1063/1.555913
- G. Raunio, L. Almqvist and R. Stedman, Phys. Rev. 178 (1969) 1496,
  https://doi.org/10.1103/PhysRev.178.1496
- G. Raunio and S. Rolandson, Phys. Rev. B 2 (1970) 2098,
  https://doi.org/10.1103/PhysRevB.2.2098, erratum Phys. Rev. B 6 (1972)
  2511, https://doi.org/10.1103/PhysRevB.6.2511
- N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171,
  https://doi.org/10.1107/S0108767392006974
- M. Merisalo and T. Paakkari, Acta Cryst. 23 (1967) 1107,
  https://doi.org/10.1107/S0365110X67004384
- M. Mettler et al., Chem. Commun. 59 (2023) 12739,
  https://doi.org/10.1039/D3CC03727D
- R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969) 473,
  https://doi.org/10.1098/rspa.1969.0021
- R. E. Schmunk and D. R. Winder, J. Phys. Chem. Solids 31 (1970) 131,
  https://doi.org/10.1016/0022-3697(70)90294-5
- R. Q. Fugate and D. E. Schuele, J. Phys. Chem. Solids 27 (1966) 493,
  https://doi.org/10.1016/0022-3697(66)90191-0
- R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods, Phys.
  Rev. 131 (1963) 1030, https://doi.org/10.1103/PhysRev.131.1030
- L. Koester, K. Knopf and W. Waschkowski, Z. Phys. A 292 (1979) 95
  (EXFOR 21660012, 21660017).
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, https://doi.org/10.1021/acs.jctc.0c00569
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- NIST-JANAF Thermochemical Tables, https://doi.org/10.18434/T42S31
