# GaSe_sg194_GalliumSelenide

A quick fix (see `docs/process.md`): the positions of Ga and Se, and the
header.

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
  0.5 to 16.5 Aa (1.2% below 6 Aa). F^2 (barn) of (002) 1.07 to 0.55, (008)
  2.94 to 0.87, (004) 9.76 to 12.77, (101) 0.93 to 0.33. The scattering
  cross section per atom changes by -3% at 6 Aa, -14% at 8 Aa and -18% at
  10 Aa (20K: -29% and -34% at 8 and 10 Aa), but absorption dominates at
  long wavelengths, so the total cross section per atom changes by less
  than 0.7% at all wavelengths.
- **Header** rewritten in the usual style: title with the polytype
  ("Gallium selinde" before), the melting point instead of a phase range
  for this polytype, a note on the polytypes, the structure reference with
  its DOI, the compatible entries checked again (COD 9008968 and mp-1943,
  with the sites as in the proposed file), why COD 1530863 is not used,
  the OCLIMAX reference with its two authors (three before), the phonondb
  address of NIMS (the Kyoto one before), and a note that the VDOS curves
  give too large displacements, with numbers. The note "converted with
  ncrystal_onlinedb2ncmat" is dropped.
- Data lines: VDOS curves unchanged (same numbers, reformatted by
  `NCMATComposer`). No uij (none before, none measured in tables).

Not changed: the VDOS curves, whose displacements are 1.3 times the
measured Beq (see Dynamics and the question in `open.json`).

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
0 to 1230K" is the melting point of GaSe (960 C, 1233K), not a range of
the beta polytype, the phonondb address is the Kyoto one (moved to NIMS),
and the OCLIMAX paper is given a third author (Kolesnikov), which it does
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
- A. Kuhn, A. Chevy and R. Chevalier, Phys. Status Solidi A 31 (1975) 469,
  https://doi.org/10.1002/pssa.2210310216: grown crystals of GaSe have the
  epsilon structure with many stacking faults.
- phonondb of A. Togo, entry of mp-1943,
  https://mdr.nims.go.jp/datasets/34b3f880-e8f4-4236-9073-ad313db19812:
  the source of the VDOS curves (its version of 2018-04-17).
- Melting point 960 C (1233K): the value given by Wikipedia (Gallium(II)
  selenide), not checked against a primary source.

## Structure

beta-GaSe (2H, P6_3/mmc): Se-Ga-Ga-Se layers stacked along c, two per
cell. Benazeth et al. is the only single crystal refinement of this
polytype found: it is used, cell and positions, at 293K. The compilation
of Wyckoff (COD 9008968, source not given there) has the same sites with
Ga-Ga 5% shorter. Benazeth et al. call the earlier structures of the
polytypes, from powder diffraction (Schubert, Doerre and Kluge 1955,
Jellinek and Hahn 1961), a rather poor approximation. Bragg cross
sections at 293.15K (all with the dynamics of the proposed file):

![Structures compared](results/plots/structures.svg)

Mean differences to the proposed file from 0.5 to 16.5 Aa: COD 9008968
4.5%, NCrystal 4.4.6 and COD 1530863 12.3%, mp-1943 15.8% (its c is 3.3%
larger, so its peaks are shifted). Both sites are 3m: uij would be
uniaxial along c. phonondb gives anisotropies 0.46 (Ga) and 0.57 (Se)
(triage), but no measured uij are tabulated, and this quick fix adds none.

## Dynamics

The VDOS curves are kept. They are the phonondb force constants processed
with OCLIMAX (triage: mean energies above the grid start agree with
phonopy within 0.1% after a half step offset). Their first point at 2.25
meV is too high (0.071 of the maximum against 0.022 for phonopy), and
NCrystal extends the curves below it as E^2. msd at 293.15K:

| | Ga | Se |
| --- | --- | --- |
| VDOS curves of the file | 0.01700 | 0.01614 |
| phonopy on phonondb mp-1943 (triage, 75x75x15 mesh) | 0.01466 | 0.01387 |
| Beq of Benazeth et al. 1988 (X-ray, 293K), Beq/8pi^2 | 0.01317 | 0.01229 |

The curves give 1.29 (Ga) and 1.31 (Se) times the measured values, and
phonopy 1.11 and 1.13 times. X-ray Beq can be lowered by errors of the
absorption correction (transmission 0.16 to 0.25 here), so they are a
lower bound rather than a precise value. The harmonic Cv of the file is
above that of phonondb by 23% at 10K and 1.4% at 50K (triage). Measured
heat capacities below 300K (Korshunov et al. 1983, Aldzhanov 1989) are
held but not read: a full pass of the dynamics is proposed in `open.json`.

## Validation

On the validation page (`results/datalib/`):

- msd plot with the Beq of Ga and Se of Benazeth et al. 1988 (293K).
- the VDOS (no tabulated measured spectrum).

Missing: total cross sections of GaSe (none in EXFOR, searched in the
triage), measured heat capacities (Tyurin et al. 2014 from 300K,
Korshunov et al. 1983 and Aldzhanov 1989 below: held, tables not
transcribed), phonon dispersion (Jandl, Brebner and Powell 1976, held,
not read).

Total cross sections of the files of NCrystal 4.4.6 and of `results/` at
293.15 and 20K:

![Cross sections](results/plots/xs.svg)

## Open issues

- The polytype: beta (the file name) against epsilon (most grown
  crystals). Question in `open.json`.
- The VDOS curves give 1.3 times the measured displacements. Question in
  `open.json`.
