# W_sg229

## Summary

- **Data file** (`results/W_sg229.ncmat`): the cell and the VDOS curve of
  NCrystal 4.4.6, with the header brought up to date (title, phase range,
  sources, the method of the curve). The curve, digitised from Fig. 2 of
  Crocombette et al. 2015, is the phonon spectrum of an embedded atom
  potential, too soft (mean phonon energy 16.6 meV, against 20.0 meV of
  the proposal): its msd is 29% above the Mossbauer value of Bullard et
  al. 1991 at 297K, and at 293K (0.00277 Aa^2) at least 32% above those
  of all spectra fitted to the measured phonons.
- **Proposed, not applied:** the VDOS of the third-neighbour force
  constants that Larose and Brockhouse 1976 fitted to the phonons of W
  (their own, measured at 22C, and those of the thesis of Chen 1964) and to
  the elastic constants (fit C b of their Table 2, `output/W_sg229.ncmat`).
  msd at 293.15K 0.00210 Aa^2 (B=0.166 Aa^2). Against the msd from the
  Mossbauer recoilless fraction of 183W of Bullard et al. 1991 (80 to
  1067K, about 1%): 2.3% below at 297K, 1 to 3% below from 80 to 669K.
  Bragg cross sections at 293K 5.3%
  above the curve of `results/` at 1 Aa and 13% at 0.6 Aa. Heat capacity
  within 5.6% of the recommended values (White and Collocott 1984) from 10
  to 300K, entropy 0.9% above NIST-JANAF at 298K. A decision for the
  maintainer (see Open issues).
- Settled by Bullard et al. 1991: their msd at 297K, 0.002176(19) Aa^2
  (B=0.172 Aa^2), is 2.4% above the proposal and 6% below the B=0.18(1)
  Aa^2 recommended by Butt et al. 1988 (within its error). So the spectrum
  of the measured dispersion is kept, not scaled to Butt et al. (that would
  be 8%, 7 standard deviations of Bullard et al. away). The remaining 2.3%
  makes the Bragg peaks 0.4% too strong at 1 Aa and 0.9% at 0.6 Aa at
  297K. On heating the measured msd rises 2.4% faster than the harmonic
  curve from 297 to 968K (4.8% above it at 968K).
- Total cross sections cannot tell the candidates apart: inelastic
  scattering is 0.64 barn of 14.7 barn at 1 Aa, and the candidates differ
  by at most 0.1% in the total (3.2% without Bragg scattering). Havens et
  al. 1947 and Schmunk et al. 1960 agree within their scatter (6 to 8%)
  below 0.1 eV.
- The Materials Project phonons of mp-91 match the msd of the proposal
  (within 0.2%) only by compensation: their L branch along [xi,0,0] is 7
  to 14% below the measured one near H and at 3 THz, their T branch there
  is too stiff, and their elastic constants are far off (c11 345 GPa,
  against 522 GPa of the force constants fitted to the elastic constants).
  Not proposed.
- No own DFPT: the measured dispersion already fixes the spectrum to about
  1%, and the measured msd of Bullard et al. agrees within 1 to 3% up to
  669K.
- Inputs: the tables of the publications used are in `input/` (written by
  `scripts/fetch.py`, transcribed as printed and checked against the page
  images). Nothing was digitised.

## Review of the existing file

The header of NCrystal 4.4.6 cites Wyckoff 1963 for the cell twice (as
AMCSD 0011236 and as COD 9008558, the same entry), and the VDOS as
digitised by T. Kittelmann (engauge) from Fig. 2 of J.-P. Crocombette, P.
Notargiacomo and M.-C. Marinica, J. Phys.: Condens. Matter 27 (2015)
165501, https://doi.org/10.1088/0953-8984/27/16/165501. The paper was
read: Fig. 2 shows the phonon density of states of W from the embedded
atom potential of Marinica et al. (J. Phys.: Condens. Matter 25 (2013)
395502) used for its molecular dynamics, on an axis in THz. Its peaks lie
near 3.65 and 5.0 THz and it ends near 5.5 THz, as digitised. So the
digitisation is right and the curve itself is soft. The inset of the
same figure (the dispersion of the potential) reaches about 6.1 THz, and
the paper states no temperature for the curve.

Numbers of the review (scripts/plots.py):

| | file of NCrystal 4.4.6 | proposal | reference |
| --- | --- | --- | --- |
| largest phonon energy [meV] | 22.6 | 27.4 | 27.5 (force constants of the measured dispersion) |
| msd at 293K [Aa^2] | 0.00277 | 0.00210 | 0.002176(19) at 297K (Bullard et al. 1991), 0.00228(13) (Butt et al. 1988), 0.00204 (Sears and Shelley 1991, calculated) |
| entropy at 100K, 298.15K | +35%, +14% | +3.2%, +0.9% | NIST-JANAF W-002 |
| Cv at 20K, 100K | +61%, +16% | +4.4%, +1.7% | White and Collocott 1984 |
| Bragg at 293K, 1 Aa and 0.6 Aa | -5.1%, -11.6% | | relative to the proposal |

Other problems of the header: title not in the form of
`docs/ncmat_style.md`, no phase range, no Materials Project entry, lines
over 80 characters, the authors of Crocombette et al. as "et al". All
fixed in `results/W_sg229.ncmat`.

## Sources

- A. Larose and B. N. Brockhouse, Can. J. Phys. 54 (1976) 1819,
  https://doi.org/10.1139/p76-215: phonons of W single crystals at 22C
  (triple-axis neutron spectrometer). Printed: the force constants of
  five third-neighbour Born-von Karman fits (Table 2,
  `input/larose1976_table2.csv`), the L phonons near H from constant-Q
  scans (Fig. 3, `input/larose1976_fig3.csv`) and the wave vector of the L
  phonon of 3.00 THz from constant-energy scans (Fig. 2,
  `input/larose1976_fig2.csv`). Fit A is that of Chen and Brockhouse 1964,
  B is fitted to the phonons of Larose and Brockhouse (without the
  branches [0 xi xi]T1 and [xi xi 1]Pi1), C to those and the phonons of
  Chen 1964, a without and b with the elastic constants of Featherston and
  Neighbours 1963. Their other frequencies (Table 1) were deposited with
  the Depository of Unpublished Data (CISTI), not printed.
- F. H. Featherston and J. R. Neighbours, "Elastic constants of tantalum,
  tungsten, and molybdenum", Phys. Rev. 130 (1963) 1324,
  https://doi.org/10.1103/PhysRev.130.1324: elastic constants of W from 0
  to 300 K by ultrasound (Table III, `input/featherston1963_table3.csv`).
- G. K. White and S. J. Collocott, J. Phys. Chem. Ref. Data 13 (1984)
  1251, https://doi.org/10.1063/1.555728 (free reprint at
  https://srd.nist.gov/jpcrdreprint/1.555728.pdf): recommended Cp of W
  from 1 to 3400K and Cv from 60K (Table 4,
  `input/white1984_table4.csv`). Below 25K the fit of Triplett et al. 1973
  (Cp = 1.008T + 0.0346T^3 + 2.84e-8 T^7 mJ/(K mol)), stated to be
  representative within 5% at 10K and 2% at 20K, from 25 to 300K the
  analysis of Reilly and Furukawa of the measurements of Clusius and
  Franzosini 1959 and DeSorbo 1958. gamma = 1.008 mJ/(K^2 mol) is taken
  from that fit. The values at 3200 and 3400K are printed in brackets and
  not used.
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929: B=0.18(1) Aa^2
  at 293K, recommended from three diffraction studies (Table 1,
  `input/butt1988_table1.csv`).
- B. R. Bullard, J. G. Mullen and G. Schupp, Phys. Rev. B 43 (1991)
  7405, https://doi.org/10.1103/PhysRevB.43.7405: recoilless fraction f
  of the 46.48 keV transition of 183W in W metal from 80 to 1067K
  (Mossbauer transmission, Table II, `input/bullard1991_table2.csv`,
  checked against the page), without corrections for thermal expansion.
  They print f/(1+alpha) and f with alpha = 8.76(10), the internal
  conversion coefficient they fitted with a Debye model including a
  correction for thermal expansion (their eq. 9, Grueneisen parameter
  1.62, the point at 1067K left out, Theta_M = 336.5(7)K). The f of Raj
  and Puri 1969, calculated from neutron phonon data, give alpha = 8.84 at
  80K and 8.73 at 297K, a check of the scale. No B or msd is printed:
  converted with f = exp(-k^2 <u_x^2>), k = E/(hbar c) = 23.555 1/Aa for
  E = 46.48 keV. The 1.0% error of 1+alpha shifts all msd by the same
  1.8e-5 Aa^2 (0.8% at 297K, 2.3% at 80K), combined in quadrature with the
  errors of f. Mass of 183W against natural W (0.5%): negligible.
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: coefficients of their
  Debye-Waller factor model for W (Table 1, `input/sears1991_tables.csv`),
  from the phonon spectrum of Higuera, Brotzen, Smith and Wakabayashi,
  Phys. Rev. B 31 (1985) 730, https://doi.org/10.1103/PhysRevB.31.730
  (not read).
- NIST-JANAF W-002 (Cp and entropy of the crystal), COD 9008558 (Wyckoff
  1963), COD 9006486 (L. S. Dubrovinsky and S. K. Saxena, Phys. Chem.
  Miner. 24 (1997) 547, https://doi.org/10.1007/s002690050070, 298K),
  mp-91 with its
  pheasy force constants (CC BY 4.0).
- Phonons: phonondb has no entry for W. The Materials Project phonons of
  mp-91 are analysed with phonopy by `scripts/phonons.py` (slow script,
  `output/phonons.json`, `output/vdos_mp.txt`): 55^3 mesh for the msd,
  141^3 for the VDOS, no imaginary modes.
- EXFOR: searched for `74-W-0` targets (29 subentries of total cross
  sections). Usable at thermal energies: Havens et al. 1947 (12184002, 15
  meV to 805 eV), Schmunk et al. 1960 (11634007, 2 meV to 0.29 eV), Knopf
  and Waschkowski 1987 (22045007, four energies), Mezentseva et al. 2006
  (41491002, 1.25 meV, no uncertainty). Not used: Antonov et al. 1978
  (41584004, the value at 2200 m/s extrapolated as 1/v from 4.5 to 82
  m/s), Kim et al. 2003 (31581002, uncertainties of 9 to 17 barn, as large
  as the values), and the sets in the resonance region only (12152002,
  12153002, 12154004, 12154005, 12168002, 13770006, 23323002 to 23323004,
  41519007).
- Not useful here: S. K. Rai and P. Thapa, Advances in Optics 2014
  (2014) 814909, https://doi.org/10.1155/2014/814909, an electronic and
  optical study. Jette and Foote 1935 (COD 9012433) is in kX units (see
  UPSTREAM_ERRORS.md) and not used.

## Structure

bcc (Im-3m), W at (0,0,0), a=3.16469 Aa (COD 9008558, Wyckoff 1963),
unchanged. COD 9006486 (Dubrovinsky and Saxena 1997, 298K) has a=3.1648
Aa, 0.003% more, and mp-91 (DFT, relaxed) 3.1703 Aa, 0.18% more (its
pheasy phonons are at a=3.1556 Aa, 0.3% less):

![Structures compared](results/plots/structures.svg)

The site is cubic (m-3m): displacements are isotropic, no uij.

## Dynamics

W absorbs strongly (18.3 barn at 25 meV) and scatters mostly coherently
(b=4.86 fm, sigma_inc 1.6 barn). What the phonons decide for neutron
transport is the Debye-Waller factor of the Bragg peaks: at 293K and 1
Aa, Bragg scattering is 2.54 barn, incoherent elastic 1.39, inelastic
0.64 and absorption 10.2 barn. Candidates (`scripts/produce.py`, numbers
from `scripts/plots.py`, at 293.15K unless stated):

| | msd [Aa^2] | Bragg at 0.6, 1 Aa | [0,0,xi]L near H | S(298K) | Cv at 10K, 20K, 30K |
| --- | --- | --- | --- | --- | --- |
| proposed: fit C b of Larose and Brockhouse 1976 | 0.00210 | | +0.8% | +0.9% | -2.9%, +4.4%, +5.2% |
| fit A (Chen and Brockhouse 1964) | 0.00199 | +2.2%, +0.9% | +2.7% | -0.6% | -17%, -8.4%, -4.1% |
| Materials Project mp-91 (pheasy) | 0.00210 | -0.1%, 0.0% | -10.7% | +1.6% | -16%, +4.1%, +10% |
| Crocombette et al. 2015 (`results/`) | 0.00277 | -11.6%, -5.1% | | +14% | +16%, +61%, +77% |

Bragg cross sections are relative to the proposal (polycrystal), the
dispersion column the mean deviation from the eight L frequencies of Fig.
3 of Larose and Brockhouse, the entropy relative to NIST-JANAF and Cv
relative to the recommended values of White and Collocott, both with the
electronic part gamma T removed. At 20K the Bragg cross sections of all
candidates are within 0.3% of the proposal at 0.6 Aa (that of `results/`
2.4%).

The other fits of Table 2: fit Ba (msd 0.00201, S(298K) +0.1%, Cv at 10K
-18%), Bb (0.00208, +0.7%, -2.9%), Ca (0.00207, +0.7%, -9.2%). Fits
without the elastic constants (A, Ba, Ca) have too little heat capacity
below 20K: their sound velocities are too high, Debye temperatures at 0K
of 401 to 414K against 383K from the T^3 term of Triplett et al. Those
with them (Bb, Cb) give 390 and 391K. The elastic constants of
Featherston and Neighbours 1963 (Table III,
`input/featherston1963_table3.csv`) give 384.6K at 0K (their Table VII:
384.3K), in line with Triplett et al. (elastic constants in GPa, Debye
temperature at 0K from the sound velocities in all directions):

| | c11 | c12 | c44 | c' | Debye limit [K] |
| --- | --- | --- | --- | --- | --- |
| Featherston and Neighbours, 0K | 532.5 | 205.0 | 163.1 | 163.8 | 384.6 |
| Featherston and Neighbours, 300K | 523.3 | 204.5 | 160.7 | 159.4 | 380.8 |
| fit C b (proposed) | 522.0 | 195.9 | 174.4 | 163.0 | 391.3 |
| fit B b | 522.6 | 195.3 | 172.5 | 163.7 | 390.4 |
| fit A (Chen and Brockhouse) | 525.2 | 168.1 | 198.4 | 178.5 | 412.4 |
| mp-91 | 345.2 | 47.8 | 253.6 | 148.7 | 415.8 |

Fit C b, fitted with the constants of Featherston and Neighbours, has c44
8.5% above their value at 300K (sound velocity 4%), so its Debye
temperature at 0K is 1.7% above theirs.

![VDOS](results/plots/vdos.svg)

Phonon dispersion: only the L phonons along [0,0,xi] near H and the L
phonon of 3.00 THz (xi=0.174 to 0.1945 in the four accepted scans) are
printed. Fit C b is within 0.8% on average near H and puts 3.00 THz at
xi=0.191. Fit A is 2.7% above near H. The Materials Project phonons are
7 to 14% below near H (4.60 THz at H, against 5.35(6) THz measured at
xi=0.98) and put 3.00 THz at xi=0.222. Their elastic constants (from the
slopes of the branches) are c11=345, c44=254 and c'=149 GPa, against 522,
174 and 163 GPa for fit C b: the long wavelength phonons of mp-91 are
wrong, and their msd matches only by compensation (listed in
UPSTREAM_ERRORS.md).

![Dispersion](results/plots/dispersion.svg)

msd: Bullard et al. 1991 (Mossbauer, 183W, about 1%) against the
candidates (curve / measured):

| T [K] | 80 | 297 | 373 | 469 | 572 | 669 | 770 | 869 | 968 | 1067 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| measured msd [1e-3 Aa^2] | 0.821 | 2.176 | 2.657 | 3.360 | 4.079 | 4.803 | 5.550 | 6.332 | 7.033 | 7.942 |
| proposed (fit C b) | 0.968 | 0.977 | 0.992 | 0.978 | 0.978 | 0.969 | 0.964 | 0.952 | 0.954 | 0.931 |
| fit A (Chen and Brockhouse) | 0.929 | 0.924 | 0.938 | 0.924 | 0.924 | 0.915 | 0.910 | 0.899 | 0.901 | 0.879 |
| Materials Project mp-91 | 0.969 | 0.978 | 0.994 | 0.980 | 0.980 | 0.971 | 0.965 | 0.954 | 0.956 | 0.932 |
| Crocombette et al. 2015 | 1.201 | 1.288 | 1.312 | 1.296 | 1.298 | 1.286 | 1.280 | 1.265 | 1.268 | 1.237 |

(621K: proposal 0.972.) This settles the question raised by Butt et al.
1988 (proposal 8% below their B=0.18(1) Aa^2 at 293K): Bullard et al.
give B=0.172 Aa^2 at 297K (about 0.170 at 293K), 2.4% above the proposal and 6% below Butt et al., within the error of Butt et
al. Sears and Shelley note that the B compiled by Butt et al. have an
average estimated error of 7% (absorption, extinction and thermal diffuse
scattering are hard to correct for). The model of Sears and Shelley 1991
is 5% below Bullard et al. at 293K. So the proposal stays as fitted to the
measured dispersion, unscaled. Scaling its msd by 2.4% (phonon energies
1.2% lower) would be within the 0.8% of the fit near H and the 0.8% systematic
error of Bullard et al. at 297K, and would change the Bragg cross sections
by 0.4% at 1 Aa: not done, as the entropy points the other way (proposal
1.2% too soft in its Debye temperature from the entropy at 298K). The
Debye temperatures from the msd show where the two differ: the measured
msd gives 335 to 338K from 297 to 572K (mean 336.0K, as the 336.5(7)K of
Bullard et al. with their correction for thermal expansion), the proposal
338.4K, so the low frequencies, which the msd weights most, are about 1%
too stiff.

Raj and Puri 1969 (Phys. Lett. 29A (1969) 510, not read), as quoted by
Bullard et al., calculated f(297K)=0.2977 from neutron phonon data, msd
0.002184 Aa^2, 0.4% above Bullard et al. and 9% above fit A.

![msd](results/plots/msd.svg)

Debye temperatures from the entropy of NIST-JANAF fall from 323K at 100K
to 318K at 298K and 307K at 1000K: the phonons soften on heating (the
proposal: 313.9K and 313.5K). Bullard et al. measure it directly: their
Debye temperature from the msd falls from 335.2K at 297K to 331.4K at 968K
(1.1%) and 327.3K at 1067K. So the measured msd rises 2.4% faster than
the harmonic curve of the proposal from 297 to 968K: at 968K it is 4.8%
above the proposal (4% estimated from the entropy), and
7.4% at 1067K, a point Bullard et al. left out of their fit (chi^2 rose
sharply). Bragg peaks of the proposal are therefore 2.2% too strong at 1
Aa and 4.1% at 0.6 Aa at 968K, 3.7% and 6.6% at 1067K (from the
temperature at which the proposal has the measured msd). Bullard et al.
remove most of this with a correction for thermal expansion (their eq. 9,
Fig. 6), which a fixed spectrum cannot follow.

![Debye temperatures](results/plots/debye.svg)

Heat capacity: from 10 to 300K the proposal is within 5.6% of the
recommended values (largest at 30 to 40K, where the measurements of
Clusius and Franzosini and of DeSorbo set them), within 1.7% above 100K.
Below 10K it is 3 to 5% low, within the 5% that White and Collocott
state. Cp - Cv is 0.15 J/(K mol) at 300K and 0.66 at 1000K (from their
Table 4), so above room temperature Cp rises above any harmonic Cv:

![Heat capacity](results/plots/heatcapacity.svg)

Trade-offs:

- Bragg intensities: the spectra fitted to measured phonons span 5% in
  the msd at 293K (fits A to C b), 0.9% in the Bragg cross section at 1
  Aa and 2.2% at 0.6 Aa. Fit C b uses all the measured phonons and the
  elastic constants and gives the largest msd of them, 2.3% below Bullard
  et al. at 297K (Bragg peaks 0.4% too strong at 1 Aa). Fit A is 7.6%
  below.
- Heat capacity and entropy: fit A matches the entropy best (within 0.6%
  from 100 to 298K) but has 17% too little heat capacity at 10K and the
  largest misfit near H. Fit C b is 3.2% high in entropy at 100K and 0.9%
  at 298K. Both are well within what matters for Bragg scattering.
- Anharmonicity: one harmonic spectrum of room temperature is used at all
  temperatures. The softening on heating is not followed: the measured
  msd is 4.8% above the proposal at 968K (2.3% at 297K).
  At low temperatures the Debye-Waller factor is set by zero point motion,
  where all fitted spectra agree within 2%.
- Inelastic scattering uses the incoherent approximation, though 65% of
  the scattering of W is coherent. It is 0.64 barn of 14.7 barn at 1 Aa
  and 0.09 barn beyond the Bragg cut-off (4.47 Aa), against 61 barn of
  absorption at 6 Aa, so its error hardly shows in any total.

So the proposal is fit C b (`output/W_sg229.ncmat`). Fit A
(`output/W_sg229_chen.ncmat`) would be the alternative with the best
entropy near room temperature, at 5% less msd (7 to 12% below Bullard et
al.).

DFPT: not done. The spectrum is fixed by the measured dispersion (fits
within 1% near H) and agrees with the msd of Bullard et al. within 1 to 3%
up to 669K: a harmonic PBE calculation would add nothing that decides.
Cost, for comparison: one atom per cell with semicore states, 6x6x6
q-grid, about 4 to 8 hours on 4 cores, as for Ba.

## Validation

Total cross sections of the candidates at 293.15K (polycrystal, faint
lines without Bragg scattering), and relative to the proposal:

![Cross sections](results/plots/xs.svg)

From 4 to 100 meV, Havens et al. 1947 scatter by up to 6% around the
proposal (median 1.006), Schmunk et al. 1960 by up to 8% (median 1.017).
From 0.1 to 1 eV both are 5 to 6% higher: the tails of the resonances of
the isotopes (the lowest at 4.15 eV) are not modelled. Below the Bragg
cut-off (4.1 meV) absorption is over 95% of the total. Knopf and
Waschkowski 1987: 0.93 of the proposal at 0.57 meV, 1.06 at 1.26 eV.
Mezentseva et al. 2006: 1.12 at 1.25 meV (no uncertainty given). These
test the absorption and free atom cross sections, not the phonons.

Delivered to ncrystal-datalib (`results/datalib/`): validation plots for
the proposal (total cross sections, heat capacity, entropy, msd, VDOS
without data, dispersion), with the force constants of Chen and
Brockhouse as a data file shown by default, and on request the curve of
NCrystal 4.4.6 and the Materials Project phonons. Literature data:
`white1984_w` and `janaf_w002_w_entropy` (evaluations, shown as
calculated), `bullard1991_w` (msd from the Mossbauer recoilless
fraction, 80 to 1067K), `butt1988_w`, `sears1991_w` (calculated),
`larose1976_w`,
and the branches `larose1976_w_bvk`, `chen1964_w_bvk` and
`materialsproject_mp91_w` (calculated). EXFOR 31581002 (Kim et al. 2003)
is not shown (uncertainties as large as the values). Checked with `ncdatalibtool check` in a copy of
ncrystal-datalib.

## Open issues

- Proposal (fit C b of Larose and Brockhouse 1976) or the curve of
  `results/`: for the maintainer (see Dynamics).
- Settled: the msd of the proposal is 2.3% below that of Bullard et al.
  1991 at 297K, and the B of Butt et al. 1988 is 6% above Bullard et al.,
  within its error. No paper is wanted.
- Only a few frequencies of the dispersion are printed. The full
  dispersion is in Fig. 1 of Larose and Brockhouse (not digitised) and in
  their deposited Table 1, which also lists the frequencies of Chen's
  thesis (S. H. Chen 1964, McMaster University, unpublished) used in fit
  C. Chen and Brockhouse 1964 (Solid State Commun. 2 (1964) 73,
  https://doi.org/10.1016/0038-1098(64)90043-2) is not held and not asked for: the msd of Bullard et al. decides. The comment
  of the dispersion plot says why these phonons are not shown. Higuera
  et al. 1985 measured W in the Ta-W system (not asked for).
- The heat capacity plot shows only evaluations (White and Collocott,
  NIST-JANAF). Measured values: Clusius and Franzosini 1959 (open access,
  but the publisher's site blocks automated downloads).
