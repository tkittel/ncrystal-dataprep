# MgH2_sg136_MagnesiumHydride

## Summary

- No error in the data of the file: `results/` holds the file of NCrystal
  4.4.6 as it is.
- **uij of phonondb proposed** (`output/MgH2_sg136_MagnesiumHydride.ncmat`,
  the data file of the validation page): both sites are strongly
  anisotropic (largest over smallest msd 2.3 for H, 1.8 for Mg), and the
  uij improve the agreement with the total cross sections of Granada et
  al. 2021 below 0.1 eV (rms of ln(calculated/measured) 0.027 to 0.020 at
  20K, 0.021 to 0.018 at 293K). Same structure and VDOS curves.
- Header updated in the proposed file (and in
  `output/MgH2_sg136_MagnesiumHydride_nouij.ncmat`, the data lines of
  NCrystal 4.4.6 with the header alone, if the uij are not taken): phase
  range 0 to 560K (NCrystal 4.4.6: 600K), journal and DOI of Ellinger et al. 1955, a
  note on the H position, COD 2310994 as compatible, three typos in the
  references, the former tool name dropped, checks of the VDOS (heat
  capacity and entropy against the measurements, and the total cross
  sections, with the numbers of each file).
- VDOS curves of Campi and Bernasconi kept: closer to the heat capacity,
  entropy, INS peak and total cross sections than those of phonondb, which
  are an extra data file of the page.
- **No candidate passes the heat capacity and entropy tests.** The kept
  VDOS has a harmonic Cv 1.0%, 1.2% and 0.6% above Cp of NIST-JANAF at
  100, 200 and 298.15K, and S(298.15K) 32.00 J/(K mol), 2.9% above
  NIST-JANAF (31.09(84)) and 4.4% above Bogdanovic et al. 1999 (30.64(5),
  27 times its uncertainty): its phonon energies are 2 to 3% too low.
  phonondb fails by more (+2.5%, +3.7%, +1.8%, S +5.1% and +6.6%). An own
  calculation is still to be made, and the calorimetry behind the entropy
  of Bogdanovic et al. (Wolf et al. 1998) is asked for (`open.json`).
- H at x=0.306 kept: neutron data on MgD2 give 0.306, 0.3056(5) and
  0.3040(2), and the total cross sections can not tell 0.306 from 0.304.

## Review of the existing file

The file of NCrystal 4.4.6 has the structure of COD 4124639, F. H.
Ellinger, C. E. Holley, B. B. McInteer, D. Pavone, R. M. Potter, E.
Staritzky, W. H. Zachariasen, "The Preparation and Some Properties of
Magnesium Hydride", J. Am. Chem. Soc. 77, 2647 (1955),
https://doi.org/10.1021/ja01614a094 (Crossref: the COD entry has no DOI),
and the VDOS curves of D. Campi and M. Bernasconi (DFPT, PBE), with no
publication of their own. Cell, space group and positions agree with the
COD entry. Density 1.4185 g/cm3. Isotropic displacements.

Header:

1. "doi: 10. 1103/RevModPhys.73.515" (stray space), "arXiv:0012092v1"
   (the identifier is cond-mat/0012092) and "Q. J. Phys.: Condens.
   Matter" (J. Phys.: Condens. Matter): the same typos as in
   MgD2_sg136_MagnesiumDeuteride.ncmat.
2. "Structure converted with ncrystal_onlinedb2ncmat": a former name of
   the tool.
3. Title "MagnesiumHydride" without a space (already in
   `ncrystal/patches/080600-stdlib-titles.patch`).
4. Phase range 0 to 600K. NIST-JANAF H-056 notes decomposition at 560K,
   and its Gibbs energy of formation is -9.195 kJ/mol at 500K and +4.734
   at 600K, zero near 566K (1 bar of hydrogen). Antonov et al. 2022 give
   about 550K in vacuum. So 560K. MgD2_sg136_MagnesiumDeuteride.ncmat also
   says 600K.
5. The H position x=0.306 is not a measurement. Ellinger et al. 1955 had
   X-ray powder data, which can not locate H, and chose x for six equal
   Mg-H distances (1.9546 Aa twice, 1.9536 Aa four times with the file).
   The header of NCrystal 4.4.6 does not say so.

## Sources

`scripts/fetch.py` gets: the file of NCrystal 4.4.6, COD 4124639 (used),
COD 2310994 (MgD2, Zachariasen et al. 1963, neutron), the Materials
Project entry mp-23710 (structure, its pheasy force constants and their
Born charges),
phonondb mp-23710 (PBEsol, with Born charges, A. Togo and I. Tanaka, Scr.
Mater. 108 (2015) 1-5, https://doi.org/10.1016/j.scriptamat.2015.07.021),
NIST-JANAF H-056 and the
total cross sections of Granada et al. 2021 (from ncrystal-datalib).

Searched and used:

- M. Bortz, B. Bertheville, G. Boettger, K. Yvon, "Structure of the high
  pressure phase gamma-MgH2 by neutron powder diffraction", J. Alloys
  Compd. 287, L4 (1999), https://doi.org/10.1016/S0925-8388(99)00028-6:
  alpha-MgD2 at 260K (D1A, ILL, a sample with about equal amounts of
  gamma and alpha): a=4.5010(1), c=3.0100(1) Aa, D at x=0.3040(2), Biso Mg
  0.56(5), D 1.69(4) Aa^2, Mg-D 1.9351(9) Aa twice and 1.9549(6) Aa four
  times.
- H. Kohlmann, Y. Zhao, M. F. Nicol, J. McClure, Z. Kristallogr. 223, 706
  (2008), https://doi.org/10.1524/zkri.2008.1126: alpha-MgD2 by neutron
  powder diffraction at room temperature and ambient pressure,
  a=4.5075(4), c=3.0149(4) Aa, D at x=0.3056(5).
- B. Bogdanovic et al., "Thermodynamic investigation of the
  magnesium-hydrogen system", J. Alloys Compd. 282, 84 (1999),
  https://doi.org/10.1016/S0925-8388(98)00829-9: S(298K) = 30.64(5)
  J/(K mol) and Cp(T) = 2.8711 + 0.11061 T + 68611/T^2 J/(K mol) from 298
  to 373K, from the calorimetry of U. Wolf, K. Bohmhammel and G. Wolf,
  Thermochim. Acta 310, 37 (1998) (used as quoted, not held). Their
  reference 21 prints page 167. Crossref gives pages 37-42 for U. Wolf, K.
  Bohmhammel, G. Wolf, "A simple adiabatic low-temperature calorimeter
  based on a helium refrigerator system", Thermochim. Acta 310 (1998)
  37, https://doi.org/10.1016/S0040-6031(97)00382-1 (closed access), asked
  for in `open.json`.
- NIST-JANAF H-056: Cp and S from 100 to 300K rest on the low temperature
  calorimetry of Sinke and Hildenbrand (25 to 300K, Dow Chemical,
  personal communication 1958). Above 300K the table is estimated (by
  comparison with MgF2), so it is not used there. S(298.15K) =
  31.09(84) J/(K mol).
- H. G. Schimmel et al., Mater. Sci. Eng. B 108, 38 (2004),
  https://doi.org/10.1016/j.mseb.2003.10.035: INS spectrum of MgH2 on
  TOSCA (ISIS), in figures only. The text puts its sharp peak near 75
  meV, from a flat branch of H modes.
- V. E. Antonov et al., J. Alloys Compd. 905, 164208 (2022), open access
  (OSTI 1870216): quotes the INS study of A. I. Kolesnikov et al., J.
  Alloys Compd. 509S, S599 (2011): g(E) of alpha-MgH2 at 7K (SEQUOIA,
  SNS), u_H^2 = 0.019 Aa^2 as a fitting parameter of the multiphonon
  correction, Cv from g(E) within 2.5% of NIST-JANAF. INS bands of H from
  40 to 105 and 105 to 190 meV. Used as quoted.
- J. R. Granada et al., "Development of neutron scattering kernels for
  cold neutron reflector materials", J. Neutron Res. 23, 167 (2021),
  https://doi.org/10.3233/JNR-210013 (arXiv:2103.09145): total cross
  sections of MgH2 powder at 20 and 293K (VESUVIO, ISIS), 1 meV to 9 eV.

EXFOR (all of it, 2026-09-08): no MgH2 data (searched MGH, MG-?H2,
MG-?D2, MAGNESIUM.*HYDR for any process, 12-MG-CMP, 1-H-CMP with MG,
HYDRIDE). No single crystals of MgH2 exist, so no measured dispersion. No
measured uij or msd of MgH2 itself were found.

Not reachable: the open copy of J. R. Santisteban et al., "Vibrational
spectrum of magnesium hydride", Phys. Rev. B 62, 37 (2000) (INS and
Raman, repository connection reset), and Granada et al. 2020 in EPJ Web
of Conferences (bot check). Neither would change a decision here.

## Structure

Kept: COD 4124639, as in NCrystal 4.4.6. Mg at 2a, H at 4f listed as
(.194,.806,1/2), x=0.306.

| Source | a [Aa] | c [Aa] | H (D) x |
| --- | --- | --- | --- |
| Ellinger 1955 (COD 4124639, X-ray, x assumed) | 4.5168 | 3.0205 | 0.306 |
| Zachariasen 1963, MgD2 (COD 2310994, neutron) | 4.5025 | 3.0123 | 0.306 |
| Kohlmann 2008, MgD2 (neutron, room temperature) | 4.5075 | 3.0149 | 0.3056(5) |
| Bortz 1999, MgD2 (neutron, 260K) | 4.5010 | 3.0100 | 0.3040(2) |
| phonondb mp-23710 (PBEsol, static) | 4.4696 | 3.0062 | 0.3044 |
| Materials Project mp-23710, pheasy cell | 4.4721 | 3.0058 | 0.3045 |

Two of the three neutron studies of MgD2 support x=0.306, and DFT gives
0.3044 to 0.3045. The difference matters little:
`output/MgH2_sg136_MagnesiumHydride_x0304.ncmat` (the proposed file with
x=0.304) changes the Bragg cross section by 0.4% on average (1.2% rms,
2.6% at most, 0.5 to 6 Aa), and its rms against Granada et al. 2021
differs from that of x=0.306 by at most 0.0002 in any energy range.

![Structures compared](results/plots/structures.svg)

**uij**: no measured anisotropic displacements of MgH2 were found. COD
2310000 (MgD2, Zachariasen et al. 1963) has them only for a label "H"
which is not a site, 3 to 4 times smaller than the phonon msd. They are
calculated (`scripts/phonons.py`) with phonopy from phonondb mp-23710 at
293K, on a Gamma-centred mesh of 19x19x27 (no imaginary modes), with the
origin shift of the phonondb cell taken into account, and symmetrised.
The force constants of the Materials Project give the same shapes within
1.5%:

| Site | U11=U22 | U33 | U12 | msd per axis at 293K [Aa^2] |
| --- | --- | --- | --- | --- |
| H (.194,.806,1/2), phonondb | 0.02956 | 0.02084 | 0.0118 | 0.0414 [110], 0.0208 [001], 0.0178 [1-10] |
| H, Materials Project | 0.02938 | 0.02079 | 0.01166 | 0.0410, 0.0208, 0.0177 |
| Mg (0,0,0), phonondb | 0.01169 | 0.007505 | -0.001538 | 0.0132 [1-10], 0.0102 [110], 0.0075 [001] |
| Mg, Materials Project | 0.01163 | 0.007503 | -0.00149 | 0.0131, 0.0101, 0.0075 |

The uij belong to the listed position: with U12 of opposite sign the
structure factors change by up to 8.3 barn (`scripts/produce.py` checks
this against structure factors computed directly). H moves most along
[110], perpendicular to the plane of its three Mg neighbours. With the
uij the Bragg cross section changes by 2.8% rms (5.9% at most) at 293K.
These uij are those of MgD2_sg136_MagnesiumDeuteride.ncmat for Mg, and
for H with the mass of D.

## Dynamics

Candidates: the curves of the file (Campi and Bernasconi, PBE, DFPT),
phonondb mp-23710 (PBEsol, Born charges, no imaginary modes) and the
Materials Project force constants of mp-23710 (pheasy, with the Born
charges and dielectric tensor of the same calculation, no imaginary
modes, against 4 small imaginary modes without the Born charges, lowest
-0.23 THz). No own calculation is made: docs/process.md asks for one
(the same 6-atom rutile cell takes about 2 hours on 4 cores for
MgF2_sg136_MagnesiumFlouride), and it is still to be run, noted in
`open.json`.

| | msd H at 293K [Aa^2] | msd Mg | mean energy H [meV] | mean energy Mg |
| --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | 0.02591 | 0.01043 | 120.57 | 28.95 |
| phonondb (phonopy) | 0.02665 | 0.01030 | 120.55 | 29.28 |
| Materials Project (phonopy) | 0.02652 | 0.01026 | 120.49 | 29.23 |

The two phonopy candidates are nearly the same. The file has its sharp H
peak at 73.8 meV, phonondb at 69.5 and the Materials Project at 70.0 meV,
against "near 75 meV" measured on TOSCA (Schimmel et al. 2004). The upper
H bands of the file lie up to 5 meV lower than in phonondb. Zone centre
modes of phonondb (meV, without the LO-TO correction): 22.5, 28.7, 37.1
(x2), 60.4 (x2), 91.4, 110.3, 123.8 (x2), 140.2, 151.4 (x2), 164.0,
183.7.

![VDOS](results/plots/vdos.svg)

VDOS per principal axis of the displacements (`output/vdos_phonondb.txt`,
for a future format):

![VDOS per axis](results/plots/vdos_axes.svg)

Heat capacity and entropy (per mol of atoms). Harmonic Cv against Cp:

| | 100K | 200K | 298.15K | 298.15K (Bogdanovic) | S(298.15K) [J/(K mol)] |
| --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | +1.0% | +1.2% | +0.6% | -2.9% | 32.00 |
| phonondb | +2.5% | +3.7% | +1.8% | -1.7% | 32.66 |
| measured | | | | | 31.09(84) JANAF, 30.64(5) Bogdanovic |

A harmonic Cv above the measured Cp (and an entropy above the measured
one) means phonon energies too low: the entropy of NIST-JANAF
implies energies 3.0%, 2.0% and 2.6% above those of the file at 100, 200
and 298K (phonondb 4.1%, 3.7% and 4.5%). The file is closer than
phonondb on every point, but neither passes: a harmonic Cv must not
exceed Cp, and the entropy of the file is 4.4% (27 times the uncertainty)
above that of Bogdanovic et al. and 2.9% above that of NIST-JANAF, within
its uncertainty of 2.7% (phonondb 6.6% and 5.1%). NIST-JANAF rests below
300K on unpublished data (Sinke and Hildenbrand 1958), so the low
temperature Cp of Wolf et al. 1998 would be a second measurement. Above
300K Cp of Bogdanovic et al. 1999 exceeds both (thermal expansion,
anharmonicity).

![Heat capacity and entropy](results/plots/thermo.svg)

msd: the only measured values are weak evidence. u_H^2 = 0.019 Aa^2 at 7K
(a fitting parameter of Kolesnikov et al. 2011) is 7% below the file
(0.0205) and 10% below phonondb (0.0211). Biso of Mg in MgD2 at 260K
(Bortz et al. 1999, powder) gives 0.0071(6) Aa^2, against 0.0094 for the
file at 260K, 32% above (phonondb 0.0095): powder Biso are often low, but
the difference also fits phonon energies too low.

![msd](results/plots/msd.svg)

## Validation

Total cross sections of Granada et al. 2021, rms (mean) of
ln(calculated/measured):

| | T | 1-5 meV | 5-100 meV | 0-0.1 eV | 0.1-1 eV | 1-10 eV |
| --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | 20K | 0.020 | 0.029 (-0.024) | 0.027 | 0.027 | 0.009 (-0.007) |
| proposed (uij) | 20K | 0.019 | 0.021 (-0.017) | 0.020 | 0.032 | 0.009 (-0.007) |
| phonondb VDOS and uij | 20K | 0.020 | 0.028 (-0.025) | 0.026 | 0.030 | 0.009 (-0.008) |
| NCrystal 4.4.6 | 293K | 0.027 | 0.019 (-0.008) | 0.021 | 0.018 | 0.009 (+0.008) |
| proposed (uij) | 293K | 0.026 | 0.014 (-0.005) | 0.018 | 0.020 | 0.009 (+0.008) |
| phonondb VDOS and uij | 293K | 0.031 | 0.019 (-0.011) | 0.023 | 0.019 | 0.009 (+0.008) |

Below 5 meV the data scatter by several percent. From 5 to 100 meV, where
Bragg scattering and the elastic incoherent scattering of H matter, the
uij help most. From 0.1 to 1 eV the data have few points and all files
dip to -7% near 0.12 eV.

![Total cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): a validation page for the proposed
`output/MgH2_sg136_MagnesiumHydride.ncmat` with the total cross sections
(Granada et al. 2021, already in ncrystal-datalib), heat capacity and
entropy (NIST-JANAF H-056 up to 300K and Bogdanovic et al. 1999, as
literature files), the phonon spectra with the reason why no measured
spectrum is shown, the summary of `results/summary.md`, and as an extra
data file `output/MgH2_sg136_MagnesiumHydride_phonondb.ncmat` (VDOS
curves and uij of phonondb).

## Open issues

- Whether to add the uij, and if not, whether to update the header alone
  (`open.json`).
- No VDOS candidate passes the heat capacity and entropy tests (see
  Dynamics). An own calculation is to be made, and the calorimetry of Wolf
  et al. 1998 is asked for.
- MgD2_sg136_MagnesiumDeuteride.ncmat says 0 to 600K: by NIST-JANAF H-056
  MgH2 decomposes at 560K, and MgD2 should be close.
- Measured spectra (Kolesnikov et al. 2011, Santisteban et al. 2000,
  Schimmel et al. 2004) are only in figures, so the VDOS is judged by the
  heat capacity, entropy, the 75 meV peak and the total cross sections.
