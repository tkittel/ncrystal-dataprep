# Ni_sg225

Header only: the data lines of `results/Ni_sg225.ncmat` are those of
Ni_sg225.ncmat of NCrystal 4.4.6 (written with `matutils.with_header`).
For comparison only, `output/Ni_sg225_vdos_x1.05.ncmat` has the same VDOS
with energies scaled by 1.05, which fits the measured Debye-Waller factor,
`output/Ni_sg225_bvk_birgeneau1964.ncmat` the VDOS of the Born-von Karman
model of Birgeneau et al. 1964 (fitted to phonons measured at 296K), and
`output/Ni_sg225_bvk_kresch2007.ncmat` that of the Born-von Karman model of
Kresch et al. 2007 (fitted to the DOS measured at 10K).

## Summary

Changes against Ni_sg225.ncmat of NCrystal 4.4.6:

- **Header**: title with formula and "cubic, SG-225 / Fm-3m", phase range 0
  to 1728K and ferromagnetism below 631K (NIST-JANAF Ni-001), magnetic
  scattering not included, the structure source cited once (COD 9008476,
  Wyckoff 1963, which is AMCSD 0011153), compatible COD entries 9012427
  (Jette and Foote 1935) and 9013024 (Suh et al. 1988) and Materials
  Project mp-23, what Fig. 4 of Kresch et al. 2007 is (the DOS measured at
  10K, scaled and broadened to fit 300 to 1275K, which line was digitised
  is not known), and the known
  deficit with numbers: msd at 293K 10% above Butt et al. 1988, Cv 20 to
  32% above the measured heat capacity of Corruccini and Gniewek 1960 from
  10 to 30K and 3.8% at 100K, and the effect of a scaled curve on heat
  capacity, Bragg and total cross sections. The sentence on validation against Allen et al. 1954 and
  Palevsky 1954 is dropped from the header: both sets are on the validation
  page by default.
- Data lines: unchanged. Cross sections and Bragg edges are unchanged.

## Review of the existing file

- Cell a=3.52387 Aa, density 8.908 g/cm3: agrees with Jette and Foote
  (3.5168 kX = 3.5239 Aa at 25C) and Suh et al. (3.524 Aa at 293K)
  (`results/plots/structures.svg`). mp-23 (DFT, moment 0.71 muB) is 1.4%
  smaller. No quick fix needed.
- VDOS too soft, as triage found: msd at 293.15K 0.005145 Aa^2, 9.8% above
  Butt et al. 1988 (0.00469(13), 3.6 standard deviations) and 11% above the
  Sears and Shelley model (from the DOS of Birgeneau et al. 1964). Against
  NIST-JANAF less gamma T (7.0 mJ/(K^2 mol), NBS Monograph 21): Cv/Cp-1
  +3.6% at 100K, and
  the entropy implies phonon energies 2.3 to 4.1% above those of the file
  from 100 to 300K (a lower bound: magnetic entropy is not removed).
- Kresch et al. 2007, Fig. 4 (p. 104301-3): measured DOS (markers) at
  300, 575, 875 and 1275K, with lines that are not independent fits: the
  DOS measured at 10K with its energies scaled by Delta and convolved with
  a damped oscillator function (Eqs. 5 and 6, Delta 0.988 to 0.920 in
  Table I). So whichever line was digitised, it has the shape of the 10K
  DOS, broadened. The 10K DOS itself is only in Fig. 2. Their Table I
  gives <E>(300K)/<E>(10K) = 0.985, so the temperature of the digitised
  line cannot explain 5%. In the reduction the elastic peak was removed
  below about 5 meV and replaced by a straight line (p. 104301-3, Sec.
  III C). The digitised curve starts at 6.5 meV, so that line is not in
  the file (NCrystal extends the curve below 6.5 meV as E^2). The excess
  lies above it: from 2 to 6 meV the density of the file (E^2 extension)
  is 1.36 to 1.42 times that of the Born-von Karman model of Birgeneau et
  al. 1964, at 8 and 10 meV 1.24 times, at 15 meV 1.11 times, while its
  mean phonon energy (24.53 meV) is only 1.1% below that of the model
  (24.81 meV). Weight moved to low energies with little change of the mean
  is what the broadening of Eq. 6 does, so the broadening, together with
  the shape of the measured DOS from 5 to 10 meV, is the likely cause of
  the Cv excess of 20 to 32% from 10 to 30K. The earlier text of this
  README said the figure had curves at 10K too: it has not.
- Scaled by 1.05 (`output/`): msd 0.004688 Aa^2 at 293.15K (fits Butt),
  Bragg cross sections at 293.15K +3.2% at 1 Aa and +1.1% at 2 Aa, total
  (with absorption) -0.11% at 1 Aa and +0.22% at 2 Aa, at most 0.3%.
  Against NIST-JANAF less gamma T: Cv/Cp-1 -1.8% at 100K, entropy energies
  -0.4 to -2.4% from 100 to 300K, which the magnetic heat capacity and Cp -
  Cv allow (see Dynamics). Not adopted: the maintainer decided to keep the
  curve (see Open issues).
- Magnetic Bragg scattering: 0.7% of the nuclear scattering in the
  dominant reflection (Shull 1959, p. 172), not modelled by NCrystal.
- Element data (not this file): the free scattering cross section of Ni in
  NCrystal is 17.91 b, Goldberg and Harvey 1953 measured 17.43(5) b (EXFOR
  12599005). At 3 to 10 eV Merrison and Wiblin 1952 agree with NCrystal
  within 1%, so the evidence is weak. Proposal in the report.

## Sources

- C. G. Shull, "Recent magnetic structure studies by neutron diffraction",
  J. Phys. Radium 20 (1959) 169,
  https://doi.org/10.1051/jphysrad:01959002002-3016900 (open access): p.
  172, the magnetic scattering adds 0.7% of the nuclear scattering to the
  dominant Bragg reflection of nickel.
- COD 9008476, 9012427, 9013024 (CC0), mp-23 structure (CC BY 4.0, no
  phonons), NIST-JANAF table Ni-001, EXFOR subentries in `scripts/fetch.py`.
- R. J. Birgeneau, J. Cordes, G. Dolling and A. D. B. Woods, "Normal modes
  of vibration in nickel", Phys. Rev. 136 (1964) A1359,
  https://doi.org/10.1103/PhysRev.136.A1359: phonon frequencies measured by
  inelastic neutron scattering at 296K on a single crystal (99.97%), 94
  points on nine branches, stated precision about 2% (Table I, p. A1361),
  force constants of a general fourth-neighbour (a) and an axially
  symmetric fifth-neighbour (b) Born-von Karman model fitted to them
  (Table II, p. A1362), mass 58.71 amu, a = 3.5239 Aa and the elastic
  constants C11 2.46, C12 1.50, C44 1.22 x 10^12 dyn/cm2 of de Klerk 1959
  (Table III, p. A1362). Tables I and II transcribed into
  `scripts/fetch.py`, rows checked against the pages. They give a Debye
  temperature at 0K of 449.9K from model (a), expected about 10K too low
  because the phonons were measured at 296K, and quote 441K from
  calorimetry without and 468K with an allowance for the magnetic part
  (p. A1364).
- M. Kresch, O. Delaire, R. Stevens, J. Y. Y. Lin and B. Fultz, Phys. Rev.
  B 75 (2007) 104301, https://doi.org/10.1103/PhysRevB.75.104301: Fig. 4
  (source of the VDOS, the 10K DOS scaled and broadened), Fig. 2 (measured
  DOS with Born-von Karman fits), Table I (p. 104301-3, cells, energy
  scale factors, mean energies), Table II (p. 104301-4, Born-von Karman
  tensor force constants in N/m to the fifth neighbour at 10, 300, 575, 875
  and 1275K, fitted to the measured DOS with the damped oscillator and the
  instrument resolution included, no uncertainties printed). Tables I and
  II transcribed into `scripts/fetch.py`, Table II checked against the
  page. Its first-neighbour longitudinal constants (1xx + 1xy, 36.56 N/m at
  10K) match Fig. 5. The mass is not printed: natural Ni is used.
- N. M. Butt et al., Acta Cryst. A44 (1988) 396,
  https://doi.org/10.1107/S0108767387011929: B=0.37(1) Aa^2 at 293K.
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model B (Table 1).
- Heat capacity of nickel from 1 to 300K: R. J. Corruccini and J. J.
  Gniewek, Specific heats and enthalpies of technical solids at low
  temperatures, NBS Monograph 21 (1960), Table 4 (printed p. 11),
  https://doi.org/10.6028/NBS.MONO.21 (free from NIST), smoothed from Busey
  and Giauque 1952, Keesom and Clark 1935 and Rayne and Kemp 1956, stated
  accuracy at best about 1% up to 20K and 0.2% above 40K. Transcribed into
  `scripts/fetch.py`, all rows checked against the page image. Its
  enthalpies match its Cp integrated by monotone cubic interpolation within
  1.8% at 20K (the two digits of the enthalpy) and 0.1% from 50 to 300K.
  Table 3 (p. 6): Cp = gamma T + alpha T^3 below 4K, gamma = 7.0 mJ/(K^2
  mol), used for all comparisons, Debye temperature at 0K 440K.
  NIST-JANAF Ni-001 agrees with it
  within 0.3% in Cp from 100 to 300K and 0.1% in entropy at 298K. No more
  recent open compilation of the heat capacity of nickel below 100K was
  found.
- For Cp - Cv: the linear expansion coefficient of nickel, 6.1, 11.0 and
  12.6e-6/K at 100, 200 and 300K, from R. J. Corruccini and J. J.
  Gniewek, Thermal expansion of technical solids at low temperatures, NBS
  Monograph 29 (1961), Table 2.1 (printed p. 6),
  https://doi.org/10.6028/NBS.MONO.29 (free from NIST, data of Krupkowski
  and de Haas 1928 and Nix and MacNair 1941), and the bulk modulus of
  nickel, best value 1.903(127)e12 dyn/cm2 = 190 GPa, from H. M. Ledbetter
  and R. P. Reed, J. Phys. Chem. Ref. Data 2 (1973) 531,
  https://doi.org/10.1063/1.3253127, Table 15 (p. 581).

## Structure

One site, Ni on 4a with site symmetry m-3m: isotropic by symmetry, no
uij. Unchanged.

## Dynamics

Four curves: the VDOS of NCrystal 4.4.6 (digitised from Kresch et al.
2007), the same with energies scaled by 1.05, the VDOS of model (a) of
Birgeneau et al. 1964 (`scripts/produce.py`, `ncdataprep.bvk`, 192^3 mesh,
mass 58.71 amu), and the VDOS of the Born-von Karman model of Kresch et
al. 2007, Table II, 10K (same mesh, mass of natural Ni, 58.688 amu). The
10K set is fitted to the DOS measured at 10K, free of the broadening of
Fig. 4.

### Born-von Karman model of Birgeneau et al. 1964

Dispersion of model (a) against their Table I
(`results/plots/dispersion.svg`), each measured frequency against the
nearest branch of the model at its q, (measured - model)/measured:

| branch | points | (a) rms | (a) mean | (b) rms | (b) mean |
|---|---|---|---|---|---|
| [00z]L | 12 | 4.1% | +2.4% | 4.2% | +1.4% |
| [00z]T | 12 | 0.7% | -0.4% | 0.8% | +0.4% |
| [zzz]L | 11 | 1.2% | -0.1% | 1.3% | +1.0% |
| [zzz]T | 12 | 2.6% | -1.3% | 2.4% | -1.7% |
| [0zz]L | 14 | 1.0% | +0.0% | 1.1% | -0.2% |
| [0zz]T2 | 11 | 4.6% | -1.5% | 5.1% | -1.7% |
| [0zz]T1 | 8 | 1.8% | +0.8% | 3.4% | +2.1% |
| [0z1]Lambda | 5 | 1.2% | +0.3% | 1.3% | +0.6% |
| [0z1]Pi | 9 | 0.6% | +0.3% | 0.5% | +0.2% |
| all | 94 | 2.5% | +0.0% | 2.8% | +0.1% |

The larger deviations of [00z]L and [0zz]T2 are at small q, where the
authors say the model and the measured points disagree slightly with the
sound velocities (p. A1361). Model (b) fits slightly worse and gives
nearly the same VDOS (msd at 293.15K 0.004765 against 0.004737 Aa^2), so
only (a) is used. The maximum frequency of model (a), 8.89 THz (36.76
meV), matches [zzz]L at L (8.88(17) THz). The curve
of NCrystal 4.4.6 extends to 40.1 meV, beyond any measured phonon.

Elastic limit, against the elastic constants of their Table III (296K):
sound velocities along [001] 3700 m/s (T) and 5254 m/s (L), model (a)
3659 and 5329, along [111] 2856 and 6219, model 2843 and 6246. Debye
temperature at 0K (average over directions): elastic constants 453.1K,
slopes of model (a) 451.8K, curve of model (a) 452K (E^2 below the first
point, as in NCrystal).

msd at 293.15K: model (a) 0.004737 Aa^2 (B = 0.374 Aa^2), against
0.00469(13) of Butt et al. 1988 (+1.0%, 0.4 standard deviations). Mean
phonon energy 24.81 meV, against 24.53 meV of the curve of NCrystal 4.4.6.

### Born-von Karman model of Kresch et al. 2007

Kresch et al. measured no dispersion. Their 10K and 300K sets against
Table I of Birgeneau et al. (296K), as above:

| branch | points | 10K rms | 10K mean | 300K rms | 300K mean |
|---|---|---|---|---|---|
| [00z]L | 12 | 3.9% | +1.5% | 5.0% | +3.1% |
| [00z]T | 12 | 0.6% | -0.0% | 3.6% | +3.1% |
| [zzz]L | 11 | 1.4% | +0.4% | 3.6% | +3.1% |
| [zzz]T | 12 | 3.6% | -2.8% | 2.0% | +1.4% |
| [0zz]L | 14 | 0.9% | +0.2% | 2.2% | +1.9% |
| [0zz]T2 | 11 | 4.6% | -2.0% | 3.5% | +0.9% |
| [0zz]T1 | 8 | 1.4% | -0.4% | 2.6% | +1.2% |
| [0z1]Lambda | 5 | 1.3% | +0.1% | 1.5% | +0.6% |
| [0z1]Pi | 9 | 0.6% | -0.1% | 1.2% | +1.0% |
| all | 94 | 2.6% | -0.4% | 3.1% | +1.9% |

The 10K set fits the phonons measured at 296K as well as model (a) does
(rms 2.6% against 2.5%), 0.4% stiffer on average, as expected from the
1.5% fall of the mean phonon energy from 10 to 300K (Table I). The 300K
set is 1.9% softer than the measured phonons at the same temperature: the
sets of Table II scatter (msd at 293.15K 0.004656, 0.004967, 0.005142,
0.005580 and 0.005631 Aa^2 for the sets at 10, 300, 575, 875 and 1275K,
64^3 mesh), as Kresch et al. say (only the first-neighbour longitudinal
constant falls monotonically). Maximum energy of the 10K set 36.5 meV.

Elastic limit (cell at 10K of Table I, a = 3.513 Aa), against the elastic
constants of Birgeneau et al. (296K, none at low temperature held): along
[001] 3643 (T) and 5316 m/s (L), against 3700 and 5254, along [111] 2882
and 6179, against 2856 and 6219, within 1.6%. Debye temperature at 0K of
the slopes 458.7K, elastic constants 453.1K (at 296K: elastic constants
rise on cooling), curve 459K.

msd at 293.15K: 0.004660 Aa^2 (B = 0.368 Aa^2), against 0.00469(13) of Butt
et al. 1988 (-0.6%, 0.2 standard deviations). Mean phonon energy 24.93 meV.

### Heat capacity

Heat capacity and entropy of the curves against Corruccini and Gniewek
1960, Cp less gamma T (gamma = 7.0 mJ/(K^2 mol) of its Table 3), entropy
integrated from it from 10K (`results/plots/lowtemp.svg`). Rows below 10K
are left out: below 4K they are the formula of Table 3, and up to 8K the
lattice is less than a fifth of Cp, so the rounding of the table and of
gamma exceeds it (the Debye temperature at 0K stands for them). Cv: mean
of Cv/(Cp - gamma T) - 1 over the rows in each range. theta0: Debye
temperature at 0K, from Cv/T^3 at 1K (E^2 below the grid, as in
NCrystal):

| VDOS | theta0 | Cv 10-20K | 20-30K | 30-60K | 60-100K | 100-200K | 200-300K | S 20K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|
| measured | 440K | | | | | | | | | | |
| NCrystal 4.4.6 (Kresch et al. 2007) | 401K | +26.0% | +23.9% | +15.6% | +6.4% | +1.8% | -2.0% | +27.9% | +16.1% | +8.0% | +2.0% |
| energies x1.05 | 421K | +8.7% | +5.9% | +0.5% | -2.0% | -1.7% | -3.1% | +10.1% | +0.7% | -1.4% | -2.0% |
| Birgeneau et al. 1964, model (a) | 452K | -6.5% | +1.5% | +5.9% | +3.8% | +1.0% | -2.2% | -2.7% | +5.0% | +3.9% | +0.6% |
| Kresch et al. 2007, Table II, 10K | 459K | -10.4% | -2.3% | +3.4% | +2.8% | +0.7% | -2.3% | -6.7% | +2.4% | +2.7% | +0.2% |

Model (a) at single temperatures: 10K -13.2%, 15K +0.3%, 20K -0.5%, 25K
+3.5%, 30K +5.9%, 40K +6.1%, 50K +5.7%, 70K +3.9%, 100K +2.4%, 160K +0.4%,
200K -0.9%, 300K -4.2%. Against NIST-JANAF less gamma T the entropy of
model (a) implies phonon energies 1.9, 1.6 and 0.7% above those of the
curve at 100, 200 and 298K (NCrystal 4.4.6: 4.1, 3.4 and 2.3%).

The model of Kresch et al. at single temperatures: 10K -17.0%, 15K -3.9%,
20K -4.4%, 25K -0.2%, 30K +2.6%, 40K +3.7%, 50K +3.9%, 70K +2.8%, 100K
+1.9%, 160K +0.1%, 200K -1.1%, 300K -4.3%. Against NIST-JANAF less gamma
T its entropy implies phonon energies 1.3, 1.0 and 0.1% above those of the
curve at 100, 200 and 298K.

The Debye temperature from the measured Cp - gamma T is 426 to 440K from 10
to 20K (the two digits of Cp at 15 and 20K give about 1%), falls to 408K at
30K and is 390K from 50 to 100K. That of the curve of NCrystal 4.4.6 is
401K up to 15K and 374 to 378K from 50 to 100K, that of the scaled curve
421K and 393 to 396K, that of model (a) 447K at 10K, 440K at 15K, 427K at
20K (as measured) and 381 to 382K from 50 to 100K, that of the model of
Kresch et al. 454K at 10K, 446K at 15K, 433K at 20K and 383 to 385K from
50 to 100K. The row at 10K (426K)
falls below both the T^3 term of Table 3 (440K) and the row at 15K (440K),
and its lattice part is a quarter of Cp: it carries little weight.

Magnetic heat capacity: nickel is ferromagnetic, and its spin waves add a
part growing as T^(3/2) to Cp. Neither Table 4 nor the fit of its Table 3
(gamma T + alpha T^3) separate it, so it stays in Cp - gamma T here (part
of it is absorbed in gamma and the T^3 term). Removing it would lower the
measured lattice part and so raise the excess of Cv over it: where Cv is
above Cp - gamma T the excess is a lower bound of the error. From 40K up
it grows with the magnetisation falling towards the Curie point (631K),
and together with Cp - Cv it allows a harmonic Cv below Cp - gamma T.
Cp - Cv = T V beta^2 K is 0.04, 0.27 and 0.54 J/(K mol) at 100, 200 and
300K (0.3, 1.2 and 2.1% of Cp), with the linear expansion 6.1, 11.0 and
12.6e-6/K of NBS Monograph 29 (Table 2.1, p. 6) and K = 190 GPa (best
value of Ledbetter and Reed 1973, Table 15, p. 581, uncertainty 13 GPa).
It explains half of the shortfall of the scaled curve at 200K (2.3%) and
less than half at 300K (4.8%), leaving the rest to the magnetic part and
anharmonicity.

So the curve of NCrystal 4.4.6 is too soft at all temperatures up to
160K: Cv 20 to 32% too high from 10 to 30K and 3.8% at 100K, entropy 8.0%
too high at 100K and 2.0% at 298K (phonon energies 4.2 and 2.4% too low, a
lower bound). The scaled curve is better at every temperature and fits the
msd of Butt et al., but it is still too soft from 10 to 30K (Cv 3 to 14%
high, 6 to 9% on average over 10 to 20K and 20 to 30K, against an
accuracy of 1 to 2% there), and
below 40K a uniform scale can not fix the shape of the curve. Being an
adjusted curve that does not agree with the measurements within their
uncertainties, it is not proposed: the maintainer decides (`open.json`).
Its Cv from 40 to 200K, 0.3 to 2.3% below Cp - gamma T, is consistent with
the magnetic part and Cp - Cv.

Model (a) of Birgeneau et al. 1964 is not adjusted: it rests on 94
measured phonons (rms 2.5%), fits the elastic constants within 1.4% in
sound velocity (Debye temperature at 0K 452K against 453K) and the msd of
Butt et al. (+1.0%). Against the heat capacity it agrees from 15 to 20K
(within 0.5%) and lies 3.5 to 6.1% above Cp - gamma T from 25 to 70K and
2.4% at 100K, where the magnetic part should put a harmonic Cv below Cp -
gamma T: its phonons are still too soft there, by 2 to 6% in Cv at least,
as expected from phonons measured at 296K (the authors expected their
Debye temperature at 0K to be about 10K too low). Its excess is 1.7 to
2.6 times smaller than that of the curve of NCrystal 4.4.6 from 30 to
100K, and it removes the excess from 10 to 25K. Its theta0, 452K, lies between 441K and 468K
(calorimetry without and with the magnetic allowance, as quoted by
Birgeneau et al.).

The model of Kresch et al. 2007 at 10K is not adjusted either: it rests
on the DOS measured at 10K, fits the phonons measured at 296K by Birgeneau
et al. as well as model (a) (rms 2.6%), the sound velocities within 1.6%
and the msd of Butt et al. (-0.6%). From 25 to 160K it is closer to Cp -
gamma T than model (a) at every row: 2.6 to 3.9% above from 30 to 70K
(model (a) 3.9 to 6.1%), 1.9% at 100K (2.4%). That is still too soft
there, by more than the accuracy of the table (0.2% above 40K), as the
magnetic part only adds to the measured Cp. Below 25K it is 4% below Cp -
gamma T at 15 and 20K (model (a) within 0.5%), beyond the accuracy of 1%
and the two digits of Cp there (1 to 2%). There a harmonic Cv may lie
below Cp - gamma T, as the spin waves add to Cp, by an amount not known
here, and its theta0, 459K, lies between 441K and 468K (calorimetry
without and with the magnetic allowance, as quoted by Birgeneau et al.).
Its entropy is the closest to the measured one from 50 to 298K (+2.4% at
50K, +0.2% at 298K).

Decision: no curve agrees with the heat capacity within the accuracy of
the table (0.2 to 1%) from 10 to 100K, so none is proposed and
`results/` keeps the curve of NCrystal 4.4.6. Of the four, the model of
Kresch et al. at 10K is the best: measured and not adjusted, fitted to
phonons at low temperature, it fits the dispersion, the sound velocities
and the msd as well as model (a) of Birgeneau et al., and from 25 to 160K,
where both are too soft, its excess over Cp - gamma T is smaller by 3.3
points at 30K, 1.8 at 50K and 0.5 at 100K. Below 25K it is the stiffer of the two, which the unknown
magnetic part can explain, while an excess can not be explained. The
choice is put to the maintainer in `open.json`.

## Validation

`results/plots/xs_exfor.svg`, `msd.svg`, `thermo.svg`, `lowtemp.svg`,
`vdos.svg`, `dispersion.svg`. On the validation page: total cross sections (Allen et al.
1954, Palevsky 1954, Gatti et al. 1954, Brown and Bollinger 1958, Merrison
and Wiblin 1952 by default, four more on request), Cp of Corruccini and
Gniewek 1960 from 10K and of NIST-JANAF to 500K (magnetic heat capacity
grows towards 631K), entropy integrated from Corruccini and Gniewek and of
NIST-JANAF, msd against Butt et al. 1988.
The sets spread by about 10%, so EXFOR does not test the VDOS.

## Open issues

- VDOS too soft (msd +10%). Decided with the maintainer: kept, and
  first on the shortlist for a further round of materials (e.g.
  recomputed from the force constants of Kresch et al. 2007). The heat
  capacity of Corruccini and Gniewek 1960 confirms it at low temperatures
  (Cv 20 to 32% too high from 10 to 30K). The Born-von Karman models of
  Kresch et al. 2007 (10K) and of Birgeneau et al. 1964 (296K) are
  measured candidates that fit the msd and are much closer in heat
  capacity (still 2.6 to 3.9% and 3.9 to 6.1% soft from 30 to 70K):
  whether one replaces the curve is a question in `open.json`.
- Magnetic scattering not included (NCrystal feature).
