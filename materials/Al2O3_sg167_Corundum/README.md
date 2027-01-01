# Al2O3_sg167_Corundum

## Summary

- **Structure unchanged** (Kirfel and Eichhorn 1990, COD 9007498: cell of
  their synchrotron data at 295K, positions of their refit MULSF of the
  X-ray data of Lewis et al. 1982), written at the representative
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
- **Own DFPT** (LDA, `output/Al2O3_sg167_Corundum_dfpt.ncmat`, extra
  file): closest to the measurements that depend only on the phonons. Cv
  within 1.3% from 10 to 300K, optical modes +0.3% (rms 1.3%), acoustic
  3% soft, mean energy of the measured neutron-weighted DOS within 0.7%.
  Against: msd 3 to 4% below phonondb, and the single crystal cross
  section from 0.03 to 1 eV 4 to 8% above it. Whether it should replace
  phonondb is an open question.
- **Validation data added**: entropy (Furukawa et al. 1956), msd up to
  1173K (Ishizawa et al. 2006), neutron-weighted DOS (Loong 1999,
  digitised, README only), heat capacity from 1.93K (Dai et al. 2016),
  which confirms Ditmars et al. and changes no conclusion.

## Review of the existing file

| Source | a, c [Aa] | V [Aa^3] | Density | Al-O [Aa] | Bragg, mean diff. to COD 9007498 |
| --- | --- | --- | --- | --- | --- |
| COD 9007498 (Kirfel 1990, MULSF), NCrystal 4.4.6 and `results/` | 4.757 12.988 | 254.52 | 3.991 | 1.854-1.971 | NCrystal 4.4.6 0.10%, `results/` 0.01% |
| COD 9007496 (Lewis 1982) | 4.7602 12.993 | 254.98 | 3.984 | 1.855-1.972 | 0.43% |
| COD 2101056 (Maslen 1993, synchrotron) | 4.754 12.982 | 254.09 | 3.998 | 1.853-1.970 | 0.26% |
| COD 2300448 (powder, 298K) | 4.7582 12.99 | 254.69 | 3.989 | 1.854-1.972 | 0.35% |
| COD 9007634 (Ishizawa 1980, 300K) | 4.754 12.99 | 254.25 | 3.996 | 1.852-1.972 | 0.33% |
| COD 9008081 (Wyckoff) | 4.7589 12.991 | 254.79 | 3.987 | 1.856-1.969 | 0.44% |
| mp-1143 (relaxed) | 4.805 13.116 | 262.26 | 3.874 | 1.873-1.989 | 3.6% |

All refinements at room temperature agree within 0.15% in a and c, so the
structure is kept. The file of NCrystal 4.4.6 listed Al at 0,0,0.14782 and O at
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
- mp-1143 (CC BY 4.0): CIF, force constants (pheasy, 3x3x3 supercell of
  the rhombohedral cell, 270 atoms), and the Born effective charges and
  dielectric tensor of the same calculation.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021 (phonondb)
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
- NIST-JANAF Al-096 (table of December 1979): Cp and S, an evaluation
  (Cp from the equations of Ditmars et al. for SRM 720, based on adiabatic
  calorimetry from 8.6 to 371K and enthalpies to 1173K and above). Used as
  a check only.
- G. T. Furukawa, T. B. Douglas, R. E. McCoskey, D. C. Ginnings, J. Res.
  Natl. Bur. Stand. 57, 67 (1956), https://doi.org/10.6028/jres.057.008.
  Read. Table 5: Cp, H and S of synthetic sapphire from 0 to 1200K,
  smoothed from their own adiabatic (13 to 380K) and drop (273 to 1173K)
  calorimetry, with a Debye function below 13K. In `input/`. Its S is
  within 0.03% of NIST-JANAF from 200 to 1200K (0.2% at 100K).
- N. Ishizawa, S. Kondo, H. Hibino, S. Igarashi, M. Nakamura, R. Saho,
  Annu. Rep. Ceram. Res. Lab. Nagoya Inst. Technol. 6, 12 (2006),
  http://www.crl.nitech.ac.jp/ar/2006/02ishizawa0319.pdf. Read (text in
  Japanese, tables in English). Tables 4 and 5: Uij and Uiso of Al and O
  of a sphere by single crystal X-ray diffraction at 23C (after heating),
  300, 600 and 900C, and 1900C quoted from Ishizawa et al. 1980. In
  `input/`. Used: 23, 600 and 900C. Left out: 300C, whose bump the
  authors call an artefact (powder rings of the adhesive of the mount),
  and 1900C (not their measurement, near the melting point). No
  correction for thermal diffuse scattering or extinction is mentioned:
  their Uiso at 23C is 35% above MUSY and 13 to 15% above Lewis et al.
- C.-K. Loong, J. Eur. Ceram. Soc. 19, 2241 (1999),
  https://doi.org/10.1016/S0955-2219(99)00110-7. Read (preprint, OSTI
  report 10941). Fig. 7: generalised (neutron-weighted) DOS of a sample
  at 10K (HRMECS at IPNS), arbitrary units. Digitised from the page scan
  by a script: 88 markers from 11 to 119 meV (`input/loong1999_fig7.csv`,
  see its header). Sample form, incident energy and resolution are not
  given.
- R. Dai, S. Zhang, N. Yin, Z.-C. Tan, Q. Shi, J. Chem. Thermodyn. 92,
  60 (2016), https://doi.org/10.1016/j.jct.2015.08.031. Not held. Its
  ThermoML file (archive of NIST TRC, `input/dai2016_thermoml.json`, data
  set 5, the other sets being copper, benzoic acid and the subject of the
  paper): Cp of sapphire (a standard reference material, 99.95%), 80
  points from 1.93 to 397.8K by relaxation calorimetry, with expanded
  uncertainties (95%) evaluated by NIST TRC: 7.0 to 8.6% below 21K, 4.1%
  above.
- EXFOR 31743002 (Cantargi 2015, single crystal, 293K), 13761006 (Harvey
  1977, single crystal, thick direction), 14302002 (Mildner 1993, sapphire
  filters). 13761007 (the thin direction of the same crystal) is not kept:
  it is much noisier, with points down to 1/100 of the others near 6 meV.

Not checked (no decision depends on them): Mildner et al., J. Appl.
Cryst. 26, 438 (1993), behind EXFOR 14302002. Fugate and Swenson, J.
Appl. Phys. 40, 3034 (1969), Cp from 2 to 25K. Kondo et al., Jpn. J.
Appl. Phys. 47, 616 (2008), the journal version of the experiment of
Ishizawa et al. 2006. Held but not used: D. G. Archer, J. Phys. Chem.
Ref. Data 22, 1441 (1993), an evaluation within 0.1% of NIST-JANAF.
- W. E. Tefft, J. Res. Natl. Bur. Stand. 70A, 277 (1966),
  https://doi.org/10.6028/jres.070A.024. Read. Table 1: elastic
  compliances from 0 to 900K (resonance of rods, measured from 80K), in
  `input/`. The first row is printed as 273.2K but is at 25C (text p.
  279, see UPSTREAM_ERRORS.md). No density and no axis convention given
  (they refer to Wachtman et al. 1960). Used at 298.2K for sound
  velocities (see Validation) and Cp - Cv at 298K.
- G. K. White and R. B. Roberts, High Temp. High Press. 15 (1983) 321,
  recommended thermal expansion of alpha-Al2O3, as tabulated in the NIST
  Structural Ceramics Database (NIST SRD 30,
  https://doi.org/10.18434/T4F30D, citation Z00627, read, the paper
  itself not held): alpha_ab 5.06 and alpha_c 5.80e-6/K at 293K, 5.15 and
  5.90e-6/K at 300K, interpolated to 298.15K for Cp - Cv.
No measured total cross section of a polycrystal or powder of corundum
was found in EXFOR or the literature.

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
| MP, phonopy at 293K | 0.00289 (0.059) | 0.00332 (0.392) |

Al is nearly isotropic in all: 0.06 to 0.07, just above the threshold,
except MUSY and IAMLSF (0.015, a refit of the Lewis data). The threshold
was applied to the refinement used (MUSY), so Al has no uij. O: the longest axis is the same in all, phonondb less anisotropic.

## Dynamics

![VDOS](results/plots/vdos.svg)

| | NCrystal 4.4.6 | proposed (phonondb) | MP | own DFPT | measured |
| --- | --- | --- | --- | --- | --- |
| msd Al at 295K [Aa^2] | 0.00336 | 0.00296 | 0.00296 | 0.00283 | 0.00243 (MUSY), 0.00285 (Lewis, 293K), 0.00327 (Ishizawa, 296K) |
| msd O at 295K [Aa^2] | 0.00349 | 0.00340 | 0.00339 | 0.00326 | 0.00285 (MUSY), 0.00343 (Lewis, 293K), 0.00387 (Ishizawa, 296K) |
| msd/Ishizawa-1 at 873, 1173K, Al and O | +3, +3%, -8, -7% | -11, -11%, -11, -10% | -11, -11%, -11, -10% | -15, -16%, -15, -14% | |
| mean energy Al, O [meV] | 49.8, 62.6 | 53.1, 65.5 | 53.2, 65.5 | 54.7, 67.4 | |
| Cv/Cp-1 at 2.15 to 9.3K (Cp of Dai et al.) | -24 to -18% | -0.1 to +5.1% | -0.7 to +4.4% | -1.8 to +2.5% | 7 to 8% |
| Cv/Cp-1 at 10, 20, 30K | -18, -10, +15% | +4, +7, +9% | +4, +6, +8% | 0.0, +1.3, +1.2% | accuracy 10% at 10K |
| Cv/Cp-1 at 50, 100K | +42, +27% | +11, +8.2% | +11, +8.0% | +1.3, +0.3% | 1%, 0.1% |
| Cv/Cp-1 at 200, 298K | +11, +5.1% | +3.5, +1.3% | +3.3, +1.1% | -0.7, -1.1% | 0.1% |
| S/S(Furukawa)-1 at 50, 100, 298K | +30, +33, +13% | +11, +9.9, +4.1% | +11, +9.7, +3.9% | +2.4, +1.0, -0.5% | |
| S/S(Furukawa)-1 at 1000, 1200K | +3.6, +2.6% | -0.1, -0.6% | -0.2, -0.7% | -2.1, -2.4% | |
| neutron-weighted DOS (Loong, 10K): mean energy, rms difference | -8.0%, 48% | -3.7%, 35% | -3.5%, 34% | -0.7%, 16% | 66.5 meV |
| acoustic, xi 0.15-0.25: measured/calculated, weighted (chi^2/n) | | 1.054(13) (0.3) | 1.054(13) (0.3) | 1.033(13) (0.14) | Schober, 20K, 21 values |
| optical above 8.5 THz: calculated/measured-1 (rms), nearest calculated mode | | -0.9% (1.9%) | -0.8% (2.0%) | +0.3% (1.3%) | 364 values |

![Heat capacity](results/plots/heatcapacity.svg)

Cv can not exceed Cp, so wherever Cv is above Cp the excess is a lower
bound of the error, whatever Cp - Cv is. No data on Cp - Cv are needed
below 300K.

Below 10K, where Ditmars et al. are only accurate to 10%, the heat
capacity of Dai et al. 2016 (open circles, against their Cp, with their
uncertainty shaded) is the only measurement used. It agrees with
Ditmars et al. where both exist: +0.3 to +1.7% at 10.3 to 26.2K and -1.0
to +0.5% at 29 to 398K (Ditmars et al. interpolated as ln Cp against ln
T, crosses). Below 10K, from 2.15 to 9.3K, the Cv of phonondb is -0.1 to
+5.1% from it, MP -0.7 to +4.4%, own DFPT -1.8 to +2.5%, all within the
uncertainty, and the curves of NCrystal 4.4.6 -24 to -18%. At 1.93K all
three are 8 to 9% low (NCrystal 4.4.6: 30%): that point is high against its
neighbours, within its 8.6%. So the T^3 range does not separate
phonondb, MP and own DFPT, and confirms that the curves of NCrystal
4.4.6 are too stiff there. No conclusion changes.

Per element (Cv in J/(K mol atoms) of each element):

| | Al at 50K | O at 50K | Al at 100K | O at 100K | Al at 298K | O at 298K |
| --- | --- | --- | --- | --- | --- | --- |
| NCrystal 4.4.6 | 0.700 | 0.245 | 4.77 | 2.26 | 18.21 | 15.55 |
| proposed | 0.499 | 0.225 | 3.95 | 2.00 | 17.56 | 14.96 |
| own DFPT | 0.452 | 0.207 | 3.68 | 1.85 | 17.23 | 14.56 |

The excess of the curves of NCrystal 4.4.6 is mostly from Al (40% above
the proposed at 50K, O 9%). The msd says the same: Al of NCrystal 4.4.6
is 38% above
MUSY and 18% above Lewis, the proposed 22% and 3%. For O both candidates
are within 2% of Lewis and 19 to 22% above MUSY. The two X-ray data sets
differ by 15 to 20%, so the msd alone does not settle O.

Where the candidates differ by more than the measurement uncertainty:

- NCrystal 4.4.6 against proposed: at all temperatures from 2 to 400K, except
  near 25K where the curves cross (below 10K: 21 to 24% apart against 7
  to 8%, 30K: 6% apart against about 3%, 100K: 19% against 0.1%, 298K:
  3.8% against 0.1%). From 500K on they differ
  by 1% or less, and all fall below Cp (by 1 to 4.5% at 600 to 1000K),
  which is where Cp - Cv matters: there the heat capacity does not
  decide.
- phonondb against MP: nowhere. They agree within 1% from 10K on (MP
  0.5 to 0.8% lower at 10 to 30K, where the accuracy is 3 to 10%).

![Thermodynamics against NIST-JANAF](results/plots/thermo.svg)

![Entropy](results/plots/entropy.svg)

The entropy of Furukawa et al. is their measured Cp integrated from 0K,
so it tells the same as the heat capacity, summed over all lower
temperatures: phonondb is 10 to 11% high from 40 to 100K, the own DFPT
within 2.8% at all temperatures up to 300K. Above 500K all harmonic
curves fall below the data (by 0.6 to 2.4% at 1200K), as the measured
entropy holds thermal expansion and anharmonicity. The own DFPT falls
most, being the stiffest. NIST-JANAF is shown only as a check: it agrees
with Furukawa et al. within 0.03% from 200 to 1200K and 0.2% at 100K.

![msd](results/plots/msd.svg)

Ishizawa et al. (2006) give isotropic displacements at 296, 873 and
1173K. All harmonic curves have a near constant ratio to them from 296
to 1173K (within 3% for each curve and element), so the rise with
temperature is harmonic. Their scale is high: at 296K they are 35% above
MUSY and 13 to 15% above Lewis et al., so they do not decide between
candidates. At room temperature the own DFPT is 1% (Al) and 5% (O) below
Lewis et al. and 16% and 14% above MUSY, phonondb 3% above and 1% below
Lewis et al.

![uij of O](results/plots/uij.svg)

uij of O as NCrystal gives them (the shape of MUSY scaled to the msd of
the VDOS), at the position x,0,1/4 listed in the data file, against
Kirfel 1990 MUSY, Lewis 1982 and Ishizawa 2006 (23, 600 and 900C, all six
components printed, at O x = 0.694 with the structure shifted by 0,0,1/2,
which leaves the uij unchanged at x = 0.306: `plots.o_uij_shown`). Checked
with structure factors: F^2 of the data file with the uij of each source
in NCrystal against an independent sum at the position of the source
agree to 1.4e-13, and differ by 1.2 to 2.3 with U13 and U23 negated there.
Ishizawa's printed U12 and U13 obey U12 = U22/2 and U13 = U23/2 within
1e-5. At 295K, proposed (phonondb) over measured - 1 for U11, U22, U33,
U23: MUSY +19% for all (same shape), Lewis -4, 0, +1, -17%, Ishizawa
(296K) -12, -10, -14, +13%. Against Ishizawa the diagonal components stay
8 to 14% low at 873 and 1173K: no sign of anharmonic growth of any
component. Own DFPT is 4 to 5% below phonondb, MP within 1%. The
measured shapes agree on U33 being largest (12 to 20% above U11), less on
U23 (25%, 29% and 20% of U11 in MUSY, Lewis and Ishizawa).

![Neutron-weighted phonon spectrum](results/plots/loong.svg)

The generalised DOS measured by Loong (1999, 10K, HRMECS) is digitised
from Fig. 7 of the preprint (see Sources). The curves are weighted by
the bound scattering cross section over the mass of each element (no
Debye-Waller factor, which the paper does not mention), broadened by a
Gaussian of 4 meV FWHM and scaled to the area of the data from 11 to 119
meV. The resolution is not given: with 2 to 8 meV the rms differences
change but keep their order (own DFPT 14 to 26%, phonondb and MP 24 to
46%). The two peaks near 49 and 95 meV are at higher energies than in
phonondb and MP (about 45 and 90 meV), and match the own DFPT within
about 2 meV. The data are in arbitrary units without a published scale,
so only shape and energies count.

![Dispersion](results/plots/dispersion.svg)

(The dispersion plot for ncrystal-datalib, see Validation, plus the own
DFPT, which is shown only here.)

Against the dispersion measured at 20K, phonondb and MP do equally well:
optical modes -0.9% and -0.8% against the nearest calculated mode (rms
1.9% and 2.0%), -2.3% (rms 2.9%) in both by representation and branch,
and acoustic branches 5.4(13)% soft in both (chi^2/n 0.3), which fits
their Cv being 8 to 11% above Cp at 30 to 100K. All branches of MP are
within 0.5 THz of those of phonondb, the longitudinal optical modes near
Gamma included (both with the non-analytic term from Born charges). They
differ in the sound velocities near Gamma (see Validation): phonondb -4.4
to +2.8% off the elastic ones, MP -8.4 to +3.3% (its quasi-transverse
wave along Gamma-D 8% slow, the transverse one along Gamma-Z 3% fast).

Scaling the phonondb energies below 30 meV by 1.03 to 1.06 fixes Cv at
or below 50K, but leaves +4 to +7% at 80 to 100K and +1% at 298K. It is
not applied: the excess at 80 to 300K is spread over the whole spectrum.

**Proposed**: replace both curves by phonondb (Al and O).

- For, at low T: Cv within the accuracy at 10K (+4%) and within 5.1% of
  Dai et al. from 2.15 to 9.3K (uncertainty 7 to 8%), 7 to 11% above Cp
  at 20 to 100K, against -24% to +42% for NCrystal 4.4.6. Acoustic
  branches 5.4(13)% soft against 20K data.
- For, at room T: Cv 1.3% above Cp (NCrystal 4.4.6 5.1%). Al msd 0.00296
  against 0.00243 and 0.00285 measured (NCrystal 4.4.6 0.00336). O
  0.00340 against 0.00285 and 0.00343 (NCrystal 4.4.6 0.00349, no real
  difference). Entropy implies phonon energies 2.7% higher (NCrystal
  4.4.6 8.8%).
- Against: still too soft (Cv +11% at 50K, +1.3% at 298K). At 10 to 30K
  MP's Cv is 0.5 to 0.8% lower (closer, but well within the accuracy of
  Cp), but its sound velocities are further from the elastic ones (up to
  8% off, phonondb 4%). The total cross section
  of Cantargi is 2.6% above the proposed curve at 0.03 to 0.1 eV and 2.1%
  at 0.3 to 1 eV (errors 1.3% and 0.3%), where NCrystal 4.4.6 is off by
  -2.6% and 0.0%. Below 30 meV the proposed curve is closer (see
  Validation).

Own DFPT (LDA, see Own calculation), extra file
`output/Al2O3_sg167_Corundum_dfpt.ncmat`, against phonondb:

- Heat capacity: within 1.3% of Cp from 10 to 300K (phonondb up to 11%
  high). At 200 to 298K it is 0.7 to 1.1% below Cp. At 298K, Cp - Cv
  is 0.63% of Cv (`scripts/plots.py`: T V alpha.c.alpha / Cp with the
  expansion of White and Roberts 1983, alpha_V 16.1e-6/K, the elastic
  constants of Tefft 1966 and Cp of Ditmars et al.), so the own DFPT is
  about 0.5% below the measured Cv there.
- Dispersion: optical modes +0.3% (rms 1.3%), acoustic 3.3(13)% soft
  with chi^2/n 0.14 (phonondb -0.9%, rms 1.9%, and 5.4(13)%), each
  optical value against the nearest calculated mode.
- Neutron-weighted DOS: mean energy 0.7% below Loong's, rms difference
  16% of the mean (phonondb 3.7% and 35%).
- Against: the msd at 295K is 3 to 4% below phonondb (further from Lewis
  et al., closer to MUSY), and the total cross section of Cantargi from
  0.03 to 1 eV is 4 to 8% above it (phonondb 2 to 2.6%, see Validation).
  Without Bragg scattering, that cross section above 30 meV mainly
  follows exp(-2W): the smaller msd of the stiffer curves keeps more
  scattering elastic, which a single crystal does not see.

On the measurements that depend only on the phonon spectrum (Cv, S,
dispersion, spectrum) the own DFPT is the closest of all four candidates.
Whether it should replace phonondb in the proposed file is an open
question (see `open.json`).

## Own calculation

The phonons of `output/Al2O3_sg167_Corundum_dfpt.ncmat` come from
`scripts/dft.py` (slow script, about 4 hours on 4 cores), run with
`ncdataprep run Al2O3_sg167_Corundum --full`:

- Code: Quantum ESPRESSO 7.6 (pw.x, ph.x, q2r.x, ld1.x, conda-forge build,
  versions in `output/tools_dft.lock`), and phonopy for the analysis.
- Functional: LDA (Perdew-Zunger), chosen as it is stiffer than PBEsol
  (phonondb).
- Pseudopotentials: scalar relativistic norm-conserving
  (Troullier-Martins), generated by the script with ld1.x of the same QE
  from the inputs in it, for the same functional. Al: 3s, 3p projectors,
  radii 1.40 and 1.50 bohr, nonlinear core correction (radius 0.7 bohr),
  local part from the all-electron potential (radius 1.4 bohr). O: 2s,
  2p projectors, radii 1.35 and 1.45 bohr. Checks: the excitation
  energies of three excited or ionised configurations are within 0.7
  mRy (Al) and two within 1.8 mRy (O) of the all-electron ones, fcc Al
  relaxes to a = 3.980 Aa (larger radii gave up to 4.017 Aa), and O
  radii smaller by 0.2 bohr change the relaxed volume of corundum by
  0.006%.
- Cell: the 10-atom rhombohedral cell, relaxed (vc-relax, cell and
  positions, 130 Ry): a = 4.7214, c = 12.8733 Aa (hexagonal axes), 0.75%
  and 0.88% below the measured cell at 295K, volume 2.4% below. Al z =
  0.35202, O x = 0.30585 (measured 0.35218, 0.30625). Residual pressure
  -0.3 kbar, forces below 1e-3 Ry/bohr.
- Convergence (at the measured cell): pressure changes by 0.9 kbar from
  130 to 160 Ry (0.04% in volume), the largest force by under 3e-5
  Ry/bohr from 70 Ry on. k-grid 3x3x3 against 4x4x4 and 6x6x6 (110 Ry):
  pressure within 0.13 kbar, relaxed volume within 0.004% of 4x4x4. DFPT at 100 Ry: frequencies at Gamma within 0.11%
  of those at 130 Ry, dielectric tensor within 0.2% of a 4x4x4 k-grid.
- DFPT: q-grid 3x3x3 (6 irreducible wave vectors, tr2_ph 1e-16),
  dielectric tensor and Born charges at Gamma. Force constants with q2r.x
  twice: with the dipole part removed (`x.fc`, as matdyn.x would use them)
  and without the dielectric data, kept for phonopy (`x_nonac.fc`), which
  adds the non-analytic term itself (Gonze) from the Born charges and the
  dielectric tensor. Both, with the SCF input, are in
  `output/dfpt_fc.tar.xz`.
- q-grid check: a direct DFPT at Z (1/2, 1/2, 1/2, not on the 3x3x3
  grid) gives frequencies within 0.6% (rms 0.25%, at most 0.04 THz) of
  those interpolated from the 3x3x3 force constants.
- Analysis: as for the other candidates (`scripts/phonons.py`, phonopy
  mesh of about 80 Aa, msd and uij at 293.15K), giving
  `output/vdos_dfpt.txt` and `output/dfpt.json`.

## Validation

![Total cross sections](results/plots/exfor.svg)

Measured over calculated (bragg=0, 293K, median per range):

| Set | 1-3 meV | 3-10 meV | 10-30 meV | 30-100 meV | 0.1-0.3 eV | 0.3-1 eV | 1-10 eV |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Cantargi 31743002, NCrystal 4.4.6 | 0.926 | 0.904 | 0.940 | 0.974 | 0.965 | 1.000 | 1.00 |
| Cantargi, proposed | 0.948 | 0.928 | 0.960 | 1.026 | 0.999 | 1.021 | 1.01 |
| Cantargi, MP | 0.948 | 0.929 | 0.961 | 1.028 | 1.000 | 1.022 | 1.01 |
| Cantargi, own DFPT | 0.961 | 0.947 | 0.985 | 1.081 | 1.044 | 1.037 | 1.01 |
| Cantargi, typical error | 3.9% | 2.6% | 2.0% | 1.3% | 0.5% | 0.3% | 0.3% |
| Harvey 13761006, NCrystal 4.4.6 | 1.04 | 0.96 | 1.00 | 1.02 | 1.07 | 1.10 | 1.04 |
| Mildner 14302002, NCrystal 4.4.6 | 0.84 | 0.69 | 0.61 | 0.76 | 0.78 | 0.96 | |

Below 10 meV absorption is most of the cross section (0.33 of 0.47 b per
atom at 2 meV), so the 7 to 10% deficit of Cantargi means scattering
about 25% below NCrystal 4.4.6 there (18% below the proposed one).
Al and O scatter coherently, and NCrystal treats their inelastic
scattering in the incoherent approximation, which is poor at low energies
in single crystals: the cross sections below about 0.1 eV are weak
evidence for or against a VDOS. Neutron-electron scattering is under 1%
at 1 to 10 eV and neglected.
Harvey's sets are about 10% above Cantargi from 0.1 to 1 eV and much
noisier. The proposed curve is up to 5% below NCrystal 4.4.6 from 10 meV to
1 eV, the own DFPT up to 9% (stiffer phonons, smaller msd, so more of
the scattering stays elastic and is not seen without Bragg peaks).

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
- heat_capacity: Ditmars et al. 1982 and Dai et al. 2016 (all 80
  points, the only data below 10K), gamma [0, 0], from 2 to 500K. Above,
  the curves differ by under 1.5% and Cp exceeds them by up to 5% at
  1000K (thermal expansion, anharmonicity).
- entropy: Furukawa et al. 1956 (`furukawa1956_al2o3_entropy`, 15 to
  1200K, gamma [0, 0]), shown from 30 to 1200K. Below 30K the entropy is
  too small to tell candidates apart, and the published values there lean
  on the Debye extrapolation below 13K. NIST-JANAF agrees within 0.03%
  from 200K on and is not shown (an evaluation of later measurements).
- msd, one plot per element (all in one would show 7 curves and data
  sets, over the limit of 6): Kirfel and Eichhorn (MUSY, 295K), Lewis et
  al. (293K) and Ishizawa et al. 2006 (296, 873 and 1173K), up to 1200K.
- uij (O only, Al has no uij in the data file): Kirfel and Eichhorn
  (MUSY, 295K), Ishizawa et al. 2006 (296, 873 and 1173K) and Lewis et
  al. (293K, `extra`, as 4 curves and 12 series would be over the
  maximum of 15), components U11, U22, U33 and U23 at the position
  x,0,1/4 of the data file (`"position"`), up to 1200K,
  `max_shown` 12. Not used: COD 1000032 (Rietveld, O U11 0.0021(71)),
  2300375 (O tensor not positive definite), 9007634 (odd uij), 9007635
  (Ishizawa et al. 1980 at 2170K, publication not held), Kirfel IAMSY
  (same data as MUSY) and MULSF, IAMLSF (refits of the data of Lewis).
- vdos: no data. The measured spectrum (Loong 1999) is neutron-weighted,
  which the plot can not show for a compound: compared in Dynamics
  above, and the comment says so.
- dispersion (Gamma-Z, Gamma-A, Gamma-D, xi in reciprocal units of the
  rhombohedral cell, as Schober et al.): all values of Tables 5 to 11 of
  Schober et al. (20K, `schober1993_al2o3`, one series per table, i.e.
  per representation, with errors), and the branches of phonondb and of the Materials Project
  (`togo_phonondb_mp1143_al2o3`, `materialsproject_mp1143_al2o3`, 70 kB
  each), tied to the proposed file (`vdos_of_cfg`) and to the Materials
  Project data file. All series carry their representation as `branch`
  label (see "Branch labels"). The calculated branches are at steps of 0.01 in xi, followed through
  crossings by eigenvector overlap (phonopy's band connection): the
  largest second difference along a branch is 0.09 THz (phonondb) and
  0.08 THz (MP), against 0.22 and 0.28 THz when frequencies are sorted
  instead. Checked by eye, then drawn as
  lines. The acoustic points at xi 0.05 and 0.1 are kept, with a note on
  the wave vector resolution in their origin. phonondb and MP are within
  0.5 THz of each other in all branches, so the plot shows them alike.
- dispersion, sound velocities (`tefft1966_al2o3_sound`, lines from the
  zone centre, `direction_vectors` at xi 1 in hexagonal indices: Gamma-Z
  0,0,3, Gamma-A -1,1,1, Gamma-D 1,-1,2): from
  Tefft's compliances at 298.2K inverted to c_ij (c11 497.4, c33 499.4,
  c44 147.4, c12 164.0, c13 112.3 GPa, |c14| 23.6 GPa) with the density of
  the data file (3.991 g/cm^3, Tefft gives none), Christoffel equation
  along the three directions, waves labelled by representation from their
  polarisation (along the 2-fold axis normal to the plane of the
  direction and c: Sigma2, Sigma'2). The sign of s14 depends on the
  axes: in those of the data file (x along a, z along c) it is negative
  (c14 = +23.6 GPa). All three calculations need that sign: with s14
  positive phonondb would be off by -9 to +13% instead of -4 to +3%. The
  slow TA of Schober et al. at xi 0.1 is 1% (Gamma-A) and 12% (Gamma-D)
  above the elastic value with this sign, -5% and +28% with the other.
  Gamma-Z does not depend on the sign. Velocities (m/s) and calculated /
  elastic - 1 near Gamma (from xi 0.01 and 0.02), labels matched for
  phonondb and MP, by order for the own DFPT (no labels):

  | Direction, wave | Tefft | phonondb | MP | own DFPT |
  | --- | --- | --- | --- | --- |
  | Gamma-Z LA (Lambda1) | 11186(16) | -2.9% | -3.2% | -0.1% |
  | Gamma-Z TA (Lambda3) | 6078(4) | -1.0% | +3.3% | +4.0% |
  | Gamma-A qTA (Sigma1) | 6157(4) | -3.7% | -0.5% | -0.4% |
  | Gamma-A TA (Sigma2) | 6158(7) | +2.8% | +0.8% | +0.9% |
  | Gamma-A qLA (Sigma1) | 11274(18) | -3.1% | -2.1% | -0.7% |
  | Gamma-D TA (Sigma'2) | 6762(9) | -0.7% | -2.9% | -0.8% |
  | Gamma-D qTA (Sigma'1) | 6953(7) | -4.4% | -8.4% | -3.4% |
  | Gamma-D qLA (Sigma'1) | 10393(21) | -1.9% | +2.4% | +1.4% |
- `[[datafile]]` extra: the own DFPT file (`Al2O3_sg167_Corundum_dfpt.ncmat`)
  and the Materials Project file (`Al2O3_sg167_Corundum_mp.ncmat`). The
  dispersion plot shows only published calculations, so the branches of
  the own DFPT are compared in Dynamics.

These files are written for the proposed data file (phonondb) as final:
the curves of the file of NCrystal 4.4.6 are shown only in the builds
made for the review.

`ncdatalibtool fetch` and `ncdatalibtool check -n biome` pass with these
files in a clone of ncrystal-datalib.

## Branch labels

Can each series of the dispersion plot carry a branch label, so that
ncrystal-datalib can highlight one branch across the data sets?
`scripts/labels.py` labels the calculated branches of both candidates,
checks them and compares them with Schober et al. (all in
`output/branch_labels.json`). Nothing in `results/` uses the labels yet.

**Measured.** Schober et al. label every value: one table per
representation (Tables 5 to 11), and the branch number as the column (1 to
15). Their Table 2 defines the representations by characters. Along
Gamma-Z the classes are E, the three-fold rotations about [xi,xi,xi] and
the mirror planes containing [xi,xi,xi] (glides, with a translation along
the three-fold axis): Lambda1 (1, 1, 1), Lambda2 (1, 1, -1), Lambda3 (2,
-1, 0). Along Gamma-A they are E and the plane perpendicular to a two-fold
axis (their Sigma-plane, Fig. 2, which holds Gamma, Z, A and D): Sigma1 (1,
1), Sigma2 (1, -1). Gamma-D has the same two, named Sigma'1 and Sigma'2.
Indices are rhombohedral (Bravais vectors of their Table 1). Lambda1 and
Lambda2 have 5 branches, Lambda3 10 (doubly degenerate), the others 15. In
all 431 values the frequency increases with the number at each xi: the
numbers are the frequency order within the representation. Lambda1 meets
Lambda2 at Z and Lambda3 pairs become four-fold there, Sigma1 meets Sigma2
at A, Sigma'1 and Sigma'2 do not meet at D (so Tables 6 and 9, of Lambda2
and Sigma2, stop at xi 0.45). Lambda1 and Lambda2, Sigma1 and Sigma2 are
told apart by selection rules (even or odd zones of the Sigma-plane).
Lambda3 values and close branches of one representation rest on the
intensities of their shell models, in particular the Lambda3 pairs (3, 4),
(5, 6), (7, 8), and discrepancies remained for Sigma1 10, 11 and Sigma2 9
to 11. Branches
6 to 9 of Sigma'1 and 1, 4 to 6, 10 of Sigma'2 (11 to 16 THz) were not
measured. `input/schober1993_tables5-11.csv` uses the names of Table 2.

**Calculated.** phonopy 4.15.1 names representations only at Gamma, so
`labels.py` decomposes the characters of `run_irreps` at xi 0.01 to 0.49
(steps of 0.01) with Table 2. Its characters of the glides carry the phase
exp(-2 pi i q.t), removed by multiplying with exp(2 pi i q.t) (its option
`is_little_cogroup` gives +-exp(2 pi i q.t), not real). Then all characters
are integers within 3e-8 (phonondb) and 1.5e-5 (MP, whose force constants
split degenerate modes by up to 7e-5 THz: modes within 1e-4 THz count as
degenerate there, 1e-5 THz for phonondb). Mapping:

| Schober | Point group of q, name, characters | From Gamma (phonopy) | Lowest modes at xi 0.01 (phonondb) |
| --- | --- | --- | --- |
| Lambda1 | 3m, A1, 1 1 1 | A1g, A2u | longitudinal acoustic |
| Lambda2 | 3m, A2, 1 1 -1 | A2g, A1u | no acoustic, lowest 9.0 THz (measured 9.3) |
| Lambda3 | 3m, E, 2 -1 0 | Eg, Eu | transverse acoustic |
| Sigma1, Sigma'1 | m, A', 1 1 | A1g, A2u, Eg, Eu | two acoustic, in the Sigma-plane |
| Sigma2, Sigma'2 | m, A'', 1 -1 | A2g, A1u, Eg, Eu | transverse acoustic along the two-fold axis |

The acoustic modes fix the mapping without any phase convention: the
calculated Sigma2 and Sigma'2 acoustic mode is polarised along the normal
of the glide plane (|cos| 1.00), as Schober et al. state for the first
Sigma2 branch, and the Sigma1 ones lie in the plane (|cos| 0.00). Their
text also fits: Lambda1 branch 4 starts at the A1g Raman mode (19.35 THz
measured, 18.82 calculated), branch 5 at the polar A2u longitudinal optical
mode (26.13 THz infrared, 25.52 calculated). Each calculated branch gets
its representation and its number in frequency order within it, as in the
paper.

**One-to-one check.** Both candidates have the counts of the paper in all
three directions. Measured against calculated of the same representation
and number (431 values):

| | phonondb | MP |
| --- | --- | --- |
| above 8.5 THz, calculated/measured-1 (rms) | -2.3% (2.9%) | -2.3% (2.9%) |
| largest mean difference of a branch | -0.95 THz (Lambda1 4) | -0.94 THz (Lambda1 4) |
| values nearer another branch of the label, beyond the error (calculated times 1.025, 1.024: median measured/calculated) | 8 | 7 |

Of the 8
values of phonondb, 4 are branch 11 of Sigma1, Sigma2, Sigma'1, Sigma'2 at
17.1 to 17.4 THz (xi 0.1, 0.15), nearer the calculated branch 10, where
Schober et al. report discrepancies. 3 are where two measured or two
calculated branches of the label lie within about 0.5 THz (Sigma1 4 at xi
0.05, 8 at 0.1, 7 at 0.4). Only Sigma'2 3 at xi 0.5 (10.60 THz, nearer
branch 4 in both candidates) may be a different branch: from xi 0.4 the
measured branch 3 rises while the calculated one falls to 9.7 THz. MP has
6 of these 8, and one more (Sigma1 7 at xi 0.05).

**Crossings and degeneracies.** Branches of different representations
cross (none exactly on the grid). Branches of one representation never
touch: the smallest gap between neighbours inside the zone is 0.005 THz in
phonondb (Sigma'1 4 and 5 at xi 0.315, minimised on a grid 100 times
finer) and 0.011 THz in MP (Sigma'1 4 and 5 at xi 0.303, and two Lambda3
pairs at xi 0.01), against the degeneracy tolerances of 1e-5 and 1e-4
THz.
Lambda3 pairs close in towards their four-fold degeneracy at Z (0.014 THz
at xi 0.49). The band connection of `phonons.py` (eigenvector overlap, the
series of the dispersion files) keeps the representation along every
branch of both candidates. It keeps the number too, except where it goes
straight through a narrow avoided crossing within one representation, so
that two series swap numbers there: phonondb Sigma'1 4 and 5 at xi 0.315
(gap 0.005 THz), MP Sigma'1 4 and 5 at 0.303 (0.011) and Sigma'2 4 and 5
at 0.408 (0.024).

**MP against phonondb.** Each branch of MP, by label and number, is
within 0.5 THz of that of phonondb at every xi. Both have the non-analytic
term, so their longitudinal optical modes at Gamma agree (Lambda1 5 25.52
THz in both, Sigma1 15 26.19 THz in MP, 26.26 in phonondb).

**Reliable:** the representation of every calculated branch at every xi,
in both candidates, and of every measured value. Numbers: in frequency
order everywhere, the band-connected series except two beyond xi 0.315 in
phonondb (Sigma'1 4 and 5) and four in MP (Sigma'1 4 and 5 beyond 0.303,
Sigma'2 4 and 5 beyond 0.408). Not reliable: measured numbers of
close-lying branches assigned by model intensities (above).

**Used in the dispersion plot:** series are labelled by representation
only (Lambda1, Lambda2, Lambda3, Sigma1, Sigma2, Sigma'1, Sigma'2), with
one measured series per table. This is exact for all data, constant along
every series, and leaves at most 15 branches to compare per direction (5
for Lambda1, Lambda2). Branch numbers are not used: they would need the
calculated series in frequency order within each representation, not by
eigenvector overlap.

## Open issues

- Replace the VDOS by phonondb, or by the own DFPT (see `open.json`).
- The neutron-weighted DOS of Loong (1999) can only be shown here until
  ncrystal-datalib can plot it for a compound.
- COD 9007496 and 9007498: U12 of O is U11/2, it should be U22/2 (in
  UPSTREAM_ERRORS.md, whose older entry for them says U11 and U22 are
  swapped, which they are not).
