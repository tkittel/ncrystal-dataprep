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
- VDOS curve (120K) unchanged (msd at 293.15K 0.1761 Aa^2). Measured
  entropies show that it is right near 150K, and that at room temperature
  the phonons are about 7% softer, with a msd about 15% larger (see
  Dynamics and Open issues).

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

Kelly and Pearson measured the thermal expansion of Rb by X-rays (and
dilatometry) from 77K to room temperature. Their two samples agree to
0.05% at 297K (the COD entries note that these values are "estimated",
presumably from the fit of their expansion data, as Rb melts at 312K) and
to 0.1% with Barrett at 77-78K. Their expansion from 77 to 297K (1.57%)
is close to that of K from 78 to 298K (1.58%, see K_sg229). The thermal
expansion of Rb was not found in other tabulated sources. COD 9012876 is
used: a COD entry with a DOI, near room temperature, in agreement with the
other sample and with the 298K value adopted by Alcock et al. The
paper was not read (behind a paywall, see PAPERS_WANTED.md). The new
density, 1.5327 g/cm3, agrees with the handbook value of 1.53 g/cm3 near
room temperature (old file 1.6120). The "transition at ~180K" of the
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

The VDOS curve is the one at 120K of Landolt-Boernstein III/13a (1981),
which also has one at 12K (not used). These are presumably from Copley
and Brockhouse 1973, who measured the phonon dispersion of Rb at 12, 85,
120 and 205K and computed VDOS curves from fitted force constants
(abstract of the paper). No other VDOS is available here (see Sources).
The curve is checked against the thermodynamic tables of Alcock et al.
1994, as for K (see K_sg229): Cv against Cp minus the electronic part
gamma T, and the entropy against the measured one, whose difference gives
the mean shift of the phonon energies at each temperature (bottom panel):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 10 | 20 | 30 | 50 | 100 | 200 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cv/(Cp-gamma T)-1 | +8.1% | +2.4% | +0.2% | -0.9% | -3.1% | -7.8% | -17.7% |
| phonon energies from entropy | +1.5% | +2.9% | +3.1% | +3.1% | +1.7% | -2.0% | -7.1% |

The curve is right near 150K, softer than measured below (as expected for
a curve at 120K, phonons stiffen on cooling), and stiffer above. At room
temperature the phonons are about 7% softer than the curve. With its
energies scaled to match the entropy at each temperature, the msd at
298.15K is 0.2064 instead of 0.1791 Aa^2 (+15%):

![msd](results/plots/msd.svg)

![VDOS](results/plots/vdos.svg)

No tabulated measured msd or Debye-Waller factors of Rb could be obtained
(PAPERS_WANTED.md). The curve is kept (it is what was measured), and the
header states its temperature dependence. Whether to replace it by a
curve for room temperature is a decision for the maintainer (see Open
issues).

## Validation

Heat capacity: Cv against Cp of NIST-JANAF (Rb-002, only 100, 200, 250,
298.15 and 300K): -4.1%, -9.6%, -13.3% and -19.9% at 100, 200, 250 and
298.15K. Much of it is Cp-Cv (thermal expansion, as for K), but the
entropy analysis above shows that the curve is also too stiff at these
temperatures:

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
  it (done, with a note in the header), the curve at 205K of Copley and
  Brockhouse 1973 (from their tabulated force constants, if available),
  or scale the energies to match the entropy at 293K (an empirical fix).
  A decision for the maintainer, together with K_sg229.
- Tables of the measured phonons and force constants (Copley and
  Brockhouse 1973), and measured Debye-Waller factors, to check the curve
  and the msd (PAPERS_WANTED.md).
