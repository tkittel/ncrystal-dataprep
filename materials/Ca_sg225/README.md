# Ca_sg225

## Summary

- **Cell corrected** to room temperature: a=5.5884 Aa (Bernstein and
  Smith 1959, 26C, COD 9011033, also the 298K value adopted by Alcock et
  al. 1993) instead of 5.576 Aa (Wyckoff 1963, COD 9008464, no
  temperature). Volume +0.67%, density from 1.5355 to 1.5253 g/cm3, Bragg
  edges 0.22% longer in wavelength ((111) from 6.4386 to 6.4529 Aa).
- Header rewritten in the current style: name with phase and space group,
  phase range (0 to 716K), cell source with its temperature, compatible
  entries, VDOS reference with DOI and a summary of its validation, note
  that the site is isotropic (no uij).
- VDOS curve unchanged (Stassis et al. 1983, measured at room
  temperature, msd at 293.15K 0.02542 Aa^2). Its msd agrees with Peng et
  al. 1996 within 1% at 280K, and the measured entropies agree with it
  within 3% in phonon energies up to 500K.

## Review of the existing file

The file cites AMCSD 0011141, the same as COD 9008464 (Wyckoff, Crystal
Structures vol. 1, 1963), a=5.576 Aa without a temperature. The book was
not checked, so the origin of the value is unknown. Other values:

| Source | T | a [Aa] |
| --- | --- | --- |
| COD 9008464 (Wyckoff 1963), old file | not given | 5.576 |
| COD 9011033 (Bernstein and Smith 1959, Acta Cryst. 12, 419) | 26C | 5.5884 |
| Pearson's Handbook (Villars and Calvert 1985), adopted in Alcock et al. 1993 (Table 1-1) | 298K | 5.5884 |
| COD 9012731 (Schottmiller et al. 1958, J. Phys. Chem. 62, 1446) | 25C | 5.601 |
| mp-45 (Materials Project, PBE) | | 5.577 |
| Materials Project phonons of mp-45 (relaxed cell) | | 5.457 |

Bernstein and Smith (a study of the thermal expansion of fcc and bcc Ca,
with the DOI of the COD entry checked against Crossref) is used: it is a
COD entry with a DOI and a stated temperature, and it is the value
adopted by the handbook and the review. Schottmiller et al. used Ca with
0.2% metallic impurities and reported a hcp phase, which Peterson and
Fattore (1961) showed to be a solid solution of hydrogen in Ca (Alcock et
al. 1993, section 4.4.1), so their cell is less reliable. The new
density, 1.5253 g/cm3, is 0.7% below the old one.

Header: the file had no phase range, no space group in the title, and an
AMCSD number instead of the COD entry with its address. Calcium is fcc
(alpha-Ca) from 0 to 716K, then bcc (beta-Ca) up to the melting point at
1115K (Alcock et al. 1993, Tables 4-5 and 4-7, from the best studies of
pure Ca). The VDOS reference had a DOI without address.

## Sources

- COD 9011033, 9008464, 9012731 (CC0), mp-45 (CC BY 4.0).
- C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
  the group IIA elements", J. Phys. Chem. Ref. Data 22 (1993) 1,
  https://doi.org/10.1063/1.555935 (free reprint at
  https://srd.nist.gov/jpcrdreprint/1.555935.pdf): lattice parameters
  (Table 1-1), adopted Cp and entropy of Ca from 5 to 716K (Tables 4-9
  and 4-10, typed into `scripts/plots.py`, checked against the page
  image), electronic heat capacity gamma=1.99 mJ/(K^2 mol) (section 4.7),
  transition and melting temperatures, and the history of the hcp phase.
- L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, Acta Cryst. A52
  (1996) 456, https://doi.org/10.1107/S010876739600089X (free copy at
  https://rengroup.lbl.gov/page5/assets/1996-ACTA-A2.pdf): Table 1,
  Debye-Waller factors B of fcc and bcc Ca from 85 to 280K, calculated
  from phonon densities of states based on measurements (compiled by Sears
  and Shelley 1991). Values for fcc Ca typed into `scripts/plots.py`.
- NIST-JANAF table Ca-002 (alpha-Ca), Cp.
- Materials Project phonons of mp-45 (DFT with VASP and pheasy, at its
  own relaxed cell a=5.457 Aa, 2.3% below the measured one): phonon DOS,
  fetched with `mp-api`.
- EXFOR 30467002: A. Abdel-Kawi et al., Atomkernenergie 20 (1972) 149,
  total cross sections of Ca metal (5 cm diameter, 7.75 and 10.85 g/cm2,
  in 1 mm Al containers, purity and temperature not given) from 2 to 790
  meV.
- EXFOR 23531002: L. A. Rodriguez Palomino et al., Nucl. Instrum. Methods
  A 927 (2019) 443, https://doi.org/10.1016/j.nima.2019.02.072: total
  cross section of Ca from 0.06 to 94 eV, derived from measurements on
  CaCO3 with water. NCrystal's scattering length of Ca comes from this
  work.
- EXFOR searches (`ncdataprep exfor`, EXFOR of 2026-09-08):
  `'20-CA-(0|40|NAT)?\('` with `--emax 1` (6 subentries: the two above, a
  derived 25 meV value, a Maxwellian average of Dunning et al. 1935 on CaO,
  and Schwartz 1969 and Foster 1971, MeV measurements without data in
  the JSON version),
  `'20-CA-' --process '' --emax 1` (97: scattering lengths, absorption,
  resonances, single points, concrete spectra) and
  `'CALCIUM' --process '' --emax 1` (39, nothing more). Abdel-Kawi et al.
  is the only measurement on Ca metal in the thermal range.
- Phonons: phonondb has no entry for Ca (searched in the NIMS Materials
  Data Repository collection by title and Materials Project ID, e.g. "for
  Ca /" and "materials id 45": no Ca entries, while a test search finds
  the elemental entry of Tl, mp-39). The Materials Project has phonons of
  mp-45 (used above).

## Structure

fcc (Fm-3m), Ca at (0,0,0), a=5.5884 Aa. Bragg cross sections of the
structures compared:

![Structures compared](results/plots/structures.svg)

The site is cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

The VDOS curve is that of Stassis et al. 1983, from phonon dispersion
curves measured at room temperature on a single crystal (the abstract
says they evaluated the phonon density of states from them; the paper was
not read, see PAPERS_WANTED.md). The curve in the file runs from 7.3 to
19.4 meV, NCrystal extends it as E^2 below.

Against the Materials Project phonons of mp-45, calculated for a cell
2.3% smaller (7% smaller volume): similar shape, with a mean phonon
energy 4% higher (14.17 against 13.59 meV) and a msd at 293K 16% lower
(0.0213 against 0.0254 Aa^2), as expected for the compressed cell. The
measured curve has more weight below 12 meV.

![VDOS](results/plots/vdos.svg)

Thermodynamics, as for K_sg229: Cv of the curve against Cp minus the
electronic part gamma T of Alcock et al. 1993, and the mean shift of the
phonon energies from the measured entropy (S changes by -3R per unit
change of the mean ln(E) of the phonons):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 20 | 50 | 100 | 200 | 298.15 | 400 | 500 | 600 | 716 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cv/(Cp-gamma T)-1 | +15.9% | +7.1% | +0.2% | -1.8% | -3.2% | -6.5% | -10.9% | -15.4% | -20.6% |
| phonon energies from entropy | +0.4% | +2.1% | +3.7% | +3.2% | +2.3% | +0.8% | -1.2% | -4.0% | -7.8% |

At 298K the measured entropy implies phonon energies 2.3% above those of
the curve, about twice the uncertainty of the adopted entropy (42.54 +-
0.3 J/(K mol), 1.2% in energies). The reviews differ more than that:
NIST-JANAF (1985) has 41.59, Robie (1985) 42.91 J/(K mol). Below 50K the
curve gives too much heat capacity: its low energy part (soft phonons at
room temperature, and the E^2 extension from 7.3 meV, which corresponds
to a Debye temperature of 207K, while the calorimetric one at 0K is 250K)
does not apply at low temperatures. Above 500K the phonons soften
(anharmonicity and thermal expansion), by about 8% at 716K.

msd: the file against the B factors of Peng et al. 1996 (from measured
phonons), and the curve with its energies scaled to match the entropy at
each temperature:

![msd](results/plots/msd.svg)

| T [K] | 85 | 140 | 210 | 280 |
| --- | --- | --- | --- | --- |
| msd file [Aa^2] | 0.00839 | 0.01268 | 0.01844 | 0.02431 |
| Peng et al. [Aa^2] | 0.00735 | 0.01211 | 0.01815 | 0.02417 |
| file / Peng - 1 | +14.1% | +4.8% | +1.6% | +0.6% |

The values of Peng et al. are proportional to T (B/T is constant within
0.2% from 85 to 280K), so they apparently leave out the zero point
motion, which explains the difference at low temperatures. With its
energies scaled to the entropy, the msd is 4% lower at 298K, 2.5% higher
at 500K and 17% higher at 716K.

The curve is kept: it is measured, it agrees with the tabulated msd and
the measured entropy near room temperature, and the header states the
softening at higher temperatures.

## Validation

Heat capacity: Cv against Cp of NIST-JANAF (Ca-002, up to the transition
at 716K): +3.4%, -3.8%, -6.2%, -13.2% and -24.1% at 100, 200, 298.15, 500
and 716K. Cp-Cv, the electronic part (gamma T = 0.6 J/(K mol) at 298K)
and the softening above explain the deviations at higher temperatures:

![Heat capacity](results/plots/heatcapacity.svg)

Total cross sections against EXFOR (new file at 293.15K):

![EXFOR](results/plots/xs_exfor.svg)

- Abdel-Kawi et al. 1972 (Ca metal): the Bragg edges are at the right
  energies, but the data are 16% above the file below 16 meV (mean of 86
  points, with large scatter) and 17% below it from 0.1 to 1 eV (mean
  0.834, scatter 0.016). Their own fit, 3.00 + 0.21/sqrt(E[eV]) barn, is
  close to the older bound scattering cross section of Ca (2.83 b, from
  b=4.7 fm), which NCrystal replaced with that of Rodriguez Palomino et
  al. (4.27 b).
  The excess at low energies may come from hydrogen or oxide in the
  sample, which is not described.
- Rodriguez Palomino et al. 2019: data/model 0.967 (scatter 0.018) from
  0.1 to 1 eV. Not an independent check, as their result set the
  scattering length of Ca in NCrystal.

The validation plot definition (`results/datalib/validation/Ca_sg225.toml`)
keeps the two data sets that ncrystal-datalib already shows, with a
comment on both.

Old and new file at 77, 293.15 and 600K: the Bragg edges move by 0.22%,
the rest only through the density per atom:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the JANAF Cp (Ca-002,
up to 716K), the Cp table of Alcock et al. 1993 (id `alcock1993_Ca`, with
gamma in its note) and the validation plot definition. No VDOS curves
(the Materials Project curve is at a wrong volume and not our own work).

## Open issues

- The paper of Stassis et al. 1983 was not read: whether its VDOS figure
  starts at 0 or at 7.3 meV (the curve in the file has no points below),
  and its elastic constants, to check the E^2 extension
  (PAPERS_WANTED.md).
- Above 500K the curve is too stiff (8% at 716K, msd 17% too low). As for
  K and Rb, a decision for the maintainer: keep (done, with a note in the
  header) or scale to the entropy at a chosen temperature.
- Abdel-Kawi et al. 1972 disagree with NCrystal's scattering length of Ca
  (adopted from Rodriguez Palomino et al. 2019) by 17%. No other
  measurement on Ca metal exists in EXFOR.
