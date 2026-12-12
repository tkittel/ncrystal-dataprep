# K_sg229

## Summary

- **Cell corrected** to room temperature: a=5.328 Aa (Liu 1986, COD
  9011970, zero pressure) instead of 5.247 Aa, the cell at 78K (Barrett
  1956, via Wyckoff 1963, COD 9008540). Volume +4.7%, density from 0.8989
  to 0.8585 g/cm3, Bragg edges 1.5% longer in wavelength (e.g. (110) from
  7.420 to 7.535 Aa).
- Header: cell source and temperatures, melting point 337K (Alcock et
  al. 1994, was 330K), VDOS reference with a DOI address (ISBNs dropped),
  tool name dropped, notes on thermal expansion, on the phonon softening at
  room temperature, and that the site is isotropic (no uij).
- VDOS curve unchanged (msd at 293.15K 0.1299 Aa^2). It reproduces the
  measured heat capacity at low temperatures, but measured entropies show
  that at room temperature the phonons are about 11% softer, with a msd
  about 24% larger (see Dynamics and Open issues).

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
| COD 9011970 (Liu 1986, J. Phys. Chem. Solids 47, 1067), zero pressure | room temperature | 5.328 |
| Pearson's Handbook (Villars and Calvert 1985), adopted by Alcock et al. 1994 (Table 1.1) | 298K | 5.3298 |
| mp-58 (Materials Project, PBE) | | 5.395 |

Liu 1986 (one of a series of COD entries up to 40 GPa) is used: a COD
entry with a DOI, in agreement with the 298K value adopted by the review
of Alcock et al. (0.03%). The paper was not read: the temperature is
taken as room temperature, as in diamond anvil cell studies (see
PAPERS_WANTED.md). Thermal expansion: from 78 to 298K the cell grows by
1.58% (Barrett to Pearson), a mean linear expansion coefficient of
7.1e-5/K, plausible against about 8.3e-5/K at room temperature (CRC
Handbook value). The thermal expansion measurements of Schouten and Swenson
1974 (2 to 320K) could not be obtained (PAPERS_WANTED.md). The new density,
0.8585 g/cm3, agrees with the handbook value of about 0.86 g/cm3 near room
temperature (old file 0.8989).

Other header points: K melts at 336.6K (adopted by Alcock et al. from six
studies, NIST-JANAF 336.35K), the file said 330K. "Structure converted
with ncrystal_onlinedb2ncmat" names a tool which no longer exists. The
Materials Project address is now with `www.` (as fetched). COD 9008540
is replaced by the original paper (9011007) in the compatible list.

## Sources

- COD 9011970, 9008540, 9011007, 9011005 (CC0), mp-58 (CC BY 4.0).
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
  elemental metals such as Al are absent too), and the Materials Project
  has no phonons for mp-58. Own DFT was not done (see Open issues).

## Structure

bcc (Im-3m), K at (0,0,0), a=5.328 Aa. Bragg cross sections of the
structures compared:

![Structures compared](results/plots/structures.svg)

The site is cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The VDOS curve is from Landolt-Boernstein III/13a (1981). The temperature
it is for is not stated, nor how it was made (most such curves are
calculated from force constants fitted to measured dispersion curves, for
K by Cowley et al. 1966 at 9K). No other VDOS is available here (see
Sources). The curve is checked against the thermodynamic tables of Alcock
et al. 1994. Cv of the curve is compared with Cp minus the electronic part
gamma T (Cp-Cv is negligible at low temperatures). The entropy of the curve
is compared with the measured one (again without gamma T): as S changes by
-3R per unit change of the mean ln(E) of the phonons, the difference gives
the mean shift of the phonon energies at each temperature, including the
softening from thermal expansion (bottom panel):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 10 | 20 | 30 | 50 | 100 | 200 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cv/(Cp-gamma T)-1 | -2.9% | -0.8% | -1.0% | -1.5% | -3.2% | -7.4% | -14.3% |
| phonon energies from entropy | -0.3% | -0.5% | -0.7% | -1.2% | -2.6% | -6.2% | -10.7% |

Up to 50K the curve agrees with the measurements, as expected for a curve
from measurements at low temperature (at 5K Cv is 12% low, from the E^2
extrapolation below the first point at 0.65 meV). At room temperature the
phonons are about 11% softer than the curve. With its energies scaled to
match the entropy at each temperature, the msd at 298.15K is 0.1635
instead of 0.1321 Aa^2 (+24%):

![msd](results/plots/msd.svg)

![VDOS](results/plots/vdos.svg)

No tabulated measured msd or Debye-Waller factors of K could be obtained
(PAPERS_WANTED.md). The curve is kept (it is what was measured), and the
header states the softening, so that users know the msd at room
temperature is underestimated. Whether to replace it by a curve for room
temperature is a decision for the maintainer (see Open issues).

## Validation

Heat capacity: Cv against Cp of NIST-JANAF (K-002, only 100, 200, 250,
298.15 and 300K): -3.8%, -8.8%, -11.7% and -15.9% at 100, 200, 250 and
298.15K. Cp-Cv of K is large (about 2.6 J/(K mol) at 298K from its
expansion and compressibility), so most of this is expected, but the
entropy analysis above shows that the curve is also too stiff at these
temperatures:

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
  too high, msd 24% too low at 298K, from measured entropies). Options:
  keep it (done, with a note in the header), scale its energies to match
  the entropy at 293K (an empirical fix), or a curve from the measured
  phonons at higher temperatures (Buyers and Cowley 1969) or from own DFT
  at the room temperature cell (which would miss the intrinsic
  anharmonicity). A decision for the maintainer.
- The temperature of the zero pressure cell of Liu 1986, and the thermal
  expansion of Schouten and Swenson 1974 (PAPERS_WANTED.md).
- Tables of the measured phonons and force constants (Cowley et al. 1966,
  Buyers and Cowley 1969), and measured Debye-Waller factors, to check the
  curve and the msd (PAPERS_WANTED.md).
