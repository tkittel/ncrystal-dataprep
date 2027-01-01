# Si_sg227

## Summary

- **Structure unchanged**: Wyckoff (1963), a=5.4307 Aa at 300K, one site
  (8a, -43m), isotropic by symmetry. Density 2.3295 g/cm3.
- **Header updated** in `results/Si_sg227.ncmat`: title and phase range in
  style (0 to 1685K, NIST-JANAF Si-001), the Wyckoff reference with its COD
  address (COD 9008565 is the copy of AMCSD 0011243, so it is the source,
  not an independent check), mp-149 added as compatible, the VDOS paper
  dated 2014 (not 2015) with its authors in full, that the curve is one of
  three volumes of Fig. 6, and its msd, heat capacity and entropy against
  measurements.
- **VDOS curves unchanged** in `results/` (Liu et al. 2014, PBEsol,
  digitised). Too soft at low energies: msd at 293K 0.00677 Aa^2, 19% above
  the 0.0057(1) Aa^2 recommended by Butt et al. (1988) and 15% above the
  X-ray value of Spackman (1986), Cv 7.7% above the measured Cp at 100K and
  33% at 30K, S(298.15K) 5.3% high.
- **Proposed** (`output/Si_sg227.ncmat`): the VDOS of the sixth-neighbour
  Born-von Karman model of Flensburg and Stewart (1999), fitted to 189
  measured phonon frequencies, the Raman line and the elastic constants
  (`scripts/bvk_diamond.py`). Against measurements: TA branches within
  1.2% rms of Nilsson and Nelin (1972) (all 41 points 1.2%), Raman 15.58
  against 15.595 THz, msd at 293K 0.00593 Aa^2 (+4% against Butt et al.,
  +1% against Spackman, +1.1% at 298K against the single crystal X-ray
  value of Hardy (1974), within the error of neutron powder diffraction),
  S(298.15K) 18.82 J/(K mol) against 18.815(38), Cv -1.8 to +3.6% from Cp
  from 30 to 300K.
- **No candidate agrees with all measurements within their
  uncertainties.** The Cv of the proposal is above the measured Cp by more
  than its stated accuracy (0.2% above 20K) from 22 to 138K, by up to 3.6%
  at 41K, and its msd at 293K is 1.8 standard deviations above the value
  of Butt et al. The other candidates are further off (Cv 33 to 40% high at
  30K, msd 19 to 21% high). See Choice.
- **What changes with the proposal** (against NCrystal 4.4.6): at 293K the
  coherent elastic (Bragg) cross section rises by 6% at 1 Aa and 13% at
  0.5 Aa (smaller Debye-Waller damping), the inelastic
  one falls by 4 to 15% from 0.5 to 6 Aa (incoherent approximation), at
  20K by 4 to 33% (long wavelengths most). The comment of the msd plot
  gives the Bragg change against phonondb (6% at 1 Aa, 13% at 0.5 Aa).
- **Single crystal cross sections**: in raw numbers the DFT curves are
  closer (within 2% from 12 meV to 1 eV, the proposal 5 to 9% below the
  data), but the same data are 8 to 11% above all curves above 5 eV.
  Scaled to that level, the scattering of the proposal is flat within 4%
  from 40 meV to 1 eV, the DFT curves fall up to 15% below (see
  Validation). The choice stays with the proposal.
- **Not proposed**: phonondb and the Materials Project (mp-149), whose TA
  branches are 9.4 and 9.5% below the measured ones (11.7 and 11.0% at X),
  with msd 21% above Butt et al. and Cv 7% above Cp at 100K and 40% at
  30K. The PBEsol curve of NCrystal 4.4.6 is within 2% of phonondb in msd
  (-1.6%) and mean phonon energy (-1.4%), not in Cv at 30K (-5%).
- **New validation data**: Cp from 7.72 to 300.45K and S(298.15K) of
  Flubacher et al. (1959), msd and B at room temperature (Butt et al. 1988,
  Hardy 1974, Spackman 1986 and Baisheng et al. 1990 as quoted by
  Flensburg and Stewart), the measured dispersion (Nilsson and Nelin 1972,
  Tables I and II) with the Raman frequency, and the branches of the three
  calculations, all from tables or text, and the phonon spectra of Kim et
  al. (2015) at 100 to 1500K, extracted by `scripts/fetch.py` from the
  vector graphics of a figure.

## Review of the existing file

The file of NCrystal 4.4.6 cites AMCSD 0011243 (Wyckoff 1963) with the COD
mirror of the same entry as an "additional reference", and a VDOS curve
digitised by T. Kittelmann from Fig. 6 of Liu, Wang and Shang, Sci. Rep. 4
(2014) 7043 (the header says 2015). That figure has three curves (three
volumes, PBEsol): which one was digitised is not said. The header has no
title in the style, no phase range and no Materials Project entry.

The triage found the VDOS too soft at low energy from the JANAF heat
capacity and entropy. With the measured heat capacity below 100K and the
measured dispersion and Debye-Waller factor this is confirmed and
quantified: see Dynamics.

## Sources

- Structure: COD 9008565 (Wyckoff 1963, AMCSD 0011243), `input/`. mp-149
  (relaxed, a=5.4437 Aa, +0.24%) agrees.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- VDOS candidates: the curve of NCrystal 4.4.6 (`input/Si_sg227.ncmat`),
  phonondb mp-149 (PBEsol, 64-atom supercell, a=5.4346 Aa, CC-BY-4.0,
  https://mdr.nims.go.jp/datasets/634c64a4-2849-47ae-9011-f53d1cf6bcac),
  Materials Project mp-149 force constants (pheasy, 128 atoms), and
  the Born-von Karman model of C. Flensburg and R. F. Stewart, Phys. Rev. B
  60 (1999) 284, https://doi.org/10.1103/PhysRevB.60.284 (Table I).
- Measurements: G. Nilsson and G. Nelin, Phys. Rev. B 6 (1972) 3777,
  https://doi.org/10.1103/PhysRevB.6.3777 (Tables I and II, 300 and 80K),
  P. Flubacher, A. J. Leadbetter and J. A. Morrison, Phil. Mag. 4 (1959)
  273, https://doi.org/10.1080/14786435908233340 (Appendix I, Tables 2, 3
  and 5, stated accuracy 0.2% above 20K, 0.5% from 10 to 20K, p. 279),
  W. H. Hardy II, Debye-Waller measurements in silicon, thesis, University
  of Illinois (1974), report COO-1198-1075,
  https://doi.org/10.2172/4296998 (B = 0.470(4) Aa^2 at 298K, 95%
  confidence limits, from 2012 X-ray reflections of a single crystal,
  p. 14), N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst.
  A44 (1988) 396, https://doi.org/10.1107/S0108767387011929 (Table 1), the
  values of M. A. Spackman, Acta Cryst. A42 (1986) 271,
  https://doi.org/10.1107/S0108767386099312, Zhang Baisheng et al., Acta
  Cryst. A46 (1990) 435, https://doi.org/10.1107/S0108767389013401, and
  J. H. Parker, D. W. Feldman and M. Ashkin, Phys. Rev. 155 (1967) 712,
  https://doi.org/10.1103/PhysRev.155.712, as quoted by Flensburg and
  Stewart, NIST-JANAF Si-001, and 13 EXFOR subentries of total cross
  sections.
- Phonon spectra: D. S. Kim, H. L. Smith, J. L. Niedziela, C. W. Li, D. L.
  Abernathy and B. Fultz, Phys. Rev. B 91 (2015) 014307,
  https://doi.org/10.1103/PhysRevB.91.014307, inelastic neutron scattering
  on a powder at 100, 200, 300 (refrigerator), 301, 600, 900 and 1000 to
  1500K (furnace), in Fig. 1 only. Extracted by `scripts/fetch.py` from
  the vector graphics of Fig. 1 of the preprint of 8 October 2014 (the
  submitted version, OSTI 1185765,
  https://www.osti.gov/servlets/purl/1185765) into
  `input/kim2015_fig1.csv`: every vertex of the 12 curves (every 1 meV),
  energy and DOS from the major axis ticks (residuals 0.0001 meV and
  4e-7 1/meV), the offset of each curve from its dashed baseline, the
  temperatures from the labels. `fetch.digitised` traces raster images
  only, and the figure holds none. An independent extraction of the same
  figure agrees within 1e-6 1/meV. Misprints: the abstract gives the mean
  isobaric Grueneisen parameter as 6.95(67), Table I as 7.00(67), and "a
  kinetic energy cutoff of 500 meV" (p. 2) is meant as 500 eV.
- Tables were transcribed from the publications (`input/*.csv`, with
  headers citing table and page). Values used here were checked against
  the page: the Flubacher Appendix (138.00 K 2.603, 213.38 K 3.924, 12.649
  K 0.004151), Nilsson Table I, Flensburg and Stewart Table I (which also
  reproduces their Tables II and III, see below).

## Structure

Unchanged. The diamond structure has one free parameter, a=5.4307 Aa
(Wyckoff, 300K). The site is cubic (-43m), so the displacements are
isotropic: no uij.

## Dynamics

![VDOS](results/plots/vdos.svg)

### Born-von Karman model of Flensburg and Stewart

`scripts/bvk_diamond.py` builds the dynamical matrix of the diamond
structure from the 21 force constants of Table I (first to sixth
neighbours, Herman's notation). The paper does not print the matrix of each
shell, so the assignment of the symbols to the components allowed by the
site symmetry was found by testing the candidates against the measured
dispersion and Tables II and III of the paper (the matrices are listed in
the script, which checks each shell against the symmetry of the site and
the completeness of the shells). The result reproduces the paper:

- equivalent Debye frequencies nu_D(n) of Table II within 0.03 to 0.10% for
  n=-1 to 8, and +0.25% for n=-2,
- B(293K) 0.4669 Aa^2 (paper 0.4691(16), -0.47%), msd 0.00591 Aa^2 on the
  mesh, 0.00593 Aa^2 from the VDOS curve in NCrystal (paper
  0.005941(21)),
- the derivatives dB/dP of Table III with the same signs, 16 of the 21
  within 0 to 6% (alpha -3%, beta -2%, mu -4%, delta 0%), but mu''''
  -9%, gamma'''' +11%, nu' -15%, nu'''' +22% and the small delta' 0.0048
  against 0.0028 (32^3 mesh).

The residuals of nu_D(-2) and B do not come from the sampling: on a 64^3
mesh with a finer sampling near Gamma (`bvk_diamond.mesh_energies` with
n=64, k=8, m=8) nu_D(-2) is +0.22% and B 0.4672 Aa^2 (-0.41%, 1.2
standard deviations of the paper), and the derivatives change by at most
0.0004 Aa^2 m/N (n=64, k=8, m=4). They may come from the rounding of Table
I to 0.01 N/m (about 0.0009 Aa^2 rms in B, from the derivatives of Table
III) or from the numerics of the paper. For the data file they are
negligible (0.4% in msd).

The force constants then go to phonopy (conventional 3x3x3 supercell,
frequencies within 2e-6 THz of the dynamical matrix), which makes the VDOS
curve, the msd and the branches in the same way as for phonondb and the
Materials Project (`scripts/phonons.py`).

### Candidates against measurements

![dispersion](results/plots/dispersion.svg)

| | TA rms | TA(X) | Gamma optical | msd 293K | Cv/Cp-1 30K, 100K | S(298K) |
|---|---|---|---|---|---|---|
| measured | | 4.51 THz | 15.595 THz | 0.0057(1) Aa^2 | | 18.815(38) J/(K mol) |
| proposed (Flensburg and Stewart) | 1.2% | +0.7% | 15.58 | 0.00593 | +3.2%, +0.9% | +0.0% |
| NCrystal 4.4.6 (Liu et al.) | (no branches) | | | 0.00677 | +32.9%, +7.7% | +5.3% |
| phonondb | 9.4% low | -11.7% | 15.29 | 0.00688 | +39.5%, +6.9% | +4.7% |
| Materials Project | 9.5% low | -11.0% | 15.25 | 0.00690 | +39.8%, +7.0% | +4.8% |

TA rms: the 25 transverse acoustic phonons of Table I of Nilsson and Nelin
(Delta5, Lambda3, Sigma4), calculated over measured. TA(X): calculated
against the measured 4.51 THz.

![msd](results/plots/msd.svg)

The measured msd at room temperature: B=0.45(1) Aa^2 at 293K recommended by
Butt et al. (msd 0.00570), 0.005866(14) Aa^2 from X-rays (Spackman, 293 to
298K, a range which alone spreads the value by 0.000099 Aa^2), B=0.470(4)
Aa^2 at 298K from X-rays on a single crystal (Hardy, 95% limits, msd
0.00595), B=0.45(2) Aa^2 at 284K from neutron powder diffraction (Baisheng
et al.). The proposal is 4.1% (1.8 standard deviations), 1.1%, 1.1% (just
outside the 95% limits) and 0.3 standard deviations above them, the DFT
curves and the curve of NCrystal 4.4.6 15 to 21% above the first three. Hardy (p. 54) also quotes the Pendelloesung value
of Aldred and Hart 1973 (Theta 532.1 +- 2 K at 293.2K, which he converts to
B=0.4704(30) Aa^2 at 300K) and calls the Theta of 543K of Batterman and
Chipman 1962, one of the sources of Butt et al., "definitely in error".

Measured msd at other temperatures: none tabulated was found. Hardy gives
B from 20 to 300K in figures only (Figs. IV-6 to IV-15, as equivalent
Debye temperatures, the values below 100K unreliable by his own account,
p. 54), and so do Zaluzec et al. 1994 (electron diffraction, OSTI report,
Fig. 1). The temperature dependent measurements cited by Flensburg and
Stewart (p. 290 and Fig. 3) are not held and not open: B. W. Batterman and
D. R. Chipman, Phys. Rev. 127 (1962) 690,
https://doi.org/10.1103/PhysRev.127.690 (X-ray powder intensities against
temperature), D. T. Keating et al., Phys. Rev. B 4 (1971) 2472,
https://doi.org/10.1103/PhysRevB.4.2472, J. B. Roberto et al., Phys. Rev.
B 9 (1974) 2590, https://doi.org/10.1103/PhysRevB.9.2590, J. B. Hastings
and B. W. Batterman, Phys. Rev. B 12 (1975) 5580,
https://doi.org/10.1103/PhysRevB.12.5580 (neutron structure factors up to
1523K), P. J. E. Aldred and M. Hart, Proc. R. Soc. London A 332 (1973)
223 and 239, and J. Z. Tischler and B. W. Batterman, Phys. Rev. B 30
(1984) 7060, https://doi.org/10.1103/PhysRevB.30.7060. They would show
the rise of the msd with temperature and its anharmonic part, but not
change the choice: near 293K the DFT curves are 17 to 21% above the
values of Butt et al., Spackman and Hardy.

![heat capacity](results/plots/heatcapacity.svg)

Measured Cp of Flubacher et al. (accurate to 0.2% above 20K and 0.5% from
10 to 20K, p. 279, Cp-Cv is at most 0.004 cal/(K mol) at 300K, Table 2,
and Si has no electronic part). The proposal is -1.8 to +3.6% from it from
30 to 300K, outside that accuracy: Cv exceeds Cp by more than 0.2% from 22
to 138K (+3.2% at 30K, +3.6% at 41K, +0.9% at 100K), and is 1.1 to 1.8%
below it from 250 to 300K, where Cp-Cv is at most 0.08%. Its force
constants describe the phonons at 300K, and Nilsson and Nelin measured the
TA phonons 1.1% stiffer at 80K (TA(X) 4.56 against 4.51 THz), which is
enough for the 3% excess near 40K (Cv at low temperature goes as the
inverse cube of the TA frequencies). On heating, anharmonicity adds to the
measured Cp, which no harmonic curve follows. Below 20K the measured values
scatter by up to 6% (as printed). The DFT curves and the curve of NCrystal
4.4.6 are above the measured Cp by more than 0.2% from 20K to 256K (DFT)
and 300K (NCrystal 4.4.6), by 33 to 40% at 30K.

![thermo](results/plots/thermo.svg)

Against NIST-JANAF the proposal gives the phonon energies of the entropy
within 1.0% from 100 to 298K, and 0.9% low at 500K, 3.9% at 1000K
(anharmonic softening on heating, which no fixed VDOS follows).

### Phonon spectra of Kim et al. 2015

![Phonon spectra of Kim et al.](results/plots/kim.svg)

The spectra (averaged over 10 1/Aa, so close to the phonon spectrum of a
monatomic crystal, resolution not given, so none is applied to the curves)
against the curves on a grid of 0.1 meV, normalised over 0 to 80 meV
(`kim_numbers` in `scripts/plots.py`): measured/curve - 1 of the mean
energy, the rms difference from 4 meV up relative to the highest measured
value, and the change of the phonon energies of the curve that gives the
harmonic entropy of the measured spectrum:

| T (K) | proposal | NCrystal 4.4.6 (Liu et al.) | phonondb | Materials Project |
| --- | --- | --- | --- | --- |
| 100 | -2.1%, 12.3%, -2.6% | +2.2%, 23.4%, +3.3% | +0.8%, 17.6%, +4.1% | +1.0%, 18.3%, +4.1% |
| 200 | -1.9%, 12.2%, -1.9% | +2.4%, 23.0%, +3.4% | +1.1%, 17.2%, +3.1% | +1.2%, 17.9%, +3.2% |
| 300 | -1.9%, 11.9%, -1.7% | +2.4%, 21.8%, +3.3% | +1.1%, 16.0%, +2.8% | +1.2%, 16.6%, +2.9% |
| 301 | -1.0%, 12.2%, -0.8% | +3.4%, 22.3%, +4.3% | +2.0%, 16.5%, +3.7% | +2.2%, 17.2%, +3.8% |
| 600 | -2.0%, 15.2%, -1.7% | +2.4%, 17.7%, +3.2% | +1.0%, 13.6%, +2.5% | +1.1%, 13.8%, +2.6% |
| 1000 | -3.5%, 20.8%, -3.3% | +0.8%, 13.6%, +1.5% | -0.6%, 15.0%, +0.8% | -0.4%, 14.7%, +0.9% |
| 1500 | -5.9%, 29.4%, -6.2% | -1.7%, 18.8%, -1.6% | -3.0%, 24.1%, -2.3% | -2.9%, 23.9%, -2.2% |

Mean energies measured: 40.85 meV at 100K, 40.94 at 200 and 300K, 41.33
at 301K (furnace), 40.28 at 1000K, 39.28 at 1500K (-3.8% from 100K).
Peaks of the transverse acoustic and optical modes: measured 19 to 20 and
60 meV at 100 to 300K (points every 1 meV), proposal 18.5 and 61.0, DFT
17.0 and 59.5 to 60.0, Liu et al. 17.8 and 58.7.

At 100 to 300K the proposal has the shape of the spectra best (rms 12%
against 16 to 18% for the DFT curves and 22 to 23% for Liu et al.), but
its mean energy is about 2% higher and the entropy of the spectra asks for
energies 1.7 to 2.6% lower. The spectra are softer than the calorimetry,
though: their harmonic entropies are 7.0% (100K), 3.1% (200K) and 1.8%
(300K) above NIST-JANAF, and that of the 300K spectrum at 298.15K, 19.155
J/(K mol), is 1.8% above the 18.815(38) of Flubacher et al., which the
proposal matches. From 600 to 1500K the entropies of the spectra agree with
NIST-JANAF within 1% (+0.2%, -0.3%, -0.9%), as the paper says (Fig. 5).
So at low temperatures the spectra have too much weight at low energies
(resolution or the momentum average of a coherent scatterer), and the
calorimetry, dispersion and msd, which the proposal meets, are the
stronger tests. The DFT curves have the entropy of the spectra with
energies 2.8 to 4.1% higher, even though the spectra are soft. The
softening on heating is in the spectra as in the entropy: relative to the
proposal, the spectra soften by 0.7% from 100 to 1000K and 3.7% to 1500K
(entropy of the spectra), NIST-JANAF by 4.9% and 9.0%: the spectra soften
less than the entropy of the calorimetry asks.

### Choice

No candidate agrees with all measurements within their uncertainties, as
step 5 of docs/process.md asks of a proposal. The heat capacity alone
rules out every candidate: against the stated accuracy of Flubacher et al.
(0.2% above 20K), the Cv of the proposal is +3.2% at 30K, +3.6% at 41K and
+0.9% at 100K, and -1.8% at 295K, those of phonondb and the Materials
Project +39.5 and +39.8% at 30K and +6.9 and +7.0% at 100K, that of
NCrystal 4.4.6 +32.9% and +7.7%. A harmonic Cv above the measured Cp is
wrong whatever Cp - Cv is, so the excess of the proposal near 40K is a
real error of at least 3%, from the stiffening of the TA phonons on
cooling (1.1% at 80K) that a curve fitted to the phonons at 300K does not
have. Its msd at 293K is 4.1% (1.8 standard deviations) above Butt et al.,
1.1% above Spackman and, at 298K, 1.1% above Hardy (just outside his 95%
limits).

The proposal is still by far the closest: TA branches within 1.2% (DFT
9.4 and 9.5% low, 11.0 to 11.7% at X), msd within 1 to 4% of the measured
values (DFT 17 to 21% above), entropy at 298.15K equal to the measured one
(DFT +4.7 and +4.8%), Cv errors of 4% at most from 30 to 300K (DFT up to
40%). Curves spliced from different sources or adjusted by hand, the last
resort of docs/process.md, are not made: the errors of the proposal are
those of the temperature dependence of the phonons (stiffening on cooling,
anharmonicity on heating), which no fixed VDOS removes at both ends.
Whether to adopt the proposal with the errors stated is the question for
the maintainer in `open.json`.

There is no own DFPT calculation. It would be one more candidate, judged
against the same measurements, and would show whether the 11 to 12%
softness of the TA branches at X of phonondb and the Materials Project
comes from the functional or from their settings. What it needs is listed
with the questions in `open.json`.

## Validation

![single crystals](results/plots/xs_crystals.svg)

Single crystal total cross sections against the curves without Bragg
scattering (measured over calculated). Above 5 eV, where the phonons no
longer matter and all curves agree, the measurements are 8 to 11% above
the curves (Brugger et al. 1979 +10 to +11%, Harvey and Mook 1982 +8%, the
high resolution Larson et al. 1976 +3%, Alexandrov et al. 2003 +1%). From
12 meV to 1 eV they are, against the proposal and against NCrystal 4.4.6:

| set | proposal | NCrystal 4.4.6 | above 5 eV |
|---|---|---|---|
| Brugger 21K | +5.1% (sd 4.8%) | +1.3% (sd 4.6%) | +10.0% |
| Brugger 77K | +6.3% (sd 3.8%) | +0.7% (sd 4.1%) | +10.0% |
| Brugger 298K | +8.6% (sd 2.4%) | +1.6% (sd 4.1%) | +10.9% |
| Harvey and Mook 293K | +6.4% (sd 3.1%) | -0.1% (sd 4.4%) | +8.0% |

In raw numbers the DFT curves (Liu et al., phonondb and the Materials
Project alike, within 2%) are closer from 12 meV to 1 eV. But the same
measurements are 8 to 11% above all curves above 5 eV, and this excess is
in the scattering, not in the normalisation of the transmission: at 21 K
below 20 meV, where absorption is 97% of the cross section, they agree
with all curves (0.99 to 1.00), which a thickness error of 10% would not
allow. The measured scattering (total minus the absorption of NCrystal)
over the calculated one, relative to its mean from 5 to 40 eV, in bins
from 40 meV to 1 eV (`scripts/plots.py`):

| set | proposal | NCrystal 4.4.6 (Liu et al.) | phonondb |
|---|---|---|---|
| Brugger 21K | -3.6 to +0.9% | -10.0 to -2.2% | -10.2 to -2.3% |
| Brugger 77K | -2.2 to +2.1% | -11.1 to -3.2% | -11.9 to -3.4% |
| Brugger 298K | -1.9 to -0.8% | -12.9 to -2.5% | -14.4 to -2.7% |
| Harvey and Mook 293K | -4.2 to -0.5% | -13.4 to -2.5% | -14.7 to -2.7% |

So scaled to its own level above 5 eV, the scattering of the proposal is
flat within 4%, while the DFT curves fall 10 to 15% below it near 50 to
150 meV: their raw agreement comes from a too soft VDOS (more inelastic
scattering) compensating the excess of these measurements. Below 40 meV
the scattering is a small part of the total and the incoherent
approximation is poor for a single crystal, so that range is not used.
This is stated in the comments of the website plots and in the summary,
which also say where the raw data favour the DFT curves. The coherent
inelastic scattering of Si is treated in the incoherent approximation in
all curves. Aizawa et al. (1985, a rod) and Grabcev et al. (1979) are 10
to 25% below the other measurements from 25 meV to 0.3 eV.

![polycrystal](results/plots/xs.svg)

Datalib files (`results/datalib/`): the proposal as the data file of the
material, phonondb as a data file shown by default, the Materials Project
and the curve of NCrystal 4.4.6 (labelled by its source, "Liu et al. 2014
(PBEsol)", as the website shows the file being replaced only in review
builds) as extra data files. Plots:

- dispersion: Nilsson and Nelin at 300K (80K extra), Raman, branches
  of the proposal, phonondb and the Materials Project. The curve of
  NCrystal 4.4.6 has no branches (digitised VDOS).
- msd: Butt et al., Spackman, Hardy, Baisheng et al., and Flensburg and
  Stewart (calculated, on request), all near room temperature: no
  tabulated msd at low or high temperatures was found (see Dynamics).
- heat_capacity: Flubacher et al. 7.72 to 300.45K (NIST-JANAF starts at 100K
  and above room temperature Cp-Cv and anharmonicity dominate, so not
  shown).
- entropy: Flubacher et al. at 298.15K and NIST-JANAF 100 to 1000K
  (calculated).
- vdos: the spectra of Kim et al. 2015 at 100 and 300K (1000 and 1500K
  on request), extracted from the vector graphics of the preprint, with a
  comment on their soft low-temperature entropies.
- total_xs: single crystals at 21 and 77K, single crystals at room
  temperature (868K extra), powders, above 1 eV. EXFOR 13759002
  (Harvey and Larson, 5910 points) is left out: too large for the
  repository (150 kB).

`ncdatalibtool check -n biome` passes in a clone with these files.

## Open issues

- Adopt the proposed VDOS (a decision for the maintainer), although no
  candidate meets the heat capacity within its accuracy (see Choice).
- The measured epithermal cross sections are 1 to 11% above the free atom
  cross section of NCrystal (2.020 b from the bound coherent length 4.1491
  fm), 3% for the high resolution data of Larson et al.: worth a look at
  the scattering length of Si, beyond this material.
- The harmonic curve cannot follow the stiffening of the TA phonons on
  cooling (Cv up to 3.6% high at 30 to 50K) or the softening on heating
  (msd and entropy at high temperature).
- No tabulated msd below or above room temperature (the papers that have
  them are named in Dynamics, none held).
- No own DFPT calculation (what it needs is in `open.json`).
