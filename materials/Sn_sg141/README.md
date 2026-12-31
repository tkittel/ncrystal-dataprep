# Sn_sg141

## Summary

- **Data file** (`results/Sn_sg141.ncmat`): the file of NCrystal 4.4.6
  with the cell in Aa (a quick fix) and the header brought up to date. Cell
  a=5.83146, c=3.18129 Aa (Straumanis 1949, 25C, COD 9012005) instead of
  5.8197, 3.17488, which are the same measurement in kX units (factor
  1.00202), from COD 9008570 (Wyckoff 1963). Density from 7.331 to 7.287
  g/cm3, Bragg edges 0.2% longer in wavelength (first edge (200) from 5.820
  to 5.832 Aa). VDOS curve (Brovman and Kagan 1966, digitised) and data
  lines kept, its known problems stated in the header.
- **Proposed, not applied:** the VDOS and the shape of the displacements
  (uij, U33/U11=1.13) from phonopy with the force constants of the
  Materials Project (mp-84), in `output/Sn_sg141.ncmat`. Heat capacity
  within 1.8% of the measured one (Corruccini and Gniewek 1960) from 15 to
  80K, entropy within 0.5% from 40 to 110K, 1.7% below CODATA at 298K
  (phonon energies 3.5% too high, as the phonons of tin soften on
  heating). msd at 293K 0.0199 Aa^2. A decision for the maintainer (Open
  issues).
- The curve of NCrystal 4.4.6 is too soft: its heat capacity is 65% above
  the measured one at 10K, 38% at 15K and 14% at 30K, its entropy 3.9%
  above CODATA at 298K (phonon energies 7.8% too low). Its msd at 293K
  (0.0260 Aa^2) is 31% above the proposal: Bragg cross sections at 293K
  24% lower at 0.8 Aa, 15% at 1.5 Aa.
- No candidate agrees with all measurements within their uncertainties.
  The proposal has too many modes below about 2 meV: its sound velocities
  give a Debye temperature of 135K at 0K, against 195(2)K from the heat
  capacity, so its heat capacity is 49% too high at 6K. Modes below 2 meV
  carry 18% of its msd at 293K, while the entropy at 298K points to an msd
  7% larger. The two act in opposite directions, so the msd at room
  temperature is uncertain by several percent.
- Total cross sections cannot tell the candidates apart (inelastic
  scattering is 2.2 barn of 5.2 at 1.5 Aa). Below the Bragg cut-off three
  of four data sets are 12 to 18% below either candidate (Validation).

## Review of the existing file

The file of NCrystal 4.4.6 cites AMCSD 0011248 and Wyckoff, Crystal
Structures vol. 1 (1963) via COD 9008570, with a=5.8197 and c=3.17488.
These are the values of M. E. Straumanis, J. Appl. Phys. 20, 726 (1949) in
kX units: 5.83146/1.00202=5.81970 and 3.18129/1.00202=3.17488. COD 9012005
(the same paper) states this in its changelog (2018: cell converted from
kX, c and space group fixed). All other measurements agree with the
converted cell:

| Source | T | a [Aa] | c [Aa] | c/a |
| --- | --- | --- | --- | --- |
| COD 9008570 (Wyckoff 1963, NCrystal 4.4.6) | | 5.8197 | 3.17488 | 0.5455 |
| COD 9012005 (Straumanis 1949, Sn_sg141.ncmat) | 25C | 5.83146 | 3.18129 | 0.5455 |
| COD 1534488 (Lee and Raynor 1954) | | 5.8317 | 3.1813 | 0.5455 |
| COD 7040217 (Allison et al. 2016, neutron powder) | 298K | 5.8323(6) | 3.1823(6) | 0.5456 |
| COD 7222460 (Oehl et al. 2015) | | 5.8393(7) | 3.1876(4) | 0.5459 |
| mp-84 (Materials Project, structure) | | 5.880 | 3.199 | 0.5440 |
| mp-84 (phonon calculation) | | 5.837 | 3.155 | 0.5406 |

The header of NCrystal 4.4.6 names neither a temperature nor a phase
range. White tin is the stable form from 286K (13C, below which grey tin,
alpha-Sn, is stable) up to the melting point 505K. The transformation is
so slow that beta-Sn is usually found at lower temperatures as well, so
the file is still used there. Both headers say so. The VDOS paragraph of
NCrystal 4.4.6 names only three of the six authors of Barla et al.
(2000), and the curve is not their measurement but the calculation shown
with it (Brovman and Kagan 1966). The Materials Project entry (mp-84) was
not cited.

## Sources

- COD 9012005, 9008570, 1534488, 7040217, 7222460 (CC0), mp-84 structure,
  phonon DOS and force constants (CC BY 4.0, Materials Project, method
  pheasy). phonondb has no entry for Sn.
- Heat capacity of white tin in the normal state from 4 to 300K: R. J.
  Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Table 4,
  https://doi.org/10.6028/NBS.MONO.21 (free from NIST), smoothed from
  Corak and Satterthwaite 1956, Goodman 1957, Keesom and van den Ende
  1932, Lange 1924 and Rodebush 1923 (accuracy at best 1% up to 20K and
  0.2% above 40K). Transcribed into `scripts/fetch.py` from the text layer
  of the scan, checked against the page image. The enthalpies of the table
  match trapezoids of its Cp within the rounding of the enthalpies (0.1
  J/g, up to 1.6% at 300K) above 20K, and below 20K the enthalpy steps
  are up to 7% smaller than the trapezoids, as expected for a convex Cp. Their Table 3 gives the
  Debye temperature of the T^3 term at 0K, 195(2)K, and gamma 1.75
  mJ/(K^2 mol).
- R. J. Corruccini and J. J. Gniewek, "Thermal expansion of technical
  solids at low temperatures", NBS Monograph 29 (1961),
  https://doi.org/10.6028/NBS.MONO.29: Table 2.1 (p. 8), mean linear
  expansion coefficient of white tin from 100 to 300K (data of Erfling
  1939), for Cp - Cv.
- H. Tatsumi, A. M. Ito, A. Takayama and H. Nishikawa, "Comparison of
  elastic constants and surface energies of beta-Sn from density
  functional theory, universal machine learning potential, and empirical
  potentials", Modelling Simul. Mater. Sci. Eng. 34 (2026) 065007,
  https://doi.org/10.1088/1361-651X/ae9568 (open access): Table 2 (p. 6)
  quotes the measured elastic constants of Rayne and Chandrasekhar 1960,
  C11 72.3, C12 59.4, C13 35.8 and C33 88.4 GPa: Reuss bulk modulus 54.9
  GPa, for Cp - Cv.
- CODATA key values (Cox, Wagman and Medvedev 1989): S(298.15K)=51.18(8)
  J/(K mol) for white tin. The entropy integrated from the Cp of
  Corruccini and Gniewek is 51.40 (+0.43%). No NIST-JANAF table exists for
  Sn.
- Electronic heat capacity coefficient 1.80 mJ/(K^2 mol): C. A. Bryant and
  P. H. Keesom, Phys. Rev. 123, 491 (1961),
  https://doi.org/10.1103/PhysRev.123.491 (abstract). Range 1.75 to 1.85
  in the validation plots.
- Phonon spectrum of a beta-Sn foil measured by nuclear inelastic
  scattering of 119Sn at 110K: K. Houben et al., Phys. Rev. B 100, 075408
  (2019), https://doi.org/10.1103/PhysRevB.100.075408 (open access copy at
  the University of Antwerp). Table IV gives its entropy, heat capacity,
  Lamb-Mossbauer factor, msd and mean force constant, the spectrum itself
  is only in a figure.
- Mossbauer anisotropy f(001)/f(100)=0.65(2) at zero pressure: A. A.
  Opalenko and A. A. Kornilova, Phys. Status Solidi B 150, 25 (1988),
  https://doi.org/10.1002/pssb.2221500104 (abstract).
- Debye temperature 161K of large-grained beta-Sn (X-ray, 77 and 293K):
  L. B. Hong, C. C. Ahn and B. Fultz, J. Mater. Res. 10, 2408 (1995),
  https://doi.org/10.1557/JMR.1995.2408 (abstract).
- EXFOR total cross sections (`scripts/fetch.py`): 30592002 (Mayer et al.
  1981, 20C), 11355003 and 11355004 (Palevsky 1954, 298 and 478K),
  11795003 (Havens et al. 1948), 41323007 (Zhitarev et al. 1981, 22C),
  22451016 (Knopf et al. 1997). Searched in the EXFOR JSON: targets
  `50-SN-(0|NAT)?(` below 1 eV (9 subentries), all `50-SN-` targets
  without process filter (182) and `TIN|SN` in any field (411). The
  others are isotopes, capture or resonance data. No inelastic spectra of
  white tin in EXFOR.
- Searched in OpenAlex for measured displacements, Debye-Waller factors,
  recoilless fractions and phonon spectra of beta-Sn. Not read (no open
  access copy): Barla et al. 2000 (measured phonon spectrum), the
  Mossbauer recoilless fraction of beta-Sn from 1.3 to 370K (Phys. Rev.
  139, A185 (1965)), the Debye-Waller factor of white tin and its
  anisotropy (Phys. Rev. 131, 529 (1963)), and the phonon dispersion of
  Price 1967 and Price and Rowe 1969.

## Structure

COD 9012005: Sn on 4a of I4_1/amd, origin choice 1 (`141:1`), as in the
file of NCrystal 4.4.6. The Bragg cross sections are those of the other
measurements, and NCrystal 4.4.6 is off by the kX factor:

![Structures compared](results/plots/structures.svg)

**uij** (proposed file only, Aa^2, CIF convention, before NCrystal scales
them to the msd of the VDOS): site symmetry -4m2 allows U11=U22 and U33.
From phonopy at 293K (conventional cell of the calculation, mesh with 120
Aa length, `scripts/phonons.py`): U11=0.01850, U33=0.02084 (U33/U11=1.126).
The ratio converges slowly with the mesh (1.20 at length 40, 1.16 at 80,
1.13 at 120). These values are about 2% low, as modes below 0.05 THz are
left out on this mesh, but their ratio is that of the converged ones (U11
about 0.0189, U33 0.02129). No measured uij were found: the neutron
refinement of COD 7040217 has Uiso=0 (not refined). The Mossbauer
anisotropy f(001)/f(100)=0.65 (Opalenko and Kornilova 1988, 23.88 keV)
gives U33-U11=0.0029 Aa^2, the phonons 0.0023. The effect of the uij on
Bragg scattering is small:

![uij compared](results/plots/uij.svg)

`check_uij` in `scripts/plots.py` compares the structure factors of
NCrystal with an independent sum over the 4 atoms of the cell: they agree
to 3e-15 (relative).

## Dynamics

Candidates:

- NCrystal 4.4.6: digitised by T. Kittelmann from Fig. 4 of Barla et al.,
  Phys. Rev. B 61, R14881 (2000). It is the calculation of Brovman and
  Kagan (1966), not the measured DOS of that paper. Mean energy 9.63 meV.
- Proposed: phonopy with the force constants of mp-84 (DFT, pheasy, no
  imaginary modes). It agrees with the DOS tabulated by the Materials
  Project (mean energies 10.64 and 10.63 meV):

![VDOS](results/plots/vdos.svg)

**Heat capacity** (harmonic Cv against Cp - gamma T of Corruccini and
Gniewek):

| T [K] | 6 | 8 | 10 | 15 | 20 | 30 | 50 | 80 | 100 | 200 | 300 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | +149% | +77% | +65% | +38% | +25% | +14% | +7.6% | +2.3% | -0.4% | -3.4% | -4.7% |
| proposed | +49% | +8.7% | +7.3% | +1.8% | -0.4% | -1.6% | 0.0% | -1.1% | -2.6% | -4.0% | -4.9% |

Where Cv exceeds the measured Cp it is wrong by at least the excess: the
curve of NCrystal 4.4.6 has far too many low energy modes. Above 80K
both fall below the measurements, as Cp rises above Cv and the phonons
soften: Cp - gamma T reaches 3R, the limit of any harmonic Cv, at 200K
(0.10 J/(K mol) above it) and is 0.87 J/(K mol) above it at 300K.
Cp - Cv = T V beta^2 K (expansion of NBS Monograph 29, Reuss bulk modulus
54.9 GPa from the elastic constants of Rayne and Chandrasekhar 1960) is
0.9% of Cp - gamma T at 100K, 1.5% at 150K and 2.2% at 200K: from 150K
it exceeds the difference between the candidates (1.1% at 150K). Below
10K the proposal is also too high: its sound velocities (phonopy at
q=0.002 1/Aa in 4000 directions) give a Debye temperature at 0K of 135K,
against 195(2)K from the T^3 term of the heat capacity. Its VDOS at 1 to 2
meV gives the same (132K), so this is not the E^2 extrapolation of NCrystal
below 2 meV: the DFT has about (195/135)^3=3 times too many acoustic modes
at the lowest energies, possibly because the force constants of a 54-atom
supercell miss long-range interactions.

![Heat capacity](results/plots/heatcapacity.svg)

**Entropy**: Debye temperatures from the entropy
(`compare.debye_from_entropy`) of the candidates, and of the entropy
integrated from the Cp of Corruccini and Gniewek (gamma T removed). The
proposal matches the measurement within 1K from 30 to 100K (entropy
within 0.5% from 40 to 110K), and is 2.1% below it at 298K (Debye
temperatures 155 and 148K) as the measured phonons soften on heating. The
curve of NCrystal 4.4.6 is 15K too low above 30K:

![Debye temperatures](results/plots/debye.svg)

Against CODATA at 298.15K (gamma T removed, 50.64 J/(K mol)):

| | S harmonic [J/(K mol)] | entropy | energies from S | msd 298K | scaled to S |
| --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | 52.59 | +3.9% | +7.8% | 0.0265 | 0.0226 Aa^2 |
| proposed | 49.77 | -1.7% | -3.5% | 0.0203 | 0.0217 Aa^2 |

(Debye temperature from the entropy of CODATA: 149K.) Anharmonicity is
large in tin, so a harmonic curve from 0K DFT is expected to be somewhat
stiff at room temperature. Scaling all energies would spoil the agreement
from 15 to 110K, so the proposal is not scaled.

**msd**: no measured msd of white tin was found that tests the candidates
reliably:

- Houben et al. 2019 (nuclear inelastic scattering, foil, 110K): msd
  0.0061(3) Aa^2, 27% below the proposal (NCrystal 4.4.6: 64% above it).
  Their spectrum lacks low energy modes, which carry much of the msd (18%
  of the msd of the proposal at 293K comes from modes below 2 meV, 28%
  from below 3 meV): its entropy, 2.9(1) kB, is 8.3% below that of the
  measured heat capacity at 110K (3.16 kB), which the proposal matches
  (3.14 kB). Its mean force constant, 69(3) N/m, is above both candidates
  (60 and 50 N/m). So it is shown, but does not decide.
- Hong et al. 1995 (X-ray, from the abstract): Debye temperature 161K,
  msd 0.0140 Aa^2 at 293K, 30% below the proposal. Without the paper it is
  not known how extinction, which lowers refined displacements in large
  grains, was treated.
- From the entropy at 298K: 0.0217 Aa^2 at 298K for the proposal scaled
  (+7%). The excess of low energy modes acts the other way.

![msd](results/plots/msd.svg)

VDOS per axis (a-b plane and c axis, from the eigenvalues of the phonopy
displacements, for a future format):

![VDOS per axis](results/plots/vdos_axes.svg)

## Validation

Total cross sections (per atom), data over model (proposal, NCrystal
4.4.6 in brackets where different):

| Data | below Bragg cut-off (2.4 meV) | 2.4-100 meV | 0.1-1 eV | 1-20 eV |
| --- | --- | --- | --- | --- |
| Mayer et al. 1981, 20C | 1.10 (1.08) | 1.00 | 1.02 | 1.02 |
| Palevsky 1954, 298K | 0.82 (0.81) | 0.41 | | |
| Palevsky 1954, 478K | 0.87 (0.85) | | | |
| Zhitarev et al. 1981, 22C | 0.82 | | | |
| Knopf et al. 1997 | 0.88 (0.87) | | | |
| Havens et al. 1948 | | 0.79 | 1.00 | 0.99 |

Mayer et al. agree with the model above the cut-off. Palevsky and Havens
lie between the curves with and without Bragg scattering, as expected for
samples of large crystals. Below the cut-off three independent data sets
are 12-18% below the model. At 0.5 meV the model has 4.97 barn, of which
4.45 is absorption (0.626 barn at 2200 m/s). The 0.603(9) barn of
Mughabghab 2006 (EXFOR V1001506) would lower the total by 3.3% there, so
absorption does not explain the difference. The dynamics changes the
ratios by 1 to 2.5%:

![EXFOR](results/plots/xs_exfor.svg)

Candidates at 77, 293.15 and 450K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`), written for the
proposed file: the summary, the total cross section plot (cfg "" and
"bragg=0", the six EXFOR sets, Palevsky at 478K and Havens et al. on
request), heat capacity (Corruccini and Gniewek, 3 to 150K: above that,
Cp - Cv exceeds the differences between the candidates), entropy
(integrated from Corruccini and Gniewek, shown as calculated, and
CODATA), msd (Houben et al.), and a VDOS plot without data. The curve of
NCrystal 4.4.6 with the cell in Aa is an extra data file
(`Sn_sg141_brovman.ncmat`). It replaces the validation file of
Sn_sg141.ncmat in ncrystal-datalib (five EXFOR sets, without Zhitarev et
al.). Not on the website,
as there is no measured data for such a plot: the uij (only the Mossbauer
anisotropy) and the phonon dispersion (not held). The Debye temperature
at 0K is in the comment of the heat capacity plot.

## Open issues

- Maintainer: the VDOS and uij from the Materials Project (mp-84), or keep
  the digitised calculation of Brovman and Kagan (without uij)? The
  proposal is much the better one from 8 to 110K, but too soft below 8K
  and 3.5% too stiff at 298K.
- The acoustic modes of the proposal are too soft (Debye temperature at
  0K 135K against 195K). Stiffening them by hand (e.g. `phonons.warp`)
  would be a last resort, and would lower the msd at room temperature,
  while the entropy at 298K asks for a larger one. A measured msd at room
  temperature (e.g. the Mossbauer recoilless fraction of 119Sn, no open
  access copy) or the measured phonon spectrum of Barla et al. 2000 would
  settle it.
- The cold neutron data are 12-18% below the model, not explained by the
  absorption cross section (Mughabghab 2006: 3.3% at 0.5 meV).
- COD 9008570, 9017494 and 1540069 have wrong cells or space groups, COD
  9012005 a wrong density (see UPSTREAM_ERRORS.md).

## References

- M. E. Straumanis, J. Appl. Phys. 20, 726 (1949),
  https://doi.org/10.1063/1.1698520
- A. Barla, R. Rueffer, A. I. Chumakov, J. Metge, J. Plessel, M. M.
  Abd-Elmeguid, Phys. Rev. B 61, R14881 (2000),
  https://doi.org/10.1103/PhysRevB.61.R14881
- E. G. Brovman and Yu. Kagan, Sov. Phys. Solid State 8, 1120 (1966).
- R. J. Corruccini and J. J. Gniewek, Specific heats and enthalpies of
  technical solids at low temperatures, NBS Monograph 21 (1960),
  https://doi.org/10.6028/NBS.MONO.21
- J. D. Cox, D. D. Wagman and V. A. Medvedev, CODATA Key Values for
  Thermodynamics, Hemisphere, New York (1989).
- K. Houben, J. K. Jochum, D. P. Lozano, M. Bisht, E. Menendez, D. G.
  Merkel, R. Ruffer, A. I. Chumakov, S. Roelants, B. Partoens, M. V.
  Milosevic, F. M. Peeters, S. Couet, A. Vantomme, K. Temst, M. J. Van
  Bael, Phys. Rev. B 100, 075408 (2019),
  https://doi.org/10.1103/PhysRevB.100.075408
- Materials Project, mp-84, https://next-gen.materialsproject.org/materials/mp-84
