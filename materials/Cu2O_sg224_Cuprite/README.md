# Cu2O_sg224_Cuprite

## Summary

- **Dynamics replaced**: VDOS curves from the force constants of the
  Materials Project (mp-361, VASP and pheasy, with the Born charges and
  dielectric tensor of the same calculation) with the phonon energies
  below 20 meV scaled up by 15.2% (tapering to no change at 40 meV),
  fitted to the measured entropy at 298.15K (NIST-JANAF). The old curves
  (phonondb of 2018 with OCLIMAX) gave msd 1.75 (Cu) and 1.88 (O) times
  the displacements measured by Kirfel and Eichhorn 1990, and an entropy
  7% too high at room temperature. The new curves give msd 1.19 and 1.17
  times the measured ones, and the entropy within 2.3% from 100 to 500K.
  The Born charges (`fetch.mp_born`, applied by `phonons.load_mp`) raise
  the msd by 5% (Cu) and 6% (O), scaled or not: without them the data
  file had 0.0216 and 0.0207 Aa^2 (scale factor 1.151). The scaling is
  an empirical correction of the calculation: a decision for the
  maintainer. The old curves, and the unscaled ones, with the new header,
  are kept in `output/` for comparison.
- **Measured elastic constants** (Hallberg and Hanson 1970, from Table I
  of Gupta et al. 2014) support the correction: C44 is 10.9 GPa against
  2.7 GPa of the Materials Project (2.4 GPa phonondb), so its transverse
  acoustic modes are too soft. The measured INS densities of states are
  only figures and were not digitised (see Sources).
- **uij added** for Cu (U12=U13=U23<0: smaller displacements along the
  O-Cu-O axis [111]), shape from the same calculation, which agrees with
  the measured shape (anisotropy 0.13 in both). O is isotropic.
- Structure unchanged (Kirfel and Eichhorn 1990, a=4.2685 Aa).
- Header: the measured C44 with reference [5] (Gupta et al. 2014),
  phase range 0 to 1517K (melting point in NIST-JANAF, was 1500K),
  COD 9005769 added to the compatible structures, dynamics sources and
  checks, references (the dead phonondb address and the OCLIMAX citation,
  with a wrong author list, are gone with the old curves).

## Review of the existing file

The VDOS curves came from phonondb (2018 version, mp-361) through
OCLIMAX (K. Ramic). The review found the dynamics clearly wrong.
Confirmed:

| | old file | MP, unscaled | new file | measured |
| --- | --- | --- | --- | --- |
| msd at 293.15K, Cu [Aa^2] | 0.0333 | 0.0298 | 0.0226 | 0.0190 (Ueq, Kirfel and Eichhorn 1990) |
| msd at 293.15K, O [Aa^2] | 0.0354 | 0.0284 | 0.0219 | 0.0188 |
| S(100K) - S(JANAF) [J/(K mol)] | +6.77 | +6.32 | +0.84 | (37.09) |
| S(298.15K) - S(JANAF) [J/(K mol)] | +6.54 | +6.36 | -0.01 | (92.36) |
| S(500K) - S(JANAF) [J/(K mol)] | +5.62 | +5.57 | -0.89 | (127.00) |

All calculations (old file, current phonondb, Materials Project) have
nearly the same entropy, 7 to 9% too low phonon energies (in the mean of
ln E) from 100 to 500K, and msd far above the measured ones. Their high
energy (O) modes agree with each other.

Phase range: NIST-JANAF has the melting point of Cu2O at 1516.7K, the
file said 1500K.

Compatible structures: COD 9005769 (Hafner and Nagel 1983, a=4.2696 Aa)
agrees within 0.33% in Bragg cross section (added). The other listed
entries are kept: COD 1000063 (Neuburger 1930, a=4.252, 1.9%), COD 1010941
(a=4.26) and 1010963 (a=4.258) (cells from the COD search, not fetched),
and mp-361 (current CIF, a=4.2467, 2.4%).

## Sources

- COD 9007497: A. Kirfel and K. Eichhorn, Acta Cryst. A46 (1990) 271,
  https://doi.org/10.1107/S0108767389012596: structure and anisotropic
  displacements (U11=0.0190 and U12=-0.00084 for Cu, U11=0.0188 Aa^2 for
  O, room temperature, synchrotron X-rays).
- COD 9005769 (Hafner and Nagel 1983), 1000063 (Neuburger 1930), mp-361:
  compared.
- Materials Project force constants of mp-361 (VASP, pheasy, CC BY 4.0),
  at its relaxed cell a=4.231 Aa, with the Born charges and dielectric
  tensor of the same calculation (`input/mp-361_born.json`): VDOS and uij
  used.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
- phonondb mp-361 (A. Togo, PBEsol, CC BY 4.0, a=4.213 Aa):
  https://mdr.nims.go.jp/datasets/68971256-6919-4e62-96cd-8c806ce3f528,
  compared. Its uij are nearly isotropic (U12=+0.0002, anisotropy 0.016).
- NIST-JANAF table Cu-019 (Cu2O, crystal): entropy and Cp.
- M. K. Gupta et al., J. Appl. Phys. 115 (2014) 093507,
  https://doi.org/10.1063/1.4867437 (arXiv:1311.4701),
  and C. N. Saunders et al., Phys. Rev. B 105 (2022) 174308 (accepted
  manuscript at OSTI 1873803): measured and calculated phonons of Cu2O.
  The lowest modes soften under pressure (negative Grueneisen parameters
  below 6.5 meV, and down to -4 at X), and are strongly anharmonic: the
  whole lowest TA branch shifts up in energy from 10 to 300K (Saunders
  et al.). Gupta et al. quote the measured elastic constants (C11 121,
  C12 105, C44 10.9 GPa, J. Hallberg and R. C. Hanson, Phys. Status
  Solidi B 42 (1970) 305) in their Table I, with their own PBE values at
  a=4.31 Aa (127.2, 105.4, 6.3 GPa). The measured
  densities of states are only given as figures (Gupta Fig. 2, Saunders
  Fig. 3a). They were not digitised: `fetch.digitised` follows black
  curves in JPEG images, while the curves of Saunders et al. are coloured
  in other images, and those of Gupta et al. overlap at low resolution.
- EXFOR: searched for Cu2O, cuprite, cuprous oxide, copper oxide, CuO,
  and `29-CU-CMP` (only YBCO) and `8-O-CMP` targets with Cu. No thermal
  data.

## Structure

Unchanged: Pn-3m (origin choice 1), O at (0,0,0), Cu at (1/4,1/4,1/4),
a=4.2685 Aa. Bragg cross sections at 293.15K of the structures compared
(the old file differs only by its dynamics: its larger msd lowers the
Bragg peaks at short wavelengths, by 12% on average):

![Structures compared](results/plots/structures.svg)

**uij of Cu** (site 4b, -3m): U11=U22=U33=0.03216, U12=U13=U23=-0.001411
Aa^2 (Materials Project, 293K): msd 0.0293 along [111] and 0.0336
perpendicular (anisotropy 0.13). Kirfel and Eichhorn: 0.0173 and 0.0198
(0.13). phonondb has nearly isotropic Cu (anisotropy 0.016, opposite
sign), so it is not used. The uij change the Bragg cross section by 0.22%
on average. With those of Kirfel and Eichhorn instead it differs by less
than 0.01%.
`compare.check_uij` (spglib hall number 521, d>0.5 Aa, 808 hkl) agrees to
1e-14, negating the off-diagonal uij gives deviations of 0.7.

## Dynamics

The calculations are at cells 0.9% (Materials Project) and 1.3%
(phonondb, PBEsol) smaller than the measured one. Cu2O has modes that
soften under pressure (see Sources), so the low energy phonons of the
calculations are probably too soft: the smaller the cell, the larger the
msd (phonondb 0.0392 converged, MP 0.0322, measured 0.019 Aa^2 for Cu).
The high energy modes (O, 65 to 85 meV) are much less affected.

The measured elastic constants show the same. From the acoustic slopes
near Gamma (`elastic_check` in `scripts/plots.py`):

| GPa | C11 | C12 | C44 | C'=(C11-C12)/2 |
| --- | --- | --- | --- | --- |
| measured (Hallberg and Hanson 1970) | 121 | 105 | 10.9 | 8 |
| Materials Project (a=4.231 Aa) | 140.9 | 127.2 | 2.7 | 6.9 |
| phonondb (a=4.213 Aa) | 150.5 | 142.2 | 2.4 | 4.1 |
| Gupta et al. 2014, PBE (a=4.31 Aa) | 127.2 | 105.4 | 6.3 | 10.9 |

C44 sets the slope of the transverse acoustic branches along [100]. It is
4 times too small in both calculations, which puts too many modes at low
energy. The calculation of Gupta et al. at a larger cell is closer, as
expected from the negative Grueneisen parameters.

A uniform scaling of all energies cannot fix both: fitted to the entropy
at 298.15K (factor 1.11), it still leaves msd 1.27 (Cu) and 1.23 (O)
times the measured ones, moves the O modes 11% up, and makes Cv 5% too
low at room temperature. Scaling only the energies below 20 meV (factor
1.152,
tapering linearly to 1 at 40 meV, in the sparsely populated region
between the Cu and O bands) fits the entropy at 298.15K, and then also matches the
entropy at 100 and 500K (within 1.2% in phonon energy) and the measured
msd within 19%. The result hardly depends on the taper: 15 to 30 meV and
25 to 50 meV give the same msd within 2% (`taper_check` in
`scripts/plots.py`).

![VDOS](results/plots/vdos.svg)

![Entropy](results/plots/entropy.svg)

Heat capacity (Cv/Cp(JANAF)-1 at 100, 200, 298.15 and 500K: old file
+0.036, -0.013, -0.024, -0.031 and new file -0.005, -0.018, -0.024, -0.030):

![Heat capacity](results/plots/heatcapacity.svg)

![msd](results/plots/msd.svg)

Choice for the maintainer: the new curves (an empirical correction of a
DFT calculation, supported by entropy, heat capacity and displacements),
the unscaled Materials Project curves (`output/Cu2O_sg224_Cuprite_unscaled.ncmat`),
or the old ones (`output/Cu2O_sg224_Cuprite.ncmat`). A phonon calculation
at the measured cell (not done here) would likely make the correction
unnecessary.

## Validation

No measured thermal cross sections exist in EXFOR, so there is no
validation plot definition. Old and new file at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity (100 to 298.15K, where
Cp - Cv exceeds the difference between the scaled and unscaled curves) and
entropy (to 1500K) against NIST-JANAF Cu-019, of the msd of Cu and O and
the uij of Cu against Kirfel and Eichhorn 1990 (room temperature, taken as
293K), and of the phonon spectra (no measured data in numbers, the elastic
constants in the comment), with the unscaled Materials Project curves as
an extra data file, and the summary of `results/summary.md`.

## Open issues

- Empirically corrected curves, unscaled curves or the old ones: for the
  maintainer.
- A phonon calculation at the measured cell (a=4.2685 Aa), or a measured
  VDOS in numbers (Saunders et al. 2022, Gupta et al. 2014,
  not asked for), to replace the correction. Digitising their figures
  would need `fetch.digitised` to read coloured curves and non-JPEG
  images.
- The anharmonicity of the low energy modes is not modelled.
