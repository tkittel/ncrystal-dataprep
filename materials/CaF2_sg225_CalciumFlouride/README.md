# CaF2_sg225_CalciumFlouride

A review of CaF2_sg225_CalciumFlouride.ncmat of NCrystal 4.4.6. The data
file has no error of its data, so `results/` holds it unchanged. Proposed
for the maintainer to decide (see Dynamics and `open.json`): VDOS curves
made with phonopy from phonondb (`output/CaF2_sg225_CalciumFlouride.ncmat`,
the data file of the validation page) and, if the curves are kept, a
header alone (`output/CaF2_sg225_CalciumFlouride_oclimax.ncmat`).

## Summary

- `results/CaF2_sg225_CalciumFlouride.ncmat`: the file of NCrystal 4.4.6
  as it is. Its structure is right. Its header has errors (phase range,
  OCLIMAX authors, dead address), which are not errors of the data, so a
  quick fix (docs/process.md) does not apply.
- **Proposed VDOS** (`output/CaF2_sg225_CalciumFlouride.ncmat`): curves
  made with phonopy from phonondb mp-2741 (PBEsol, with Born charges), with
  a header following docs/ncmat_style.md. Against the measured heat
  capacity they are +3% below 6K, +9% at 20K, +21% at 30K and +5% at 95K,
  where the curves of NCrystal 4.4.6 are +36%, +35%, +40% and +7%. Their
  displacements at 293K are 10% (Ca) and 5% (F) smaller, 2.2% and 4.4%
  above the temperature factors that Cooper and Rouse (1971) calculated
  from the measured phonons (NCrystal 4.4.6: 13.8% and 10.3%). The force
  constants of the Materials Project (mp-2741, pheasy, with its Born
  charges) give nearly the same curves
  (`output/CaF2_sg225_CalciumFlouride_mp.ncmat`), with a heat capacity +7%
  from the measured one below 6K (proposed +3%).
- **Header alone** (`output/CaF2_sg225_CalciumFlouride_oclimax.ncmat`,
  data lines of NCrystal 4.4.6 kept as they are): phase range 0 to 1691K
  (melting point, NIST-JANAF Ca-014) instead of 0 to 1600K, with a note
  that the F ions become mobile from about 1400K (superionic transition at
  1424K in NIST-JANAF). Structure reference with its journal (Physics and
  Chemistry of Minerals 29, 2002) and without the COD suffix "; Sample: P
  = 0 GPa" in its title, no tool name. Compatible entries checked and
  listed (COD 9009005, 5000222, 2300449, 1000043, mp-2741). OCLIMAX
  reference with its two authors (not Kolesnikov), phonondb at its address
  of NIMS MDR. A note that the VDOS grid starts at 15.6 meV, with the heat
  capacity and displacements of the curves against measured ones.
- No total cross sections of CaF2 at thermal energies in EXFOR.

## Review of the existing file

Triage (`triage.json`) and this review:

- Structure: COD 9007060 (Speziale and Duffy 2002, 0 GPa), a=5.4631 Aa,
  Ca at 4a, F at 8c. Correct. The other COD entries agree within 0.02% in
  a (5.4625 to 5.46321 Aa at room temperature), Bragg cross sections
  within 0.16% (structures plot below). Density 3.1806 g/cm3 (Huffman
  and Norwood 1960 give 3.1795 at 300K).
- Phase range "0 to 1600K": wrong. CaF2 melts at 1691K, with the
  superionic transition at 1424K (NIST-JANAF Ca-014, also Schmalzl et
  al. 2003: conductivity saturates at 1420K, melting near 1690K).
- Header: tool name "converted with ncrystal_onlinedb2ncmat", the COD
  title suffix and no journal, OCLIMAX given a third author (Kolesnikov),
  the phonondb address of Kyoto (dead), only mp-2741 listed as
  compatible, nothing on the VDOS grid.
- VDOS curves: made by K. Ramic with OCLIMAX from the phonondb files of
  2018 (triage: the same as phonondb without Born charges, shifted by
  about half a bin). The grid starts at 15.6 meV, and NCrystal fills the
  range below with E^2, which puts too many phonons at low energies (see
  Dynamics).
- Element data (NCrystal 4.4.7 with the patches of this repository): Ca
  b=4.70 fm, F 5.654 fm. Cheetham et al. 1971 refine b(Ca) = 4.77(4) fm
  from CaF2 with b(F) = 5.74 fm fixed, i.e. b(Ca)/b(F) = 0.831(7), 4.70(4)
  fm with b(F) = 5.654 fm: consistent (see `proposals/element_data/`).
- File name: "Flouride" is misspelt (already in `FILE_NAMES.md`).

## Sources

- Structure: COD 9007060, 9009005 (Wyckoff 1963), 5000222 (Batchelder and
  Simmons 1964), 2300449 (Schreyer et al. 2014, X-ray powder at 298K,
  with Uiso), 1000043 (Cheetham et al. 1971), 1559793 (Kleemiss et al.
  2021, single crystal X-ray at 100K, with Uani). Materials Project
  mp-2741 (relaxed, a=5.516 Aa, 1.0% above the measured cell, same
  structure).
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- Phonons: phonondb mp-2741 (A. Togo, PBEsol, with Born charges, CC BY
  4.0), `https://mdr.nims.go.jp/datasets/e656e00b-aeae-46a8-b882-7e828ae0bbb7`.
  Force constants of the Materials Project mp-2741 (pheasy, with Born
  charges, cell a=5.4253 Aa).
- Heat capacity: D. R. Huffman and M. H. Norwood, Phys. Rev. 117 (1960)
  709, doi 10.1103/PhysRev.117.709 (single crystal, 123 g, 3.6 to 30K,
  Table I, with elastic constants and densities from 4.2 to 300K in Table
  II). S. S. Todd, J. Am. Chem. Soc. 71 (1949) 4115, doi
  10.1021/ja01180a068 (ground natural fluorite crystals, 53 to 297K,
  Table I, accuracy 0.3%, entropy at 298.16K in Table II). NIST-JANAF
  Ca-014.
- Displacements: A. K. Cheetham, B. E. F. Fender and M. J. Cooper, J.
  Phys. C 4 (1971) 3107, doi 10.1088/0022-3719/4/18/016 (neutron powder,
  room temperature, Table 4: B(Ca) 0.57(4), B(F) 0.81(2) Aa^2). Kleemiss
  et al., Chem. Sci. 12 (2021) 1675, doi 10.1039/D0SC05526C (COD 1559793,
  100K: Ca 0.00334(4), F 0.00505(6) Aa^2). Schreyer et al., J. Appl.
  Cryst. 47 (2014) 659, doi 10.1107/S1600576714003379 (COD 2300449, 298K:
  Ca 0.00629(25), F 0.00783(5) Aa^2). M. J. Cooper and K. D. Rouse, Acta
  Cryst. A27 (1971) 622, doi 10.1107/S0567739471001360 (not open, Table 12
  transcribed, input/cooper1971_table12.csv): integrated Bragg intensities
  of a CaF2 single crystal (cylinder, 1.5 mm radius) at room temperature
  at three wavelengths, corrected for extinction (severe) and thermal
  diffuse scattering. For CaF2 the harmonic parameters correlated with the
  extinction, so they were not refined but held at values calculated from
  the temperature factors of Elcombe and Pryor (1970), which come from
  their phonon frequency measurements (p. 627): B(Ca) 0.507 and B(F)
  0.697 Aa^2, no standard deviations, msd 0.00642 and 0.00883 Aa^2. Only
  the third order term of the F potential was refined (beta_F =
  -5.66(1.16)e-12 erg/Aa^3), which does not change the msd to first order.
  With their harmonic parameters alpha (Table 12) B = 8 pi^2 kT/alpha
  gives T = 293.0 K (Ca) and 292.8 K (F), so the values are taken at
  293 K. These values are not a diffraction measurement of the msd, but a
  harmonic msd of a model fitted to measured phonons, and they gave
  discrepancy indices of 3.9 to 6.3% against the corrected intensities
  (their Table 11). N. M. Butt, J. Bashir and M. Nasir Khan, Acta
  Cryst. A49 (1993) 171, doi 10.1107/S0108767392006974 (Table 1
  transcribed, input/butt1993_table1.csv): recommended values at 293 K,
  weighted means of seven studies (Cheetham et al. 1971 among them),
  B(Ca) 0.55(5), B(F) 0.76(7) Aa^2, msd 0.00697(63) and 0.00963(89)
  Aa^2.
- Phonons measured: K. Schmalzl, D. Strauch and H. Schober, Phys. Rev. B
  68 (2003) 144301, doi 10.1103/PhysRevB.68.144301: zone centre energies
  at 300K (Table III: TO 32.28, Raman 39.6, LO 58.65 meV), and the
  lowest (X'2) and highest (X1) modes at X at 300K, 17.9 and 48.62 meV,
  the centres of fits printed as numbers beside Figs. 3 and 4 (not read
  off curves). Their dispersion at room temperature (IN1, IN3) is only in
  Fig. 2.
- Tables of Huffman and Norwood (I, II), Todd (I, II), Cheetham et al.
  (4), Butt et al. (1, row CaF2) and Schmalzl et al. (III) were
  transcribed independently and are in
  `input/` as written by `scripts/fetch.py` (provenance in
  `input/provenance.json`). They agree with the readings of this review
  in every value. Table I of Huffman and Norwood is headed C_p, with a few
  values not monotonic in T as printed (e.g. 26.38K 0.2168, 26.52K
  0.2108): their theta_0 column follows them, so they are as measured.
- EXFOR (`ncdataprep exfor`, 'CAF2|CA-F2|CALCIUM.?FLUOR|FLUORITE', 57
  subentries, '20-CA-CMP', '9-F-CMP'): no total cross section of CaF2 at
  thermal energies. There are coherent scattering lengths (Shull 1951,
  Koester), mirror reflection (Fermi 1947), MeV cross sections (Koester
  1988, Abfalterer) and Koester 22217008 (Ca at 1970 eV from CaF2, a free
  atom value). No measured phonon spectrum (VDOS) of CaF2 was found in
  Crossref searches. Not read: Elcombe and Pryor, J. Phys. C 3 (1970)
  492 (dispersion and the temperature factors used by Cooper and Rouse),
  Iizumi, J. Phys. Soc. Jpn. 35 (1973) 204 and Strock and Batterman, Phys.
  Rev. B 5 (1972) 2337 (anharmonic displacements).

## Structure

![Structures](results/plots/structures.svg)

The COD entries at room temperature give the same Bragg cross sections
within 0.16%. Kleemiss et al. (100K, a=5.45095 Aa) differ by 1.1%, from
the smaller cell. Both sites are cubic (Ca m-3m, F -43m), so the
displacements are isotropic and the file has no uij.

## Dynamics

The proposed curves are made with phonopy (`scripts/phonons.py`, mesh
51x51x51 for the msd, 101x101x101 for the DOS, no imaginary modes) from
the phonondb calculation, at its relaxed cell (a=5.4132 Aa, 0.9% below
the measured one), and in the same way from the force constants of the
Materials Project (a=5.4253 Aa, pheasy, with its Born charges):

![VDOS](results/plots/vdos.svg)

| msd at 293.15K [Aa^2] | Ca | F |
| --- | --- | --- |
| curves of NCrystal 4.4.6 (`results/`) | 0.00731 | 0.00974 |
| phonondb, phonopy curves (proposed) | 0.00656 | 0.00922 |
| phonondb, phonopy itself (293K) | 0.00645 | 0.00911 |
| Materials Project, curves | 0.00659 | 0.00915 |
| Materials Project, phonopy itself (293K) | 0.00647 | 0.00904 |

The proposed curves (from 2 meV, E^2 below) give 1.7% (Ca) and 1.2% (F)
more than phonopy itself. Mean energies: Ca 27.18 and 27.80 meV, F 32.90
and 33.15 meV (NCrystal 4.4.6, proposed), Materials Project 27.91 and
33.20 meV.

Heat capacity of a single crystal (Huffman and Norwood 1960, 3.6 to 30K)
and of natural crystals (Todd 1949, 53 to 297K), per mol of CaF2:

![Heat capacity](results/plots/heatcapacity.svg)

| Cv/Cp - 1 | 3.6K | 5.0K | 8.2K | 14.6K | 20.2K | 25.5K | 30.1K | 53.5K | 76K | 95K | 124K | 156K | 206K | 297K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | +34% | +38% | +38% | +36% | +36% | +34% | +40% | +16% | +9.8% | +7.2% | +4.0% | +1.8% | -0.1% | -1.9% |
| proposed | +1.5% | +4.2% | +4.4% | +5.5% | +8.9% | +12% | +21% | +9.7% | +6.5% | +5.0% | +2.7% | +0.9% | -0.6% | -2.2% |
| Materials Project | +5.5% | +8.2% | +7.7% | +6.9% | +8.9% | +11.5% | +19% | +8.3% | +5.7% | +4.5% | +2.4% | +0.8% | -0.8% | -2.2% |

(Cp-Cv)/Cp from the thermal expansion and the elastic constants of
Huffman and Norwood (T V beta^2 K, densities and c11, c12 of their Table
II): 0.24% at 80K, 0.46% at 100K, 1.2% at 160K, 3.0% at 300K. So a
harmonic Cv must lie below Cp at all temperatures, by these amounts
above 100K. Both sets of curves are above Cp below about 200K, those of
NCrystal 4.4.6 by much more below 50K. Debye temperatures at 0K: 508(5)K
from the measured heat capacity below 8K and 513.6(25)K from the elastic
constants at 4.2K (Huffman and Norwood, recomputed here: 514.2K), 504.9K
from the sound velocities of phonondb, 502K from the proposed curves at
2K, 497.4K and 496K from the sound velocities and curves of the
Materials Project and 457K from the curves of NCrystal 4.4.6 at 2K.

Heat capacity and entropy against NIST-JANAF:

![Heat capacity and entropy](results/plots/thermo.svg)

Entropy at 298.16K: Todd 68.87(33) J/(K mol CaF2), NCrystal 4.4.6 70.64
(+2.6%), proposed 69.54 (+1.0%), Materials Project 69.33 (+0.7%). As
phonon energies from the entropy:
+6.2%, +4.4% and +3.2% at 100, 200 and 298K for NCrystal 4.4.6, +3.7%,
+2.6% and +1.5% for the proposed curves, +3.3%, +2.2% and +1.2% for
those of the Materials Project (too low by that much). Above
500K the harmonic entropy falls below NIST-JANAF (anharmonicity and the
approach to the superionic transition).

Phonons, against the energies at the zone centre and at X of Schmalzl et
al. (300K) and the sound velocities of the elastic constants of Huffman
and Norwood (4.2K solid, 300K dotted), phonondb solid red, Materials
Project dashed blue:

![Dispersion](results/plots/dispersion.svg)

| | measured | phonondb | Materials Project |
| --- | --- | --- | --- |
| TO (meV, 300K) | 32.28 | 31.23 (-3.2%) | 31.61 (-2.1%) |
| Raman (meV, 300K) | 39.6 | 40.00 (+1.0%) | 39.87 (+0.7%) |
| LO (meV, 300K) | 58.65 | 57.85 (-1.4%) | 57.97 (-1.2%) |
| X'2 (meV, 300K) | 17.9 | 16.75 (-6.4%) | 17.30 (-3.4%) |
| X1 (meV, 300K) | 48.62 | 48.40 (-0.4%) | 48.30 (-0.6%) |
| [100] LA (m/s, 4.2K / 300K) | 7362 / 7182 | 7166 (-2.7% / -0.2%) | 7223 (-1.9% / +0.6%) |
| [100] TA | 3345 / 3256 | 3220 (-3.8% / -1.1%) | 3183 (-4.8% / -2.2%) |
| [110] LA | 6856 / 6688 | 6569 (-4.2% / -1.8%) | 6673 (-2.7% / -0.2%) |
| [110] TA [001] | 3345 / 3256 | 3220 (-3.7% / -1.1%) | 3184 (-4.8% / -2.2%) |
| [110] TA [1-10] | 4287 / 4178 | 4308 (+0.5% / +3.1%) | 4216 (-1.7% / +0.9%) |
| [111] LA | 6679 / 6514 | 6358 (-4.8% / -2.4%) | 6480 (-3.0% / -0.5%) |
| [111] TA | 3998 / 3895 | 3978 (-0.5% / +2.1%) | 3902 (-2.4% / +0.2%) |

phonondb is harmonic at a cell 0.9% smaller than the measured one. Its
sound velocities are up to 4.8% below those at 4.2K, and its TO mode is
3.2% low. The heat capacity points the same way: the phonons are a few
per cent too soft, more so for the zone boundary acoustic modes that
dominate Cv from 15 to 50K (+5% to +21%) than for the sound velocities:
the lowest mode at X is 6.4% low. The Materials Project, with its Born
charges, is a little stiffer at X (-3.4%) and at the zone centre (TO
-2.1%, LO -1.2%), but softer in its transverse sound velocities along
[100] (-4.8% at 4.2K), and its heat capacity is about the same from 15
to 300K and higher below 10K. The largest second difference along a
branch is 0.05 THz for both (curves checked by eye).

Displacements against diffraction:

![msd](results/plots/msd.svg)

| calculated / measured - 1 (NCrystal 4.4.6, proposed, Materials Project) | Ca | F |
| --- | --- | --- |
| Cheetham 1971, neutron powder, RT (Ca 0.00722, F 0.01026) | +1.2%, -9.1%, -8.8% | -5.1%, -10.1%, -10.8% |
| Kleemiss 2021, X-ray single crystal, 100K (0.00334, 0.00505) | -2.7%, -10.5%, -10.3% | -4.5%, -8.1%, -8.6% |
| Schreyer 2014, X-ray powder, 298K (0.00629, 0.00783) | +18.0%, +5.9%, +6.3% | +26.1%, +19.4%, +18.5% |
| Cooper 1971, from the measured phonons of Elcombe and Pryor 1970, 293K (0.00642, 0.00883) | +13.8%, +2.2%, +2.6% | +10.3%, +4.4%, +3.6% |
| Butt 1993, recommended from seven studies, 293K (0.00697(63), 0.00963(89)) | +4.9%, -5.8%, -5.4% | +1.1%, -4.2%, -5.0% |

The diffraction values disagree: at room temperature the X-ray powder
values are 13% (Ca) and 24% (F) below the neutron ones. Two of three
studies favour the curves of NCrystal 4.4.6, but those curves owe their
larger msd to the spurious low-energy phonons that also make their heat
capacity 36% too high below 30K. The heat capacity, which like the msd
depends most on the lowest phonon energies, shows the proposed phonons
to be too soft (as do most sound velocities at 4.2K and the TO mode), so
their harmonic msd should be a little too large, not 9 to 10% too small.
The single crystal study of Cooper and Rouse could not settle it by
diffraction: extinction was severe and correlated with the harmonic
parameters, which they held at the values of a lattice dynamical model
fitted to the measured phonons (Elcombe and Pryor 1970). Those values,
the harmonic msd of the measured phonons, lie between the X-ray powder
and the neutron powder values, and the proposed curves are 2.2% (Ca) and
4.4% (F) above them, as expected for phonons a few per cent too soft,
the Materials Project 2.6% and 3.6%, the curves of NCrystal 4.4.6 13.8%
and 10.3%. So the measured phonons agree with the heat capacity on the
choice. The neutron powder and 100K X-ray values may hold other
contributions (static disorder, anharmonicity, systematic errors of the
refinements, no correction for thermal diffuse scattering). The values
recommended by Butt et al. (1993) from seven diffraction studies, with
uncertainties of 9%, lie between the two sets of curves (proposed 5.8%
and 4.2% below, NCrystal 4.4.6 4.9% and 1.1% above) and do not decide.

Total cross sections of the file of NCrystal 4.4.6 and the proposed file
at 293.15 and 20K:

![Cross sections](results/plots/xs.svg)

Without Bragg scattering the proposed file scatters 2.7% less at 293.15K
from 0.5 to 6.4 Aa (0.9% beyond), 0.75% less at 20K.

So the phonopy curves of phonondb are proposed:
`output/CaF2_sg225_CalciumFlouride.ncmat`, the data file of the validation
page, with the curves of the Materials Project
(`output/CaF2_sg225_CalciumFlouride_mp.ncmat`) as an extra data file. The
curves of NCrystal 4.4.6 appear only in the plots of this page
(`results/plots/`), not on the validation page. The
Materials Project is not preferred: with its Born charges its curves are
about as good for the heat capacity, entropy, displacements and the
energies at the zone centre, but worse below 10K (+7% against +3% below
6K), where the heat capacity tests the lowest phonon energies. None
agrees with the heat capacity within its uncertainties below 150K. Curves spliced or adjusted by hand were not made: there is no
measured spectrum or tabulated dispersion to adjust them to.

## Validation

On the validation page (`results/datalib/`), written for the proposed
file as the data file of the material, final (its texts describe that
file and never the curves of NCrystal 4.4.6):

- heat capacity: Huffman and Norwood (3.6 to 30K) and Todd (53 to 297K),
  per mol of CaF2 (divide_by 3), up to 150K, where Cp - Cv (1.1% at 150K,
  from the expansion and elastic constants of Huffman and Norwood)
  becomes larger than the difference between the curves of phonondb,
  the Materials Project and NCrystal 4.4.6 (0.9% at 150K).
- entropy: Todd at 298.16K and NIST-JANAF (calculated) from 100 to 1400K.
- msd of Ca and F: Cheetham et al. (B, neutron powder), Kleemiss et al.
  (100K) and Schreyer et al. (298K), the recommended B of Butt et al.,
  and the B of Cooper and Rouse (from the measured phonons of Elcombe
  and Pryor, shown as calculated).
- phonon dispersion: energies at the zone centre (Table III) and at X
  (fits beside Figs. 3 and 4) of Schmalzl et al., sound velocities of
  Huffman and Norwood (4.2K, 300K on request), and the branches of
  phonondb (tied to the proposed file) and of the Materials Project (tied
  to its data file).
- the VDOS (no measured spectrum).
- the curves of the Materials Project as an extra data file.

No total cross section plot (no measured data, see Sources).

## Open issues

- Adopt the phonondb VDOS (`output/`)? Question in `open.json`.
- If the curves of NCrystal 4.4.6 are kept, adopt the header alone
  (`output/CaF2_sg225_CalciumFlouride_oclimax.ncmat`, needs a patchid and
  changelog)? Question in `open.json`.
- The phonondb curves are still too soft (Cv +5% to +21% from 15 to 50K).
  Question in `open.json`.
- Measured displacements disagree with each other by up to 24%. Cooper
  and Rouse 1971 did not refine them for CaF2 (extinction): their values
  are those of Elcombe and Pryor 1970 from measured phonons, which favour
  the proposed curves. The recommended values of Butt et al. 1993 lie
  between the two sets of curves, within their uncertainties of 9%.
- Not read: the dispersion and temperature factors of Elcombe and Pryor
  1970, the displacements of Iizumi 1973, Strock and Batterman 1972 and
  Mair et al. 1983.
- Proposal for `UPSTREAM_ERRORS.md`: the title of COD 9007060 carries the
  suffix "; Sample: P = 0 GPa" (a COD artefact copied into the NCrystal
  header).
