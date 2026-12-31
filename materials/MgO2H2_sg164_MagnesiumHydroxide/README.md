# MgO2H2_sg164_MagnesiumHydroxide

## Summary

- **Structure unchanged** (Catti et al. 1995, COD 9006330, neutron powder
  at ambient pressure: a=3.14979, c=4.7702 Aa, O z=0.2203, H z=0.413, H
  on the 3-fold axis).
- **uij added** for all sites, as measured by single crystal neutron
  diffraction at 298K with one H site (Desgranges et al. 1996, Table 2):
  anisotropy Mg 1.09, O 0.63, H 0.79. Mean difference of the Bragg cross
  sections to COD 9006330 (Mg and O isotropic) 1.0%, to the old file
  (no uij) 3.0% (293K).
- **Header**: title (brucite), phase range corrected ("0 to 623K" ->
  decomposes into MgO and water vapour at about 540K under 1 bar of water
  vapour, NIST-JANAF), all authors, journal and the DOI of the reference
  added (it had none), dead phonondb address replaced, OCLIMAX authors
  fixed, a note that the VDOS curves are too soft (msd at 293K, and their
  rise from 70 to 298K, against the measured ones).
- **VDOS curves unchanged** (policy of this batch), but too soft. Their
  msd at 298K (H 0.065, O 0.0103, Mg 0.0096 Aa^2) seem close to the Ueq
  measured by Desgranges et al. 1996 (0.038, 0.0094, 0.0096), but from 70
  to 298K they grow 3.2x (H) and 1.9-2.0x (O, Mg) as much as the Ueq. The
  Ueq of Mg and O hold a temperature-independent part of about 0.0035
  Aa^2. Their dynamic part at 298K (Mg 0.0057, O 0.0062) agrees with the
  powder Uiso of Catti (0.0055, 0.0053). The curves give 1.7x that, and
  2.2-3.0x the dynamic part of H. The JANAF entropy implies phonon
  energies 2.4-4.8% higher (100-500K).
- **Rise from 313 to 553K** (Xu et al. 2013, neutron powder diffraction
  on Mg(OD)2): the Uiso grow by 2.6 (Mg), 2.9 (O) and 8.5-9.3 (D)
  1e-5 Aa^2/K. The classical rise does not depend on the mass, so D tests
  the H curves: all three sets rise twice as fast (17-18e-5). For Mg and O
  the old curves rise 1.1x as fast as measured, the phonondb ones 0.8-0.9x,
  with room for the anharmonic part of the measured rise.
- **Nothing proposed**: the phonondb calculations (P-3m1 and C2) are
  unstable. With the imaginary modes left out they are better than the old
  curves for Mg and O (entropy within 1.8%, msd 1.35x the dynamic part
  instead of 1.7x), but not for H (in data files, msd 0.064-0.066 at 298K
  and its rise from 70K as for the old curves), which dominates the
  scattering. So `output/MgO2H2_sg164_MagnesiumHydroxide_phonondb.ncmat`
  gains little as an interim replacement. The Materials Project has no
  phonons for brucite.

## Review of the existing file

At 293.15K, all with the dynamics of the new file:

| Source | a, c [Aa] | V [Aa^3] | Density | Mg-O, O-H [Aa] | Bragg, mean diff. to COD 9006330 |
| --- | --- | --- | --- | --- | --- |
| COD 9006330 (Catti 1995, neutron powder) | 3.1498 4.7702 | 40.99 | 2.3628 | 2.100, 0.919 | |
| new file (same, uij of Desgranges 1996) | 3.1498 4.7702 | 40.99 | 2.3628 | 2.100, 0.919 | 1.05% |
| old file (same structure, no uij) | 3.1498 4.7702 | 40.99 | 2.3628 | 2.100, 0.919 | 3.04% |
| COD 2101438 (Desgranges 1996, neutron, 298K, H split) | 3.148 4.779 | 41.01 | 2.3612 | 2.097, 0.956 | 1.91% |
| COD 2101439 (Desgranges 1996, neutron, 70K, H split) | 3.145 4.740 | 40.60 | 2.3851 | 2.093, 0.957 | 2.35% |
| COD 1000054 (Zigan and Rothbauer 1967) | 3.142 4.766 | 40.75 | 2.3767 | 2.099, 0.995 | 2.97% |
| mp-30247 (relaxed, 2x larger cell, H off the axis) | 5.4438 4.6131 | 78.77 | 2.4590 | 2.090, 0.964 | 5.29% |

![Structures compared](results/plots/structures.svg)

The structure is kept. The Desgranges 1996 entries put H on a 3-fold
split site (6i), but give no occupancy (1/3, p. 83 of the paper) and no
displacements, so NCrystal can not load them as they are
(`UPSTREAM_ERRORS.md`). `plots.py` adds the occupancy and loads them in
permissive mode for the comparison (without uij). The compatible entries
are kept (COD 1000054, mp-30247).

Review findings, checked:

- H msd 1.7-2x Catti 1995: confirmed (0.0638 against Ueq 0.0314, i.e. 2.0x,
  O and Mg 1.9x and 1.7x their Uiso). Against the single crystal Ueq at
  298K of Desgranges 1996 the curves give 1.7x (H), 1.1x (O) and 1.0x
  (Mg), but these Ueq hold a temperature-independent part (Dynamics):
  against their dynamic part, 2.2-3.0x (H) and 1.7x (O, Mg).
- Unstable DFT: confirmed for the phonondb entries on NIMS MDR (P-3m1: 1572 imaginary
  modes, lowest -5.48 THz. C2: 1764, -5.52 THz).
- Catti DOI: it was missing. 10.1007/BF00202300 (Phys. Chem. Minerals 22,
  200, 1995), checked against the title and authors (Semantic Scholar).
- The phase range "0 to 623K" is not supported by NIST-JANAF: from tables
  H-057, Mg-008 and H-064, the Gibbs energy of Mg(OH)2 -> MgO + H2O(g)
  (1 bar) is zero at 542K (`review.decomposition_temperature`).

## Sources

- COD 9006330: M. Catti, G. Ferraris, S. Hull, A. Pavese, Phys. Chem.
  Minerals 22, 200 (1995), neutron powder, at ambient pressure (the
  temperature is not given in COD). Cell and positions used. Ueq H
  0.0314, Uiso O 0.0053, Mg 0.0055 Aa^2.
- COD 2101438, 2101439: L. Desgranges, G. Calvarin, G. Chevrier, Acta
  Cryst. B 52, 82 (1996), https://doi.org/10.1107/S0108768195008275,
  single crystal neutron diffraction (natural crystal, no extinction
  correction, 82 and 81 reflections) at 298 and 70K. The entries are the
  split-H model (Table 4) without displacements. The paper gives the uij
  of all sites with one H site (Table 2, used here) and with H split
  (Table 4), and the cells at both temperatures.
- H. Xu, Y. Zhao, D. D. Hickmott, N. J. Lane, S. C. Vogel, J. Zhang, L. L.
  Daemen, Phys. Chem. Minerals 40, 799 (2013): time-of-flight neutron
  powder diffraction (HIPPO, LANSCE) on Mg(OD)2 under vacuum from 313 to
  583K, Rietveld refinement with D on the 3-fold axis (anisotropic U) or
  over three sites (Uiso). Cells (Table 1), positions and U (Table 2, in
  0.01 Aa^2) and distances (Table 3) of both models, in `input/`. The
  three-site Uiso are used: in the single-site model U11 of Mg is 0.0009
  Aa^2 at 313K, implausibly small next to its U33 (0.0039) and the
  three-site Uiso (0.0040), and U33 of O stays at 0.012-0.014 Aa^2 while
  U11 triples. Used to 553K: MgO appears at 583K. The abstract says that
  c grows about 7.7 times as fast as a, the text (p. 805) about 5 times:
  the ratio of the slopes in Aa/K and of the relative coefficients, both
  from their fits.
- COD 1000054: F. Zigan, R. Rothbauer, Neues Jahrb. Mineral. Monatsh.
  1967, 137 (neutron diffraction).
- mp-30247 (CC BY 4.0): CIF.
- phonondb mp-30247 (P-3m1, A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/0cd371ad-3813-43ea-ba14-8aae0c0872b0
- phonondb mp-626143 (C2):
  https://mdr.nims.go.jp/datasets/fd71244d-b8f1-48b8-908c-21e598d29d8b
- NIST-JANAF tables H-057 (Mg(OH)2), Mg-008 (MgO), H-064 (H2O gas).

The phonopy analyses symmetrise the force constants and leave modes below
0.5 THz out of the msd (without, the thermal displacements fail, and 0.03% of
the modes lie between 0.05 and 0.5 THz).

## Structure

**uij** (Aa^2, CIF convention, U22=U11, U12=U11/2, U13=U23=0) of
Desgranges et al. 1996, Table 2 (one H site), on the sites of Catti 1995:

| Site | U11, U33 at 298K (file) | at 70K | anisotropy at 298K |
| --- | --- | --- | --- |
| Mg (1a, -3m.) | 0.0061, 0.0165 | 0.0047, 0.0100 | 1.09 |
| O (2d, 3m.) | 0.0074, 0.0133 | 0.0048, 0.0098 | 0.63 |
| H (2d, 3m.) | 0.0484, 0.0181 | 0.0347, 0.0145 | 0.79 |

`compare.check_uij` (d>0.5 Aa, 609 hkl) agrees to 1e-13. With U11 and U33
of H swapped the deviation is up to 5.1. Catti 1995 refined Mg and O
isotropically, and gives for H U11 0.04192, U33 0.01039 (anisotropy 1.00),
a flatter shape than the single crystal data. With H split over three
sites (x,-x,z) (occupancy 1/3, 0.27 Aa apart, x 0.3616 and z -0.4161 at
298K), Table 4 gives for H U11=U22 0.0349, U33 0.0183, U12 0.0163,
U13=-U23 -0.0041 at 298K, and 0.0254, 0.0149, 0.0112, -0.0064 at 70K, and
nearly the same Mg and O. The H positions of that model are those of COD
2101438 and 2101439.

Cells: a 3.148(1), c 4.779(2) Aa at 298K, 3.145(1), 4.740(2) Aa at 70K
(Desgranges 1996), against 3.14979, 4.7702 of Catti (kept: powder, more
digits). The c of Desgranges at 298K is 0.19% longer. From 70 to 298K, c
grows 0.8% and a 0.1%.

## Dynamics

| | old file | phonondb P-3m1 | phonondb C2 | measured (Catti) |
| --- | --- | --- | --- | --- |
| msd H at 293K [Aa^2] | 0.0638 | 0.0546 | 0.0527 | 0.0314 (Ueq) |
| msd O at 293K [Aa^2] | 0.0102 | 0.0077 | 0.0077 | 0.0053 (Uiso) |
| msd Mg at 293K [Aa^2] | 0.0094 | 0.0071 | 0.0070 | 0.0055 (Uiso) |
| phonon energies from S, 100-500K | +2.4 to +4.8% | -1.7 to +0.7% | -1.8 to +0.7% | |

(Calculations: msd from phonopy, modes below 0.5 THz left out. The data
files with their curves give more for H, 0.0629 and 0.0648 at 293K, as the
curves have weight down to zero energy from soft, partly unstable modes.)

![VDOS](results/plots/vdos.svg)

![Heat capacity and entropy](results/plots/thermo.svg)

![msd](results/plots/msd.svg)

The old curves (phonondb of 2015 and OCLIMAX) start at 11 meV. Both
phonondb calculations on NIMS MDR give nearly the same curves and agree with
the JANAF entropy, but they leave out many imaginary modes.

Desgranges et al. 1996 measured at 70 and 298K (Ueq in Aa^2, msd of the
data files with the curves, from `plots.py`):

| | 70K | 298K | rise |
| --- | --- | --- | --- |
| measured Mg, O, H (one site) | 0.0065, 0.0065, 0.0280 | 0.0096, 0.0094, 0.0383 | 0.0031, 0.0029, 0.0103 |
| measured H (one of three split sites) | 0.0226 | 0.0299 | 0.0073 |
| old file | 0.0037, 0.0045, 0.0321 | 0.0096, 0.0103, 0.0646 | 0.0058, 0.0058, 0.0325 |
| phonondb P-3m1 | 0.0033, 0.0040, 0.0311 | 0.0078, 0.0083, 0.0637 | 0.0046, 0.0043, 0.0326 |
| phonondb C2 | 0.0033, 0.0040, 0.0315 | 0.0079, 0.0083, 0.0656 | 0.0046, 0.0043, 0.0341 |

The rise from 70 to 298K is free of temperature-independent parts (static
disorder, some systematic errors). For each set of curves, `plots.py`
finds the factor s on all phonon energies and the temperature-independent
part u0 for which u0 plus the msd of the scaled curves gives the Ueq at
both temperatures:

| | Mg: s, u0 | O: s, u0 | H one site: s, u0 | H split: s, u0 |
| --- | --- | --- | --- | --- |
| old file | 1.32, 0.0039 | 1.34, 0.0033 | 1.62, 0.0094 | 1.86, 0.0066 |
| phonondb P-3m1 | 1.18, 0.0038 | 1.17, 0.0032 | 1.64, 0.0106 | 1.90, 0.0078 |
| phonondb C2 | 1.19, 0.0038 | 1.17, 0.0032 | 1.68, 0.0109 | 1.94, 0.0081 |

Whatever the curves, Mg and O have a temperature-independent part of
0.0032-0.0039 Aa^2 (about half their Ueq at 70K), and a dynamic msd at
298K of 0.0057 (Mg) and 0.0061-0.0062 (O). These agree with the powder
Uiso of Catti 1995 (0.0055, 0.0053). The same method finds no such part
for Ca(OH)2 (see CaO2H2_sg164_CalciumHydroxide), measured by the same
group on the same instrument, but corrected for extinction and with more
reflections (211 against 82 at room temperature). So the agreement of the
old curves with the 298K Ueq of Mg and O (1.0x, 1.1x) is fortuitous: they
are too soft there (1.7x the dynamic msd, energies to be scaled by 1.32),
and so are the phonondb curves, less so (1.35x, by 1.17). For H, the
dynamic msd at 298K is 0.022-0.029 depending on the H model, and all three
curves give 0.064-0.066 (2.2-3.0x), with nearly the same rise from 70 to
298K (3.2x the measured with one H site). As H dominates the scattering,
the phonondb curves gain little over the old ones.

### Rise of the displacements from 313 to 553K

Xu et al. 2013 refined Uiso of Mg, O and D from neutron powder data of
Mg(OD)2 (D over three sites). Their rise with temperature is free of
temperature-independent parts, such as that found above in the Ueq of
Desgranges et al. 1996, and at these temperatures it is nearly classical.
Harmonic msd in the classical limit depend on the force constants only,
not on the masses, so with the same force constants for OH and OD the
rise of D tests the H curves. Quantum effects lower the slope of the H
curves by 6-7% against the classical one, and less for the heavier D, so
the slope of D should lie between the two. Scaling with 1/m, as for the
zero-point motion, does not apply to the rise. D is taken as one of the
three sites, and as one site (the Uiso plus (D-D)^2/9, the spread of the
sites about the 3-fold axis, from Table 3). Slopes of straight lines
through the 9 temperatures from 313 to 553K (1e-5 Aa^2/K, msd of the data
files with the curves, from `scripts/plots.py`):

| | Mg | O | H [classical] | measured/curves: Mg, O, D |
| --- | --- | --- | --- | --- |
| measured (Uiso, D) | 2.63 | 2.85 | 8.53 (one of three sites), 9.31 (as one site) | |
| old file | 2.94 | 3.06 | 17.3 [18.5] | 0.89, 0.93, 0.49-0.50 |
| phonondb P-3m1 | 2.35 | 2.37 | 17.1 [18.3] | 1.12, 1.20, 0.50-0.51 |
| phonondb C2 | 2.39 | 2.37 | 17.7 [18.9] | 1.10, 1.20, 0.48-0.49 |

![Rise of the msd from 313K](results/plots/msd_rise.svg)

From 313 to 553K the cell volume grows by 2.2% (Table 1). The measured
rise includes the softening by expansion and other anharmonic terms,
which harmonic curves leave out, so right harmonic curves give
measured/curves at or above 1. For Mg and O these ratios are 1.6-1.9x
those of the rise from 70 to 298K of Desgranges et al. 1996, for every set
of curves, as found for Ca(OD)2 by the same group (see
CaO2H2_sg164_CalciumHydroxide): the anharmonic part is large, or the
powder Uiso rise faster than the single crystal Ueq. The Uiso of O rises
by 0.0018 Aa^2 from 313 to 343K: fitted from 343K, its slope is 2.49e-5
Aa^2/K (0.81x the old curves, 1.05x the phonondb ones). For Mg and O the
old curves are near the measured rise and the phonondb ones below it, as
from 70 to 298K. For H all three sets rise twice as fast as D: they are
too soft for H at high temperature too, and the phonondb curves do not
improve on the old ones there.

## Validation

No measured total cross sections compared. Old and new file at 293.15
and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the heat capacity (to 300K) and entropy (to
500K) against NIST-JANAF H-057, of the msd of each element against the Ueq
of Desgranges et al. 1996 at 70 and 298K (one H site, the model of the uij
of the file, with the Ueq of one of the split H sites in the comment) and
the displacements of Catti et al. 1995 (with the rise of the Uiso of Xu
et al. 2013 from 313 to 553K in the comments), and of the phonon spectra, with
the two sets of phonondb curves of `output/` (P-3m1 and C2) as extra data
files, and the summary of `results/summary.md`.

## Open issues

- Decision: keep the old curves, or use the phonondb curves
  (`output/..._phonondb.ncmat`) as an interim replacement (better for Mg
  and O, not for H).
- The origin of the temperature-independent part of the Ueq of Mg and O
  of Desgranges 1996 (static disorder of the natural crystal, or
  systematic errors) is not known.
- A stable phonon calculation, or INS data, would settle the dynamics
  (not asked for).

## References

- M. Catti, G. Ferraris, S. Hull, A. Pavese, Phys. Chem. Minerals 22, 200
  (1995), https://doi.org/10.1007/BF00202300, COD 9006330.
- L. Desgranges, G. Calvarin, G. Chevrier, Acta Cryst. B 52, 82 (1996),
  https://doi.org/10.1107/S0108768195008275, COD 2101438, 2101439.
- H. Xu, Y. Zhao, D. D. Hickmott, N. J. Lane, S. C. Vogel, J. Zhang, L. L.
  Daemen, Phys. Chem. Minerals 40 (2013) 799,
  https://doi.org/10.1007/s00269-013-0614-4
- M. W. Chase, NIST-JANAF Thermochemical Tables, 4th ed. (1998), tables
  H-057, Mg-008, H-064.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-30247,
  https://mdr.nims.go.jp/datasets/0cd371ad-3813-43ea-ba14-8aae0c0872b0
- Y. Q. Cheng, A. J. Ramirez-Cuesta, J. Chem. Theory Comput. 16, 5212
  (2020), https://doi.org/10.1021/acs.jctc.0c00569
