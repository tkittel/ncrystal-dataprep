# Rb_sg229

## Summary

- **Cell corrected** to room temperature: a=5.700 Aa at 297K (Kelly and
  Pearson 1955, COD 9012876) instead of 5.605 Aa, the cell at 78K
  (Barrett 1956, via Wyckoff 1963, COD 9008550). Volume +5.2%, density
  from 1.6120 to 1.5327 g/cm3, Bragg edges 1.7% longer in wavelength
  (e.g. (110) from 7.927 to 8.061 Aa).
- Header rewritten in the usual style: name, melting point 312K (none
  before), structure reference with DOI, compatible entries, full
  reference of the VDOS source (the old one named an AMCSD entry and the
  Wyckoff book only), notes on thermal expansion, on the temperature
  dependence of the phonons, and that the site is isotropic (no uij).
- VDOS curve (120K) unchanged (msd at 293.15K 0.1761 Aa^2). It is the
  distribution of Copley and Brockhouse 1973 from force constants fitted
  at 120K (reproduced here from their Table 2). Measured entropies show
  that it is right near 150K, and that at room temperature the phonons
  are about 7% softer, with a msd about 15% larger.
- **Proposed** (`output/Rb_sg229.ncmat`, not applied): the VDOS from the
  force constants Copley and Brockhouse fitted at 205K. Its entropy
  matches the measured one within 1.4% in phonon energies at 280-298K
  (old curve: 7.1% too stiff), msd at 293.15K 0.2131 Aa^2 (+21%). It is
  too soft below 200K (see Dynamics).
- Header: the VDOS curve is identified as that of Copley and Brockhouse
  1973.

## Review of the existing file

The file cites AMCSD 0011228, which is COD 9008550 (Wyckoff, Crystal
Structures vol. 1, 1963): the 78K cell of Barrett 1956 (also COD 9011009,
from the paper). The header does not say so. As NCrystal has no thermal
expansion and files are used at room temperature by default, the cell
should be that at room temperature:

| Source | T | a [Aa] |
| --- | --- | --- |
| COD 9011008 (Barrett 1956, Acta Cryst. 9, 671) | 5K | 5.585 |
| COD 9011009 (Barrett 1956), 9008550 (Wyckoff 1963, old file) | 78K | 5.605 |
| COD 9012874, 9012877, 9012880 (Kelly and Pearson 1955, Can. J. Phys. 33, 17) | 77K | 5.612, 5.609, 5.607 |
| COD 9012876, 9012879 (Kelly and Pearson 1955), two samples | 297K | 5.700, 5.697 |
| Pearson's Handbook (Villars and Calvert 1985), adopted by Alcock et al. 1994 (Table 1.1) | 298K | 5.699 |

Kelly and Pearson measured the cells of Rb by X-rays (CuKa1, in Aa) from
77K to room temperature (Table I of the paper). The 297K values are
measured: from room temperature photographs (reflections up to (321)),
extrapolated with the Nelson-Riley slope of the 77 and 90K photographs
of the same undisturbed specimen (the footnote "estimated" of Table I,
copied by COD). Their two samples agree to 0.05% at 297K, and to 0.1%
with Barrett at 77-78K. Both expand by 1.56% in a from 77 to 297K (K:
1.50% from 78 to 298K, see K_sg229). The 5.699 Aa of Pearson's Handbook
(Pearson is a co-author of the paper) is probably the mean of the two,
not an independent value. Hume-Rothery and Lonsdale (quoted in Table I)
had 5.710 Aa at 291K, 0.2% larger. COD 9012876 is used: a COD entry with
a DOI, measured near room temperature, in agreement with the other
sample. The new density, 1.5327 g/cm3, agrees with the handbook value of
1.53 g/cm3 near room temperature (old file 1.6120). The "transition at ~180K" of the
title is in the resistivity, without a change of crystal structure
(abstract of the paper): Rb is bcc from 0K to melting (Alcock et al.
1994).

Other header points: the file had no phase range. Rb melts at 312.45K
(adopted by Alcock et al., NIST-JANAF 312.65K). The Materials Project
entry of bcc Rb (mp-70) is now a slightly distorted 8-atom cell (P1 at a
symmetry tolerance of 0.01 Aa, Im-3m at 0.1 Aa), so it is not listed as
compatible.

## Sources

- COD 9012876, 9012879, 9008550, 9011009, 9011008 (CC0).
- F. M. Kelly and W. B. Pearson, "The rubidium transition at ~180 K",
  Can. J. Phys. 33 (1955) 17, https://doi.org/10.1139/p55-003: the cells
  of the COD entries (Table I).
- J. R. D. Copley and B. N. Brockhouse, "Crystal dynamics of rubidium. I.
  Measurements and harmonic analysis", Can. J. Phys. 51 (1973) 657,
  https://doi.org/10.1139/p73-087: phonons measured at 12, 85, 120 and
  205K (Table 1), and force constants of four-neighbour fits at each
  temperature (Table 2, typed into `scripts/produce.py`, checked against
  the page image). Their VDOS curves (12 and 120K) are only in a figure.
- V. F. Sears and S. A. Shelley, "Debye-Waller factor for elemental
  crystals", Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: a model of the Debye-Waller
  factor fitted to the VDOS of Copley and Brockhouse (Table 1, Rb
  coefficients typed into `scripts/plots.py`). Not a measurement.
- C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
  the group IA elements", J. Phys. Chem. Ref. Data 23 (1994) 385,
  https://doi.org/10.1063/1.555945 (free reprint at
  https://srd.nist.gov/jpcrdreprint/1.555945.pdf): lattice parameters
  (Table 1.1), adopted Cp and entropy of Rb from 5 to 298.15K (Table 5.5,
  values typed into `scripts/plots.py`, checked against the page image),
  electronic heat capacity gamma=2.61 mJ/(K^2 mol) and melting point
  (Tables 5.1 and 5.3).
- NIST-JANAF table Rb-002 (Rb, crystal), Cp.
- EXFOR 11443004: E. G. Joki, L. G. Miller and J. E. Evans, total cross
  sections of Na, K and Rb from 0.03 to 10 eV (report IDO-16276 and Phys.
  Rev. 99, 610 (1955), an abstract). EXFOR has no sample description or
  temperature.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08):
  `'37-RB-(0|85|87)\('` with `--emax 1` (5 subentries: Joki 1955 and
  resonance parameters), `'37-RB-' --process '' --emax 1` (40:
  scattering lengths, absorption, resonances, single points),
  `'RUBIDIUM' --process ''` (8, nothing more). Joki et al. is the only set
  of Rb total cross sections in the thermal range.
- Phonons: phonondb has no entry for Rb (the NIMS Materials Data
  Repository and the archived listing of the Kyoto phonondb were searched,
  elemental metals such as Al are absent too), and the Materials Project
  has no phonons for mp-70. Own DFT was not done (see Open issues).

## Structure

bcc (Im-3m), Rb at (0,0,0), a=5.700 Aa. Bragg cross sections of the
structures compared:

![Structures compared](results/plots/structures.svg)

The site is cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The VDOS curve is the one at 120K of Landolt-Boernstein III/13a (1981).
It is the distribution of Copley and Brockhouse 1973 from their force
constants fitted at 120K: the constants of their Table 2, with a
Born-von Karman model on a fine q-mesh (`scripts/bvk.py`), give the same
curve (mean phonon energy 3.883 against 3.887 meV, first moment 0.939
THz as in the paper; dotted line below). The models reproduce the
measured zone boundary phonons (Table 1 of the paper):

| | H | N (L) |
| --- | --- | --- |
| 120K: model, measured [THz] | 1.325, 1.32 | 1.488, 1.465 |
| 205K: model, measured [THz] | 1.257, 1.24 | 1.422, 1.41 |

Candidates for room temperature, all judged against the measured
entropies of Alcock et al. 1994 (no measured msd of Rb exists, see Open
issues):

- OLD: the 120K curve.
- PROPOSED: the VDOS from the force constants fitted at 205K (the highest
  temperature measured, Rb melts at 312K), in `output/Rb_sg229.ncmat`.
- the 205K curve with energies scaled by 0.949, extrapolating the change
  of the mean phonon energy of the models from 120 to 205K (-5.0%) to
  293K.
- the old curve with energies scaled by 0.932, to match the entropy at
  298.15K (an empirical fix).

![VDOS](results/plots/vdos.svg)

Cv against Cp minus the electronic part gamma T, and the entropy against
the measured one (as S changes by -3R per unit change of the mean ln(E)
of the phonons, the difference gives the mean shift of the phonon
energies the measurements imply at each temperature, bottom panel):

![Heat capacity and entropy](results/plots/thermo.svg)

Phonon energies implied by the entropy, relative to each curve:

| T [K] | 10 | 50 | 120 | 200 | 280 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- |
| old (120K) | +1.5% | +3.1% | +1.1% | -2.0% | -5.9% | -7.1% |
| proposed (205K) | +3.6% | +8.4% | +6.7% | +3.7% | -0.2% | -1.4% |
| 205K extrapolated to 293K | +5.3% | +13.3% | +11.9% | +8.9% | +5.0% | +3.8% |
| old scaled to the entropy at 298.15K | +3.7% | +9.7% | +8.1% | +5.1% | +1.2% | 0.0% |

The old curve is right near 150K, close to the temperature of its force
constants. The 205K curve is not right at 205K, but near room
temperature: it is 4% softer than the entropy implies at 200K, so the fit
at 205K (fewer phonons measured, with larger errors) has softer modes
than the crystal. Extrapolating it further makes it 4% too soft at 298K.
At 298.15K the proposed curve is within 1.4%, as close as the empirical
scaling of the old curve, with the shape of measured phonons:

![msd](results/plots/msd.svg)

| msd at 293.15K [Aa^2] | |
| --- | --- |
| old | 0.1761 |
| proposed (205K) | 0.2131 |
| 205K extrapolated to 293K | 0.2367 |
| old scaled to the entropy at 298.15K | 0.2029 |
| model of Sears and Shelley 1991 (from the 120K distribution) | 0.1680 |

The model of Sears and Shelley (and the B of Peng et al. 1996, from the
same VDOS) rests on the 120K distribution, so it is not an independent
check. Against the proposal: Copley and Brockhouse note that the factor
Q^2 exp(-BQ^2/8pi^2) of their intensities peaks at Q=2.6(2pi/a) at 205K,
which implies B=8pi^2/Q^2, i.e. a msd of about 0.12 Aa^2 (5% uncertain
from the two digits). The old curve gives 0.123 at 205K, the proposed one
0.149. They do not say how B was obtained (probably from a model), so
this is a weak check. For: the entropy, a measurement, at room
temperature. The 205K curve gives the right entropy at room temperature
with phonons as measured, but it is too soft at low temperatures, where
the old one is better. A decision for the maintainer (see Open issues).

## Validation

Heat capacity: Cv against Cp of NIST-JANAF (Rb-002, only 100, 200, 250,
298.15 and 300K): -4.1%, -9.6%, -13.3% and -19.9% at 100, 200, 250 and
298.15K (proposed curve: the same within 0.2%). Most of it is Cp-Cv
(thermal expansion, as for K), which Cv cannot test (the entropy above
does):

![Heat capacity](results/plots/heatcapacity.svg)

Total cross sections: Joki et al. 1955 (0.02 to 5 eV) are 13% below the
file (mean 0.865, scatter 0.030 below 1 eV), and also below the free atom
scattering cross section of Rb (6.6 b) at the higher energies. In this
range the cross section hardly depends on the VDOS, and the scattering
cross section of Rb is well known, so the offset is probably from the
sample (not described in EXFOR). The data are not used for a validation
plot in ncrystal-datalib:

![EXFOR](results/plots/xs_exfor.svg)

Old and new file at 293.15 and 77K: the Bragg edges move, the rest only
through the density per atom:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the JANAF Cp (Rb-002)
and the Cp table of Alcock et al. 1994 (in the same format, id
`alcock1994_Rb`, with gamma in its note). No VDOS curves of other
sources, and no validation plot definition (see above).

## Open issues

- The VDOS curve is too stiff for room temperature (phonon energies 7% too
  high, msd 15% too low at 298K, from measured entropies). Options: keep
  it (done, with a note in the header), the proposed 205K curve of Copley
  and Brockhouse (right entropy near room temperature, too soft below
  200K), or scale the old curve to the entropy at 293K (empirical). A
  decision for the maintainer, together with K_sg229.
- Any measured Debye-Waller factor of Rb (PAPERS_WANTED.md): the only
  values found (Sears and Shelley 1991, Peng et al. 1996) are calculated
  from the 120K curve.
