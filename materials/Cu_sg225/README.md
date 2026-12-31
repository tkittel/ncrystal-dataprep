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
  298K right within 0.1%), the isotropic site.
- Data lines: unchanged. Cross sections and Bragg edges are unchanged.

Heat capacity and entropy are tested against the adiabatic calorimetry of
Stevens and Boerio-Goates 2004 (copper as a calorimetric reference,
uncertainty 0.2%), and the copper reference equation below 16K. The curve
of the file stays the best candidate: Cv 2.6 to 4.3% high from 2 to 60K
(phonons fitted at 298K, about 1% too soft when cold), entropy within 0.9%
in phonon energies from 50 to 390K. The phonons of
mp-30 are 2.7% too stiff at 298K by the entropy, and their msd is 10% below
the measured one.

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

| Data | T [K] | Nicklow 1967 (file) | mp-30 | Uncertainty |
|---|---|---|---|---|
| reference equation | 2 | +4.3% | -83% | 0.4% |
| reference equation | 4 | +4.2% | -27% | 0.4% |
| reference equation | 10 | +3.2% | +12.7% | 0.4% |
| Bissengaliyeva et al. | 6 to 16 | +3.8% | +9.9% | 26% |
| Dai et al. | 6 to 16 | +1.5% | +7.3% | 8.2% |
| Stevens and Boerio-Goates | 16 to 30 | +3.3% | +2.2% | 0.4% |
| Stevens and Boerio-Goates | 30 to 60 | +3.2% | -2.4% | 0.2% |
| Stevens and Boerio-Goates | 60 to 100 | +1.9% | -1.7% | 0.2% |
| Stevens and Boerio-Goates | 100 to 200 | +0.8% | -0.7% | 0.2% |
| Stevens and Boerio-Goates | 200 to 300 | +0.4% | -0.1% | 0.2% |
| Stevens and Boerio-Goates | 300 to 400 | +0.3% | +0.0% | 0.2% |

Entropy of Stevens and Boerio-Goates less gamma T: S/S(measured)-1 (with
its uncertainty for fully correlated errors of Cp), and the change of the
phonon energies it implies (positive: the measured energies are higher):

| T [K] | file S | file energies | mp-30 S | mp-30 energies | Uncertainty of S |
|---|---|---|---|---|---|
| 50 | +3.3% | +0.3% | -1.8% | -0.2% | 0.3% |
| 100 | +2.1% | +0.8% | -2.0% | -0.8% | 0.2% |
| 200 | +0.7% | +0.6% | -1.9% | -1.8% | 0.2% |
| 298.15 | -0.1% | -0.1% | -2.1% | -2.7% | 0.2% |
| 390 | -0.5% | -0.9% | -2.3% | -3.6% | 0.2% |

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
  to 200K 0.6 to 0.8% higher, and at 390K 0.9% lower (thermal softening).
  So one VDOS can not fit both ends, and the file fits where the material
  is mostly used. Above 200K Cv is 0.3 to 0.4% above the measured value,
  but it hardly depends on the phonon energies there (the file and mp-30
  differ by 0.5% in Cv but 2% in entropy).
- mp-30: its Cv is closer from 30 to 400K (by 0.1 to 0.8%), but on the
  other side (stiffer), and its entropy implies phonons 1.8 to 3.6% too
  stiff from 200 to 390K, beyond the uncertainty (0.2%). Its DOS has
  almost no modes below 1 meV (coarse mesh) and 8 to 20% more than the
  curve of the file at 2 to 4 meV, hence -27% at 4K and +13% at 10K. Its msd at 293K is 10%
  below the measured one.
- Neither curve agrees with the calorimetry within its uncertainty at all
  temperatures. The curve of the file is the better one where it matters
  (msd, entropy at room temperature), and stays.

Against NIST-JANAF less gamma T (`results/plots/thermo.svg`): Cv/Cp-1 of
the file +0.8% at 100K, -1.6% at 200K, -2.6% at 298K, and the entropy
implies phonon energies +0.9%, +0.6% and -0.2% from those of the file at
100, 200 and 298K, -2.9% at 600K where the phonons soften. Stevens and
Boerio-Goates are within 0.4% of NIST-JANAF in Cp and 0.2% in entropy from
100 to 298K.

## Validation

`results/plots/xs_exfor.svg`, `msd.svg`, `thermo.svg`, `calorimetry.svg`,
`vdos.svg`. On the
validation page: total cross sections of polycrystals (Kropff et al. 1977,
Havens et al. 1948, Skoy et al. 2002, Dilg and Mannhart 1974, Knorr 1966
by default, five more and the 77K curve on request), single crystals of
Harvey et al. 1982 against bragg=0, heat capacity from 2 to 150K against
Stevens and Boerio-Goates 2004 (from 16K) and Bissengaliyeva et al. 2011
(Dai et al. 2016 on request), entropy against Bissengaliyeva et al. (5 to
320K) and NIST-JANAF (to 800K), msd against Butt et al. 1988. The heat
capacity plot ends at 150K, where Cp - Cv (1.2%) becomes larger than the
difference between the file and mp-30 (1.5% at 140K, 1.2% at 160K): the
website compares Cv with Cp less gamma T only. mp-30 is not on the page
(no data file), its numbers are in the comments. The entropy of Stevens
and Boerio-Goates is not shown there, as it is integrated here, not
published: that of Bissengaliyeva et al. agrees with it within 0.1%. Palevsky 1955 below the Bragg cut-off at 100,
300 and 1008K (EXFOR 11782005, three temperatures in one subentry, 0.98,
0.99 and 0.92 of the file in triage) is left out.

## Open issues

- COD 5000216: `_journal_volume 359` should be 539 (NBS Circular 539, vol.
  I, 1953). For `UPSTREAM_ERRORS.md`.
