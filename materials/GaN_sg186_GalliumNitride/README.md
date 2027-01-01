# GaN_sg186_GalliumNitride

## Summary

- **N position corrected**: u=0.377 (single crystal X-ray diffraction of
  Schulz and Thiemann 1977, whose cell a=3.190, c=5.189 Aa the file
  already had) instead of the ideal u=0.375 of COD 9011658 (Xu and Ching
  1993, a DFT paper which took the measured cell with the ideal u). The
  neutron powder diffraction of Nipko et al. 1998 gives u=0.3772(2) at
  297K. Bragg cross sections change by 0.2% on average (0.5-6 Aa), the
  scattering cross section at 293K by -0.37% (2.93 Aa) to +0.84% (5.19
  Aa), with absorption by -0.26% to +0.40%.
- Header: phase range "0 to about 1170K" (decomposition into Ga and N2 at
  1 bar of N2, from earlier work quoted by Karpinski et al. 1984, the file
  of NCrystal 4.4.6 has "0 to 1900K"), the
  structure reference (Schulz and Thiemann instead of Xu and Ching), dead
  phonondb address replaced by the entry in the NIMS Materials Data
  Repository, OCLIMAX reference corrected (authors Cheng and
  Ramirez-Cuesta), tool name dropped, note that the sites are nearly
  isotropic (no uij). Ga written at z=0 (the file of NCrystal 4.4.6 has
  the same structure shifted by c/2).
- `results/` keeps the VDOS curves of NCrystal 4.4.6 (phonondb input files
  of 2015 with OCLIMAX).
- **No candidate agrees with the measurements** (docs/process.md, step
  5): the harmonic Cv of every candidate is above the Cp of single
  crystals of Kremer et al. 2005 (read off their Fig. 4, no table exists)
  by 7 to 24% from 20 to 50K, far beyond the digitisation (below 0.1%)
  and the scatter (0.35%), and a harmonic Cv can not exceed Cp. So the
  choice of the VDOS is a choice of the least wrong curves, for the
  maintainer.
- **Proposed, not applied**: the VDOS of phonondb mp-804 in the NIMS
  repository (PBEsol, with Born charges),
  `output/GaN_sg186_GalliumNitride.ncmat` (also as
  `output/GaN_sg186_GalliumNitride_phonondb.ncmat`), as less wrong than
  the curves of NCrystal 4.4.6 at low energies: Cv 8 to 12% above Cp from
  20 to 50K instead of 18 to 23%, Debye temperature for T->0 595K instead
  of 540K (652K from the elastic constants), maximum of Cv/T^3 at 40.8K
  instead of 39.0K (measured 41.4K), entropy +0.7% instead of +1.5% at
  298.15K. It moves the msd further from both X-ray studies except Ga
  against Xiong and Moss 1997: Ga +0.9% and N -7.6% from Xiong and Moss
  (NCrystal 4.4.6 +7.1% and -2.6%), -20.0% and -27.2% from Schulz and
  Thiemann 1977 (-15.1% and -23.2%). The validation page is written for
  this file.
- Alternative: the VDOS of the Materials Project force constants and
  Born charges (pheasy), `output/GaN_sg186_GalliumNitride_mp.ncmat`, an
  extra data file on the validation page. The measurements do not tell it
  from phonondb: the same msd within 0.4%, Cv about 1 point closer to
  Kremer et al. from 20 to 100K, closer to the phonon frequencies of Ruf
  et al. 2001 (rms 2.5% against 3.1%, LO modes at Gamma -3.2% and -2.8%
  against -5.1% and -4.8%) and to the entropy (+0.3%), further from the
  Debye temperature for T->0 (586K against 595K). The sound velocities
  split: phonondb is closer for the TA wave along c (-7.7% against
  -12.5%), the Materials Project for the TA wave in the basal plane
  (-8.1% against -11.3%). The LA wave along c (phonondb -0.8%, Materials
  Project -10.0%) depends by 12 to 14% on how the Born charges are
  applied, in both calculations, so it does not weigh (see Dynamics).
- All calculations are 2-3% below the measured phonon frequencies (Ruf et
  al. 2001), up to 11% (phonondb) or 13% (Materials Project) below the
  sound velocities of Polian et al. 1996, and their heat capacity is
  above that of Kremer et al. (too soft at low energies).
- No measured total cross sections of GaN were found in EXFOR.

## Review of the existing file

The file cites Xu and Ching (Phys. Rev. B 48 (1993) 4335, COD 9011658),
an electronic structure calculation that used the cell measured by Schulz
and Thiemann with the ideal u=0.375. The measured u is larger:

| Source | T | a [Aa] | c [Aa] | u |
| --- | --- | --- | --- | --- |
| COD 9011658 (Xu and Ching 1993, NCrystal 4.4.6) | | 3.190 | 5.189 | 0.375 (ideal) |
| Schulz and Thiemann 1977 (single crystal X-ray, results/) | room | 3.190(1) | 5.189(1) | 0.377(1) |
| Nipko et al. 1998 (neutron powder diffraction) | 297K | 3.1872(1) | 5.1818(1) | 0.3772(2) |
| COD 7234259 (Cai et al. 2015, film) | | 3.1972(12) | 5.207(3) | 0.3776 |
| Ruf et al. 2001 (IXS sample) | 300K | 3.189 | 5.185 | |
| COD 1010168 (Juza and Hahn 1938) and 9008868 (Wyckoff 1963) | | 3.180 | 5.166 | 0.375, 0.385 |
| COD 1535443 (Miwa and Fukumoto 1993, LDA) | | 3.146 | 5.125 | 0.377 |
| mp-804 (Materials Project, PBE) | | 3.1889 | 5.1924 | 0.3759 |
| phonondb mp-804 (PBEsol) | | 3.1808 | 5.1826 | 0.3766 |

Schulz and Thiemann is not in COD. Its cell is kept, u corrected to 0.377
(a quick fix, like the structure fixes of ZnO and BaO). Nipko et al. give
a and c 0.1% smaller. Interatomic distances Ga-N: 1.946-1.953 Aa with
u=0.375, 1.949-1.956 Aa with u=0.377. The Ga-N distances printed in Table
3 of Schulz and Thiemann (1.952(4) and 1.951(1) Aa) correspond to u of
about 0.3762, within one esd of their u=0.377(1). The neutron value of
Nipko et al. (0.3772(2)) supports 0.377.

Phase range: Karpinski et al. 1984 write that GaN decomposes at 1 bar of
N2 at temperatures as low as 900C (1173K), quoting earlier work (their
refs. 1 to 3, p. 1). Their own measurements start at 100 bar (1070C
without and 1120C with decomposition, Table 1). The 1900K of the file is
not reached without a high nitrogen pressure.

The VDOS paragraph cited the dead phonondb address of 2015 and listed
Kolesnikov among the OCLIMAX authors (Cheng and Ramirez-Cuesta, J. Chem.
Theory Comput. 16 (2020) 5212).

## Sources

- COD 9011658, 7234259, 1535443, 1010168, 9008868 (CC0, from the NCrystal
  mirror of COD), mp-804 structure, pheasy force constants and Born charges (CC BY 4.0,
  the Born charges applied by `phonons.load_mp`).
- phonondb mp-804 (A. Togo, PBEsol, with Born charges, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/cac95cd9-d717-4dd7-b051-cd330d744e0a
- Tables typed into `scripts/fetch.py` (in `input/` with provenance):
  Schulz and Thiemann 1977 Table 2 (u, U of an isotropic refinement, U11
  and U33 of an anisotropic one, printed times 100, the msd plots use
  Ueq from U11 and U33), Ruf et al. 2001 Table I (phonon frequencies at
  Gamma, M, K and A, inelastic X-ray scattering at 300K and Raman at 10K,
  ab initio values at 0K not used), Polian et al. 1996 Table I (elastic
  constants from Brillouin scattering, errors estimated from the spread
  of the data), Sedmidubsky et al. 2009 Table 1 (S(298.15K) from
  calorimetry from 2 to 320K, no uncertainty printed, Cp accuracy claimed
  not to exceed 3%). Checked against independent transcriptions.
- Xiong and Moss 1997, Table I: B11 and B33 of Ga and N of a strained
  2.5 um GaN film on (110) sapphire, refined from 42 X-ray peaks (Mo or
  Cu K-alpha1) corrected for first-order thermal diffuse scattering, with
  extinction and multiple scattering neglected (typed into
  `scripts/plots.py`). Their temperature factor is
  exp[-(B11 (h^2+hk+k^2)/(3a^2) + B33 l^2/(4c^2))], so B = 8 pi^2 U.
  The B values are given to 0.01 Aa^2 without uncertainties, and the
  temperature is not stated in the publication (taken as 293K). Their
  film has a=3.192, c=5.192 Aa, stacking fault probabilities of 0.2% and
  u=0.3730, against 0.377 in the single crystal, which they attribute
  most probably to strain.
- Heat capacities below 300K exist in figures only: Kremer et al. 2005
  (single crystals, relaxation calorimetry 20 to 300K, Fig. 4), Danilchenko
  et al. 2006 (single crystals, heat flow 20 to 300K and adiabatic
  calorimetry 5 to 70K, Figs. 1 and 2) and Sedmidubsky et al. 2009
  (sintered powder, only S(298.15K) tabulated). The text of the first two
  was read: neither has a table. Zieborak-Tomaszkiewicz et al. 2007 was not
  available. The figures of the arXiv versions of Kremer et al.
  (cond-mat/0503522v1) and Danilchenko et al. (cond-mat/0604270v2) are
  vector graphics: the marker centres were extracted from the PDF by a
  script (`input/kremer2005_fig4.csv`, `input/danilchenko2006_fig1.csv`,
  `input/danilchenko2006_fig2.csv`, method and calibration in their
  headers, provenance in `scripts/fetch.py`). Kremer et al.: 597 points of
  the main panel (20 to 300K) and 138 of the inset (20 to 80K), which
  agree within 0.3% (rms). Axis residuals 0.05K and 0.01 uJ/(K^4 mol), so
  the digitisation is good to 0.1% below 100K and 0.8% at 300K.
  Danilchenko et al.: the triangles of Fig. 1 are read as the centres of
  their bounding boxes (their centroids are 2.5K higher, which changes the
  values by up to 4% above 50K), Fig. 2 has circles. NIST-JANAF has no GaN
  table.
- EXFOR search (`ncdataprep exfor`): `'GAN\b|GA-N\b|GALL.*NITR'` (one false
  hit, 31504002), `'31-GA-CMP'` and `'7-N-CMP'` (none): no total cross
  section of GaN. The epithermal totals of elemental Ga and of N2 gas
  (30756002, 21953008, 13728002) are in `input/` for the element data.

## Structure

`scripts/produce.py` writes the cell of Schulz and Thiemann with Ga at
(1/3,2/3,0) and N at (1/3,2/3,0.377). The structures plot compares it
with NCrystal 4.4.6 (u=0.375) and the CIF entries: COD 9011658 and mp-804
differ by 0.2% on average in the Bragg cross section, the film of Cai et
al. by 1.1% (cell 0.8% larger), the LDA cell of Miwa and Fukumoto by
5.2%. Listed as compatible: COD 9011658, 7234259 and mp-804.

![Structures](results/plots/structures.svg)

## Dynamics

`scripts/phonons.py` analyses phonondb mp-804 (mesh 29x29x15, VDOS mesh
67x67x35, no imaginary modes, Born charges) and the Materials Project
force constants and Born charges (pheasy). Both give nearly isotropic
displacements at 293K (U33/U11 1.02 for Ga and 0.99 for N in phonondb,
anisotropy 0.023 and 0.012), so the file has no uij. In the Materials
Project the anisotropy of Ga is 0.055 (U33/U11 1.06), just above
`matutils.ANISO_THRESHOLD`, its alternative file keeps the structure of
the data file without uij. The measured U33/U11 are 0.52 (Ga) and 0.34 (N)
in Schulz and Thiemann (no correction for thermal diffuse scattering,
mu=305/cm), 0.93 and 0.68 in the TDS-corrected B of Xiong and Moss, who
note that their anisotropy is smaller than that of Schulz and Thiemann
and find Ga almost isotropic.

| Candidate | msd 293K Ga, N [Aa^2] | S(298.15K) [J/(K mol GaN)] | Cv/T^3 max | Debye T (T->0) |
| --- | --- | --- | --- | --- |
| NCrystal 4.4.6 (phonondb 2015 + OCLIMAX) | 0.00371, 0.00420 | 33.16 (+1.5%) | 39.0K | 540K |
| proposed: phonondb mp-804 (PBEsol, LO-TO) | 0.00349, 0.00398 | 32.91 (+0.7%) | 40.8K | 595K |
| Materials Project mp-804 (pheasy, Born charges) | 0.00348, 0.00399 | 32.78 (+0.3%) | 40.8K | 586K |
| measured | Ga 0.00346, N 0.00431 (Xiong and Moss), 0.00437(15), 0.00547(61) (Schulz and Thiemann, Ueq) | 32.67 (Sedmidubsky et al., Cp accuracy claimed within 3%), 31.72 (Kremer et al., read off Fig. 4) | 41.4K (Kremer et al., read off Fig. 4) | 652K (elastic constants of Polian et al.) |

Against Xiong and Moss: NCrystal 4.4.6 Ga +7.1%, N -2.6%, phonondb +0.9%
and -7.6%, Materials Project +0.5% and -7.3%. Against Schulz and Thiemann
all candidates are 15-28% below (their U values are large and strongly
anisotropic, without TDS correction). The curves of NCrystal 4.4.6 have
more weight below 10 meV (Ga 1.6%, against 1.1% for phonondb), which
gives the lower Debye temperature and the earlier maximum of Cv/T^3.

Phonon frequencies against Ruf et al. 2001 (17 modes, Raman at Gamma where
measured, else IXS), and sound velocities against the elastic constants of
Polian et al. 1996 (LA, TA polarised in the basal plane, TA polarised
along c along Gamma-M, LA and TA along Gamma-A, from the slopes at
|q|=0.02/Aa, `velocities` in `scripts/plots.py`):

| Calculation | below 50 meV | above 50 meV | rms | LO at Gamma (E1, A1) | sound velocities |
| --- | --- | --- | --- | --- | --- |
| phonondb | -2.2% | -2.5% | 3.1% | -5.1%, -4.8% | -5.6%, -11.3%, -6.9%, -0.8%, -7.7% |
| Materials Project | -2.0% | -2.0% | 2.5% | -3.2%, -2.8% | -4.8%, -8.1%, -6.8%, -10.0%, -12.5% |

The LA wave along c depends on how the Born charges are applied
(`nac_velocities`): without them it is 9030 m/s in phonondb and 8317 m/s
in the Materials Project at 0.02/Aa (with them 8018 and 7275 m/s,
Polian et al. 8081(203) m/s), 12 to 14% more in both. A physical effect
(piezoelectric stiffening, e33^2/eps33 of about 5 GPa next to C33 of
about 400 GPa) would change it by less than 1%, upwards. With the Born
charges the velocity of the Materials Project rises with q (7239, 7275
and 7327 m/s at 0.01, 0.02 and 0.03/Aa), which an acoustic branch should
not do, while that of phonondb falls (8048, 8018, 7969 m/s). Whether the
force constants of pheasy already hold the long range dipole part, so
that Phonopy adds it twice, is not settled (the same question is
open for Cu2O). So the LA wave along c does not weigh in the choice. The
TA wave polarised along c along Gamma-M changes too (3866 and 3868 m/s
with the Born charges, 3610 and 3638 m/s without), but alike in both. The
other three waves do not depend on them (the TA wave along c is 3830 m/s
in phonondb and 3630 m/s in the Materials Project either way), and split
between the two calculations. At 0.03/Aa the
velocities of phonondb differ by up to 1.0% from those at 0.02/Aa, a
measure of the uncertainty of the method.

The VDOS curves of NCrystal 4.4.6 come from an earlier version of the
phonondb calculation, whose force constants are not available, so their
branches can not be compared. Ruf et al. scaled their own ab initio
frequencies by 0.97 to match the measurements, while the
calculations of phonondb and the Materials Project are below them.

![VDOS](results/plots/vdos.svg)

![Mean squared displacements](results/plots/msd.svg)

![Phonon dispersion](results/plots/dispersion.svg)

Heat capacity: harmonic Cv per mol of GaN against the Cp of Kremer et al.
2005, means over the points read off their Fig. 4 (Cp - Cv is about 0.2%
at 200K and 0.4% at 300K, estimated by Kremer et al. from the thermal
expansion):

| T range | digitisation | NCrystal 4.4.6 | phonondb (proposed) | Materials Project |
| --- | --- | --- | --- | --- |
| 20-30K | 0.05% | +23.5% | +7.7% | +7.1% |
| 30-40K | 0.04% | +22.1% | +11.8% | +10.5% |
| 40-50K | 0.03% | +17.7% | +10.7% | +9.5% |
| 50-60K | 0.04% | +13.9% | +9.0% | +7.9% |
| 60-80K | 0.04% | +10.3% | +7.3% | +6.5% |
| 80-100K | 0.06% | +7.5% | +5.9% | +5.2% |
| 100-150K | 0.1% | +4.6% | +4.1% | +3.6% |
| 150-200K | 0.25% | +3.1% | +3.2% | +2.9% |
| 200-250K | 0.4% | +2.0% | +2.3% | +2.0% |
| 250-300K | 0.7% | +1.3% | +1.6% | +1.4% |

Kremer et al. give no uncertainty below 300K (their DSC above it is
within 1.5%, three runs differ by up to 2%), and note that the data of
Leitner et al. lie up to 2% above theirs at 300K. Their points scatter
by 0.35% (rms) about a smooth curve. The measured Cp/T^3 peaks at 29.0
uJ/(K^4 mol) at 41.4K (Cv/T^3: NCrystal 4.4.6 39.0K, phonondb 40.8K,
Materials Project 40.8K). Integrated with Cp/T^3 linear below 20K from
the value of the elastic constants of Polian et al. at 0K (14.0
uJ/(K^4 mol)), Kremer et al. give S(298.15K) = 31.72 J/(K mol GaN), 2.9%
below Sedmidubsky et al. (32.67): the candidates are +4.5%, +3.8% and
+3.3% from it, and +1.5%, +0.7% and +0.3% from Sedmidubsky et al. The
two measured entropies differ by about the accuracy claimed, so the
entropy does not decide. Below 100K the heat capacity ranks the
candidates: phonondb and the Materials Project are 7 to 16 and 8 to 16
points less far above Cp than NCrystal 4.4.6 at 20 to 50K, far beyond the
digitisation and the scatter, and the Materials Project is about 1 point
closer than phonondb, which decides nothing. All three are too soft at
low energies (Cv above Cp), so none agrees with the measurements. The
first-principles Cv/T^3 that Kremer et al. show in their Fig. 4 (inset,
p. 16 of the arXiv version) lies a few per cent above their points from
20 to 40K, by eye, so a calculation can do better than the 8 to 12% of
phonondb. Above 150K the excess (1.3 to 3%) is of the size of the
differences between measurements.

Danilchenko et al. 2006 disagree with Kremer et al. and with the elastic
constants. Their Fig. 2 (adiabatic calorimetry) gives Cp/T^3 of about 28
uJ/(K^4 mol) below 15K, twice the T^3 limit of the elastic constants
(14.0, their own Table I lists Debye temperatures of 563 to 657K from
seven sets of elastic constants and 404K from one, against 365K from
their fit of Cp), and +101%,
+58% and +27% from Kremer et al. at 20-30, 30-40 and 40-50K. Their Fig.
1 gives +20 to +31% at 50-80K, +7 to +9% at 100-200K and +3 to +5% at
200-300K (bounding box centres, centroids 1 to 11 points lower). Fig. 1
spans 0 to 1400K, so 20 to 100K is a few mm of it, and these points are
less certain than the bounding boxes suggest. Sedmidubsky et al. 2009
(p. 405) call the data of Kremer et al., Danilchenko et al. and their
own "in nice agreement", judged on a plot from 0 to 500K. They are above
all candidates below 100K, so they are shown in the README plot only and
left out of the validation page.

Measured phonon spectrum: Nipko et al. 1998 measured the neutron-weighted
DOS of GaN powder at 8K (inelastic neutron scattering, Fig. 1(a), figure
only), with bands at about 23 and 39 meV and at 75 and 86 meV, and a gap
from 45 to 65 meV (abstract). The neutron-weighted DOS of the candidates
(broadened by 1.5 meV, `nipko_check`) has its band maxima at 19.2, 37.2,
71.4 and 84.5 meV and a gap from 41.2 to 65.5 meV (NCrystal 4.4.6),
19.5, 36.9, 70.4, 83.7 and 40.7 to 64.6 meV (phonondb), 19.4, 37.0,
70.2, 83.9 and 40.8 to 65.2 meV (Materials Project): 1 to 5 meV below
the quoted bands, as the frequencies of Ruf et al. are, and within 1 meV
of each other. The quoted band positions do not tell the candidates
apart. Ga and N are coherent scatterers, so the spectrum is weak
evidence in any case. Digitising Fig. 1(a) would add little.

![Heat capacity](results/plots/heatcapacity.svg)

`scripts/produce.py` writes the proposed file (phonondb, emin 2 meV) to
`output/GaN_sg186_GalliumNitride.ncmat` and
`output/GaN_sg186_GalliumNitride_phonondb.ncmat`, and the Materials
Project variant to `output/GaN_sg186_GalliumNitride_mp.ncmat`.

## Validation

NCrystal 4.4.6, `results/` (u=0.377) and the proposed file at 293.15 and
20K. At 293.15K, from 0.5 to 6 Aa: the u fix changes the scattering cross
section by -0.37% (at 2.93 Aa) to +0.84% (at 5.19 Aa), -0.19% at 2 Aa
and -0.27% at 4 Aa (with absorption, as plotted, by -0.26% to +0.40%).
The proposed VDOS lowers the scattering cross section without Bragg
scattering by up to 6.1% (at 1.12 Aa, 5.6% at 1 Aa), its inelastic part
by up to 8.3% (at 1.77 Aa), and the plotted total without Bragg
scattering (with absorption) by up to 3.4% (at 0.81 Aa):

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`) for the proposed file as the data file: the heat
capacity of Kremer et al. 2005 (read off their Fig. 4, main panel, 20 to
200K: above, Cp - Cv is as large as the differences between the curves,
and the comment says that the values were read off a figure), the entropy
at 298.15K of Sedmidubsky et al., the msd of Ga and N against Schulz and
Thiemann and Xiong and Moss, the phonon dispersion (Ruf et al., Polian et
al., the branches of phonondb and of the Materials Project), and the phonon
spectra (no measured spectrum in tables, the comment gives the bands
quoted by Nipko et al. 1998 and those of the curves), with the Materials Project file
as an extra data file, and the summary of `results/summary.md`. No total
cross section plot (no data in EXFOR). The digitised points of Kremer et
al. are shown because the comparison with the curves of NCrystal 4.4.6
rests on them and no table exists. Those of Danilchenko et al. are left
out (see Dynamics).

## Open issues

- The proposal (u fix applied, phonondb VDOS proposed although no
  candidate agrees with the heat capacity): see `open.json`.
- The displacements of N: the calculations are 7-8% below Xiong and Moss,
  and the anisotropy of N in both X-ray studies (and of Ga in Schulz and
  Thiemann) is not in any calculation. Xiong and Moss give neither the
  temperature nor uncertainties, so the -7.6% of the proposed file for N
  remains unresolved. N contributes little to the X-ray structure factors
  next to Ga, so its B is the less certain of the two, and the film is
  strained.
- The heat capacities below 300K were read off figures (Kremer et al.
  2005), see `open.json`. The script that extracted the marker centres
  from the vector graphics is not in the folder (only its method, in the
  headers of the files in `input/`): `fetch.digitised` reads raster
  images only.
- Whether the force constants of pheasy (Materials Project) are full or
  short range, which decides whether Phonopy should add the dipole part
  of the Born charges to them (LA along c). Zieborak-Tomaszkiewicz et al. 2007 (adiabatic
  calorimetry, not open access) could check them, but is not needed for
  the decision against the curves of NCrystal 4.4.6 (7 to 16 points
  for phonondb, 8 to 16 for the Materials Project, at 20 to 50K). It
  would not decide between phonondb and the Materials
  Project either (1 point).

## References

- H. Schulz and K. H. Thiemann, Solid State Commun. 23 (1977) 815,
  https://doi.org/10.1016/0038-1098(77)90959-0
- Y.-N. Xu and W. Y. Ching, Phys. Rev. B 48 (1993) 4335,
  https://doi.org/10.1103/PhysRevB.48.4335
- J. C. Nipko, C.-K. Loong, C. M. Balkas and R. F. Davis, Appl. Phys.
  Lett. 73 (1998) 34, https://doi.org/10.1063/1.121714
- J. Karpinski, J. Jun and S. Porowski, J. Cryst. Growth 66 (1984) 1,
  https://doi.org/10.1016/0022-0248(84)90070-8
- T. Ruf et al., Phys. Rev. Lett. 86 (2001) 906,
  https://doi.org/10.1103/PhysRevLett.86.906
- A. Polian, M. Grimsditch and I. Grzegory, J. Appl. Phys. 79 (1996)
  3343, https://doi.org/10.1063/1.361236
- D. Sedmidubsky et al., J. Therm. Anal. Calorim. 95 (2009) 403,
  https://doi.org/10.1007/s10973-008-9246-1
- R. K. Kremer et al., Phys. Rev. B 72 (2005) 075209,
  https://doi.org/10.1103/PhysRevB.72.075209, arXiv:cond-mat/0503522
- B. A. Danilchenko, T. Paszkiewicz, S. Wolski, A. Jezowski and T.
  Plackowski, Appl. Phys. Lett. 89 (2006) 061901,
  https://doi.org/10.1063/1.2335373, arXiv:cond-mat/0604270
- X. Xiong and S. C. Moss, J. Appl. Phys. 82 (1997) 2308,
  https://doi.org/10.1063/1.366038
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-804,
  https://mdr.nims.go.jp/datasets/cac95cd9-d717-4dd7-b051-cd330d744e0a
- Y. Q. Cheng and A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16 (2020)
  5212, https://doi.org/10.1021/acs.jctc.0c00569
