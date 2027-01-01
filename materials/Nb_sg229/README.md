# Nb_sg229

## Summary

- Data unchanged: the data lines are those of the file of NCrystal 4.4.6
  (bcc, a=3.3004 Aa, density 8.5827 g/cm3, VDOS curve). Hence no
  `nctest_reason`.
- Header rewritten to docs/ncmat_style.md: title with formula and space
  group, phase range 0 to 2745K (Arblaster 2017), structure reference in
  the usual form with its address (the 4.4.6 header cited the same entry
  twice, as AMCSD 0011224 and COD 9008546), mp-75 as a compatible entry,
  VDOS reference with chapter, table and DOI and the force constants it
  comes from, note that the VDOS is probably a few % too soft against the
  measured B and heat capacity, and what that does to Bragg scattering,
  with numbers, and that the force constants of Powell et al. 1977 give
  nearly the same curve.
- Tested against the phonon dispersion and force constants of Powell,
  Martel and Woods 1977 (see Dynamics): their model reproduces the 220
  measured frequencies within 2.9% (rms) and gives nearly the curve of the
  file, so the stiffer VDOS the open issue asked for is not supported by
  the measured phonons. The curve is kept, the model is a candidate in
  `output/Nb_sg229_bvk_powell1977.ncmat` (on the validation page on
  request), and the choice is a question in `open.json`.

## Review of the existing file

The triage claims were checked and hold:

- Structure, cell, density: bcc, a=3.3004 Aa, density 8.5827 g/cm3, as in
  COD 9008546 (Wyckoff 1963, = AMCSD 0011224). mp-75: 3.3176. COD 1539041
  (Roberge 1975, 3.3063, +0.18%) is close but not listed (0.9% apart in
  Bragg cross sections).
- The site (2a, m-3m) is isotropic, so no uij.
- VDOS: Table 5 of the Nb chapter of Landolt-Boernstein III/13a (Schober
  and Dederichs, pp. 96-103, doi 10.1007/10201666_29), the spectrum at
  296K of the eighth neighbour Born-von Karman fit of Nakagawa and Woods,
  Phys. Rev. Lett. 11 (1963) 271. The file resamples the table linearly
  from 1.25 to 6.50 THz onto 127 points (steps of 0.0417 THz), which trims
  its sharp peaks by up to about 5% (ratio file/table 0.926 in general,
  0.876 at the peak at 3.65 THz).
- msd at 293K: 0.00664 Aa^2 (B 0.524), +7.0% against Butt et al. 1988
  (0.49(2), +1.7 sigma), +16.2% against Sears and Shelley 1991 (fitted to
  the spectrum of Sharp 1969). At 20K +6.3% against Sears and Shelley.
- Heat capacity against Arblaster 2017 (gamma 7.81 mJ/(K^2 mol)): Cv
  equals the total Cp within 0.3% from 50 to 120K, and exceeds Cp - gamma
  T by 4.6% (40K) to 7.8% (298K). Entropy: phonon energies 1.4 to 5.1%
  lower than the curve without gamma, 3.0% (100K) to 7.7% (298K) higher
  with gamma T removed.

Header problems found and fixed: title, no phase range, one source cited
twice, no Materials Project entry, VDOS reference to the volume only, no
note on the softness of the VDOS.

## Sources

- COD 9008546 and 1539041 (CC0), Materials Project mp-75 (CC BY 4.0,
  `input/materialsproject.md`, cell ratio 1.005).
- H. R. Schober and P. H. Dederichs, "Nb", Landolt-Boernstein III/13a
  (1981) 96-103, doi 10.1007/10201666_29 (source of the VDOS).
- J. W. Arblaster, "The Thermodynamic Properties of Niobium", J. Phase
  Equilib. Diffus. 38 (2017) 707-722, doi 10.1007/s11669-017-0557-4:
  melting point 2745(7)K, gamma 7.81 (7.79 to 7.85 in its Table 1),
  superconducting below 9.29K, Table 15 (Cp, S from 10 to 298.15K) in
  `input/arblaster2017_table15.csv`.
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929, and V. F. Sears
  and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970 (tables in `input/*.csv`).
- B. M. Powell, P. Martel and A. D. B. Woods, "Phonon properties of
  niobium, molybdenum, and their alloys", Can. J. Phys. 55 (1977) 1601,
  https://doi.org/10.1139/p77-204: phonon frequencies of Nb at 296K
  (Table 1, all 220, from Nakagawa and Woods 1963 and Powell et al. 1968,
  coherent inelastic neutron scattering) and the force constants of
  their seventh neighbour tensor Born-von Karman model (Table 9, column
  Nb, fitted with the elastic constants of Hubbell and Brotzen 1972). In
  `input/` (`scripts/fetch.py`, two independent transcriptions checked
  against the page, Table 9 also against the page image here). Its
  phonon spectrum, Debye temperatures and msd are in figures only (not
  used).
- NIST-JANAF Nb-002 (fetched, superseded by Arblaster 2017 below 298K).
- EXFOR search (`ncdataprep exfor '41-NB-93' --emax 10`, EXFOR of
  2026-09-08): 32 subentries. Used: 31668002 (Wang et al. 2011), 11751005
  (Wu et al. 1947), 10404006 (Serpa 1970), 23605003 (Endo et al. 2022, 10
  mm), 30591002 (Adib et al. 1981, 293K), and on request 23605002 (Endo et
  al., 3 mm), 11751021 (Wu et al. 1947, good resolution) and 30591003-4
  (Adib et al., 425 and 78K). EXFOR 23605002 and 23605003 give the wrong
  thickness in STATUS (see UPSTREAM_ERRORS.md), the data follow SAMPLE.
  Not used: the 94Nb sets of Serpa (10404002-5),
  transmissions and resonance data from 1.3 eV (Pilcher 1955, Drindak 2006,
  Meaze 2011), resonance parameters and single points.

## Structure

![Structures compared](results/plots/structures.svg)

mp-75 differs by 2.6% on average (DFT cell 0.5% larger).

## Dynamics

![VDOS](results/plots/vdos.svg)

Grid from 5.17 meV, mean energy 18.0 meV. The 1.33% of modes below the
grid carry 25.5% of the msd at 293K. No phonondb entry and no Materials
Project phonons were used.

![msd](results/plots/msd.svg)

Phonon energies 3.6% higher (all scaled) would match B=0.49 Aa^2: the
Bragg cross section at 293K would rise by 3.0% at 1 Aa (5.9% at 0.6 Aa,
1.0% at 1.8 Aa), inelastic scattering drop by 5% at 1 Aa, and the total
change by less than 0.3% from 0.6 to 6 Aa, except just beyond the Bragg
cut-off at 4.67 Aa (-0.4%).

The seventh neighbour tensor force constants of Powell, Martel and Woods
1977 (Table 9), fitted to the 220 frequencies measured at 296K (their
Table 1), recalculated with `ncdataprep.bvk` on a 192^3 mesh
(`output/Nb_sg229_bvk_powell1977.ncmat`), reproduce those frequencies
within 2.85% rms (mean +0.29%, branch means from -1.4% to +3.9%, the
largest deviations along [zz1]):

![Dispersion](results/plots/dispersion.svg)

Against the curve of the file, the model has the same mean energy
(18.02 meV), msd at 293K 0.00653 against 0.00664 Aa^2 (-1.7%, still
+5.3% against Butt et al.), a Debye temperature at 0K of 262 against
253K, mean Cv/(Cp - gamma T) - 1 of +3.2%, +4.8% and +6.6% at 30-50,
50-100 and 200-300K (file +3.6%, +4.9%, +6.5%), phonon energies from the
entropy less gamma T +7.6% at 298.15K (file +7.7%), and Bragg cross
sections at 293.15K +1.4%, +0.7% and +0.2% at 0.6, 1 and 1.8 Aa. Its
curve starts at 0, that of the file at 5.17 meV (E^2 below). So the
measured phonons give nearly the curve of the file: the gaps to B and to
Cp - gamma T point to the electronic part above 40K (gamma T overstates
it as the electron-phonon enhancement fades), to anharmonicity or to the
measured B, not to phonons too soft.

## Validation

![Heat capacity and entropy](results/plots/thermo.svg)

Total cross sections (median ratio data/file): Wang et al. 2011: 0.973
(55-100 meV), 0.996 (0.1-1 eV), 1.000 (1-10 eV), 0.994 (10-30 eV). Wu et
al. 1947: 1.003, 1.001, 1.011 (11751021) and 0.924, 0.968, 0.989
(11751005). Serpa 1970: 1.003 below the cut-off (3.76 meV), 0.492 at
3.8-5 meV, 0.786 in the Bragg region, 1.006 (0.1-1 eV), 1.029 (1-2.2
eV). Endo et al. 2022: 0.992 (10 mm) and 1.060 (3 mm) at 10-100 meV
(0.84 and 0.93 at 10-20 meV, 1.04 to 1.06 and 1.09 to 1.10 at 20-100
meV), 1.04 to 1.08 from 0.1 to 30 eV. Adib et al. 1981 (powder): 1.50
(293K), 1.54 (425K) and 1.49 (78K) below the cut-off, 1.01 at 3.8-5 meV
(293K), 0.971 at 10-20 meV, 0.917 from 0.1 to 2 eV. Their excess below
the cut-off does not change with temperature and their level from 0.1 to
2 eV is 8% below the other sets.

At 10 to 20 meV all metal samples are well below the file (Serpa 0.735,
Wu et al. 11751005 0.813, Endo et al. 0.841 for 10 mm and 0.926 for 3
mm), the powder of Adib et al. is not (0.971). The two plates of Endo et
al. differ by 10% there, so the deficit depends on the sample, likely
extinction in the plates, and does not show that the Bragg part of the
file is too high.

Shown by default: Wang et al. 2011 (99.99%, 15 mm, with an uncertainty
budget), Serpa 1970 (below the cut-off and the Bragg region, where it is
50% low just above the cut-off), Wu et al. 1947 (11751005, from 8 meV),
Endo et al. 2022 (10 mm plate) and Adib et al. 1981 at 293K (the only
powder, the test of the Bragg region free of the deficit of the metal
plates). On request: the 3 mm plate of Endo et al., Wu et al. 1947 at good
resolution (11751021: the same sample as 11751005, from 0.54 eV, where
Wang et al. say the same with stated uncertainties), and Adib et al. at
78 and 425K with their curves.

Delivered to ncrystal-datalib (`results/datalib/`): total cross sections
(5 sets shown, 4 on request), heat capacity and entropy (Arblaster 2017,
with gamma), msd (Butt et al., Sears and Shelley), the phonon dispersion
of Powell et al. 1977 (Table 1) with the branches of their model, and the
data file of that model (on request). The second total cross
section plot of ncrystal-datalib (Adib et al. at 78, 293 and 425K) is
merged into the first. Missing: heat capacity over 298K (not
transcribed).

## Open issues

- The VDOS seemed a few % too soft (msd +7%, Cv - Cp + gamma T). The
  fit of Powell et al. 1977 to the measured dispersion gives nearly the
  same curve (msd -1.7%), so a stiffer curve has no support in the
  measured phonons at room temperature. Earlier decided with the
  maintainer: kept, on the shortlist for a further round (after Ni). Keep
  the curve or take the model: question in `open.json`.
