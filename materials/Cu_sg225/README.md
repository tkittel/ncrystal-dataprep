# Cu_sg225

Header only: the data lines of `results/Cu_sg225.ncmat` are those of
Cu_sg225.ncmat of NCrystal 4.4.6 (written with `matutils.with_header`).

## Summary

Changes against Cu_sg225.ncmat of NCrystal 4.4.6:

- **Header**: title with "cubic, SG-225 / Fm-3m", phase range 0 to 1358K
  (NIST-JANAF Cu-001), the structure source cited once (COD 9008468,
  Wyckoff 1963, which is AMCSD 0011145), compatible COD entries 5000216
  (Swanson and Tatge 1953) and 9013014 (Suh et al. 1988) and Materials
  Project mp-30, full author list of Nicklow et al. 1967 and what its
  Fig. 4 is (a calculation from force constants fitted to phonons at
  298K), the msd against the measured value, the entropy check against
  NIST-JANAF, the known problem of the curve (Cv 2.6 to 4.3% above the
  calorimetry of Stevens and Boerio-Goates 2004 and the copper reference
  equation from 2 to 60K, phonons about 1% too soft when cold, entropy at
  298K right within 0.1%), the isotropic site. Now also the spectrum of
  the force constants that Nicklow et al. fitted at 49K (heat capacity
  within 0.6% from 30 to 100K, phonons 1.2% too stiff at 298K).
- Data lines: unchanged. Cross sections and Bragg edges are unchanged.
- Candidate `output/Cu_sg225_nicklow49K.ncmat`: the VDOS of the force
  constants of Nicklow et al. 1967 fitted at 49K (Table II), built with
  `ncdataprep.bvk`, an extra data file on the validation page with a
  dispersion plot. Not proposed, question in `open.json`.

Heat capacity and entropy are tested against the adiabatic calorimetry of
Stevens and Boerio-Goates 2004 (copper as a calorimetric reference,
uncertainty 0.2%), and the copper reference equation below 16K. The curve
of the file stays the best candidate: Cv 2.6 to 4.3% high from 2 to 60K
(phonons fitted at 298K, about 1% too soft when cold), entropy within 1.3%
in phonon energies from 50 to 390K. The phonons of
mp-30 are 2.9% too stiff at 298K by the entropy, and their msd is 10% below
the measured one. The spectrum of the force constants fitted at 49K by
Nicklow et al. fixes the low temperatures (Cv within 0.6% from 30 to 100K,
2.7% low at most from 2 to 30K) but is 1.2% too stiff at 298K and gives a
msd 7.5% below the measured one, against 5.0% for the file.

## Review of the existing file

- Cell a=3.61496 Aa, density 8.935 g/cm3: agrees with COD 5000216 (3.615
  Aa) and 9013014 (3.613 Aa at 293K), Bragg cross sections within 0.1%
  (`results/plots/structures.svg`). mp-30 (PBE) is 1.0% smaller. No quick
  fix needed.
- Fig. 4 of Nicklow et al. 1967 shows g(nu) calculated from sixth
  neighbour axially symmetric force constant models fitted at 49 and 298K,
  not a measured DOS. The header says the 298K curve was digitised.
- Triage gave the mp-30 msd at 293.15K as 0.006744 Aa^2 (file 1.6% above).
  Recomputed from the fetched DOS, both with NCrystal and directly from
  the DOS: 0.006492 Aa^2, so the file is 5.6% above mp-30 (and 5.0% below
  Butt et al. 1988). The other triage claims hold.
- COD 5000216 gives the NBS Circular 539 as volume 359 (misprint, see
  Open issues).

## Sources

- COD 9008468, 5000216, 9013014 (CC0), mp-30 structure and phonons (CC BY
  4.0), NIST-JANAF table Cu-001, EXFOR subentries in `scripts/fetch.py`.
- R. M. Nicklow, G. Gilat, H. G. Smith, L. J. Raubenheimer and M. K.
  Wilkinson, Phys. Rev. 164 (1967) 922,
  https://doi.org/10.1103/PhysRev.164.922: source of the VDOS (Fig. 4).
  Phonons measured at 49K with their errors, and the changes to 298K
  (Table I, p. 925, 71 rows), and the sixth neighbour axially symmetric
  force constants fitted at 49 and 298K (Table II, p. 926), transcribed
  into `input/nicklow1967_table*.csv` (rows checked against the pages).
  The printed constants satisfy the restrictions of the model within 1
  dyn/cm (0.6 at 5(310) alpha3). No lattice parameter is printed, none is
  needed for the frequencies.
- A. P. Miiller and B. N. Brockhouse, "Crystal dynamics and electronic
  specific heats of palladium and copper", Can. J. Phys. 49 (1971) 704,
  https://doi.org/10.1139/p71-087: phonons of Cu at 296, 473 and 673K
  (Table 4, p. 710), mean frequency ratio G(49K) = 1.0133 against 296K from
  the data of Nicklow et al. (Table 8, p. 716), harmonic and total lattice
  heat capacities from their spectrum at 296K (Table 10, p. 718), and the
  elastic constants and lattice constants used (Table 1, p. 706),
  transcribed into `input/miiller1971_table*.csv` (rows checked against
  the pages). [00z]T z=0.4 at 673K is printed 1.48(3), the value at z=0.2
  (3.02 at 296K, 2.98 at 473K): a misprint, kept as printed with a flag
  and left out. Table 8 gives 53 ratios at 673K for 40 points of Table 4.
- G. K. White and S. J. Collocott, J. Phys. Chem. Ref. Data 13 (1984)
  1251, https://doi.org/10.1063/1.555728 (free NIST reprint): the copper
  reference equation of Osborne et al. 1967 (Eq. (1), 1 to 25K, standard
  deviation 0.4%), with the electronic coefficient 0.69434 mJ/(K^2 mol)
  (A1), used to remove gamma T, and Cp - Cv from the measured expansion and
  bulk modulus (Table 2).
- R. Stevens and J. Boerio-Goates, J. Chem. Thermodyn. 36 (2004) 857,
  https://doi.org/10.1016/j.jct.2004.06.008: Cp of 99.999% Cu by adiabatic
  calorimetry, 6.56 to 397.62K (113 points), from the ThermoML archive of
  NIST TRC. The abstract states agreement with Martin and with Robie et al.
  within 0.1% from 100 to 300K and 0.5% below 100K, and errors of up to 1%
  in the older compilations (CODATA). NIST TRC gives an
  expanded uncertainty (95%) of 0.2% from 30K, 0.4% at 16 to 30K. The paper
  itself is not held.
- M. R. Bissengaliyeva, D. B. Gogol, S. T. Taymasova and N. S.
  Bekturganov, J. Chem. Eng. Data 56 (2011) 195,
  https://doi.org/10.1021/je100658y: Cp of 99.995% Cu by adiabatic
  calorimetry, 4.34 to 323.56K (293 points), and smoothed entropies, from
  the ThermoML archive.
- R. Dai, S. Zhang, N. Yin, Z.-C. Tan and Q. Shi, J. Chem. Thermodyn. 92
  (2016) 60, https://doi.org/10.1016/j.jct.2015.08.031: Cp of 99.9999% Cu
  by relaxation calorimetry, 1.93 to 398.65K (80 points, uncertainty 4 to
  7%), from the ThermoML archive.
- Not used: the ThermoML archive also has copper from Blokhin et al. 2006
  (https://doi.org/10.1021/je060094d, 6 to 368K) and Lang et al. 2006
  (https://doi.org/10.1016/j.jct.2006.03.016, 14 to 348K), both with
  uncertainties of 1.2 to 1.4% from 100K (NIST TRC), which add nothing to
  Stevens and Boerio-Goates.
- N. M. Butt et al., Acta Cryst. A44 (1988) 396,
  https://doi.org/10.1107/S0108767387011929: B=0.57(1) Aa^2 at 293K.
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model B (Table 1).

## Structure

One site, Cu on 4a with site symmetry m-3m: isotropic by symmetry, no
uij. Unchanged.

## Dynamics

Candidates: the curve of the file (Nicklow et al. 1967, force constants
fitted to the phonons measured at 298K) and the phonon DOS of mp-30 (DFT).
The folder has no other curve. At 293.15K: msd of the file 0.006855 Aa^2,
5.0% below Butt et al. (2.9 standard deviations), 2.6% below the Sears and
Shelley model, 5.6% above mp-30 (so mp-30 is 10% below Butt et al.).

### Force constants of Nicklow et al. 1967

The curve of the file is Fig. 4 of Nicklow et al., the spectrum of their
force constants fitted at 298K. Table II also gives those fitted at 49K.
Both models are computed here with `ncdataprep.bvk` (jittered 128^3
mesh, `scripts/produce.py`), the one at 49K as the candidate
`output/Cu_sg225_nicklow49K.ncmat`. The sign convention (springs) and the
components were checked by the branches against the measured phonons:

![Phonon dispersion](results/plots/dispersion.svg)

Branches against the measured phonons, rms of calculated/measured-1. The
phonons of Nicklow et al. at 298K are those at 49K less the printed
changes. One misprint of Miiller and Brockhouse is left out.

| model | data | points | rms | mean | worst branch |
| --- | --- | --- | --- | --- | --- |
| 49K | Nicklow et al. 49K | 71 | 1.2% | -0.0% | T [zzz] 2.0% |
| 49K | Nicklow et al. 298K | 68 | 2.0% | +1.2% | T [zzz] 4.3% |
| 49K | Miiller and Brockhouse 296K | 36 | 2.3% | +1.9% | T [zzz] 3.1% |
| 298K | Nicklow et al. 49K | 71 | 1.8% | -1.1% | L [zz0] 2.6% |
| 298K | Nicklow et al. 298K | 68 | 1.2% | +0.2% | T [zzz] 1.9% |
| 298K | Miiller and Brockhouse 296K | 36 | 1.4% | +0.8% | L [00z] 2.1% |
| 298K | Miiller and Brockhouse 473K | 36 | 2.9% | +2.6% | Lambda 3.8% |
| 298K | Miiller and Brockhouse 673K | 40 | 5.2% | +4.8% | Lambda 7.2% |

The phonons at 49K are 1.35% above those at 298K on average (Table I, 68
pairs), as Table 8 of Miiller and Brockhouse gives (G = 1.0133). The mean
energies of the two spectra differ by 0.8% (20.38 and 20.22 meV), as the
low modes change most (3 to 4%, p. 925 of Nicklow et al.).

Spectra (entropy of the file against that of each model, and the change
of the phonon energies it implies, positive where the model is stiffer
than the file):

| | file | model 298K | model 49K (candidate) |
| --- | --- | --- | --- |
| Debye temperature at 0K (E^2 law at the first point) | 339.6K | 332.8K | 346.3K |
| mean energy (meV) | 20.17 | 20.22 | 20.38 |
| S/S-1 of the file at 10K | | -4.2% | +5.4% |
| at 30K | | -0.5% | +4.8% |
| at 100K | | +0.3% | +1.9% |
| at 298K | | +0.1% | +0.8% |
| energies from S, 50K | | +0.1% | +1.3% |
| energies from S, 298K | | +0.2% | +1.1% |
| msd at 293.15K (Aa^2) | 0.006855 | 0.006876 | 0.006677 |

The digitised curve is the spectrum of the 298K model within 0.3% in
entropy from 30 to 298K. Below 5.8 meV, the start of the digitised curve,
NCrystal extends it as E^2, with fewer modes at the lowest energies than
the model: its Debye temperature at 0K is 6.8K higher. The 49K model has a Debye temperature at 0K of 346K,
against 344.5K from the copper reference equation (A3 = 0.047548 mJ/(K^4
mol), White and Collocott 1984).

### Heat capacity and entropy

Measured Cp as the harmonic Cv of the lattice: Cv = Cp - A Cp^2 T - gamma
T. Cp - Cv = A Cp^2 T is the Nernst-Lindemann form, with A = 3.9e-6 mol/J
from Table 2 of White and Collocott 1984 (3.8e-6 to 4.0e-6 from 100 to
500K, from the measured expansion and bulk modulus): 0.2% of Cp at 60K,
1.2% at 150K, 2.9% at 300K. Its uncertainty (about 3% of Cp - Cv, under 0.1%
of Cv) and that of gamma (1%) are small against the differences below.

The 10 points of Stevens and Boerio-Goates below 16K (6.56 to 14.81K) are
left out: they are 1 to 28% above the copper reference equation, which
Bissengaliyeva et al. and Dai et al. follow within about 2%, and the
uncertainties of NIST TRC (0.4 to 0.9%) do not cover this. Below 16K the reference equation is the test, the two
other sets a check. Their uncertainties (NIST TRC) are large there, 26% and
8% on average at 6 to 16K, once gamma T (29% of Cp at 6K, 78% at 2K) is
removed. Dai et al. below 6K add nothing: the lattice part is known there
only to 10 to 30%.

The entropy of Stevens and Boerio-Goates is their Cp integrated (Cp/T
trapezoids) from 16.17K, with the reference equation below (0.08 J/(K mol)).
It agrees with the smoothed entropy of Bissengaliyeva et al. within 0.1%
from 50 to 298K.

Cv/Cv(measured)-1, mean over the points of each range, and the
uncertainty of the measurement (95%):

| Data | T [K] | Nicklow 1967 (file) | mp-30 | Nicklow 49K model | Nicklow 298K model | Uncertainty |
|---|---|---|---|---|---|---|
| reference equation | 2 | +4.3% | -83% | +0.5% | +11.9% | 0.4% |
| reference equation | 4 | +4.2% | -27% | -0.6% | +10.3% | 0.4% |
| reference equation | 10 | +3.2% | +12.7% | -2.3% | +6.8% | 0.4% |
| reference equation | 15 | +2.8% | +9.5% | -2.7% | +4.7% | 0.4% |
| reference equation | 25 | +2.6% | -1.5% | -1.9% | +2.7% | 0.4% |
| Bissengaliyeva et al. | 6 to 16 | +3.8% | +9.9% | -1.7% | +7.5% | 26% |
| Dai et al. | 6 to 16 | +1.5% | +7.3% | -3.8% | +5.0% | 8.2% |
| Stevens and Boerio-Goates | 16 to 30 | +3.3% | +2.2% | -1.6% | +3.9% | 0.4% |
| Stevens and Boerio-Goates | 30 to 60 | +3.2% | -2.4% | +0.5% | +2.8% | 0.2% |
| Stevens and Boerio-Goates | 60 to 100 | +1.9% | -1.7% | +0.6% | +1.6% | 0.2% |
| Stevens and Boerio-Goates | 100 to 200 | +0.8% | -0.7% | +0.3% | +0.7% | 0.2% |
| Stevens and Boerio-Goates | 200 to 300 | +0.4% | -0.1% | +0.3% | +0.4% | 0.2% |
| Stevens and Boerio-Goates | 300 to 400 | +0.3% | +0.0% | +0.3% | +0.3% | 0.2% |

Entropy of Stevens and Boerio-Goates less gamma T: S/S(measured)-1 (with
its uncertainty for fully correlated errors of Cp), and the change of the
phonon energies it implies (positive: the measured energies are higher):

| T [K] | file S | file energies | mp-30 S | mp-30 energies | 49K model S | 49K model energies | Uncertainty of S |
|---|---|---|---|---|---|---|---|
| 50 | +3.3% | +1.2% | -1.8% | -0.7% | -0.2% | -0.1% | 0.3% |
| 100 | +2.1% | +1.3% | -2.0% | -1.3% | +0.2% | +0.1% | 0.2% |
| 200 | +0.7% | +0.7% | -1.9% | -2.0% | -0.4% | -0.4% | 0.2% |
| 298.15 | -0.1% | -0.1% | -2.1% | -2.9% | -0.9% | -1.2% | 0.2% |
| 390 | -0.5% | -0.9% | -2.3% | -3.7% | -1.2% | -2.0% | 0.2% |

(`results/plots/calorimetry.svg`, the numbers are printed by
`scripts/plots.py`.)

What it means:

- The file: Cv is above the measured value (and above Cp, as Cp - Cv is
  under 0.2% below 60K) by 2.6 to 4.3% from 2 to 60K, far beyond the
  uncertainties: the excess is a lower bound of its error there. This is
  what phonons about 1% too soft give (Cv goes as the inverse cube of the
  phonon energies when cold), as expected for a curve from force constants
  fitted at 298K: the low-energy density is 4% above the T^3 limit of the
  reference equation (Debye temperature 344.5K). Near room temperature the
  entropy implies phonon energies within 0.1% of those of the file, at 100
  to 200K 0.7 to 1.3% higher, and at 390K 0.9% lower (thermal softening).
  So one VDOS can not fit both ends, and the file fits where the material
  is mostly used. Above 200K Cv is 0.3 to 0.4% above the measured value,
  but it hardly depends on the phonon energies there (the file and mp-30
  differ by 0.5% in Cv but 2% in entropy).
- mp-30: its Cv is closer from 30 to 400K (by 0.1 to 0.8%), but on the
  other side (stiffer), and its entropy implies phonons 2.0 to 3.7% too
  stiff from 200 to 390K, beyond the uncertainty (0.2%). Its DOS has
  almost no modes below 1 meV (coarse mesh) and 8 to 20% more than the
  curve of the file at 2 to 4 meV, hence -27% at 4K and +13% at 10K. Its msd at 293K is 10%
  below the measured one.
- The 49K model of Nicklow et al.: Cv within 0.6% from 30 to 400K (0.3%
  above 100K, as for the file, where Cv hardly depends on the energies),
  1.6% low at 16 to 30K, +0.5% at 2K and 0.6 to 2.7% below the reference
  equation from 4 to 25K (phonons about 0.5% too stiff there), and the
  entropy right within 0.1% in energies at 50 and 100K. At room temperature
  its phonons are 1.2% too stiff (entropy at 298K), and its msd at 293K is
  7.5% below Butt et al. (4.3 standard deviations), against 5.0% for the
  file. It is what the file is at 298K: the phonons of copper soften by
  about 1.3% from 49 to 298K, and one VDOS can only be right at one end.
- The 298K model, computed from Table II, has the excess of the file from
  30 to 400K. Below 30K it is 3 to 12% high, more than the file, whose
  curve is extended as E^2 below 5.8 meV.
- Neither curve agrees with the calorimetry within its uncertainty at all
  temperatures. The curve of the file is the better one where it matters
  (msd, entropy at room temperature), and stays. The 49K model is the
  better one below 100K. Question in `open.json`.

Cp - Cv: Table 10 of Miiller and Brockhouse (C_l - C_h from their spectrum
at 296K and an anharmonic model) gives 0.33% of C_h at 60K, 0.90% at 100K,
2.15% at 200K and 3.28% at 300K, against 0.20%, 0.63%, 1.80% and 2.96%
from the measured expansion and bulk modulus (White and Collocott 1984),
which stay. Their C_h is 2.4 to 2.6% below the Cv of the file at 30 to
50K and within 0.4% from 200K.

Against NIST-JANAF less gamma T (`results/plots/thermo.svg`): Cv/Cp-1 of
the file +0.8% at 100K, -1.6% at 200K, -2.6% at 298K, and the entropy
implies phonon energies +1.4%, +0.6% and -0.2% from those of the file at
100, 200 and 298K, -2.9% at 600K where the phonons soften. Stevens and
Boerio-Goates are within 0.4% of NIST-JANAF in Cp and 0.2% in entropy from
100 to 298K.

## Validation

`results/plots/xs_exfor.svg`, `msd.svg`, `thermo.svg`, `calorimetry.svg`,
`vdos.svg`, `dispersion.svg`. On the
validation page: total cross sections of polycrystals (Kropff et al. 1977,
Skoy et al. 2002, Dilg and Mannhart 1974, Knorr 1966 by default, six more
and the 77K curve on request), single crystals of Harvey et al. 1982
against bragg=0 (EXFOR 13733006, its digitised figure 13733007 on request), heat capacity from 2 to 150K against
Stevens and Boerio-Goates 2004 (from 16K) and Bissengaliyeva et al. 2011
(Dai et al. 2016 on request), entropy against Bissengaliyeva et al. (5 to
320K) and NIST-JANAF (to 800K), msd against Butt et al. 1988, phonon
dispersion of Nicklow et al. 1967 (49K, 298K on request) and of Miiller
and Brockhouse 1971 (296K, 473 and 673K on request) with the branches of
the 298K model (that of the file) and of the 49K model, and the 49K
candidate as an extra data file. The heat
capacity plot ends at 150K, where Cp - Cv (1.2%) becomes larger than the
difference between the file and mp-30 (1.5% at 140K, 1.2% at 160K): the
website compares Cv with Cp less gamma T only. mp-30 is not on the page
(no data file), its numbers are in the comments. The entropy of Stevens
and Boerio-Goates is not shown there, as it is integrated here, not
published: that of Bissengaliyeva et al. agrees with it within 0.1%. Palevsky 1955 below the Bragg cut-off at 100,
300 and 1008K (EXFOR 11782005, three temperatures in one subentry, 0.98,
0.99 and 0.92 of the file in triage) is left out.

## Open issues

- One VDOS for all temperatures: the file (298K) has Cv 3% high below
  60K, the 49K model of Nicklow et al. has phonons 1.2% too stiff and the
  msd 7.5% low at room temperature. Question in `open.json`.

- COD 5000216: `_journal_volume 359` should be 539 (NBS Circular 539, vol.
  I, 1953). For `UPSTREAM_ERRORS.md`.
