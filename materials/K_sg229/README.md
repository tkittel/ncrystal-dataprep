# K_sg229

A quick fix (see `docs/process.md`): the cell, and the header.

## Summary

Changes of `results/K_sg229.ncmat` against K_sg229.ncmat of NCrystal 4.4.6:

- **Cell** a=5.328 Aa (COD 9011970, Liu 1986, the molar volume of K at
  297K, 45.557 cm3/mol, of Anderson and Swenson 1983) instead of 5.247 Aa,
  the X-ray cell at 78K (Barrett 1956, via Wyckoff 1963, COD 9008540).
  Volume +4.7%, density from 0.8989 to 0.8585 g/cm3, so all cross
  sections per volume 4.5% lower. Bragg edges 1.5% longer in wavelength
  ((110) from 7.420 to 7.535 Aa). Cross sections per atom change only at
  the edges.
- **Header**: title with "bcc", melting point 337K (Alcock et al. 1994,
  was 330K), the structure reference with its DOI and the source of the
  cell, the dead tool name dropped, COD 9011970 moved from the compatible
  list to the structure reference and COD 9011007 (Barrett 1956) added,
  the Materials Project address with `www.`, the VDOS reference with a
  DOI address (ISBNs dropped), notes on thermal expansion, on the phonon
  softening at room temperature with the Debye-Waller factor measured by
  Bednarz and Field 1982 and the Bragg cross sections of the curve scaled
  by 0.88, and that the site is isotropic (no uij), with four references.
- Data lines: VDOS curve unchanged (same numbers, reformatted by
  `NCMATComposer`). No uij (cubic site).

Not changed: the VDOS curve (phonons at 9K). The evaluated entropies of
Alcock et al. 1994 show that at room temperature the phonons are about 10%
softer, and the msd at 293.15K (0.130 Aa^2) is 22% below the 0.167(4)
Aa^2 measured by Bednarz and Field 1982 (B=13.2(3) Aa^2, 10 standard
deviations). A curve with energies scaled by 0.88 gives 0.168 Aa^2 and is
shown as the alternative on the validation page (by default), with the
trade-off in numbers: it is better above about 200K, the kept curve below
(see Dynamics). The choice is a decision for the maintainer
(`open.json`).

## Review of the existing file

The file cites COD 9008540 (Wyckoff, Crystal Structures vol. 1, 1963, via
AMCSD), which is the 78K cell of Barrett 1956 (the same as COD 9011007,
from the paper). The file claims compatibility with COD 9011970, which is
1.5% larger. As NCrystal has no thermal expansion and files are used at
room temperature by default, the cell should be that at room temperature:

| Source | T | a [Aa] |
| --- | --- | --- |
| COD 9011005 (Barrett 1956, Acta Cryst. 9, 671) | 5K | 5.225 |
| COD 9011007 (Barrett 1956), 9008540 (Wyckoff 1963, NCrystal 4.4.6) | 78K | 5.247 |
| COD 9011970 (Liu 1986, J. Phys. Chem. Solids 47, 1067), zero pressure | 296K | 5.328 |
| Schouten and Swenson 1974 (dilatometry), molar volume of Table I | 78K, 293.15K, 300K | 5.2503, 5.3269, 5.3298 |
| Pearson's Handbook (Villars and Calvert 1985), adopted by Alcock et al. 1994 (Table 1.1) | 298K | 5.3298 |
| mp-58 (Materials Project, DFT) | | 5.395 |

Liu 1986 (one of a series of COD entries up to 40 GPa, measured at
23(2)C) is used: a COD entry with a DOI. Its zero pressure cell is not
an X-ray measurement: Liu normalised the compression data with V0=45.55
cm3/mol "according to Anderson and Swenson" (p. 1069), and 5.328 Aa is
the cell of that volume. Anderson and Swenson (Phys. Rev. B 28 (1983)
5395, footnote of their table of the K isotherms) give V0(297K, P=0) =
45.557 cm3/mol, from Schouten and Swenson 1974, a density of 0.8583
g/cm3 and a=5.3286 Aa (a=(2V/NA)^(1/3)). Schouten and Swenson measured
the thermal expansion of K from 2 to 320K (Table I, molar volumes scaled
to pycnometric densities at 300K): a=5.3269 Aa at 293.15K, 0.02% below
the file (immaterial, the cell is kept). The 298K value of Pearson's
Handbook adopted by Alcock et al. (5.3298) is their 300K value. From 78
to 298.15K the cell grows by 1.50% (Barrett's 78K X-ray cell is 0.06%
below the dilatometric 5.2503 Aa). The density of the file, 0.8585
g/cm3, is 0.02% above the 297K density of Anderson and Swenson, 0.8583
g/cm3 (p. 5406, from their molar volume of 45.557 cm3/mol). NCrystal
4.4.6 has 0.8989.

Other header points: K melts at 336.6K (adopted by Alcock et al. from six
studies, NIST-JANAF 336.35K), the file said 330K. "Structure converted
with ncrystal_onlinedb2ncmat" names a tool which no longer exists. The
Materials Project address is written with `www.` (as fetched). COD
9011007 (Barrett 1956, the paper behind COD 9008540) is listed as
compatible, with the cell at 78K stated in the header.

## Sources

- COD 9011970, 9008540, 9011007, 9011005 (CC0), mp-58 (CC BY 4.0).
- M. S. Anderson and C. A. Swenson, "Experimental compressions for
  sodium, potassium, and rubidium metals to 20 kbar from 4.2 to 300 K",
  Phys. Rev. B 28 (1983) 5395, https://doi.org/10.1103/PhysRevB.28.5395:
  V0(297K) of K (and V0(295K) of Rb), checked against the page, and the
  isothermal bulk modulus of K at 297K and zero pressure, 29.63(4) kbar
  (Table III), for Cp - Cv.
- L.-G. Liu, "Compression and polymorphism of potassium to 400 kbar", J.
  Phys. Chem. Solids 47 (1986) 1067,
  https://doi.org/10.1016/0022-3697(86)90073-9 (COD 9011970).
- D. R. Schouten and C. A. Swenson, "Linear-thermal-expansion
  measurements on potassium metal from 2 to 320 K", Phys. Rev. B 10 (1974)
  2175, https://doi.org/10.1103/PhysRevB.10.2175: molar volumes (Table I),
  and the expansion coefficients at 290 and 300K (Table I), for Cp - Cv.
- R. A. Cowley, A. D. B. Woods and G. Dolling, "Crystal dynamics of
  potassium. I. Pseudopotential analysis of phonon dispersion curves at
  0 K", Phys. Rev. 150 (1966) 487, https://doi.org/10.1103/PhysRev.150.487:
  phonons measured at 9K (Table I) and the force constants of model A
  (Table II, typed into `scripts/produce.py`). Its VDOS is only in a
  figure.
- W. J. L. Buyers and R. A. Cowley, "Crystal dynamics of potassium. II.
  The anharmonic effects", Phys. Rev. 180 (1969) 755,
  https://doi.org/10.1103/PhysRev.180.755: phonons measured at 9, 92,
  215 and 299K, as shifts from 9K (Table II, the 299K values typed into
  `scripts/produce.py`). No VDOS or force constants above 9K.
- B. Bednarz and D. W. Field, "An X-ray diffraction study of potassium",
  Acta Cryst. A38 (1982) 3, https://doi.org/10.1107/S0567739482000023:
  single crystal X-ray diffraction (Mo Ka) of two crystals of 99.97% K,
  207 to 308K and 297 to 337K, the second with a measured absolute scale,
  corrected for thermal diffuse scattering, fitted with a one-particle
  potential with anharmonic terms (four models, Tables 2 and 3, p. 7, in
  `input/`). The mean harmonic force constant at 293K of the two crystals,
  alpha=15.1(3) eV/nm^2, gives B=13.2(3) Aa^2 (p. 9), msd=kT/alpha=0.167(4)
  Aa^2. The u_rms of the abstract, 0.0741(12) nm, does not fit this B (it
  would give 14.5 Aa^2): it is the mean of the anharmonic model 2 values
  (0.0729 and 0.0753 nm, msd 0.177 and 0.189 Aa^2), while B and the X-ray
  Debye temperature of 81(1)K follow the harmonic alpha. B is used here,
  as NCrystal is harmonic. The results rest on an assumed Grueneisen
  parameter of 1.34 for the temperature dependence of alpha (refined
  values of 1.8 to 1.9 are judged unrealistic, but give alpha at 293K
  within 2% of the other models).
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation of
  temperature factors of cubic elements", Acta Cryst. A44 (1988) 396,
  https://doi.org/10.1107/S0108767387011929: recommended B of K at 293K,
  12(2) Aa^2, the mean of Bednarz and Field 1982 and of Krishna Kumar and
  Viswamitra (Phys. Lett. A 37 (1971) 143, not read: quoted by Bednarz
  and Field as alpha=20.9(4) eV/nm^2 at 293K, B about 9.5 Aa^2). Bednarz
  and Field (p. 9) find that only two of the six reflections of Krishna
  Kumar and Viswamitra are free from extinction, which explains their
  high alpha. So the mean is not used, and is shown in the msd plot only
  for reference.
- V. F. Sears and S. A. Shelley, "Debye-Waller factor for elemental
  crystals", Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model B fitted to the VDOS
  of Cowley et al. 1966 (Table 1, K coefficients in `scripts/plots.py`).
  Not a measurement.
- C. S. Barrett, Acta Cryst. 9 (1956) 671,
  https://doi.org/10.1107/S0365110X56001790: cells at 5, 66 and 78K only
  (COD 9011005, 9011007).
- C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
  the group IA elements", J. Phys. Chem. Ref. Data 23 (1994) 385,
  https://doi.org/10.1063/1.555945 (free reprint at
  https://srd.nist.gov/jpcrdreprint/1.555945.pdf): lattice parameters
  (Table 1.1), adopted Cp and entropy of K from 5 to 298.15K (Table 4.5,
  values typed into `scripts/plots.py`, checked against the page image),
  electronic heat capacity gamma=1.83 mJ/(K^2 mol) and melting point
  (Tables 4.1 and 4.3).
- NIST-JANAF table K-002 (K, crystal), Cp.
- EXFOR 11443003: E. G. Joki, L. G. Miller and J. E. Evans, total cross
  sections of Na, K and Rb from 0.03 to 10 eV (report IDO-16276 and Phys.
  Rev. 99, 610 (1955), an abstract). EXFOR has no sample description or
  temperature.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08):
  `'19-K-(0|39|40|41)\('` with `--emax 1` (6 subentries: Joki 1955,
  Dunning et al. 1935 with one Maxwellian average of 8.2 b, not usable,
  and resonance parameters), `'19-K-' --process '' --emax 1` (36:
  scattering lengths, absorption, single points, resonances),
  `'POTASSIUM' --process ''` (11, nothing more). Joki et al. is the only
  set of K total cross sections in the thermal range.
- Phonons: phonondb has no entry for K (the NIMS Materials Data
  Repository and the archived listing of the Kyoto phonondb were searched,
  elemental metals such as Al are absent too). The Materials Project has
  force constants for mp-58 (pheasy, 3x3x3 primitive supercell, a
  5.216 Aa, no imaginary modes): msd 0.174 Aa^2 at 293.15K, but with 2 to
  4 times the file's weight below 2 meV, likely from the small supercell,
  so not evidence for a softer curve. Own DFT was not done (see Open
  issues).

## Structure

bcc (Im-3m), K at (0,0,0), a=5.328 Aa. Bragg cross sections of the
structures compared:

![Structures compared](results/plots/structures.svg)

The site is cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The VDOS curve is from Landolt-Boernstein III/13a (1981), which does not
say how it was made. It agrees with model A of Cowley et al. 1966, force
constants fitted to the phonons measured at 9K (their Table II, with a
Born-von Karman model on a fine q-mesh, `ncdataprep.bvk`): mean phonon
energy 6.43 against 6.46 meV, cut-off 10.0 meV, the measured zone
boundary phonons reproduced (H 2.208, N 0.531, 1.506, 2.418, P 1.801 THz
against 2.21, 0.53, 1.50, 2.40, 1.78 measured). The model has somewhat
more low energy modes (msd at 293.15K +8%).

At room temperature the phonons of K are softer (anharmonicity and
thermal expansion). Buyers and Cowley 1969 measured 29 phonons at 299K:
on average 12.4% below their energies at 9K (median 12.5%, from 1.9% for
the lowest N phonon to 23.5%, most 8 to 20%). Curves compared (this quick
fix keeps the first, see `docs/process.md`):

- the Landolt-Boernstein curve of NCrystal 4.4.6 (kept).
- that curve with its energies scaled by 0.88 (the mean measured shift,
  rounded), in `output/K_sg229_scaled.ncmat`, shown as an extra data file
  on the validation page.
- that curve scaled by 0.899, to match the entropy at 298.15K (an
  empirical fix).
- model A of Cowley et al. (9K).

![VDOS](results/plots/vdos.svg)

The curves against the thermodynamic tables of Alcock et al. 1994: Cv
against Cp minus the electronic part gamma T, and the entropy against the
measured one (as S changes by -3R per unit change of the mean ln(E) of
the phonons, the difference gives the mean shift of the phonon energies
the measurements imply at each temperature, bottom panel):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 10 | 30 | 50 | 100 | 200 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- |
| Cv/(Cp-gamma T)-1, NCrystal 4.4.6 | -2.9% | -1.0% | -1.5% | -3.2% | -7.4% | -14.3% |
| energies from entropy, NCrystal 4.4.6 | -0.3% | -0.7% | -1.2% | -2.6% | -6.2% | -10.7% |
| energies from entropy, x0.88 | +1.3% | +7.4% | +9.5% | +9.6% | +6.5% | +2.0% |
| energies from entropy, x0.899 | +1.0% | +6.1% | +7.8% | +7.6% | +4.4% | -0.1% |
| energies from entropy, Cowley et al. model A | 0.0% | -0.1% | -0.4% | -1.8% | -5.4% | -9.9% |

The curve of NCrystal 4.4.6 and model A fit the measurements at low
temperatures (as expected for 9K phonons, with model A even better,
within 0.6% in Cv at 10K where the curve of the file is 3% low). At room
temperature they are 10-11% too stiff. The x0.88 curve is 2% too soft at
298K by the entropy (the shift of Buyers and Cowley is an unweighted mean
of selected phonons), and 7-10% too soft from 30 to 200K.

msd against the Debye-Waller factor measured by Bednarz and Field 1982
(B=13.2(3) Aa^2 at 293K), the mean of Butt et al. 1988 (B=12(2) Aa^2,
which includes a value spoilt by extinction, see Sources), and the model
of Sears and Shelley 1991 (fitted to the 9K VDOS of Cowley et al., not
independent of the curve of the file):

![msd](results/plots/msd.svg)

| msd at 293.15K [Aa^2] | |
| --- | --- |
| NCrystal 4.4.6 (kept) | 0.1298 |
| x0.88 | 0.1676 |
| x0.899 (entropy at 298.15K) | 0.1607 |
| model A of Cowley et al. | 0.1401 |
| model of Sears and Shelley (293K) | 0.1349 |
| measured, Bednarz and Field 1982 (B/8pi^2, harmonic) | 0.167(4) |
| measured, Bednarz and Field 1982, anharmonic model 2 (crystals 1, 2) | 0.177, 0.189 |
| mean of Butt et al. 1988 (not used) | 0.152(25) |

At 293K the measurement decides: the kept curve is 22% below it (10
standard deviations), model A of Cowley et al. 16%, the curve scaled to
the entropy at 298.15K 4% (1.7 standard deviations), while the x0.88
curve agrees within 0.3%. The anharmonic fits of Bednarz and Field give
larger values still. So at room temperature the phonons are softer by
about the mean shift Buyers and Cowley measured at 299K (12%), and the
kept curve gives Bragg cross sections about 26% too high there (the
difference to the x0.88 curve, below). Against a softer curve: a single
scaled curve is too soft at low temperatures (the kept one is right
there), and the shape of the 299K spectrum is not known (the shifts vary
from 2 to 24% between phonons). Bednarz and Field tabulate their results
at 293K only. Re-evaluating the dynamics is outside a quick fix: the
curve is kept (see Open issues).

Trade-off by temperature (`tradeoff` in `scripts/plots.py`): the kept
curve scaled at each temperature to the entropy of Alcock et al. serves
as an estimate of the phonons there, and the Bragg cross sections of the
two curves at 1 and 2 Aa wavelength are compared with it. The total
cross section of a polycrystal changes by at most 0.2% between the two
curves (Bragg and inelastic scattering compensate), so the Bragg
cross section is what matters.

| T [K] | 20 | 80 | 150 | 200 | 250 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- |
| energies from the entropy | x0.995 | x0.980 | x0.958 | x0.940 | x0.921 | x0.899 |
| msd, kept / x0.88 / from entropy [Aa^2] | 0.0131 / 0.0158 / 0.0132 | 0.0366 / 0.0469 / 0.0381 | 0.0670 / 0.0863 / 0.0729 | 0.0889 / 0.1146 / 0.1005 | 0.1109 / 0.1430 / 0.1308 | 0.1321 / 0.1704 / 0.1635 |
| Bragg at 1 Aa, kept | +0.5% | +4.0% | +9.6% | +14.5% | +20.5% | +28.2% |
| Bragg at 1 Aa, x0.88 | -12.7% | -19.5% | -16.7% | -13.7% | -9.8% | -4.8% |
| Bragg at 2 Aa, kept | +0.2% | +2.3% | +7.8% | +13.2% | +19.7% | +27.7% |
| Bragg at 2 Aa, x0.88 | -4.8% | -12.7% | -14.6% | -12.9% | -9.6% | -4.8% |

The kept curve is better below about 200K, the x0.88 curve above, and
NCrystal uses 293.15K by default. The estimate weighs the phonons by
the entropy (mean ln E), the msd by 1/E^2, so it is rough: at 293K the
measured msd (0.167(4) Aa^2) is 4% above that of the estimate and agrees
with the x0.88 curve.

## Validation

On the validation page (`results/datalib/`):

- total cross sections of Joki et al. 1955 (EXFOR 11443003, 0.02 to 10
  eV), 9% above the file (mean 1.089, scatter 0.016 below 1 eV), with
  steps between parts of the data. In this range the cross section hardly
  depends on the VDOS (the x0.88 curve changes it by less than 0.1%), and
  the offset is the same where absorption is 45% and 7% of the total, so
  it is probably from the sample (not described in EXFOR, the report
  IDO-16276 was not found). Na and Rb of the same work are 7.5% above and
  13% below. Shown with this comment, as the only measurement. The Bragg
  edges are below the energies measured.
- heat capacity (Cp) and entropy adopted by Alcock et al. 1994 (Table
  4.5, 5 to 298.15K, an evaluation, shown as calculated, and named
  "evaluated" in the texts), with the
  electronic part gamma=1.83(15) mJ/(K^2 mol) subtracted.
- the Debye-Waller factor of Bednarz and Field 1982 at 293K (the mean
  of Butt et al. 1988 is left out, see Sources).
- the VDOS (no measured spectrum).
- the x0.88 curve as a data file shown by default, with the trade-off
  in numbers in the summary, its reason and the comments.

Missing: Bragg edge or diffraction data that test the cell (none found),
total cross sections of a described sample, measured Debye-Waller
factors below room temperature (Bednarz and Field tabulate 293K only), and the phonon dispersion measured at 9
and 299K (Cowley et al. 1966, Buyers and Cowley 1969) with the branches
of the force constants.

![EXFOR](results/plots/xs_exfor.svg)

Heat capacity against NIST-JANAF (K-002, 100 to 300K): -3.8%, -8.8%,
-11.7% and -15.9% at 100, 200, 250 and 298.15K (x0.88: -2.7%, -8.6%,
-11.5% and -15.8%). Cp - Cv of K is large (2.28 J/(K mol), 7.7% of Cp,
at 298K from the expansion of Schouten and Swenson 1974 and the
isothermal bulk modulus of Anderson and Swenson 1983, 2.963 GPa), so Cv
cannot test the curves there (the entropy does):

![Heat capacity](results/plots/heatcapacity.svg)

The files of NCrystal 4.4.6 and of `results/` at 293.15 and 77K: the
Bragg edges move by 1.5%, the cross sections per atom are otherwise the
same (same VDOS):

![Cross sections](results/plots/xs.svg)

## Open issues

- The VDOS curve is too stiff for room temperature (phonon energies 10%
  too high by the entropy, 12% by the phonons measured at 299K, msd at
  293K 22% below that measured by Bednarz and Field 1982). Options:
  keep it (done, with a note in the header), the curve scaled by 0.88
  (`output/K_sg229_scaled.ncmat`), the curve scaled to the entropy at
  293K (0.899), or own DFT at the room temperature cell (which would miss
  the intrinsic anharmonicity). Proposed: keep it in this quick fix, and
  settle the room temperature VDOS of K, Rb and Na together in a full
  pass (question in `open.json`, with the trade-off by temperature). With
  the measurement of Bednarz and Field, the x0.88 curve is now
  recommended for the default temperature (see the question).
