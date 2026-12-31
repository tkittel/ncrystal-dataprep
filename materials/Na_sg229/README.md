# Na_sg229

A quick fix (see `docs/process.md`): the header only. The data lines are
those of Na_sg229.ncmat of NCrystal 4.4.6 (`matutils.with_header`).

## Summary

Changes of `results/Na_sg229.ncmat` against Na_sg229.ncmat of NCrystal
4.4.6:

- **Header**: title with formula, cubic and space group (was "Sodium
  (bcc)"), phase range 35 to 371K with the martensitic transformation
  below (Alcock et al. 1994), the structure reference in the "Structure
  converted from:" form with its COD address and the cell temperature
  (AMCSD 0011223 and the "additional reference" COD 9008545 are the same
  entry, cited once), COD 9011002 (Barrett 1956, 78K) and the Materials
  Project entry mp-127 as compatible, the VDOS reference with its chapter
  (Schober and Dederichs, pp. 92-96) and a DOI address (ISBNs dropped),
  notes on thermal expansion and on the phonon softening at room
  temperature (numbers below), and that the site is isotropic. Lines of
  at most 80 characters (two had 81).
- **Data**: unchanged (cell a=4.2906 Aa, density 0.9666 g/cm3, VDOS).
  Cross sections and Bragg edges are those of NCrystal 4.4.6, so no
  `nctest_reason`.

Not changed: the VDOS curve (phonons at 90K), too stiff at room
temperature. As for K_sg229 and Rb_sg229, the curve with energies scaled
to the entropy at 298K is shown by default on the validation page, with
the trade-off in numbers. The maintainer decided to keep the curve, and to
settle a room temperature VDOS for K, Rb and Na together in a later full
pass.

## Review of the existing file

- Structure: COD 9008545 (Wyckoff 1963, AMCSD 0011223) has a=4.2906 Aa at
  293K, Na at (0,0,0), as the file (density 0.9666 g/cm3). Alcock et al.
  1994 (Table 1.1) adopt 0.4291 nm at 298K. COD 9011002 (Barrett 1956,
  78K) has a=4.235 Aa (-1.3%): listed as compatible, with its temperature
  in the header. mp-127 (DFT) has a=4.2081 Aa (-1.9%), same pattern
  (Bragg cross sections 7.1% apart on average from 0.5 to 7 Aa, from the
  cell alone): listed as compatible.
- Header: as listed above. The VDOS chapter (Crossref): H. R. Schober and
  P. H. Dederichs, "Na", Landolt-Boernstein III/13a (1981) pp. 92-96,
  https://doi.org/10.1007/10201666_28. Its maximum, 15.85 meV, is that of
  the 90K density of states used by Sears and Shelley 1991 (nu_m 3.84
  THz).
- Phase data (Alcock et al. 1994, checked against the PDF): beta (bcc)
  from the martensite start temperature Ms of 35K to melting at 370.95K.

## Sources

- COD 9008545, 9011002 (CC0), mp-127 (CC BY 4.0).
- C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
  the group IA elements", J. Phys. Chem. Ref. Data 23 (1994) 385,
  https://doi.org/10.1063/1.555945 (free reprint at
  https://srd.nist.gov/jpcrdreprint/1.555945.pdf): adopted Cp and S of Na
  from 5 to 298.15K (Table 3.9, 18 rows typed into `scripts/plots.py`,
  checked against the page image), gamma=1.36(4) mJ/(K^2 mol) (section
  3.6), phase data (Table 1.1). NIST-JANAF Na-002 agrees in Cp within 0.2%
  from 100 to 300K, and is 0.7 to 1.6% higher in S.
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929: B=7.9(2) Aa^2 at
  293K (Table 1), from two X-ray studies (Kumar, Valvoda and Viswamitra
  1971, Field and Medlin 1974, Table 2).
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model fitted
  to a 90K density of states (6.6(2) Aa^2 at 293K), and p. 445, where Na
  is named as the case where anharmonicity explains the gap to the
  measurement.
- EXFOR 11443002 (Joki, Miller and Evans 1955, 0.02 to 10.6 eV, no sample
  description) and 21281003 (Hodgson et al. 1952, from 1.27 eV, vacuum
  distilled metal): total cross sections (EXFOR search of the triage).
- Phonons: phonondb has no elemental metals, the Materials Project no
  phonons for mp-127 (triage). Millington and Squires 1971 (J. Phys. F 1,
  244) measured phonons and force constants at 296K: not used in a quick
  fix (see Open issues).

## Structure

bcc (Im-3m), Na at (0,0,0), a=4.2906 Aa at 293K. The site is cubic
(m-3m): displacements are isotropic, no uij.

![Structures compared](results/plots/structures.svg)

## Dynamics

Curves compared (this quick fix keeps the first, see `docs/process.md`):

- the 90K curve of NCrystal 4.4.6 (Landolt-Boernstein, kept), mean energy
  10.59 meV.
- that curve with its energies scaled by 0.937, to fit the entropy at
  298.15K, in `output/Na_sg229_scaled.ncmat`, shown on the validation page.

![VDOS](results/plots/vdos.svg)

Against the tables of Alcock et al. (gamma T removed):

![Heat capacity and entropy](results/plots/thermo.svg)

| T [K] | 10 | 20 | 30 | 50 | 100 | 200 | 250 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cv/(Cp-gamma T)-1, NCrystal 4.4.6 | +15.7% | +6.5% | +1.2% | +0.5% | -2.4% | -6.3% | -8.7% | -11.5% |
| energies from entropy, NCrystal 4.4.6 | +0.1% | +0.6% | +0.9% | +0.4% | -0.1% | -2.8% | -4.6% | -6.5% |
| Cv/(Cp-gamma T)-1, x0.937 | +41.0% | +21.8% | +11.6% | +5.9% | -0.9% | -5.9% | -8.5% | -11.4% |
| energies from entropy, x0.937 | +0.3% | +1.7% | +3.2% | +4.6% | +5.6% | +3.5% | +1.8% | -0.1% |

The 90K curve fits up to 100K (the Cv excess at 10 and 20K concerns
the lowest energies, and the samples hold some of the close-packed phase
below 50K), and is too stiff above. The scaled curve fits at 298K and is
too soft below 200K.

msd at 293K against Butt et al. (B/8pi^2 = 0.1001(25) Aa^2) and the model
of Sears and Shelley (0.0837 Aa^2):

![msd](results/plots/msd.svg)

| msd at 293K [Aa^2] | |
| --- | --- |
| NCrystal 4.4.6 (kept) | 0.0808 |
| x0.937 (entropy at 298.15K) | 0.0920 |
| x0.898 (needed for Butt et al.) | 0.1001 |
| model of Sears and Shelley | 0.0837 |
| measured, Butt et al. | 0.100(3) |

Both curves are below the measured msd, the kept one by 19% (7.6
standard deviations), the scaled one by 8%. The entropy and the measured
msd differ in the softening they imply (6.5% and 10% in energy): the
entropy weighs the phonons by ln E, the msd by 1/E^2, so the low energy
phonons may soften more than the mean.

Trade-off by temperature (`tradeoff` in `scripts/plots.py`): the kept
curve scaled to the entropy at each temperature as an estimate of the
phonons there, and the Bragg cross sections of the two curves at 1, 2 and
4 Aa against it:

| T [K] | 50 | 80 | 150 | 200 | 250 | 298.15 |
| --- | --- | --- | --- | --- | --- | --- |
| energies from the entropy | x1.004 | x1.003 | x0.987 | x0.972 | x0.955 | x0.937 |
| msd, kept / x0.937 / from entropy [Aa^2] | 0.0169 / 0.0188 / 0.0168 | 0.0240 / 0.0271 / 0.0239 | 0.0422 / 0.0479 / 0.0433 | 0.0556 / 0.0632 / 0.0588 | 0.0691 / 0.0787 / 0.0757 | 0.0822 / 0.0936 / 0.0936 |
| Bragg at 1 Aa, kept | -0.6% | -0.5% | +2.7% | +6.3% | +10.7% | +16.1% |
| Bragg at 1 Aa, x0.937 | -9.2% | -11.3% | -10.3% | -7.6% | -4.2% | 0.0% |
| Bragg at 2 Aa, kept | -0.2% | -0.2% | +1.8% | +4.8% | +9.0% | +14.4% |
| Bragg at 2 Aa, x0.937 | -3.9% | -5.6% | -7.1% | -6.1% | -3.7% | 0.0% |

The kept curve is better below about 210K, the scaled one above (and
NCrystal uses 293.15K by default). With the msd of Butt et al. instead of
the entropy, the kept curve would be worse still at 293K (energies
x0.898 lower its Bragg cross section at 1 Aa by 22%, `triage.json`). Total cross sections
at 293.15K: the scaled curve changes them by -0.6 to +0.3% below the
Bragg cut-off (6.07 Aa) and +1.1 to +1.2% beyond it.

Compared with K_sg229 and Rb_sg229: the same problem (curves of phonons
at 9K, 120K and 90K, too stiff at room temperature), presented the same
way (header numbers, one alternative shown by default, a question). The
differences: Na's curve fits the entropy up to 100K (K's from 20 to
100K, Rb's near 150K), Na has a precise measured msd (2.5%, K 17%, Rb
none) which both curves miss, and the alternative for Na is scaled to the
entropy (K: to measured phonon shifts at 299K, Rb: force constants at
205K). A full pass would build a room temperature VDOS from the force
constants measured at 296K by Millington and Squires 1971 (first and
second neighbour constants also in Table 3 of Copley and Brockhouse 1973),
check it against the entropy and the msd of Butt et al., and decide K, Rb
and Na on the same footing.

## Validation

On the validation page (`results/datalib/`):

- total cross sections of Joki et al. 1955 (mean ratio to the file 1.090
  at 0.01-0.1 eV, 1.076 at 0.1-1 eV, 1.073 at 1-12 eV, scatter 3%, a flat
  offset as for K (+9%) and Rb (-13%) of the same work) and of Hodgson et
  al. 1952 (0.991 at 1.27-12 eV, scatter 8%).
- Cp and entropy adopted by Alcock et al. 1994 (5 to 298.15K, an
  evaluation, shown as calculated), with gamma.
- B of Butt et al. 1988 at 293K.
- the VDOS (no measured spectrum).
- the x0.937 curve as a data file shown by default, with the trade-off in
  its reason and in the comments.

Missing: measured msd at other temperatures, the phonons measured at 90
and 296K (Woods et al. 1962, Millington and Squires 1971) on a
dispersion plot, Bragg edge data.

![EXFOR](results/plots/xs_exfor.svg)

## Open issues

- The VDOS is too stiff at room temperature. Decided with the
  maintainer: keep it, and settle a room temperature VDOS for K, Rb and
  Na together in a later full pass (e.g. from the force constants
  of Millington and Squires 1971).
