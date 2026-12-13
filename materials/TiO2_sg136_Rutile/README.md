# TiO2_sg136_Rutile

## Summary

- **Structure unchanged** (Meagher and Lager 1979, COD 9004141, X-ray
  single crystal at 25C: a=4.593, c=2.959 Aa, O at x,x,0 with x=0.3051),
  now written with the representative O position of the CIF file.
- **uij added** for both sites (Ti anisotropy 0.50, O 0.87), shapes at
  293K from phonondb (mp-2657, PBEsol). Bragg cross sections change by
  0.34% on average.
- **Header**: phase range corrected ("873 to 2000K" -> 0 to the melting
  point at 2130K), COD 1534781 (a high temperature cell) dropped from the
  compatible entries, COD 9001681 and 9007531 added, dead phonondb address,
  tool name and OCLIMAX authors fixed, a note that the VDOS curves are too
  soft.
- **VDOS curves unchanged** (policy of this batch), but they are wrong:
  msd of Ti 0.0166 Aa^2 at 293K against 0.0061 measured, and the measured
  entropy implies phonon energies 6-12% higher.
- **Proposed** (`output/TiO2_sg136_Rutile.ncmat`, a decision for the
  maintainer): phonondb curves with the transverse acoustic (TA) energies
  scaled up by 1.50, the ratio of measured to calculated TA energies at
  the zone boundary. It reproduces the measured msd (Ti 0.0060, O 0.0045
  Aa^2), entropy (within 1.3% in phonon energy, 100-1000K) and heat
  capacity (within 3%).

## Review of the existing file

| Source | a, c [Aa] | V [Aa^3] | Density | Ti-O [Aa] | Bragg, mean diff. to COD 9004141 |
| --- | --- | --- | --- | --- | --- |
| COD 9004141 (Meagher and Lager 1979, X-ray, 25C), old file | 4.593 2.959 | 62.42 | 4.249 | 1.947-1.982 | |
| COD 9015662 (Howard et al. 1991, neutron powder) | 4.5937 2.9587 | 62.44 | 4.248 | 1.949-1.980 | 0.19% (uij fixed) |
| COD 9001681 (Swope et al. 1995, X-ray, 300K, Ti 0.992) | 4.5922 2.9574 | 62.37 | 4.233 | 1.947-1.981 | 0.31% |
| COD 9007531 (Baur and Khan 1971, X-ray) | 4.5941 2.9589 | 62.45 | 4.247 | 1.945-1.986 | 0.46% |
| COD 1534781 (Seki et al. 1984, high temperature study) | 4.6107 2.9732 | 63.21 | 4.197 | 1.955-1.991 | 2.01% |
| mp-2657 (relaxed) | 4.5998 2.9592 | 62.61 | 4.236 | 1.952-1.980 | 0.68% |
| phonondb mp-2657 (PBEsol) | 4.5991 2.9443 | 62.28 | | | |
| new file | 4.593 2.959 | 62.42 | 4.249 | 1.947-1.982 | 0.16% (0.39% without uij) |

All room temperature refinements agree within 0.05% in a and c, so the
structure is kept. The old file listed O as .1949 .8051 1/2, an equivalent
position; the new one uses the CIF's x,x,0.

COD 1534781 (listed as compatible) has a cell 1.3% larger in volume: it is
from a study of rutile at high temperatures, with no temperature in the
entry. Dropped. Howard et al. 1991 agrees best, but its uij columns are
mixed up in COD (see below), so NCrystal refuses the CIF file and it can
not be listed.

Review findings, checked:

- msd of Ti 0.0166 Aa^2 at 293K against Ueq 0.0061 (Howard 1991):
  confirmed (0.01657 against 0.00607; Swope 1995: 0.0062). O: 0.0058
  against 0.0046 and 0.0052.
- DFT Ti peak at about 9 meV against 14 meV measured: confirmed. The first
  peak of the neutron-weighted DOS of phonondb is at 10.5 meV, while Lan
  et al. 2015 measured it at 14 meV at 300K; the TA energies at X and Z
  are 8.25 and 10.47 meV against 12.77 and 15.25 meV measured (Traylor et
  al. 1971, as given in Table II of Lan et al.).
- Bragg too low at short wavelengths: the stdlib file gives 15% less Bragg
  scattering at 0.8-1 Aa (293K) than the proposed file.
- Wrong phase range: confirmed. NIST-JANAF (table O-043) has rutile as
  the crystal from 0K to the melting point at 2130K.

## Sources

- COD 9004141: E. P. Meagher, G. A. Lager, Can. Mineral. 17, 77 (1979),
  sample at 25C. Structure used.
- COD 9015662: C. J. Howard, T. M. Sabine, F. Dickson, Acta Cryst. B 47,
  462 (1991), neutron powder. Its uij are in the order 11 12 13 22 23 33
  but labelled 11 22 33 12 13 23 (`UPSTREAM_ERRORS.md`); `plots.py`
  relabels them for the comparisons. Ueq Ti 0.00607, O 0.00463 Aa^2.
- COD 9001681: R. J. Swope, J. R. Smyth, A. C. Larson, Am. Mineral. 80,
  448 (1995), X-ray at 300K. Ueq Ti 0.0062, O 0.0052 Aa^2.
- COD 9007531: W. H. Baur, A. A. Khan, Acta Cryst. B 27, 2133 (1971).
- COD 1534781: H. Seki, N. Ishizawa et al., J. Ceram. Assoc. Japan 92, 219
  (1984).
- mp-2657 (CC BY 4.0): CIF, and force constants (pheasy, PBE, 12-atom
  cell): 748 imaginary modes (lowest -1.48 THz, at X and Z), so only
  compared.
- phonondb mp-2657 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/52c93f4e-c19d-4dec-8d63-616f19207388.
  Mesh 17x17x27, 8 slightly imaginary modes (lowest -0.25 THz), stable on
  a coarser mesh.
- NIST-JANAF table O-043 (rutile): Cp and S.
- T. Lan et al., Phys. Rev. B 92, 054304 (2015) (arXiv 1502.04667): Table
  II, TA energies at 300K (from Traylor et al. 1971), and the measured
  DOS (peak of the TA modes at 14 meV, read from the text).
- EXFOR: no total cross sections of TiO2. Searched (all processes) for
  `TIO2|TI-O2|RUTILE|TITAN.*OXID` and `22-TI-CMP`: Dunning 1935
  (12634020, one thermal point of an unspecified TiO2 sample) and Guber
  2011 (14324007, 14324008, transmission above 10 eV) only.

## Structure

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K:

| Site | U11=U22, U33, U12 (U13=U23=0) | msd per axis | Anisotropy | Measured (Howard 1991) |
| --- | --- | --- | --- | --- |
| Ti (2a, mmm) | 0.01357, 0.008092, -0.0004298 | [001] 0.0081, [110] 0.0131, [1-10] 0.0140 | 0.50 | 0.0068, 0.0046, -0.0004 |
| O (4f, m2m) | 0.005548, 0.004483, -0.002258 | [110] 0.0033, [001] 0.0045, [1-10] 0.0078 | 0.87 | 0.0052, 0.0035, -0.0020 |

The shapes agree with the measured ones (same signs of U12, smallest
displacement of Ti along c, of O along the Ti-O bond [110]).
`compare.check_uij` (d>0.5 Aa, 954 hkl) agrees to 1e-12; with U12 of O
negated the deviation is 930.

## Dynamics

| | old file | proposed | phonondb | MP | measured |
| --- | --- | --- | --- | --- | --- |
| msd Ti at 293K [Aa^2] | 0.0166 | 0.0060 | 0.0119 | 0.0199 | 0.0061 (Howard), 0.0062 (Swope) |
| msd O at 293K [Aa^2] | 0.0058 | 0.0045 | 0.0053 | 0.0054 | 0.0046 (Howard), 0.0052 (Swope) |
| mean energy Ti, O [meV] | 29.1, 51.4 | 34.0, 53.0 | 31.5, 52.2 | 31.7, 52.2 | |
| S at 298.15K [J/(K mol atoms)] | 19.56 | 16.76 | 18.51 | | 16.76 (JANAF) |
| phonon energies from S, 100-1000K | +6 to +12% | -1.3 to +0.3% | +4 to +8% | | |

(MP: phonopy msd of the force constants, with many imaginary modes.)

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

The old curves (phonondb 2018 and OCLIMAX) start at 4.5 meV, below which
NCrystal extrapolates them as E^2 with a high density, and their Ti
modes are softer than those of the current phonondb. The current
phonondb curves are better, but still too soft: their TA modes are 1.46
(Z) to 1.55 (X) times below those measured at 300K. These modes are
strongly anharmonic: they soften to instability on expansion in
quasiharmonic calculations, but stiffen with temperature in
measurements and in molecular dynamics (Lan et al. 2015), so a harmonic
0K calculation underestimates them.

The proposed curves (`produce.py`) map the phonondb energies E below
e1=11 meV (the TA modes; the highest TA energy at the zone boundary is
10.9 meV at A) to 1.50 E (the mean of the ratios at X and Z), linearly
between e1 and e2, and unchanged above e2. Only e2 is fitted, to the
JANAF entropy at 298.15K: 43.8 meV. All other checks are then
independent: msd of Ti and O within 2% of Howard's Ueq, entropy within
1.3% in phonon energy from 100 to 1000K (2.3% at 1500K, where Cp is
anharmonic), Cv/Cp-1 between -0.03 and +0.03 up to 1000K (old file: +0.19
at 100K). The mapped TA energies at X and Z are 12.4 and 15.7 meV
(measured 12.77 and 15.25).

The mapping is crude: it compresses the modes between 16.5 and 43.8 meV
by 17%, and the first peak of the neutron-weighted DOS (broadened by 1.5
meV) is at 16.8 meV instead of the measured 14 meV. With a scale of 1.33
(the ratio of the measured to the calculated peak) the taper must extend
to 95 meV and Ti gets 0.0072 Aa^2. `output/TiO2_sg136_Rutile_unscaled.ncmat`
has the phonondb curves without scaling.

## Validation

Neutron-weighted DOS at 300K measured by Lan et al. 2015 (ARCS,
corrected for multiphonon and multiple scattering), digitised by
`fetch.py` from Figs. 2(a) and 3(a) of arXiv:1502.04667v2, against
sigma/M weighted sums of the curves (broadened by an assumed resolution:
2.5 meV FWHM at Ei=75meV, 1.0 meV at Ei=30meV), and the AIMD (LDA) curve
of their Fig. 2(b):

![Neutron-weighted DOS](results/plots/ins.svg)

| | first peak [meV] | peaks 2, 3, 4 [meV] |
| --- | --- | --- |
| measured, Ei=75meV / 30meV | 14.2 / 13.3 (flat top 13-14) | 26.6, 37, 50 |
| old file | 9.2 | 24.5, 35.5, 46.5 |
| phonondb, MP (unscaled) | 10.4, 9.6 | about the same as the old file |
| proposed | 17.1 | 28, 37, 46.5 |
| AIMD at 300K (Lan) | 15.5 | |

All harmonic calculations put the TA band 4-5 meV too low, and most other
features 2-4 meV too low; the proposed curves put the TA band 3-4 meV too
high. Below 26 meV the proposed curves are closest to the measurement
(area of the absolute difference 0.40, against 0.68-0.74), while over
0-65 meV all are equally far (0.29-0.31). The anharmonic AIMD is closest in
the TA band. The digitised curves are reproducible to 0.1 meV (one pixel)
and agree with the peak positions marked in the figures (14.2, 13.8 meV).

No measured total cross sections (EXFOR). Old, new and proposed file at
293.15 and 77K (absorption by Ti dominates at long wavelengths):

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the JANAF heat
capacity and the phonondb VDOS curves.

## Open issues

- Decision: replace the VDOS curves by the proposed ones (empirical scaling
  of the TA modes, justified by their measured anharmonic stiffening).
- No candidate matches the measured DOS (Validation). Curves from an
  anharmonic calculation at 300K are being tried.
- The dispersion tables of Traylor et al. 1971 were not available as
  numbers (`PAPERS_WANTED.md`); with them the TA modes could be checked
  branch by branch.
- The TA energy at M is ambiguous (phonondb has two low branches, 6.7 and
  8.5 meV, against 12.15 measured), so only X and Z are used.

## References

- E. P. Meagher, G. A. Lager, Can. Mineral. 17, 77 (1979), COD 9004141.
- C. J. Howard, T. M. Sabine, F. Dickson, Acta Cryst. B 47, 462 (1991),
  https://doi.org/10.1107/S010876819100335X, COD 9015662.
- R. J. Swope, J. R. Smyth, A. C. Larson, Am. Mineral. 80, 448 (1995),
  COD 9001681.
- W. H. Baur, A. A. Khan, Acta Cryst. B 27, 2133 (1971),
  https://doi.org/10.1107/S0567740871005466, COD 9007531.
- J. G. Traylor, H. G. Smith, R. M. Nicklow, M. K. Wilkinson, Phys. Rev.
  B 3, 3457 (1971), https://doi.org/10.1103/PhysRevB.3.3457
- T. Lan et al., Phys. Rev. B 92, 054304 (2015),
  https://doi.org/10.1103/PhysRevB.92.054304, arXiv:1502.04667
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  O-043.
- A. Togo, phonondb, mp-2657,
  https://mdr.nims.go.jp/datasets/52c93f4e-c19d-4dec-8d63-616f19207388
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
