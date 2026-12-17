# K_sg229

## Summary

- **Cell corrected** to room temperature: a=5.328 Aa (Liu 1986, COD
  9011970, zero pressure, the molar volume of Anderson and Swenson 1983 at
  296K) instead of 5.247 Aa, the cell at 78K (Barrett 1956, via Wyckoff
  1963, COD 9008540). Volume +4.7%, density from 0.8989
  to 0.8585 g/cm3, Bragg edges 1.5% longer in wavelength (e.g. (110) from
  7.420 to 7.535 Aa).
- Header: cell source and temperatures, melting point 337K (Alcock et
  al. 1994, was 330K), VDOS reference with a DOI address (ISBNs dropped),
  tool name dropped, notes on thermal expansion, on the phonon softening at
  room temperature, and that the site is isotropic (no uij).
- VDOS curve unchanged (msd at 293.15K 0.1299 Aa^2). It agrees with the
  9K force constant model of Cowley et al. 1966 and reproduces the
  measured heat capacity at low temperatures, but measured entropies show
  that at room temperature the phonons are about 11% softer, and the
  phonons measured at 299K (Buyers and Cowley 1969) are 12% softer on
  average. The measured B at 293K (Butt et al. 1988) gives a msd of
  0.152(25) Aa^2.
- **Proposed** (`output/K_sg229.ncmat`, not applied): the same curve with
  its energies scaled by 0.88 (the measured shift at 299K). msd at
  293.15K 0.1676 Aa^2 (+29%, within 1 sigma of Butt et al.), entropy at
  298K within 2% in phonon energies, but too soft below 200K.
- Header (since the first delivery): the source of the cell (the 296K
  molar volume used by Liu), the thermal expansion of Schouten and Swenson
  1974, the measured phonon shifts and Debye-Waller factor.

## Review of the existing file

The file cites COD 9008540 (Wyckoff, Crystal Structures vol. 1, 1963, via
AMCSD), which is the 78K cell of Barrett 1956 (the same as COD 9011007,
from the paper). The file claims compatibility with COD 9011970, which is
1.5% larger. As NCrystal has no thermal expansion and files are used at
room temperature by default, the cell should be that at room temperature:

| Source | T | a [Aa] |
| --- | --- | --- |
| COD 9011005 (Barrett 1956, Acta Cryst. 9, 671) | 5K | 5.225 |
| COD 9011007 (Barrett 1956), 9008540 (Wyckoff 1963, old file) | 78K | 5.247 |
| COD 9011970 (Liu 1986, J. Phys. Chem. Solids 47, 1067), zero pressure | 296K | 5.328 |
| Schouten and Swenson 1974 (dilatometry), molar volume of Table I | 78K, 293.15K, 300K | 5.2503, 5.3269, 5.3298 |
| Pearson's Handbook (Villars and Calvert 1985), adopted by Alcock et al. 1994 (Table 1.1) | 298K | 5.3298 |
| mp-58 (Materials Project, PBE) | | 5.395 |

Liu 1986 (one of a series of COD entries up to 40 GPa, measured at
23(2)C) is used: a COD entry with a DOI. Its zero pressure cell is not
an X-ray measurement: Liu normalised the compression data with V0=45.55
cm3/mol of Anderson and Swenson (Phys. Rev. B 28 (1983) 5395), and 5.328
Aa is the cell of that volume (p. 1069 of the paper). Schouten and
Swenson 1974 measured the thermal expansion of K from 2 to 320K and give
the molar volume (Table I, scaled to pycnometric densities at 300K).
Converted with a=(2V/NA)^(1/3), it gives 45.55 cm3/mol at 296K, and
a=5.3269 Aa at 293.15K, 0.02% below the file (immaterial, the cell is
kept). The 298K value of Pearson's Handbook adopted by Alcock et al.
(5.3298) is their 300K value. From 78 to 298.15K the cell grows by 1.50%
(the README said 1.58%, from Barrett's 78K X-ray cell, which is 0.06%
below the dilatometric 5.2503 Aa). The new density, 0.8585 g/cm3, agrees
with the handbook value of about 0.86 g/cm3 near room temperature (old
file 0.8989).

Other header points: K melts at 336.6K (adopted by Alcock et al. from six
studies, NIST-JANAF 336.35K), the file said 330K. "Structure converted
with ncrystal_onlinedb2ncmat" names a tool which no longer exists. The
Materials Project address is now with `www.` (as fetched). COD 9008540
is replaced by the original paper (9011007) in the compatible list.

## Sources

- COD 9011970, 9008540, 9011007, 9011005 (CC0), mp-58 (CC BY 4.0).
- L.-G. Liu, "Compression and polymorphism of potassium to 400 kbar", J.
  Phys. Chem. Solids 47 (1986) 1067,
  https://doi.org/10.1016/0022-3697(86)90073-9 (COD 9011970).
- D. R. Schouten and C. A. Swenson, "Linear-thermal-expansion
  measurements on potassium metal from 2 to 320 K", Phys. Rev. B 10 (1974)
  2175, https://doi.org/10.1103/PhysRevB.10.2175: molar volumes (Table I).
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
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, "Compilation of
  temperature factors of cubic elements", Acta Cryst. A44 (1988) 396,
  https://doi.org/10.1107/S0108767387011929: recommended measured B of K
  at 293K, 12(2) Aa^2, from two X-ray studies (Table 1).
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
  elemental metals such as Al are absent too). The Materials Project now
  has force constants for mp-58 (pheasy, 3x3x3 primitive supercell, a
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
Born-von Karman model on a fine q-mesh, `scripts/bvk.py`): mean phonon
energy 6.43 against 6.46 meV, cut-off 10.0 meV, the measured zone
boundary phonons reproduced (H 2.208, N 0.531, 1.506, 2.418, P 1.801 THz
against 2.21, 0.53, 1.50, 2.40, 1.78 measured). The model has somewhat
more low energy modes (msd at 293.15K +8%).

At room temperature the phonons of K are softer (anharmonicity and
thermal expansion). Buyers and Cowley 1969 measured 29 phonons at 299K:
on average 12.4% below their energies at 9K (median 12.5%, from 1.9% for
the lowest N phonon to 23.5%, most 8 to 20%). Candidates:

- OLD: the Landolt-Boernstein curve.
- PROPOSED: that curve with its energies scaled by 0.88 (the mean
  measured shift, rounded), in `output/K_sg229.ncmat`.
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
| Cv/(Cp-gamma T)-1, old | -2.9% | -1.0% | -1.5% | -3.2% | -7.4% | -14.3% |
| energies from entropy, old | -0.3% | -0.7% | -1.2% | -2.6% | -6.2% | -10.7% |
| energies from entropy, proposed (x0.88) | +1.3% | +7.4% | +9.5% | +9.6% | +6.5% | +2.0% |
| energies from entropy, x0.899 | +1.0% | +6.1% | +7.8% | +7.6% | +4.4% | -0.1% |
| energies from entropy, Cowley et al. model A | 0.0% | -0.1% | -0.4% | -1.8% | -5.4% | -9.9% |

The old curve and model A fit the measurements at low temperatures (as
expected for 9K phonons, with model A even better, within 0.6% in Cv at 10K
where the old curve is 3% low). At room temperature they are 10-11% too
stiff. The proposed curve is 2% too soft at 298K by the entropy (the
shift of Buyers and Cowley is an unweighted mean of selected phonons),
and 7-10% too soft from 30 to 200K.

msd against the measured Debye-Waller factor of Butt et al. 1988
(B=12(2) Aa^2 at 293K, the mean of two X-ray studies), and the model of
Sears and Shelley 1991 (fitted to the 9K VDOS of Cowley et al., not
independent of the old curve):

![msd](results/plots/msd.svg)

| msd at 293.15K [Aa^2] | |
| --- | --- |
| old | 0.1298 |
| proposed (x0.88) | 0.1676 |
| x0.899 (entropy at 298.15K) | 0.1607 |
| model A of Cowley et al. | 0.1401 |
| model of Sears and Shelley (293K) | 0.1349 |
| measured, Butt et al. (B/8pi^2) | 0.152(25) |

The measured value lies between the old and the proposed curve, within
one standard deviation of both: with 17% uncertainty it cannot decide.
For the proposal: the measured phonon shifts and entropy both show that
the phonons at room temperature are 11-12% softer than the old curve.
Against: a single scaled curve is too soft at low temperatures (the old
one is right there), and the shape of the 299K spectrum is not known
(the shifts vary from 2 to 24% between phonons). The curve is kept until
the maintainer decides (see Open issues).

## Validation

Heat capacity: Cv against Cp of NIST-JANAF (K-002, only 100, 200, 250,
298.15 and 300K): -3.8%, -8.8%, -11.7% and -15.9% at 100, 200, 250 and
298.15K (proposed curve: -2.7%, -8.6%, -11.5% and -15.8%). Cp-Cv of K is
large (about 2.6 J/(K mol) at 298K from its expansion and
compressibility), so Cv cannot test the curves there (the entropy above
does):

![Heat capacity](results/plots/heatcapacity.svg)

Total cross sections: Joki et al. 1955 (0.02 to 10 eV) are 9% above the
file (mean 1.089, scatter 0.016 below 1 eV), with steps between parts of
the data. In this range the cross section hardly depends on the VDOS (a
curve with 11% lower energies changes it by less than 0.1%), and the
scattering and absorption cross sections of K are well known, so the
offset is probably from the sample (not described in EXFOR). The data
are not used for a validation plot in ncrystal-datalib:

![EXFOR](results/plots/xs_exfor.svg)

Old and new file at 293.15 and 77K: the Bragg edges move, the rest only
through the density per atom (absorption dominates beyond the edges):

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the JANAF Cp (K-002)
and the Cp table of Alcock et al. 1994 (in the same format, id
`alcock1994_K`, with gamma in its note). No VDOS curves of other sources,
and no validation plot definition (see above).

## Open issues

- The VDOS curve is too stiff for room temperature (phonon energies 11%
  too high by the entropy, 12% by the phonons measured at 299K). Options:
  keep it (done, with a note in the header), the proposed curve scaled by
  0.88 (`output/K_sg229.ncmat`), the curve scaled to the entropy at 293K
  (0.899), or own DFT at the room temperature cell (which would miss the
  intrinsic anharmonicity). A decision for the maintainer, together with
  Rb_sg229.
- More precise measured Debye-Waller factors of K near room temperature
  (the B of Butt et al. has 17% uncertainty, and its sources, Kumar and
  Viswamitra 1971 and Bednarz and Field 1982, are not read).
