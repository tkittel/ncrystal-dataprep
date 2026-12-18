# SiO2-alpha_sg154_AlphaQuartz

## Summary

- **Structure unchanged** (Antao et al. 2008, COD 9013321, X-ray powder:
  a=4.9134, c=5.4051 Aa), now written with the representative positions
  of the CIF file (Si .47 0 2/3 instead of the equivalent 0 .47 1/3).
- **uij added** for both sites (Si anisotropy 0.39, O 1.10), shapes at
  293K from phonondb (mp-7000, PBEsol, the other hand P3_121, inverted).
  They agree with the measured ones (Kihara 1990). Mean difference of the
  Bragg cross sections to the CIF file 0.37% (old file 0.62%).
- **Header**: phase range corrected ("0 to 850K" -> 0 to 847K, NIST-JANAF),
  COD 2100188 dropped from the compatible entries, COD 9005017, 9000775,
  2300370 and mp-6930 added, all five Antao authors, Kresse and
  Furthmuller reference completed, OCLIMAX authors fixed, a note on how
  the VDOS curves compare with measurements.
- **VDOS curves unchanged**: they are good. msd 0.0061 (Si) and 0.0119
  (O) Aa^2 at 293K against Ueq 0.0067 and 0.0126 (Kihara, 298K), and the
  JANAF entropy implies phonon energies within -0.3 to -3.8% of the curves
  from 100 to 800K (the deviation grows towards the transition, where
  quartz is strongly anharmonic).
- **Nothing proposed**: phonondb and Materials Project curves are no
  better (+1 to +3%, the other sign).

## Review of the existing file

| Source | a, c [Aa] | V [Aa^3] | Density | Si-O [Aa] | Bragg, mean diff. to COD 9013321 |
| --- | --- | --- | --- | --- | --- |
| COD 9013321 (Antao 2008, X-ray powder), old file | 4.9134 5.4051 | 113.01 | 2.6486 | 1.605-1.611 | |
| COD 9005017 (Kihara 1990, X-ray, 298K) | 4.9137 5.4047 | 113.01 | 2.6486 | 1.605-1.613 | 0.34% |
| COD 9000775 (Levien et al. 1980, X-ray, 1 atm) | 4.916 5.4054 | 113.13 | 2.6457 | 1.605-1.614 | 0.21% |
| COD 2300370 (Lignie et al. 2012, X-ray, 298K) | 4.9164 5.4084 | 113.21 | 2.6439 | 1.607-1.613 | 0.45% |
| COD 5000035 (Will et al. 1988, synchrotron powder) | 4.9124 5.4039 | 112.93 | 2.6504 | 1.605-1.611 | 0.64% |
| COD 2100188 (Caspi et al. 2005) | 4.9143 5.4058 | 113.06 | 2.6474 | 1.601-1.605 | 1.07% |
| mp-6930 (relaxed) | 4.9166 5.4316 | 113.71 | 2.6324 | 1.611-1.616 | 0.72% |
| new file | 4.9134 5.4051 | 113.01 | 2.6486 | 1.605-1.611 | 0.37% (0.62% old file, no uij) |

All room temperature refinements agree within 0.2% in volume, so the
structure is kept. COD 2100188 (listed as compatible) is from a paper on
aragonite ("On the structure of aragonite"). Its Si-O distances are 0.3%
short and it deviates most, so it is dropped. COD 9005017 and 9000775 use
an origin shifted by c/3. NCrystal loads them in permissive mode for the
comparison (`plots.bragg_from_cif(..., permissive=True)`).

Review finding, checked: the phase range was wrong. NIST-JANAF (table
O-037) has the alpha-beta transition at 847K.

## Sources

- COD 9013321: S. M. Antao, I. Hassan, J. Wang, P. L. Lee, B. H. Toby,
  Can. Mineral. 46, 1501 (2008). Structure used. Uiso Si 0.0062, O 0.0109
  Aa^2 (Ueq from its uij 0.0064, 0.0110).
- COD 9005017: K. Kihara, Eur. J. Mineral. 2, 63 (1990), single crystal at
  298K. Ueq Si 0.0067, O 0.0126 Aa^2.
- COD 9000775: L. Levien, C. T. Prewitt, D. J. Weidner, Am. Mineral. 65,
  920 (1980).
- COD 2300370: A. Lignie et al., J. Appl. Cryst. 45, 272 (2012), SiO2 end
  member at 298K. Ueq Si 0.0069, O 0.0124 Aa^2.
- COD 5000035: G. Will, M. Bellotto, W. Parrish, M. Hart, J. Appl. Cryst.
  21, 182 (1988).
- COD 2100188: E. N. Caspi et al., Acta Cryst. B 61, 129 (2005),
  https://doi.org/10.1107/S0108768105005240.
- mp-6930 (CC BY 4.0): CIF, and force constants (pheasy, PBE): msd Si
  0.0066, O 0.0129 Aa^2 at 293K. Not fully stable: imaginary modes down
  to -0.30 THz near Gamma on meshes of 16 and finer, and with these
  excluded and a Debye patch below the msd is Si 0.0064, O 0.0127.
- phonondb mp-7000 (A. Togo, PBEsol, CC BY 4.0, P3_121):
  https://mdr.nims.go.jp/datasets/ee371b43-32fd-4451-a705-f02fe8f2fb2d.
  Mesh 19x19x15, 12 slightly imaginary modes (lowest -0.43 THz). Mapped
  onto the P3_221 setting of the file with `phonons.match_setting`
  (inversion). msd Si 0.0062, O 0.0124 Aa^2 at 293K.
- NIST-JANAF table O-037 (quartz): Cp and S.

## Structure

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, U11 U22 U33 U12 U13 U23), from phonopy at
293K, against Kihara 1990:

| Site | phonondb | Kihara 1990 (298K) | Anisotropy |
| --- | --- | --- | --- |
| Si (3a, .2.) | 0.00674 0.00494 0.00627 0.00247 -0.00010 -0.00020 | 0.00734 0.00560 0.00666 0.00280 -0.00017 -0.00035 | 0.39 |
| O (6c, 1) | 0.01619 0.01171 0.01255 0.00949 -0.00337 -0.00526 | 0.01642 0.01193 0.01258 0.00936 -0.00303 -0.00478 | 1.10 |

`compare.check_uij` (d>0.5 Aa, 1869 hkl) agrees to 5e-13. With U13 and
U23 of O negated (the other hand) the deviation is 230.

## Dynamics

| | old file | phonondb | MP | measured |
| --- | --- | --- | --- | --- |
| msd Si at 293K [Aa^2] | 0.0061 | 0.0062 | 0.0066 | 0.0067 (Kihara), 0.0069 (Lignie), 0.0064 (Antao) |
| msd O at 293K [Aa^2] | 0.0119 | 0.0124 | 0.0129 | 0.0126 (Kihara), 0.0124 (Lignie), 0.0110 (Antao) |
| mean energy Si, O [meV] | 75.1, 68.7 | 73.6, 65.3 | 73.6, 65.4 | |
| phonon energies from S, 100-800K | -0.3 to -3.8% | +1.3 to +3.0% | +1.1 to +2.9% | |

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

The old curves (VASP, Phonopy and OCLIMAX) start at 9.5 meV, below which
NCrystal extrapolates them as E^2. They are slightly stiffer than the
measured entropy implies, and the phonondb and MP curves slightly softer,
by similar amounts. The msd of all three are within 10% of the X-ray Ueq.
No reason to change the curves. `output/` has data files with the
phonondb and MP curves, for the comparisons only.

## Validation

No measured total cross sections compared. Old and new file at 293.15
and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`): the JANAF heat
capacity and the phonondb VDOS curves.

## Open issues

None.

## References

- S. M. Antao, I. Hassan, J. Wang, P. L. Lee, B. H. Toby, Can. Mineral.
  46, 1501 (2008), https://doi.org/10.3749/canmin.46.5.1501, COD 9013321.
- K. Kihara, Eur. J. Mineral. 2, 63 (1990),
  https://doi.org/10.1127/ejm/2/1/0063, COD 9005017.
- L. Levien, C. T. Prewitt, D. J. Weidner, Am. Mineral. 65, 920 (1980),
  COD 9000775.
- A. Lignie, D. Granier, P. Armand, J. Haines, P. Papet, J. Appl. Cryst.
  45, 272 (2012), https://doi.org/10.1107/S0021889812003081, COD 2300370.
- G. Will, M. Bellotto, W. Parrish, M. Hart, J. Appl. Cryst. 21, 182
  (1988), https://doi.org/10.1107/S0021889887011567, COD 5000035.
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), table
  O-037.
- A. Togo, phonondb, mp-7000,
  https://mdr.nims.go.jp/datasets/ee371b43-32fd-4451-a705-f02fe8f2fb2d
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
