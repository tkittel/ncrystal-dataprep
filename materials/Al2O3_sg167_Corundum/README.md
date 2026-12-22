# Al2O3_sg167_Corundum

## Summary

- **Structure unchanged** (Kirfel and Eichhorn 1990, COD 9007498: cell of
  their synchrotron data at 295K, positions of their refit MULSF of the
  X-ray data of Lewis et al. 1982), now written at the representative
  positions of the CIF file (Al 0,0,z with z=0.35218, O x,0,1/4).
- **uij of O added**, shape from the refinement MUSY of Kirfel and
  Eichhorn (synchrotron, 295K, the best of their four). Al stays
  isotropic: its MUSY anisotropy is 0.016, below the threshold of 0.05.
  Bragg cross sections change by 0.1% on average.
- **Header**: phase range (0K to the melting point at 2327K, NIST-JANAF),
  mp-1143 added, journal of Lodziana and Parlinski fixed, note on the
  cell and positions, and a note that the VDOS curves are too soft.
- **VDOS curves unchanged** (a decision for the maintainer), but too soft:
  their harmonic heat capacity (Cv) is above the measured Cp by 42% at
  50K, 27% at 100K and 5.1% at 298K, which is impossible as Cv can not
  exceed Cp. The excess is mostly from Al.
- **Proposed** (`output/Al2O3_sg167_Corundum.ncmat`): the curves of
  phonondb mp-1143 (PBEsol) as they are. Cv +11% at 50K, +8.2% at 100K,
  +1.3% at 298K. Acoustic phonons 5% softer than measured at 20K.

## Review of the existing file

| Source | a, c [Aa] | V [Aa^3] | Density | Al-O [Aa] | Bragg, mean diff. to COD 9007498 |
| --- | --- | --- | --- | --- | --- |
| COD 9007498 (Kirfel 1990, MULSF), old and new file | 4.757 12.988 | 254.52 | 3.991 | 1.854-1.971 | old 0.10%, new 0.01% |
| COD 9007496 (Lewis 1982) | 4.7602 12.993 | 254.98 | 3.984 | 1.855-1.972 | 0.43% |
| COD 2101056 (Maslen 1993, synchrotron) | 4.754 12.982 | 254.09 | 3.998 | 1.853-1.970 | 0.26% |
| COD 2300448 (powder, 298K) | 4.7582 12.99 | 254.69 | 3.989 | 1.854-1.972 | 0.35% |
| COD 9007634 (Ishizawa 1980, 300K) | 4.754 12.99 | 254.25 | 3.996 | 1.852-1.972 | 0.33% |
| COD 9008081 (Wyckoff) | 4.7589 12.991 | 254.79 | 3.987 | 1.856-1.969 | 0.44% |
| mp-1143 (relaxed, PBE) | 4.805 13.116 | 262.26 | 3.874 | 1.873-1.989 | 3.6% |

All refinements at room temperature agree within 0.15% in a and c, so the
structure is kept. The old file listed Al at 0,0,0.14782 and O at
0,0.30625,1/4, equivalent positions.

Triage claims, checked:

- Cv of the file above Cp (Ditmars et al. 1982) by 27% at 100K and 5% at
  298K: confirmed (26.9% and 5.1%). phonondb +8.2% and +1.3%: confirmed.
- msd of Al at 293K (0.00335 Aa^2) above the X-ray values: confirmed, but
  the triage compared with MULSF (0.00265), a refit of older data. The
  authors' own synchrotron refinement MUSY gives 0.00243 at 295K.
- U11 and U22 of O swapped in COD 9007496 and 9007498: not so. U11, U22,
  U33, U23 are as printed. Only U12 is wrong: U11/2 instead of U22/2
  (site x,0,1/4 with the 2-fold axis along a). Fixed in `plots.py` before
  use.
- COD 9007498 is not the synchrotron refinement but MULSF, with the
  synchrotron cell (Kirfel and Eichhorn, Table 6).
- EXFOR 14302002 not a factor 10 below the other sets: confirmed (20 to
  40% below, see Validation).

## Sources

- COD 9007498: A. Kirfel, K. Eichhorn, Acta Cryst. A 46, 271 (1990),
  https://doi.org/10.1107/S0108767389012596. Read. Table 6: positions and
  uij of four refinements at 295K (Table 2), in `input/`.
  MUSY: Ueq Al 0.00243, O 0.00285 Aa^2 (corrected for thermal diffuse
  scattering). MULSF values are 10(3)% larger (text): the difference is
  between the data sets, not the models.
- COD 9007496: J. Lewis, D. Schwarzenbach, H. D. Flack, Acta Cryst. A 38,
  733 (1982), https://doi.org/10.1107/S0567739482001478. Read. Table 3,
  refinement f2, room temperature (taken as 293K): Ueq Al 0.00285, O
  0.00343 Aa^2. No correction for thermal diffuse scattering mentioned.
- COD 2101056, 2300448, 9007634, 9008081, 9007635 (2170K), 1000032
  (Rietveld), 2300375 (O tensor not positive definite): structure
  comparison only. 9007634 has odd uij (O U11 = U22, Al U33 0.0019
  against U11 0.0051) and is not used for uij.
- mp-1143 (CC BY 4.0): CIF, and force constants (pheasy, PBE, 3x3x3
  supercell of the rhombohedral cell, 270 atoms).
- phonondb mp-1143 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/085cd23e-52cd-43fa-8d44-27371dcc82d5.
  2x2x1 supercell of the hexagonal cell (120 atoms). Mesh 21x21x21, no
  imaginary modes.
- Z. Lodziana, K. Parlinski, Phys. Rev. B 67, 174106 (2003),
  https://doi.org/10.1103/PhysRevB.67.174106. Read. Source of the curves
  of the file (Fig. 5, digitised). GGA (PW91), 80-atom supercell, forces
  at Gamma only. The relaxed cell is 0.5% too large and their Gamma
  frequencies are 7 to 9% below the experimental ones they quote
  (Table II), which fits the soft curves.
- D. A. Ditmars et al., J. Res. Natl. Bur. Stand. 87, 159 (1982),
  https://doi.org/10.6028/jres.087.012. Read. Table 2: Cp of SRM 720
  sapphire, 10 to 1020K used. Accuracy 10% near 10K, about 1% near 50K,
  0.1% from 100 to 350K. Its values are those of NIST-JANAF Al-096 at 100
  and 200K. Some subscript digits of the scan were settled with the
  smoothing functions of the paper (eqs. 1, 2).
- H. Schober, D. Strauch, B. Dorner, Z. Phys. B 92, 273 (1993),
  https://doi.org/10.1007/BF01308745. Read. Tables 5 to 11: phonon
  frequencies measured at 20K by inelastic neutron scattering along
  Gamma-Z, Gamma-A, Gamma-D (all values in `input/`). Errors in
  brackets, else 0.3 THz (their convention). The wave vector
  resolution is poor (text), which raises the measured acoustic
  frequencies near Gamma, so the acoustic comparison uses xi 0.15 to 0.25.
- NIST-JANAF Al-096: Cp and S.
- EXFOR 31743002 (Cantargi 2015, single crystal, 293K), 13761006 (Harvey
  1977, single crystal, thick direction), 14302002 (Mildner 1993, sapphire
  filters). 13761007 (the thin direction of the same crystal) is not kept:
  it is much noisier, with points down to 1/100 of the others near 6 meV.

Not checked (no decision depends on them): Mildner et al., J. Appl.
Cryst. 26, 438 (1993), behind EXFOR 14302002. Loong, J. Eur. Ceram. Soc.
19, 2241 (1999), measured phonon spectrum in a figure only. Elastic
constants and thermal expansion of sapphire (the acoustic branches of
Schober et al. serve instead of elastic constants, and Cp - Cv only
matters above 400K, see Dynamics).

## Structure

![Structures compared](results/plots/structures.svg)

**uij of O** (Aa^2, CIF convention, before NCrystal scales them to the
msd of the VDOS), MUSY of Kirfel and Eichhorn with U12 = U22/2 and
U13 = U23/2: 0.00265 0.00288 0.0031 0.00144 0.00033 0.00066.
`review.check_uij` (d>0.5 Aa, 1210 hkl) agrees to 2e-13. With U13 and
U23 negated the deviation is 2.1.

| Source | Ueq Al (anisotropy) | Ueq O (anisotropy) |
| --- | --- | --- |
| Kirfel 1990 MUSY (synchrotron, 295K) | 0.00243 (0.016) | 0.00285 (0.469) |
| Kirfel 1990 IAMSY (same data) | 0.00241 (0.066) | 0.00285 (0.473) |
| Kirfel 1990 MULSF (data of Lewis 1982) | 0.00265 (0.064) | 0.00313 (0.505) |
| Lewis 1982 f2 | 0.00285 (0.060) | 0.00343 (0.553) |
| phonondb, phonopy at 293K | 0.00289 (0.066) | 0.00333 (0.392) |
| MP, phonopy at 293K | 0.00285 (0.070) | 0.00330 (0.399) |

Al is nearly isotropic in all: 0.06 to 0.07, just above the threshold,
except MUSY and IAMLSF (0.015, a refit of the Lewis data). The threshold
was applied to the refinement used (MUSY), so Al has no uij. O: the longest axis is the same in all, phonondb less anisotropic.

## Dynamics

![VDOS](results/plots/vdos.svg)

| | old file | proposed (phonondb) | MP | measured |
| --- | --- | --- | --- | --- |
| msd Al at 295K [Aa^2] | 0.00336 | 0.00296 | 0.00292 | 0.00243 (MUSY), 0.00285 (Lewis, 293K) |
| msd O at 295K [Aa^2] | 0.00349 | 0.00340 | 0.00336 | 0.00285 (MUSY), 0.00343 (Lewis, 293K) |
| mean energy Al, O [meV] | 49.8, 62.6 | 53.1, 65.5 | 53.2, 65.5 | |
| Cv/Cp-1 at 10, 20, 30K | -18, -10, +15% | +4, +7, +9% | -11, -7, -1% | accuracy 10% at 10K |
| Cv/Cp-1 at 50, 100K | +42, +27% | +11, +8.2% | +8.6, +8.1% | 1%, 0.1% |
| Cv/Cp-1 at 200, 298K | +11, +5.1% | +3.5, +1.3% | +3.4, +1.2% | 0.1% |
| S at 298.15K [J/(K mol atoms)] | 11.55 | 10.61 | 10.59 | 10.19 (JANAF) |
| acoustic, xi 0.15-0.25: measured/calculated, weighted (chi^2/n) | | 1.054(13) (0.3) | 1.070(14) (2.4) | Schober, 20K, 21 values |
| optical above 8.5 THz: calculated/measured-1 (rms) | | -0.9% (1.9%) | -1.0% (3.0%) | 364 values |

![Heat capacity](results/plots/heatcapacity.svg)

Cv can not exceed Cp, so wherever Cv is above Cp the excess is a lower
bound of the error, whatever Cp - Cv is. No data on Cp - Cv are needed
below 300K.

Per element (Cv in J/(K mol atoms) of each element):

| | Al at 50K | O at 50K | Al at 100K | O at 100K | Al at 298K | O at 298K |
| --- | --- | --- | --- | --- | --- | --- |
| old file | 0.700 | 0.245 | 4.77 | 2.26 | 18.21 | 15.55 |
| proposed | 0.499 | 0.225 | 3.95 | 2.00 | 17.56 | 14.96 |

The excess of the old curves is mostly from Al (40% above the proposed
at 50K, O 9%). The msd says the same: Al of the old file is 38% above
MUSY and 18% above Lewis, the proposed 21% and 4%. For O both candidates
are within 2% of Lewis and 19 to 22% above MUSY. The two X-ray data sets
differ by 15 to 20%, so the msd alone does not settle O.

Where the candidates differ by more than the measurement uncertainty:

- Old file against proposed: at all temperatures from 10 to 400K, except
  near 25K where the curves cross (30K: 6% apart against about 3%, 100K:
  19% against 0.1%, 298K: 3.8% against 0.1%). From 500K on they differ
  by 1% or less, and all fall below Cp (by 2 to 4.5% at 600 to 1000K),
  which is where Cp - Cv matters: there the heat capacity does not
  decide.
- phonondb against MP: only from 15 to 40K (30K: +8.6% against -1.1%,
  accuracy about 3%). From 60K on they agree within 1%.

![Thermodynamics against NIST-JANAF](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

![Dispersion](results/plots/dispersion.svg)

(The same as the dispersion plot for ncrystal-datalib, see Validation,
kept here so that it can be reviewed before the website is built.)

Against the dispersion measured at 20K, phonondb is better than MP:
the longitudinal acoustic branch of MP along Gamma-Z is 20 to 30% too
soft at xi up to 0.2 (visible in the plot), its acoustic branches do not
scale as one (chi^2/n 2.4 against 0.3) and its optical modes scatter
more (rms 3.0% against 1.9%). MP has no non-analytic term (no Born
charges), so its highest longitudinal optical modes near Gamma are 4 to 5
THz below the measured ones. Both are 5 to 7% too soft in the acoustic
branches, which fits their Cv being 8 to 11% above Cp at 30 to 100K.
Why MP's Cv is lower than phonondb's at 10 to 30K is not clear from the
measured branches.

Scaling the phonondb energies below 30 meV by 1.03 to 1.06 fixes Cv at
or below 50K, but leaves +4 to +7% at 80 to 100K and +1% at 298K. It is
not applied: the excess at 80 to 300K is spread over the whole spectrum.

**Proposed**: replace both curves by phonondb (Al and O).

- For, at low T: Cv within the accuracy at 10K (+4%), 7 to 11% above Cp
  at 20 to 100K, against -18% to +42% for the old curves. Acoustic
  branches 5.4(13)% soft against 20K data.
- For, at room T: Cv 1.3% above Cp (old 5.1%). Al msd 0.00296 against
  0.00243 and 0.00285 measured (old 0.00336). O 0.00340 against 0.00285
  and 0.00343 (old 0.00349, no real difference). Entropy implies phonon
  energies 1.7% higher (old 5.4%).
- Against: still too soft (Cv +11% at 50K, +1.3% at 298K). At 20 to 30K
  MP's Cv is closer, but its dispersion is worse. The total cross section
  of Cantargi is 2.6% above the proposed curve at 0.03 to 0.1 eV and 2.1%
  at 0.3 to 1 eV (errors 1.3% and 0.3%), where the old curve is within
  2.5% and 0.4%. Below 30 meV the proposed curve is closer (see
  Validation).

## Validation

![Total cross sections](results/plots/exfor.svg)

Measured over calculated (bragg=0, 293K, median per range):

| Set | 1-3 meV | 3-10 meV | 10-30 meV | 30-100 meV | 0.1-0.3 eV | 0.3-1 eV | 1-10 eV |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cantargi 31743002, old | 0.926 | 0.904 | 0.940 | 0.975 | 0.969 | 1.004 | 1.00 |
| Cantargi, proposed | 0.948 | 0.928 | 0.960 | 1.026 | 0.999 | 1.021 | 1.00 |
| Cantargi, typical error | 3.9% | 2.6% | 2.0% | 1.3% | 0.5% | 0.3% | 0.3% |
| Harvey 13761006, old | 1.04 | 0.96 | 1.00 | 1.02 | 1.07 | 1.10 | 1.04 |
| Mildner 14302002, old | 0.84 | 0.69 | 0.61 | 0.76 | 0.78 | 0.96 | |

Below 10 meV absorption is most of the cross section (0.33 of 0.47 b per
atom at 2 meV), so the 7 to 10% deficit of Cantargi means scattering
about 25% below the old curve there (18% below the proposed one).
Al and O scatter coherently, and NCrystal treats their inelastic
scattering in the incoherent approximation, which is poor at low energies
in single crystals: the cross sections below about 0.1 eV are weak
evidence for or against a VDOS. Neutron-electron scattering is under 1%
at 1 to 10 eV and neglected.
Harvey's sets are about 10% above Cantargi from 0.1 to 1 eV and much
noisier. The proposed curve is up to 5% below the old one from 10 meV to
1 eV.

`results/datalib/validation/Al2O3_sg167_Corundum.toml` (from the file of
ncrystal-datalib, which had 13761006, 14302002 and 31743002 with
divide_by 5):

- total_xs (cfg "" and bragg=0): 31743002 (single crystal). 13761006 kept
  but `extra`: it agrees with 31743002 within 2 to 10%, but its points
  scatter widely, some far below the absorption cross section near 15 meV,
  which would hide the other data. 14302002 kept but `extra`: it
  is 20 to 40% below both others from 3 meV to 0.3 eV, and the paper
  (Mildner et al. 1993) is not held to see why. 13761007 left out (see
  Sources).
- heat_capacity: Ditmars et al. 1982, gamma [0, 0], up to 500K. Above,
  the curves differ by under 1.5% and Cp exceeds them by up to 4.5% at
  1000K (thermal expansion, anharmonicity).
- msd: Kirfel and Eichhorn (MUSY, 295K) and Lewis et al. (293K), per
  element.
- vdos: no data (Loong 1999 is a figure only). Its comment points to
  the dispersion plot.
- dispersion (Gamma-Z, Gamma-A, Gamma-D, xi in reciprocal units of the
  rhombohedral cell, as Schober et al.): all values of Tables 5 to 11 of
  Schober et al. (20K, `schober1993_al2o3`, one series per direction,
  with errors), and the branches of phonondb and of the Materials Project
  (`togo_phonondb_mp1143_al2o3`, `materialsproject_mp1143_al2o3`, 70 kB
  each), tied to the proposed file (`vdos_of_cfg`) and to the Materials
  Project data file. The
  calculated branches are at steps of 0.01 in xi, followed through
  crossings by eigenvector overlap (phonopy's band connection): the
  largest second difference along a branch is 0.09 THz (phonondb) and
  0.15 THz (MP, at an avoided crossing near 19 THz), against 0.22 and 0.28
  THz when frequencies are sorted instead. Checked by eye, then drawn as
  lines. The acoustic points at xi 0.05 and 0.1 are kept, with a note on
  the wave vector resolution in their origin. This is the plot that shows
  the evidence for phonondb against MP.
- `[[datafile]]` extra: the Materials Project file, as
  `Al2O3_sg167_Corundum_mp.ncmat`.

These files are written for the proposed data file (phonondb) as final:
the curves of the file of NCrystal 4.4.6 are shown only in the builds
made for the review.

`ncdatalibtool fetch` and `ncdatalibtool check -n biome` pass with these
files in a clone of ncrystal-datalib.

## Open issues

- Replace the VDOS by phonondb (see `open.json`).
- COD 9007496 and 9007498: U12 of O is U11/2, it should be U22/2 (for
  UPSTREAM_ERRORS.md).
