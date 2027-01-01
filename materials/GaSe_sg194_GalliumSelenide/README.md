# GaSe_sg194_GalliumSelenide

A quick fix (see `docs/process.md`): the positions of Ga and Se, uij and
the header, with a proposed change of the VDOS curves
(`output/GaSe_sg194_GalliumSelenide.ncmat`, a decision for the
maintainer, see Dynamics).

## Summary

Changes of `results/GaSe_sg194_GalliumSelenide.ncmat` against
GaSe_sg194_GalliumSelenide.ncmat of NCrystal 4.4.6:

- **Sites**: Ga at z=0.1736 and Se at z=0.60151 (both 4f, 1/3 2/3 z),
  from the single crystal X-ray refinement of Benazeth et al. 1988 at
  293K, instead of Ga at 0.6 and Se at 0.177. The file of NCrystal 4.4.6
  follows COD 1530863, which swaps the two elements: it has Se-Se pairs at
  2.324 Aa and Ga-Ga at 3.75 Aa, where GaSe has Ga-Ga pairs inside
  Se-Ga-Ga-Se layers (2.443 Aa in Benazeth et al.).
- **Cell**: a=3.750, c=15.995 Aa (Benazeth et al., 293K) instead of 3.75,
  15.92 Aa (COD 1530863). Volume +0.47%, density 5.0949 to 5.0710 g/cm3,
  so cross sections per volume 0.47% lower. Bragg edge (002) from 15.920
  to 15.995 Aa, (100) unchanged at 6.495 Aa.
- **Effect** at 293.15K: Bragg cross sections 12% apart on average from
  0.5 to 16.5 Aa (1.3% below 6 Aa). F^2 (barn) of (002) 1.07 to 0.55, (008)
  2.94 to 0.84, (004) 9.76 to 12.59, (101) 0.93 to 0.33. The scattering
  cross section per atom changes by -3% at 6 Aa, -14% at 8 Aa and -18% at
  10 Aa (20K: -29% and -34% at 8 and 10 Aa), but absorption dominates at
  long wavelengths. The total cross section per atom changes, away from
  Bragg edges, by less than 0.6% below 6 Aa and by -0.5% to -1.0% from 6
  to 15.9 Aa (-0.49% at 6 Aa, -0.64% at 10 Aa), by -1.0% to +1.1% between
  the two (002) edges near 16 Aa, and by up to +10% (293.15K) and +12%
  (20K) next to the edges that move with c (e.g. at 3.737 Aa,
  `edge_changes` in `scripts/plots.py`).
- **uij added** for Ga and Se: shapes at 293K from the PBEsol phonons of
  phonondb mp-1943 (U33/U11 = 1.52 and 1.69, U12 = U11/2 and U13 = U23 =
  0 by the site symmetry 3m). Benazeth et al. refined anisotropic
  displacements but deposited them only (not held). The uij change the
  Bragg cross sections by 0.30% on average. Added for the same reason as
  in KOH and Y2SiO5: the anisotropy (about 1.6) is well above that of
  cubic or nearly isotropic sites. The shape of Se depends on the model:
  the Born-von Karman model of Jandl et al. 1976 gives U33/U11 = 1.64
  (Ga) and 1.03 (Se) (see Dynamics), and the measured shapes are not at
  hand. Whether to keep the uij of both sites, of Ga only or of neither
  is a question in `open.json`.
- **Header** rewritten in the usual style: title with the polytype
  ("Gallium selinde" before), the decomposition temperature of epsilon
  crystals (Kosyakov et al. 2019) instead of a phase range for this
  polytype, a note on the polytypes with the Bragg difference to epsilon,
  the structure reference with its DOI, the compatible entries checked
  again (COD 9008968 and mp-1943, with the sites as in the proposed
  file), why COD 1530863 is not used, the OCLIMAX reference with its two
  authors (three before), the phonondb address of NIMS (the Kyoto one
  before), and notes on the displacements (with their effect on Bragg
  intensities) and the heat capacity against measured ones. The note
  "converted with ncrystal_onlinedb2ncmat" is dropped.
- `results/`: VDOS curves unchanged (same numbers, reformatted by
  `NCMATComposer`).
- **No candidate VDOS agrees with the measurements** (docs/process.md,
  step 5): the two made from phonondb have a Cv up to 23% and 31% above
  the measured Cp (20K), the Born-von Karman model of Jandl et al. 1976 is
  up to 21% below it. Which is least wrong depends on the measurement
  weighed (see Dynamics), so the choice is for the maintainer.
- **Proposed** (`output/GaSe_sg194_GalliumSelenide.ncmat`, the data file
  of the validation page): the same with VDOS curves made with phonopy
  from the same phonondb calculation, closer than the curves of
  `results/` (made with OCLIMAX from the same force constants) to every
  measurement: displacements 1.10 and 1.12 times the measured Beq
  (`results/`: 1.29 and 1.31), heat capacity 23% above the measured one
  at 20K (`results/`: 31%). Against the Born-von Karman model the
  evidence is split, see Dynamics.

Diff of the data lines against NCrystal 4.4.6: `@CELL` (c 15.92 to
15.995), `@ATOMSITES` (Ga 1/3 2/3 .1736 and Se 1/3 2/3 .60151, was Ga at
.6 and Se at .177, both with uij), VDOS numbers unchanged in `results/`,
replaced by the phonopy curves in the proposed file.

## Review of the existing file

The file cites COD 1530863 (Tatarinova, Auleitner and Pinsker,
Kristallografiya 1 (1956) 537, electron diffraction) and converts it
faithfully: Ga at (1/3, 2/3, -0.1), which is the orbit of z=0.6, and Se at
z=0.177. All other sources put Ga where COD 1530863 has Se:

| Source | a, c [Aa] | Ga z | Se z | Ga-Ga, Ga-Se, Se-Se [Aa] |
| --- | --- | --- | --- | --- |
| Benazeth et al. 1988, single crystal X-ray, 293K (proposed) | 3.750, 15.995 | 0.1736 | 0.60151 | 2.444, 2.453, 3.750 |
| COD 9008968 (Wyckoff 1963, AMCSD 0011646) | 3.742, 15.919 | 0.177 | 0.600 | 2.324, 2.484, 3.742 |
| mp-1943 (PBE, relaxed) | 3.773, 16.526 | 0.1761 | 0.6041 | 2.441, 2.466, 3.773 |
| COD 1530863, NCrystal 4.4.6 | 3.75, 15.92 | 0.6 | 0.177 | 3.750, 2.488, 2.324 |

(Distances from `scripts/plots.py`. Benazeth et al. print Ga-Ga 2.443(3)
and Ga-Se 2.453(1) Aa.) The header claimed that COD 9008968 and mp-1943
are compatible, which held for the cell but not for the sites. COD 1530863
lists the same numbers as COD 9008968 with the elements exchanged. The
paper of Tatarinova et al. is not held, so whether the swap is in the
paper or in COD is not known.

Other header points: "Gallium selinde" is misspelt, the phase range "from
0 to 1230K" is a melting point of GaSe, not a range of the beta
polytype, the phonondb address is the Kyoto one (moved to NIMS), and the
OCLIMAX paper is given a third author (Kolesnikov), which it does
not have (Crossref).

## Sources

- S. Benazeth, Nguyen-Huy Dung, M. Guittard and P. Laruelle, "Affinement
  sur monocristal de la structure du polytype 2H du seleniure de gallium
  GaSe forme beta", Acta Cryst. C 44 (1988) 234,
  https://doi.org/10.1107/S0108270187010102: single crystal X-ray (Mo Ka,
  119 reflexions, R 0.057, absorption and extinction corrected) at 293K.
  Cell from the abstract, positions and Beq from Table 1 (two rows, typed
  into `scripts/produce.py` and checked against the page image). The
  anisotropic displacements were deposited only (British Library SUP
  44443).
- COD 1530863, 9008968 (CC0), mp-1943 (CC BY 4.0).
- COD 2105478 (CC0): epsilon-GaSe (P-6m2), K. Cenzual, L. M. Gelato, M.
  Penzo and E. Parthe, Acta Cryst. B 47 (1991) 433, compared only.
- A. Kuhn, A. Chevy and R. Chevalier, Phys. Status Solidi A 31 (1975) 469,
  https://doi.org/10.1002/pssa.2210310216: grown crystals of GaSe have the
  epsilon structure with many stacking faults.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- phonondb of A. Togo, entry of mp-1943 (PBEsol, CC BY 4.0),
  https://mdr.nims.go.jp/datasets/34b3f880-e8f4-4236-9073-ad313db19812:
  uij and the proposed curves. Its version of 2018-04-17, from which the
  curves of NCrystal 4.4.6 were made with OCLIMAX, as archived by the WMD
  group (https://github.com/WMD-group/phonondb, CC BY 4.0): same cell
  (198.80 Aa^3) and force constants (phonopy gives the same msd and Cv
  within 1e-9), GGA = PS in its VASP input, so PBEsol.
- A. V. Kosyakov, I. N. Nekrylov, N. Yu. Brezhnev, E. N. Malygina and A.
  Yu. Zavrazhnov, Kondens. Sredy Mezhfaz. Granitsy 21 (2019) 519,
  https://doi.org/10.17308/kcmf.2019.21/2363 (open access, abstract read,
  full text not reachable from here): differential thermal analysis of
  Ga-Se from 48.0 to 61.5 mol% Se. epsilon-GaSe decomposes peritectically
  into a melt and gamma-GaSe at 921(2) C (1194K). This replaces the
  melting point 960 C of Wikipedia. No temperature for the beta polytype
  was found.
- A. V. Tyurin, K. S. Gavrichev, A. V. Khoroshilov and V. P. Zlomanov,
  Inorg. Mater. 50 (2014) 233, https://doi.org/10.1134/S0020168514030157
  (read): smoothed Cp, S, Phi and H of epsilon-GaSe from 15 to 700K (table
  on p. 235), below 300K from their adiabatic calorimetry of 2004 (Russ.
  J. Phys. Chem. 78 (2004) 1539), above from DSC (3%). Cp and S taken
  from the text layer of the PDF with pdftotext and checked digit for
  digit against the page image (all 55 rows agree): second differences
  of Cp smooth, H(298.15K) from Cp within 0.03% of the table, Phi = S -
  H/T within 0.07% in every row. They are in `scripts/plots.py`.
- S. Jandl, J. L. Brebner and B. M. Powell, Phys. Rev. B 13 (1976) 686,
  https://doi.org/10.1103/PhysRevB.13.686: inelastic neutron scattering
  at 100K on a crystal of mostly the epsilon polytype, measured
  dispersion only in figures, fitted by an axially symmetric Born-von
  Karman model of five bonds. Table I (bonds) and Table II (force
  constants, N/m), p. 688, in `input/jandl1976_table1.csv` and
  `input/jandl1976_table2.csv` (two independent transcriptions, checked
  against the page). Equilibrium conditions were not imposed (p. 688).
  Their Debye temperature of the model is 187K as T goes to 0 (p. 690).
- V. A. Korshunov, M. A. Aldzhanov, K. K. Mamedov and T. G. Kerimov, Phys.
  Status Solidi B 119 (1983) K47, https://doi.org/10.1002/pssb.2221190160:
  a VDOS inverted from the heat capacity of Mamedov et al. (figure only),
  not a measurement, not used. M. A. Aldzhanov, Sov. J. Low Temp. Phys. 15
  (1989) 41, https://doi.org/10.1063/10.0032099: heat capacities only in a
  figure in reduced units, not used, as Tyurin et al. tabulate the same
  range.

## Structure

beta-GaSe (2H, P6_3/mmc): Se-Ga-Ga-Se layers stacked along c, two per
cell. Benazeth et al. is the only single crystal refinement of this
polytype found: it is used, cell and positions, at 293K. The compilation
of Wyckoff (COD 9008968, source not given there) has the same sites with
Ga-Ga 5% shorter. Benazeth et al. call the structures of the
polytypes, from powder diffraction (Schubert, Doerre and Kluge 1955,
Jellinek and Hahn 1961), a rather poor approximation. Bragg cross
sections at 293.15K (all with the dynamics of the proposed file):

![Structures compared](results/plots/structures.svg)

Mean differences to the proposed file from 0.5 to 16.5 Aa: without uij
0.30%, COD 9008968 4.35%, NCrystal 4.4.6 13.7%, COD 1530863 12.0%,
mp-1943 15.7% (its c is 3.3% larger, so its peaks are shifted).

Epsilon: COD 2105478 (P-6m2, a=3.743, c=15.919 Aa) differs by 5.0%, and
epsilon built from the layers of Benazeth et al. (Ga at (0,0,+-0.0764),
Se at (2/3,1/3,+-0.14849), and the second layer at z=1/2 shifted to
(1/3,2/3) and (0,0), same cell) by 3.4%. The average hides that single
peaks differ several times (barn, d>1.6 Aa, beta against epsilon):

| d [Aa] | 3.248 | 3.183 | 3.009 | 2.521 | 2.061 | 1.703 | 1.624 | 1.615 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| beta (this file) | 53.1 | 4.0 | 1.5 | 35.9 | 0.3 | 2.4 | 45.5 | 3.2 |
| epsilon, same layers | 13.2 | 45.4 | 14.5 | 14.6 | 53.9 | 21.9 | 11.0 | 37.6 |

(F^2 times multiplicity, summed over reflexions of the same d.) So the
header says that this file does not describe epsilon crystals.

uij: both sites are 3m, so the uij are uniaxial along c. Independent
structure factors (`review.check_uij`, spglib hall number 488, d>0.5 Aa,
2466 hkl) agree to 1.2e-13. Exchanging U11 and U33 gives deviations of
4.4.

## Dynamics

The curves of NCrystal 4.4.6 are the phonondb force constants processed
with OCLIMAX (triage: mean energies above the grid start agree with
phonopy within 0.1% after a half step offset). Their first point at 2.25
meV is too high (0.071 of the maximum against 0.022 for phonopy), and
NCrystal extends the curves below it as E^2. The proposed curves are made
with phonopy (`scripts/phonons.py`, 77x77x15 mesh, no imaginary modes).
They start at 2 meV as usual, and about a fifth of the msd of phonopy
comes from below 2 meV (19% for Ga, 20% for Se on a 47x47x9 mesh,
`shapes` in `scripts/plots.py`), far from little. NCrystal's E^2
extension below the first point happens to give the msd of phonopy
within 1% (see the msd table), so nothing is lost:

![VDOS](results/plots/vdos.svg)

| msd at 293.15K [Aa^2] | Ga | Se |
| --- | --- | --- |
| OCLIMAX curves (`results/`) | 0.01700 | 0.01614 |
| phonopy curves (proposed) | 0.01453 | 0.01371 |
| phonopy itself | 0.01440 | 0.01361 |
| Beq of Benazeth et al. 1988 (X-ray, 293K), Beq/8pi^2 | 0.01317 | 0.01229 |

![msd](results/plots/msd.svg)

The OCLIMAX curves give 1.29 (Ga) and 1.31 (Se) times the measured
values, the phonopy curves 1.10 and 1.12 times. X-ray Beq can be lowered
by errors of the absorption correction (transmission 0.16 to 0.25 here),
so they are a lower bound rather than a precise value. If they are
right, Bragg intensities are too low by exp(-Q^2 dmsd): with the excess
dmsd of 0.0038 Aa^2 of the OCLIMAX curves 4% at d=2 Aa and 14% at d=1
Aa, with the 0.0014 Aa^2 of the phonopy curves 1% and 5%. The two sets
of curves give Bragg cross sections 4.5% (2 Aa) and 11.7% (1 Aa) apart.

Heat capacity and entropy of epsilon-GaSe (Tyurin et al. 2014), per mol
of atoms:

![Heat capacity and entropy](results/plots/thermo.svg)

| Cv/Cp - 1 | 15K | 20K | 30K | 50K | 70K | 100K | 150K | 200K | 298K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| OCLIMAX | +72% | +31% | +19% | +7.9% | +5.3% | +3.5% | +1.0% | +0.2% | -1.3% |
| phonopy (proposed) | +54% | +23% | +15% | +6.3% | +4.4% | +3.0% | +0.7% | +0.1% | -1.3% |

Both are above Cp below 200K, which a harmonic Cv can not be: the
lowest phonon energies are too low, those of the OCLIMAX curves by more.
The measured values are for epsilon, but the polytypes differ only in
the stacking of the same layers, which changes little in the phonon
spectrum. Above 400K Cp rises well above Cv (10% at 500K, DSC). The
entropy at 298.15K is 3.3% (phonopy) and 4.4% (OCLIMAX) above the
evaluated 70.12 J/(K mol), as if all phonon energies had to be raised by
5.1% and 6.7% (`softening_file`).

The force constants of Jandl et al. 1976, applied to the bonds of this
structure (`scripts/produce.py`, 30x30x8 mesh, finer near q=0, no
imaginary modes), are a candidate independent of DFT, written for
comparison to
`output/GaSe_sg194_GalliumSelenide_bvk_jandl1976.ncmat`:

| | Born-von Karman, Jandl et al. | phonopy (proposed) |
| --- | --- | --- |
| Cv/Cp - 1 at 20, 30, 50K | -21%, -17%, -10% | +23%, +15%, +6.3% |
| at 70, 100, 200, 298K | -4.5%, -1.6%, -1.1%, -1.9% | +4.4%, +3.0%, +0.1%, -1.3% |
| S at 298.15K against 70.12 J/(K mol) | -3.5% | +3.3% |
| msd at 293K / Beq, Ga and Se | 0.71, 0.86 | 1.10, 1.12 |
| theta0 of the curves, Ga and Se | 221K, 212K | 173K, 166K |

Both DFT curves and the model are wrong below 100K, in opposite
directions, and the measurements do not all point the same way:

- Heat capacity: about equally far off, in opposite directions. The
  model is closer at 20K (by 2 points) and 100K (1.4 points), phonopy at
  30 and 50K (2 and 3 points) and from 150K up (by up to 1 point),
  both equal at 70K. Only the model is not above Cp, as a harmonic Cv
  must be, but its Cv is 10 to 21% below Cp from 20 to 50K,
  where Cp - Cv is negligible, which is a disagreement too.
- Entropy at 298.15K: +3.3% (phonopy) against -3.5% (model), as if all
  phonon energies had to be raised by 5.1% against lowered by 5.1%. No
  preference.
- Debye temperature at 0K: the T^3 law with the measured Cp gives 221.5K
  at 15K and 215.7K at 20K (`tyurin_debye`), and the Debye temperature
  of a real crystal usually dips below its value at 0K at such
  temperatures, so about 216K or more at 0K. The model gives 212 to 221K
  from its curves (215.8K from its sound velocities), phonopy 166 to 173K,
  OCLIMAX 142 to 147K. This favours the model.
- msd against the Beq: phonopy 1.10 and 1.12, the model 0.71 and 0.86.
  If the Beq are a lower bound (absorption), this favours phonopy. The
  Beq have no stated uncertainty.
- Sound velocities (`sound`): along c the DFT calculation gives 960 m/s
  (TA) and 1708 m/s (LA), the model 1455 and 2502 m/s, so the DFT
  calculation is 34% and 32% lower, and its C44 and C33 are about 2.2
  times smaller. In the plane its slow TA wave is 41% lower (952 against
  1620 m/s), the other two within 5% (2290 and 4282 against 2414 and
  4112 m/s). The model was fitted to the measured low branches, along c
  among them, which are its best determined part. No elastic constants
  measured directly (ultrasound or Brillouin scattering) are in the
  sources. The phonondb calculation (PBEsol, no dispersion correction)
  has c = 16.368 Aa, 2.3% above the measured 15.995 Aa, and a 4x4x1
  supercell, one cell along c: the layers are bound too weakly, which is
  the likely cause of both the Cv excess and the large U33 of the DFT
  calculation. This favours the model for the interlayer modes.
- The model has its own limits: the bond lengths of its Table I (Ga-Ga
  2.388, Ga-Se 2.473 Aa) differ from those of this structure (2.444,
  2.453 Aa), it was fitted to low branches along two directions only,
  without equilibrium conditions, and on a crystal of mostly the epsilon
  polytype. Its Debye temperature at 0K on this structure (215.8K) is
  above the 187K that Jandl et al. give for the model on their cell.

At 15K the three candidates are 24% (model), 25% (phonopy) and 31%
(OCLIMAX) higher relative to Cp than at 20K, as ratios
(1+d15)/(1+d20). The table of Tyurin et al. also implies a steep
extrapolation below 15K: Cp/S at 15K is 3.35, where Cp proportional to
T^3 gives 3, so Cp rises about as T^3.35. Both point at the lowest
point of the smoothed table rather than at the curves, so 15K is not
weighed in the comparison.

Displacement shapes: the model gives, at 293K (36x36x10 mesh, `shapes`),
U33/U11 = 1.64 (Ga) and 1.03 (Se), and msd that match its data file
(0.00913 and 0.01037 Aa^2 against 0.00929 and 0.01053), which checks
the implementation. phonondb gives 1.53 and 1.69 (47x47x9 mesh, 1.52 and
1.69 in `results/`). The Ga shape agrees between the two, that of Se
does not. In phonondb 26% (Ga) and 25% (Se) of U33 comes from modes
below 2 meV, against 14% and 16% of U11, so the c axis displacements rest
on the interlayer modes, the weakest part of the calculation. Benazeth et
al. refined anisotropic displacements but deposited them only (British
Library SUP 44443, not held). Against the uij of `results/`, the
Bragg cross sections change by 0.30% on average without uij, 0.22% with
the uij of Ga only, and 0.20% with the shapes of the model.

So no candidate agrees with the measurements. The phonopy curves are
better than the OCLIMAX curves of `results/` on every measurement (same
force constants, better start of the grid) and are proposed in
`output/GaSe_sg194_GalliumSelenide.ncmat`, the data file of the
validation page. Between them and the model of Jandl et al. the evidence
is split: the msd and the heat capacity at 30 and 50K favour phonopy,
the rule that Cv not exceed Cp, the Debye temperature at 0K and the
interlayer sound velocities favour the model, and the heat capacity at
other temperatures and the entropy tell them little apart. The choice is left to the maintainer (`open.json`).
Both other curves are extra data files of the validation page
(`output/GaSe_sg194_GalliumSelenide_oclimax.ncmat`, the same as
`results/`, and `output/GaSe_sg194_GalliumSelenide_bvk_jandl1976.ncmat`).

## Validation

On the validation page (`results/datalib/`):

Written for the proposed file:

- heat capacity and entropy of epsilon-GaSe (Tyurin et al. 2014, smoothed
  values, shown as calculated), per mol of GaSe (divide_by 2).
- msd plot with the Beq of Ga and Se of Benazeth et al. 1988 (293K).
- the VDOS (no measured spectrum).
- the OCLIMAX curves and the curves of the Born-von Karman model of
  Jandl et al. 1976 as extra data files.

Missing: total cross sections of GaSe (none in EXFOR, searched in the
triage), phonon dispersion (Jandl, Brebner and Powell 1976: measured
branches only in figures), and the Bragg changes, which no plot kind of the validation page
shows (a total_xs plot needs measured data).

Total cross sections of the files of NCrystal 4.4.6 and the proposed file
at 293.15 and 20K:

![Cross sections](results/plots/xs.svg)

## Open issues

- The polytype: beta (the file name) against epsilon (most grown
  crystals). Question in `open.json`.
- VDOS curves made with OCLIMAX (`results/`), with phonopy (proposed) or
  from the Born-von Karman model of Jandl et al. 1976 (`output/`):
  question in `open.json`. None agrees with the measured heat capacity
  below 100K.
- The uij of Se (and of Ga) in `results/`: question in `open.json`. The
  deposited anisotropic displacements of Benazeth et al. (SUP 44443)
  would settle the shapes.
- Elastic constants of GaSe measured directly (ultrasound or Brillouin
  scattering) would test the interlayer stiffness (C33, C44), where the
  DFT calculation and the model differ by a factor of about 2.2.

