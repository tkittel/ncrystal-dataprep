# BaF2_sg225_BariumFluoride

A review of BaF2_sg225_BariumFluoride.ncmat of NCrystal 4.4.6. The data
file has no error of its data, so `results/` holds it unchanged. Proposed
for the maintainer to decide (see Dynamics and `open.json`): VDOS curves
made with phonopy from phonondb with its Born charges
(`output/BaF2_sg225_BariumFluoride.ncmat`, the data file of the validation
page) and, if the curves are kept, a header alone
(`output/BaF2_sg225_BariumFluoride_oclimax.ncmat`).

## Summary

- `results/BaF2_sg225_BariumFluoride.ncmat`: the file of NCrystal 4.4.6 as
  it is. Its structure is right (COD 9009004, cell of Swanson and Tatge
  1953). Its header has errors (tool name, truncated title without the
  book, uncited source of the cell, OCLIMAX authors, dead address, no
  mineral name), which are not errors of the data, so a quick fix
  (docs/process.md) does not apply.
- Its VDOS curves were made from the phonondb force constants without the
  Born charges of the calculation. The branches of that calculation are
  2.7 meV (rms) from the phonon energies measured by Hurrell and
  Minkiewicz (1970), with Born charges 0.7 meV. The heat capacity,
  displacements and cross sections of the two sets of curves differ
  little (Cv within 0.8% from 100 to 300 K, msd within 2%, cross
  sections within 0.3%), the entropy at 15 K by 8%.
- **Proposed VDOS** (`output/BaF2_sg225_BariumFluoride.ncmat`): curves
  made with phonopy from phonondb mp-1029 (PBEsol, with Born charges),
  with a header following docs/ncmat_style.md. Cv 0.3% below the Cp of
  NIST-JANAF at 100 K (NCrystal 4.4.6: 0.5% above), entropy at 100 K
  +0.3% (+1.9%), msd at 293 K within 2.5% of the values recommended from
  diffraction (Butt et al. 1993), sound velocities 1.4 to 2.6% above
  those of the elastic constants at room temperature.
- Two more candidates were made and lost: the force constants of the
  Materials Project (mp-1029, pheasy, with its Born charges,
  `output/BaF2_sg225_BariumFluoride_mp.ncmat`) and the shell model that
  Hurrell and Minkiewicz fitted to their measurements, computed here
  (`scripts/shellmodel.py`, `output/BaF2_sg225_BariumFluoride_shellmodel.ncmat`).
  Both are extra data files of the validation page. The Materials Project
  is as close to the measured branches (0.73 meV rms, proposed 0.69) and
  closer to the sound velocities (-3.1% to +0.3%), but its msd at 293 K
  are 6.4% (Ba) and 4.4% (F) above the recommended values (proposed 2.5%
  and 2.1%) and its entropy at 100 K 1.2% above NIST-JANAF (proposed
  0.3%). The shell model is 1.15 meV (rms) from the branches and its msd
  of F 7.7% high.
- **Header alone** (`output/BaF2_sg225_BariumFluoride_oclimax.ncmat`,
  data lines of NCrystal 4.4.6 kept as they are): see `open.json`.
- No total cross section of BaF2 in EXFOR. Koester et al. (1985) measured
  BaF2 single crystals at 0.57 meV and 1.26 to 132 eV: all candidates are
  2.8 to 3.4% above at 0.57 meV (within the uncertainty of the Ba
  absorption, which Koester et al. derived from the same measurement) and
  0.3 to 1.4% below at 1.26 to 132 eV, which the neutron-electron
  scattering left out by NCrystal (about 1.2% for BaF2) explains.

## Review of the existing file

Triage (`triage.json`) and this review:

- Structure: COD 9009004 (Wyckoff 1963, the only BaF2 entry of COD),
  a=6.2001 Aa, Ba at 4a, F at 8c. Correct. The cell and density (4.886
  g/cm3) are those of H. E. Swanson and E. Tatge, NBS Circular 539 vol. 1
  (1953) 70, doi 10.6028/NBS.CIRC.539v1 (X-ray powder at 26C, page 70
  checked: a=6.2001 Aa, density 4.886). Koester et al. 1985 give 4.891(2)
  g/cm3 for their single crystals.
- Title line without the mineral name frankdicksonite (COD 9009004 gives
  it, docs/titles.md lists it).
- Phase range "0 to 1640K": NIST-JANAF Ba-019 gives melting at 1641 K and
  transitions at 1240 K (second order, where the F ions become mobile) and
  1480 K, which the header does not mention.
- Header: tool name "converted with ncrystal_onlinedb2ncmat", the COD
  title cut ("Second edition. Interscience Publishers, Fluorite
  structure", COD: "Second edition. Interscience Publishers, New York,
  New York Fluorite structure") and no book (Crystal Structures vol. 1,
  1963, pages 239 to 444), the source of the cell not cited, the phonondb
  address of Kyoto (dead, the entry is now
  `https://mdr.nims.go.jp/datasets/6b7104fb-a7cb-45e1-8654-6833b0cc6a8f`),
  OCLIMAX given a third author (Kolesnikov).
- VDOS curves: made by K. Ramic with OCLIMAX from the phonondb files of
  2018. The triage found them equal to the phonopy partial DOS of
  phonondb without the non-analytic term (Born charges), shifted down by
  about half the 0.25 meV bin. The grid starts at 5.25 meV and NCrystal
  extends it below as E^2.
- Element data (NCrystal 4.4.7 with the patches of this repository): Ba
  b=5.07 fm, sigma_inc 0.15 b, capture 1.1 b, F b=5.654 fm. Koester et
  al. 1985 recommend b(Ba)=5.07(3) fm and derive the Ba absorption
  1.10(7) b from their BaF2 total cross section at 0.57 meV: both agree.
  The scattering cross sections of Ba they derive from BaF2 (Table 4)
  are 3.29(7) to 3.40(5) b bound and 3.32(7) to
  3.44(5) b free at 1.26 to 132 eV, against 3.380 b bound and 3.331 b free
  in NCrystal: consistent.
- No anisotropy: both sites are cubic (Ba m-3m, F -43m).

## Sources

- Structure: COD 9009004 (Wyckoff 1963). Materials Project mp-1029
  (relaxed, a=6.2257 Aa, 0.4% above the measured cell, same structure,
  Bragg cross sections 1.85% from the file, from the cell). NBS Circular
  539 vol. 1 (open at NIST, read for the cell, not stored).
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- Phonons: phonondb mp-1029 (A. Togo, PBEsol, with Born charges and
  dielectric constant, CC BY 4.0),
  `https://mdr.nims.go.jp/datasets/6b7104fb-a7cb-45e1-8654-6833b0cc6a8f`.
  Force constants of the Materials Project mp-1029 (pheasy, with Born
  charges and dielectric constant, a=6.1775 Aa).
- Phonons measured: J. P. Hurrell and V. J. Minkiewicz, "The crystal
  dynamics of barium fluoride", Solid State Commun. 8 (1970) 463, doi
  10.1016/0038-1098(67)90140-8 (the DOI has 67 although the paper is of
  1970): neutron energies at room temperature along [00xi], [xixi0] and
  [xixixi] with uncertainties (Table 1), shell model parameters (Table 2),
  elastic constants and zone centre frequencies (Table 3: c11, c12, c44 =
  8.91, 4.00, 2.54 x 1e11 dyn/cm2 of Gerlich 1964 at room temperature).
- Heat capacity and entropy: NIST-JANAF Ba-019 (BaF2 cr). Its text: Cp
  below 298 K from Pitzer, Smith and Latimer 1938 (14 to 300 K, not
  held), the values from 274 to 300 K extrapolated, S(15 K) = 0.09
  cal/(K mol), drop calorimetry above 757 K.
- Displacements: R. Srinivasan and K. S. Girirajan, Pramana 19 (1982) 203,
  doi 10.1007/BF02875462 (open access at the Indian Academy of Sciences):
  X-ray powder B(Ba) and B(F) at 78.2 to 298 K with and without correction
  for thermal diffuse scattering, and in the same Table 1 the neutron
  single crystal values of Cooper, Rouse and Willis (Acta Cryst. A24
  (1968) 484, not held) at 293 to 879 K, without uncertainties. N. M.
  Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171, doi
  10.1107/S0108767392006974: recommended values at 293 K, B(Ba) 0.64(1),
  B(F) 0.99(1) Aa^2 (weighted means of Cooper et al. 1968, Beg et al.
  1974 and Srinivasan and Girirajan 1982).
- Cross sections: L. Koester, K. Knopf and W. Waschkowski, Z. Phys. A 322
  (1985) 105, doi 10.1007/BF01412022: total cross section of BaF2 single
  crystals at 0.57 meV, 9.24(7) b per BaF2 (p. 109), and the total cross
  sections per Ba atom from BaF2 at 1.26, 5.19, 18.8 and 132 eV (Table 4,
  row 1), from which 7.28 b per F2 were subtracted (footnote): shown as
  BaF2 totals with the 7.28 b added back.
- EXFOR (`ncdataprep exfor`, 'BAF2|BA-F2|BA F2|BARIUM.?FLUOR', all
  processes): only Koester 21992003 (isotopes from BaCO3) and Goldhaber
  1937, no total cross section of BaF2. The triage searched more patterns
  (56-BA-CMP, 9-F-CMP, natural Ba) with the same result.
- No measured phonon spectrum (VDOS) of BaF2 was found in Crossref
  searches.
- Not read: Carlile and Willis, Acta Cryst. A45 (1989) 708 (acoustic
  phonons of BaF2 against temperature), Kodama, Solid State Ionics 14
  (1984) 17 (X-ray, anharmonic displacements), Thomas, Chem. Phys. Lett. 40
  (1976) 111 (neutron diffraction 673 to 1423 K, no correction for thermal
  diffuse scattering), Manasreh and Pederson, Phys. Rev. B 31 (1985) 3960
  (elastic constants 300 to 1250 K). Requested in `open.json`: Dandekar et
  al. 1982 (low temperature heat capacity), Pitzer et al. 1938 (Cp 14 to
  300 K), Cooper et al. 1968 (neutron B with uncertainties), Gerlich 1964
  (elastic constants at 4.2 K).
- Tables transcribed (in `input/` as written by `scripts/fetch.py`,
  provenance in `input/provenance.json`): Butt et al. 1993 (Table 1, BaF2
  row), Hurrell and Minkiewicz (Tables 1 to 3, read from page images, the
  text layer of the PDF wrongly gives 0.32 for Lambda1(A) at 0.125, the
  page 6.32), Srinivasan and Girirajan (Table 1) and Koester et al.
  (Table 4, rows 1 to 3). They agree with the readings of this review
  except for that value and the small subscript digits that Table 1 of
  Srinivasan and Girirajan prints after four B(Ba) values (0.23, 0.28,
  0.36, 0.51, probably a 5), which are used without that digit. The
  optic branch labels of Hurrell and Minkiewicz are printed with a glyph
  like a zero, (02), and shown as (O2). The shell model reads its
  parameters from Table 2.

## Structure

![Structures](results/plots/structures.svg)

The file, COD 9009004 and the cell of Swanson and Tatge agree exactly.
mp-1029 (relaxed with PBE, a=6.2257 Aa) differs by 1.85% in the Bragg
cross section, from its cell. Both sites are cubic, so the displacements
are isotropic and the file has no uij.

## Dynamics

Candidates (all at the measured cell a=6.2001 Aa in the data files):

1. NCrystal 4.4.6: OCLIMAX curves of the phonondb files of 2018, without
   Born charges, grid from 5.25 meV.
2. phonondb mp-1029 with Born charges, made with phonopy
   (`scripts/phonons.py`, mesh 45x45x45 for the msd, 101x101x101 for the
   DOS, no imaginary modes), at its relaxed cell a=6.1778 Aa (0.4% below
   the measured one). Proposed.
3. Materials Project mp-1029 force constants (pheasy, with its Born
   charges, a=6.1775 Aa), the same way.
4. The shell model of Hurrell and Minkiewicz 1970, own calculation (below).

![VDOS](results/plots/vdos.svg)

| msd at 293.15K [Aa^2] | Ba | F |
| --- | --- | --- |
| curves of NCrystal 4.4.6 (`results/`) | 0.00831 | 0.01258 |
| phonondb, phonopy curves (proposed) | 0.00831 | 0.01280 |
| phonondb, phonopy itself (45^3 mesh, 293K) | 0.00810 | 0.01262 |
| phonondb, phonopy, 121^3 mesh | 0.00820 | 0.01271 |
| Materials Project, phonopy curves | 0.00863 | 0.01310 |
| shell model curves | 0.00814 | 0.01351 |
| Butt et al. 1993, recommended at 293K | 0.00811(13) | 0.01254(13) |

The msd of phonopy converges slowly with the mesh (41^3: Ba 0.00809,
61^3: 0.00814, 81^3: 0.00817, 121^3: 0.00820 Aa^2), as 1/n towards about
0.00826, so the 0.00831 of the proposed curves (E^2 below 2 meV) is within
0.6% of the converged value. Mean energies: NCrystal 4.4.6 Ba 13.19, F
27.02 meV, proposed 13.42, 27.20, Materials Project 13.39, 27.11, shell
model 13.65, 26.42 meV.

With the Born charges the TO-LO splitting appears (phonondb at Gamma: TO
23.10, Raman 30.69, LO along [100] 41.72 meV, measured 23.07(11),
30.10(5), 43.94(70) meV), and the acoustic branches near Gamma become
right: without them phonopy gives sound velocities up to 78% above those
of the elastic constants and a Debye temperature at 0 K of 339 K, with
them 285 K. The effect on the VDOS is a shift of Ba weight from about 8.7
to 10.8 meV and of F weight near 8 to 9 meV and 35 to 37 meV (plot
above).

### Own calculation: shell model of Hurrell and Minkiewicz

`scripts/shellmodel.py` computes the phonons of the shell model of
Hurrell and Minkiewicz (1970) with their parameters (Table 2: Z=1.89,
A1=33.28, B1=-4.04 for Ba-F, A2=0.74, B2=-0.02 for F-F, A3=-0.10,
B3=0.28 for Ba-Ba, polarisabilities alpha1=0.026 and alpha2=0.016,
d1=0.05 and d2=0.14, in their notation, adapted from the rock salt model
of `ncdataprep.rocksalt` to fluorite: Ewald sums for the Coulomb terms,
short range forces between shells, the self term of all short range forces
on the shell in k+T0). It reproduces their theoretical values: zone
centre TO 186.9, Raman 241.6 and LO 321.6 cm-1 (theirs 188, 242, 323),
elastic constants from the sound velocities c11, c12, c44 = 9.22, 3.81,
2.40 x 1e11 dyn/cm2 (theirs 9.4, 3.9, 2.6, from homogeneous deformation,
which differs from the long wave limit of the shell model), and a mean
absolute deviation from the measured energies of 0.25 meV away from the
LO branch (0.58 meV with it, they quote 0.40 meV), with the LO branch up
to 4.7 meV too low, as in their paper. VDOS from a 48^3 mesh (Gamma
excluded) with a gaussian of 0.3 meV, Debye temperature at 0 K 278.9 K,
msd at 300 K Ba 0.00811, F 0.01360 Aa^2. Runs in about 15 s.

### Heat capacity and entropy

![Heat capacity and entropy against NIST-JANAF](results/plots/thermo.svg)

| against NIST-JANAF | 4.4.6 | proposed | MP | shell model |
| --- | --- | --- | --- | --- |
| Cv/Cp-1 at 100 K | +0.5% | -0.3% | -0.0% | +1.3% |
| Cv/Cp-1 at 200 K | -2.5% | -2.7% | -2.7% | -2.1% |
| Cv/Cp-1 at 298.15 K | -3.5% | -3.6% | -3.6% | -3.3% |
| S/S-1 at 100 K | +1.9% | +0.3% | +1.2% | +1.3% |
| S/S-1 at 298.15 K | -0.8% | -1.5% | -1.2% | -0.6% |
| S(15 K) / 0.377 J/(K mol) - 1 | -12.0% | -5.6% | +2.7% | -6.5% |

Cp-Cv at 298 K is about 2.5% of Cp (9 alpha^2 B V T with literature
values of the expansion and bulk modulus, an estimate not in the scripts),
so near room temperature all four are within about 1% of the measured
heat capacity at constant volume. At 100 K, where Cp-Cv is a fraction of a
per cent, only the proposed curves and those of the Materials Project
(by 0.01%) have Cv below Cp, and the proposed entropy is closest. S(15 K) of NIST-JANAF has one digit and comes from an
extrapolation of Pitzer et al. below 14 K, so it is a weak test, but the
curves of NCrystal 4.4.6 are 12% below it. Measured heat capacities below
100 K (Pitzer et al. 1938, Dandekar et al. 1982) are requested.

### Displacements

![msd](results/plots/msd.svg)

At 293 K the proposed curves are +2.5% (Ba) and +2.1% (F) from the
recommended values of Butt et al. (1993), and -3.5% and -3.8% from the
neutron values of Cooper et al. (1968). Above 400 K the measured
displacements grow faster than the harmonic ones (-14% for Ba and -22% for
F at 879 K), from thermal expansion and anharmonicity (Cooper et al.
discuss the anharmonic terms). The proposed curves are 8 to 29% above
the X-ray powder data of Srinivasan and Girirajan (78 to 298 K) for Ba
(the measured values are 7 to 22% smaller), and -3% to +11% from them for
F. All candidates, including the shell model fitted to the measured
phonons, are 5 to 33% above them for Ba. Their B(Ba) at 298 K (0.60 Aa^2) is 12% below that of Cooper et al.
at 293 K (0.68 Aa^2) in the same table, so the X-ray B(Ba) look too low.
The Materials Project curves are 6.4% (Ba) and 4.4% (F) above the
recommended values (+0.1% and -1.5% from Cooper et al. at 293 K), the shell
model 0.3% and 7.7%.

### Phonon branches

![Phonon branches](results/plots/dispersion.svg)

Deviation from the 69 measured energies of Hurrell and Minkiewicz (nearest
calculated branch at the measured wave vector):

| | rms [meV] | largest [meV] | sound velocities / Gerlich - 1 |
| --- | --- | --- | --- |
| phonondb with Born charges (proposed) | 0.69 | -2.82 | +1.4% to +2.6% |
| phonondb without Born charges (NCrystal 4.4.6) | 2.74 | -13.25 | -5.8% to +77.6% |
| Materials Project (with Born charges) | 0.73 | -2.93 | -3.1% to +0.3% |
| shell model | 1.15 | -4.67 | -2.8% to +5.0% |

phonondb is computed at a cell 0.4% smaller than the room temperature
cell, which explains part of its sound velocities being 1.4 to 2.6% high
(the elastic constants are those at room temperature). Its largest
deviations are on the LO branch (up to -2.8 meV), the mean absolute
deviation elsewhere is 0.27 meV.

### Total cross sections

![Total cross sections](results/plots/xs.svg)

Without Bragg scattering the proposed file scatters 0.30% more than
NCrystal 4.4.6 at 293 K from 0.5 to 7.2 Aa and 0.11% less beyond, at 20 K
the same within 0.02%.

![Total cross sections against Koester et al. 1985](results/plots/xs_koester.svg)

All candidates give the same epithermal cross sections (within 0.02%),
0.27%, 0.91%, 1.43% and 1.37% below the measured ones at 1.26, 5.19, 18.8
and 132 eV (uncertainties about 0.55%). The neutron-electron scattering,
which NCrystal leaves out and the measurements contain, adds about 1.2%
for BaF2 at high energies (Ba 2.9%, F 0.4% of their cross sections,
estimate of this repository), less at low energies through the form
factor: with it the differences are within the uncertainties. At 0.57 meV
the candidates are 2.8% (proposed) to 3.4% (shell model) above 9.24(7) b.
There 79% of the cross section is absorption by Ba, whose value (1.10(7)
b at 2200 m/s, as in NCrystal) Koester et al. derived from this same
measurement with a Debye model for the inelastic scattering: its 6%
uncertainty (0.45 b at 0.57 meV) covers the 0.26 b difference, so this
point does not test the VDOS curves.

## Validation

The validation page (`results/datalib/validation/BaF2_sg225_BariumFluoride.toml`)
is written for the proposed file as final. Extra data files: the
Materials Project and shell model curves. Plots: heat capacity and
entropy (NIST-JANAF, shown as calculated, from 100 to 1200 K), msd of Ba
and F (Srinivasan and Girirajan 1982, Cooper et al. 1968 as listed by
them, Butt et al. 1993 on request), VDOS (no measured spectrum),
dispersion (Hurrell and Minkiewicz 1970, sound velocities of the elastic
constants of Gerlich at room temperature, branches of phonondb, the
Materials Project and the shell model) and total cross sections (Koester
et al. 1985). The comments are computed by `scripts/plots.py`.

## Open issues

- The X-ray B(Ba) of Srinivasan and Girirajan disagree with all
  candidates and with the neutron data (`open.json`).
- Papers wanted (`open.json`): Dandekar et al. 1982, Pitzer et al. 1938,
  Cooper et al. 1968, Gerlich 1964.
- Decision: proposed curves or header alone (`open.json`).
