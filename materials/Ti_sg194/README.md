# Ti_sg194

Header only: the data lines of NCrystal 4.4.6 are kept. The VDOS
recomputed from the force constants of Stassis et al. 1979 is in
`output/` for comparison (not adopted, question in `open.json`).

## Summary

Changes of `results/Ti_sg194.ncmat` against Ti_sg194.ncmat of NCrystal
4.4.6: only the header. No effect on cross sections or Bragg edges.

- Title with formula, phase, lattice system and space group, phase range
  0 to 1166K (alpha-beta transition, NIST-JANAF Ti-002).
- Structure: one reference, COD 9008517 (Wyckoff 1963, the same entry as
  AMCSD 0011195, which 4.4.6 cited twice). Compatible: COD 9016190,
  9017383 and mp-46.
- VDOS reference with authors, journal, volume, year and DOI (4.4.6 gave
  "Published 1 January 1979"), and what the curve is: the frequency
  distribution of the force constants fitted to the dispersion measured
  at 295K. Note on its heat capacity against the measured one below 100K
  (Corruccini and Gniewek 1960: 2 to 6% too high from 25 to 90K, 5 to 19%
  too low below 20K), its msd at 293K, and why the site is isotropic.
  Lines within 80 characters.

## Review

Triage found no physics problem of the file, checked here:

- Cell and density (4.5014 g/cm3) as COD 9008517, 9017383 (Fang et al.
  2013, same cell) and 9016190 (c 0.13% smaller). mp-46 1% smaller.
- VDOS (5.0 to 36.1 meV, mean 23.1 meV): Cv at 100, 200, 298.15K 14.26,
  21.33, 23.21 J/(K mol), NIST-JANAF Cp 14.33, 22.37, 25.24 (with the
  electronic part, its seven studies scatter by up to 2.5%), so Cv against
  Cp - gamma T (gamma 3.4 mJ/(K^2 mol), Corruccini and Gniewek 1960) +1.9%,
  -1.6%, -4.2%. msd at 293.15K 0.00668 Aa^2, Sears and Shelley 1991 model
  of the same data 0.3% lower.
- Heat capacity below 300K: see Dynamics below.
- Materials Project: own phonopy run on the mp-46 force constants
  (`scripts/phonons.py`) gives 8 imaginary modes on a 33x33x17 mesh
  (lowest -0.60 THz near q=(1/3,1/3,0.47)), msd 0.00880 Aa^2 at 293.15K
  and anisotropy 0.008. The triage numbers (msd 0.00663, anisotropy 0.150,
  "no imaginary modes") are not reproduced: they must come from another
  evaluation of the same data. Neither is usable for uij.
- Measured displacements: Gopi Krishna and Sirdeshmukh 1998 list only B
  1.00(21) Aa^2 (Spreadborough and Christian 1959, without correction for
  thermal diffuse scattering), twice the file and the model. Not used.
  No uij.

## Sources

COD 9008517, 9016190, 9017383 (CC0), mp-46 structure and force constants
(CC BY 4.0), NIST-JANAF Ti-002, EXFOR (see `input/provenance.json`).

Heat capacity of alpha-titanium from 1 to 300K: R. J. Corruccini and J. J.
Gniewek, Specific heats and enthalpies of technical solids at low
temperatures, NBS Monograph 21 (1960), Table 4 (printed p. 13),
https://doi.org/10.6028/NBS.MONO.21 (free from NIST), smoothed from Aven,
Craig, Waite and Wallace 1956, Kothen and Johnston 1953 and Wolcott 1955,
stated accuracy at best about 1% up to 20K and 0.2% above 40K. Transcribed
into `scripts/fetch.py`, all rows checked against the page image. Its
enthalpies match its Cp integrated by monotone cubic interpolation within
1.6% at 20K (the two digits of the enthalpy) and 0.1% from 50 to 300K.
Table 3 (p. 6): Cp = gamma T + alpha T^3 below 10K, gamma = 3.4 mJ/(K^2
mol), Debye temperature at 0K 420K. No more recent open compilation of
the heat capacity of titanium below 100K was found.

For Cp - Cv: the linear expansion coefficient of titanium (polycrystal
mean), 4.5, 7.3 and 8.4e-6/K at 100, 200 and 300K, from R. J. Corruccini
and J. J. Gniewek, Thermal expansion of technical solids at low
temperatures, NBS Monograph 29 (1961), Table 2.1 (printed p. 8),
https://doi.org/10.6028/NBS.MONO.29 (from Altman, Rubin and Johnston 1954
and Erfling 1942), and the elastic constants of alpha-Ti measured at 4K
(c11, c12, c13, c33 = 176, 87, 68, 191 GPa, Simmons and Wang) as given in
Table III of R. G. Hennig, T. J. Lenosky, D. R. Trinkle, S. P. Rudin and
J. W. Wilkins, Phys. Rev. B 78 (2008) 054121,
https://doi.org/10.1103/PhysRevB.78.054121 (arXiv 0706.1764), whose Voigt
average is K = 110 GPa (Reuss the same), used unchanged at all
temperatures.

## Dynamics

Not re-evaluated in depth: the curve of NCrystal 4.4.6 is kept. Its Cv
and entropy against Corruccini and Gniewek 1960, Cp less gamma T (gamma =
3.4 mJ/(K^2 mol) of its Table 3), entropy integrated from it from 6K
(`results/plots/lowtemp.svg`), with the phonons of Materials Project mp-46
(own phonopy run, 8 imaginary modes, curve from 2 meV as a data file would
hold it). Rows below 6K are left out: they are the formula of Table 3,
and the lattice is less than a fifth of Cp there (the Debye temperature at
0K stands for them). Cv: mean of Cv/(Cp - gamma T) - 1 over the rows in
each range. theta0: Debye temperature at 0K, that of the E^2 law below the
first point of the curve (as NCrystal extends it):

| VDOS | theta0 | Cv 6-15K | 15-30K | 30-60K | 60-100K | 100-200K | 200-300K | S 20K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|
| measured | 420K | | | | | | | | | | |
| NCrystal 4.4.6 (Stassis et al. 1979) | 445K | -13.1% | -6.2% | +4.8% | +2.8% | +0.6% | -2.1% | -14.7% | +3.6% | +2.9% | +0.3% |
| mp-46 (DFT, imaginary modes) | 291K | +114% | +68.7% | +29.5% | +6.7% | +1.4% | -1.9% | +75.7% | +33.1% | +12.2% | +3.1% |

The Debye temperature from the measured Cp - gamma T is 420 to 426K up to
10K, falls to 394K at 15K and 355K at 60K, and is 362K at 100K. That of
the curve is 441 to 445K up to 10K, falls to 395K at 20K and 349K at 50K,
and is 356K at 100K. So the curve is too stiff below 20K (Cv 5 to 19%
low), which comes from the part below 5 meV, where NCrystal extends it as
E^2, and too soft from 25 to 90K (Cv 2 to 6% high, entropy 3.6% high at
50K): where Cv is above the measured Cp the excess is a lower bound of the
error (Cp - Cv is below 0.15% there). Phonons stiffening on cooling would
explain it, as the curve comes from phonons measured at 295K, but no
measurement of that was compared. The two faults act
in opposite ways on the msd at low temperatures, which is mostly
zero-point motion. Above 150K Cv falls below Cp - gamma T, by 1.1% at
200K and 3.1% at 300K. Cp - Cv = T V beta^2 K is 0.11 and 0.22 J/(K mol)
there (0.5 and 0.9% of Cp), with the linear expansion 7.3 and 8.4e-6/K of
NBS Monograph 29 (Table 2.1, p. 8) and K = 110 GPa from elastic constants
measured at 4K (Table III of Hennig et al. 2008). It explains half of the
gap at 200K and a third at 300K. The rest, 0.6% at 200K and 2.2% at 300K,
is not explained here. The entropy at 298K is within 0.3% of the
measured one (NIST-JANAF, 0.4% above the integrated entropy, gives
-0.1%). mp-46 is far too soft at low temperatures (imaginary modes,
theta0 291K).

## Dynamics: Born-von Karman model of Stassis et al. 1979

The curve of the file is Fig. 5 of C. Stassis, D. Arch, B. N. Harmon and
N. Wakabayashi, Phys. Rev. B 19 (1979) 181, digitised: the frequency
distribution of the sixth-neighbour modified axially symmetric (MAS)
model of DeWames et al. that they fitted to the phonons measured at 295K
(Table I, p. 183, 79 frequencies at 295K, also 773 and 1054K, in THz).
Table II (p. 185) gives the force constants, in the notation of their
Zr paper (Stassis et al. 1978, see `materials/Zr_sg194`, where the same
form reproduces the dispersion within 2.5%). `scripts/bvkmodel.py`
builds the model with `bvk.hcp_mas` for the cell of the file and the
natural mass and writes its VDOS on a 96^3 mesh, and `scripts/produce.py`
puts it in `output/Ti_sg194_bvk_stassis1979.ncmat` for comparison. The
row printed C_BZ(6,1-2) stands where C_BZ(5,1-2) belongs, and Table 3 Ti
of Landolt-Boernstein III/13a (p. 153) has it under the 5th neighbours:
so read. Its value, 0.02 N/m, is too
small to matter (0 or -0.02 N/m change the rms below by under 0.02%).

Against Table I at 295K (`plots/dispersion.svg`): rms 3.1%, mean 0.0%.
Per branch (rms): along [00xi] TA 2.0, TO 1.1, LA 4.0 (up to +6.1%), LO
2.8%, along [xi00] TA(perp) 1.6, TA(par) 2.5, LA 5.5 (-9.7% at xi=0.1),
TO(perp) 2.6, TO(par) 1.6, LO 2.3%, along [xixi0] TA(perp) 2.7, TA(par)
3.6, LA 5.3 (-9.7% at xi=0.1), TO(perp) 0.9, TO(par) 3.2, LO 2.4%. At 773
and 1054K the model is 5.6% and 9.6% above the measured frequencies on
average. Sound velocities of the model against the elastic constants
measured at 4K (Simmons and Wang, Table III of Hennig et al. 2008, density
of the cell 4501 kg/m3): LA along c 7150 against 6514 m/s (+9.8%), LA in
the plane 5670 against 6253 m/s (-9.3%), TA polarised in the plane 2776
against 3144 m/s (-11.7%). The elastic limit of the model is off, more
than stiffening from 295 to 4K would explain (the model is too soft in
two directions and too stiff in one). Changing the sign of a single
constant of Table II, or swapping C_Bx and C_Bz of a shell, improves the
fit by 0.02% at most (3.05% against 3.07%): no misprint of that kind is
indicated.

![Dispersion](results/plots/dispersion.svg)

Above 14 meV the calculated curve lies on the digitised one
(`plots/vdos.svg`). Below 5 meV, where the digitised curve starts (and
NCrystal extends it as E^2), it follows the model. Its moments are
<nu^-2> 0.0524 THz^-2, <nu^2> 33.27 THz^2, those of the digitised curve
0.0495 and 34.04, those of the model of Sears and Shelley 1991 (fitted
to Fig. 5) 0.0494 and 34.60: Fig. 5 is 2 to 4% stiffer in <nu^2> than
Table II implies. Against Corruccini and Gniewek 1960 less gamma T, as
above:

| VDOS | theta0 | Cv 6-15K | 15-30K | 30-60K | 60-100K | 100-200K | 200-300K | S 10K | S 20K | S 50K | S 100K | S 298K |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| measured | 420K | | | | | | | | | | | |
| file (Fig. 5 digitised) | 445K | -13.1% | -6.2% | +4.8% | +2.8% | +0.6% | -2.1% | -12.3% | -14.7% | +3.6% | +2.9% | +0.3% |
| Table II, calculated | 407K | +8.7% | +5.1% | +10.2% | +4.8% | +1.3% | -1.9% | +10.3% | -0.6% | +9.6% | +5.8% | +1.4% |

Debye temperatures from Cv of the calculated curve: 411K at 6K, 402K at
15K, 362K at 25K, 344K at 40 and 50K, 351K at 100K (measured 426, 394,
379, 357, 356, 362K). B at 293.15K 0.555 Aa^2 (file 0.527, +5%). Mean
phonon energy 22.86 meV (file 23.14).

- The calculated curve fixes the excess stiffness below 20K of the
  digitised one (which comes from its start at 5 meV), but it is too soft
  below 100K: up to 15% above Cp - gamma T (at 25K), 10% on average from
  30 to 60K against 5% for the file, though 6% below at 15K. Its low
  energy phonons follow the elastic limit of the model, which is off by
  10%.
- Neither curve is right below 100K. The file fits better from 25 to
  100K, where the heat capacity is largest and best measured, and the
  calculated one below 20K.

Decision: the calculated curve is not clearly better, so the file keeps
its curve (header unchanged) and the calculated one stays in `output/`
as an alternative, shown on the validation page as an extra data file.
The choice is in `open.json`.

## Sources of the dispersion

Tables I and II of Stassis et al. 1979 are transcribed in
`scripts/fetch.py` (`input/stassis1979_table*.csv`), rows of Table I
checked against the page. Misprints: Table II gives the unit as "10^3
dyn cm" (10^3 dyn/cm meant) and a row C_BZ(6,1-2) in place of
C_BZ(5,1-2) (Table 3 Ti of Landolt-Boernstein III/13a, p. 153, has it
under the 5th neighbours). That table gives the 5th neighbour at (5a/2
sqrt3, 0, c/2), not a lattice site: (5a/2 sqrt3, a/2, c/2) is meant. In
Table I the LA [xi00] frequency at xi=0.3 is higher at 1054K (5.58) than
at 773K (5.50), kept as printed.

## Validation data (`results/datalib/`)

- Total cross sections: Schmunk et al. 1960 (11634002), Joki et al. 1961
  (11635004), Koester et al. 1993 (22241011), Kim et al. 2003 (31581003,
  on request). Not shown, reason in the TOML: Gabriel and Robson 1982
  (12747002, three ultracold points). Median ratio data/file at 293.15K:
  Joki et al. 1.002 at 0.02 to 0.1 eV, 0.982 at 0.1 to 1 eV, 0.968 at 1 to
  10 eV and 0.964 at 10 to 50 eV. Schmunk et al. 1.061 at 1 to 3.1 meV and
  1.043 at 3.1 to 100 meV, where absorption is a large part of the total.
  Koester et al. 0.935 at 1 to 10 eV and 0.927 at 18.6 eV.
- Heat capacity: Corruccini and Gniewek 1960 from 6K, and NIST-JANAF
  Ti-002 (as calculated), both with gamma = 3.4 mJ/(K^2 mol) of
  Corruccini and Gniewek. Entropy: integrated from Corruccini and Gniewek
  (as calculated), and NIST-JANAF.
- Dispersion: Table I of Stassis et al. 1979 at 295K (shown), 773 and
  1054K (on request), and the branches of their model (Table II), with
  the calculated VDOS as an extra data file.
- Missing: a measured Debye-Waller factor of Ti with thermal diffuse
  correction.

## Open issues

- The VDOS is too stiff below 20K and too soft from 25 to 90K (numbers
  in Dynamics, question in `open.json`). The VDOS calculated from Table
  II of Stassis et al. 1979 is too soft below 100K, its elastic limit
  10% off. A curve from phonons measured at low temperature, or force
  constants fitted to them and to the elastic constants, would settle it.
- Element data of Ti are assessed separately.

## References

- C. Stassis, D. Arch, B. N. Harmon and N. Wakabayashi, "Lattice
  dynamics of hcp Ti", Phys. Rev. B 19 (1979) 181,
  https://doi.org/10.1103/PhysRevB.19.181
- R. E. DeWames, T. Wolfram and G. W. Lehman, Phys. Rev. 138 (1965)
  A717, https://doi.org/10.1103/PhysRev.138.A717 (MAS model)
- H. R. Schober and P. H. Dederichs, Landolt-Boernstein III/13a (1981),
  https://doi.org/10.1007/b19988: Ti Table 3 (p. 153)
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970
- R. G. Hennig, T. J. Lenosky, D. R. Trinkle, S. P. Rudin and J. W.
  Wilkins, Phys. Rev. B 78 (2008) 054121,
  https://doi.org/10.1103/PhysRevB.78.054121
