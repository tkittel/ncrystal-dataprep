# Y3Al5O12_sg230_YAG

## Summary

- **uij added** for all four sites (none is cubic: Y 0.61, Al 16a 0.12,
  Al 24d 0.32, O 0.44), shapes at 293K from phonondb (PBEsol phonons of
  mp-3050). Bragg cross sections change by 0.1% on average.
- Sites listed at the representative positions of COD 2003066 (old file:
  equivalent ones, e.g. O at (.0318,.0511,.6498)), needed for the uij.
  Cell (a=12.0062 Aa at 296K) and structure unchanged.
- Header: phase range 0 to 2213K (melting point, was 2963K), full
  reference with all authors, note on the x=0 member of the series, one
  more compatible COD entry (4312143), dead phonondb address replaced,
  tool name dropped, OCLIMAX reference fixed.
- VDOS curves unchanged (checked against phonondb and measured
  displacements).
- The file name uses an acronym (listed in FILE_NAMES.md).

## Review of the existing file

Confirmed: "0 to 2963K" is wrong. YAG melts congruently at 1940C (2213K):
D. Klimm, S. Ganschow, A. Pajaczkowska, L. Lipinska, J. Alloys Compd. 436
(2007) 204, https://doi.org/10.1016/j.jallcom.2006.07.001
(arXiv:0804.2545), citing Bondar et al. (1984) and Mah and Petry, J. Am.
Ceram. Soc. 75 (1992) 2006,
https://doi.org/10.1111/j.1151-2916.1992.tb07236.x. The 2213-2243K of
the triage agrees.

The triage also found the msd of the file 1.15-1.3 times the
displacements of Dobrzycki et al. 2004 (COD 4312142). This holds for Y
and O, but the two room temperature refinements of pure YAG in that paper
(COD 4312142 and 4312143) differ by 33 to 41% in Ueq (Y, Al on 16a and
O), and the file lies between them for Y and at the larger one for O
(see Dynamics). Not a reason to change the VDOS.

Nakatsuka et al. 1999 (COD 2003066): the x=0 member of the Y3Al(5-x)Ga(x)O12
series, a=12.0062(5) Aa at 296K, single crystal X-ray. Density 4.5565
g/cm3.

## Sources

- COD 2003066, 4312142, 4312143, 1529037 (CC0), mp-3050 structure (CC BY
  4.0, Materials Project, which has no phonons for it).
- phonondb mp-3050 (A. Togo, PBEsol, CC BY 4.0):
  https://mdr.nims.go.jp/datasets/f100a92e-74a1-4050-95b9-974bef0ac861
- No NIST-JANAF table for Y3Al5O12.
- EXFOR search (`ncdataprep exfor`, EXFOR of 2026-09-08, `--process ''
  --emax 0`): `'Y3AL5O12|YAG\b|GARNET|Y3AL|YTTRIUM.?AL'`,
  `'Y3|YTTRIUM.?ALUM|Y-AL|AL5|AL5O12'`, `'39-Y-CMP'`. None on YAG.

## Structure

Garnet (Ia-3d), Y 24c (1/8,0,1/4), Al 16a (0,0,0), Al 24d (3/8,0,1/4), O
96h (-.0318,.0511,.1498), written as (.9682,.0511,.1498). Bragg cross
sections of the structures compared (the CIF files with their own uij
shapes, where given, and the dynamics of the new file):

| Entry | a [Aa] | Mean difference to COD 2003066 |
| --- | --- | --- |
| new file | 12.0062 | 0.10% (uij) |
| old file | 12.0062 | 0.00% |
| COD 4312142 (Dobrzycki et al. 2004, 293K) | 11.990 | 1.11% |
| COD 4312143 (Dobrzycki et al. 2004, 293K) | 12.0003 | 0.84% |
| mp-3050 (DFT) | | 0.55% |
| COD 1529037 (Yoder and Keith 1950, cell only) | 12.01 | 2.66% |

COD 4312142, 4312143 and mp-3050 are listed as compatible (the old file
listed 4312142 and mp-3050). COD 1529037 has only the cell (with assumed
positions) and is not.

![Structures compared](results/plots/structures.svg)

**uij** (Aa^2, CIF convention, before NCrystal scales them to the msd of
the VDOS), from phonopy at 293K (`scripts/phonons.py`, mesh 9x9x9, no
imaginary modes, the setting of phonondb mapped with
`phonons.match_setting`):

| Site | U11 | U22 | U33 | U12 | U13 | U23 | Anisotropy |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Y | 0.002576 | 0.004037 | 0.004037 | 0 | 0 | 0.0006921 | 0.61 |
| Al 16a | 0.003418 | = U11 | = U11 | -0.0001307 | = U12 | = U12 | 0.12 |
| Al 24d | 0.002589 | 0.003653 | 0.003653 | 0 | 0 | 0 | 0.32 |
| O | 0.004352 | 0.005289 | 0.003761 | -0.0001772 | 0.0005756 | 0.0002289 | 0.44 |

The measured uij of Y and Al 24d (COD 4312142 and 4312143, same
representative positions) have the same shapes: U11 smallest, and for Y
U23 positive (0.0006 and 0.0010). Al 16a is nearly isotropic in both. The
effect on Bragg scattering is small (0.1%):

![uij compared](results/plots/uij.svg)

`check_uij` in `scripts/plots.py` compares the structure factors of
NCrystal (d>0.8 Aa, 2801 hkl) with an independent sum over all atoms with
transformed uij: they agree to 8e-14. Negating the off-diagonal uij of O
gives deviations of 0.46.

## Dynamics

The VDOS curves of the file (phonondb of 2018 with OCLIMAX, by K. Ramic)
agree in shape with those of the phonondb entry retrieved 2026-12-13, but
the file is softer, mostly from weight below 15 meV (its grid starts at
10.5 meV):

| | msd at 293K, file | phonondb curve | phonopy | mean energy, file | phonondb |
| --- | --- | --- | --- | --- | --- |
| Y | 0.00416 | 0.00364 | 0.00355 Aa^2 | 22.95 | 23.84 meV |
| Al | 0.00367 | 0.00343 | 0.00335 Aa^2 | 54.34 | 55.12 meV |
| O | 0.00483 | 0.00455 | 0.00447 Aa^2 | 58.00 | 58.64 meV |

The phonopy column uses a 9^3 mesh and is 1.6 to 2.4% low: converged it is
0.00363 (Y), 0.00343 (Al) and 0.00454 (O) Aa^2, so the file is 15%, 7%
and 6% above.

![VDOS](results/plots/vdos.svg)

Measured Ueq at 293K (Al averaged over the sites, 2:3):

| | COD 4312142 | COD 4312143 | file |
| --- | --- | --- | --- |
| Y | 0.00365 | 0.00514 | 0.00416 Aa^2 |
| Al | 0.00186 | 0.00306 | 0.00367 Aa^2 |
| O | 0.0036 | 0.0048 | 0.00483 Aa^2 |

The two refinements differ more than the two calculations. Al 24d of COD
4312142 (Ueq 0.0011) is below the zero point motion of the calculations.

![msd](results/plots/msd.svg)

The curves are kept. `output/Y3Al5O12_sg230_YAG_phonondb.ncmat` has the
phonondb curves instead, for comparison. No heat capacity table was
available (Konings et al. 1998 was not read).

## Validation

No measured cross sections (EXFOR). Old and new file at 293.15 and 77K:

![Cross sections](results/plots/xs.svg)

Delivered to ncrystal-datalib (`results/datalib/`, written by
`scripts/plots.py`): plots of the msd (Ueq per element, Al averaged over
its sites by multiplicity) and of the uij of Y, Al (16a and 24d) and O
(diagonal and off-diagonal components apart, to keep each plot readable)
against the two refinements of Dobrzycki et al. 2004 (COD 4312142 and
4312143, 293K), and of the phonon spectra, with the phonondb variant as an
extra data file, and the summary of `results/summary.md`. Al on 24d of COD
4312142 (Ueq 0.0011(3)) is below the zero-point motion of Al in both phonon
spectra (0.0018 Aa^2), so it is left out, and with it the Ueq of Al of
that refinement. The uij of O are given at the image (0.2818, 0.1002,
0.1989) of the site of the data file nearest to the position of the
refinements. No heat capacity data, so no heat capacity or entropy plots.

## Open issues

- No heat capacity table to check the VDOS curves.
- The file name uses an acronym (FILE_NAMES.md).

## References

- A. Nakatsuka, A. Yoshiasa, T. Yamanaka, Acta Cryst. B 55, 266 (1999),
  https://doi.org/10.1107/S0108768198012567
- L. Dobrzycki, E. Bulska, D. A. Pawlak, Z. Frukacz, K. Wozniak, Inorg.
  Chem. 43, 7656 (2004), https://doi.org/10.1021/ic049920z
- D. Klimm et al., J. Alloys Compd. 436, 204 (2007),
  https://doi.org/10.1016/j.jallcom.2006.07.001, arXiv:0804.2545.
- A. Togo and I. Tanaka, Scr. Mater. 108 (2015) 1-5,
  https://doi.org/10.1016/j.scriptamat.2015.07.021
- A. Togo, phonondb, mp-3050,
  https://mdr.nims.go.jp/datasets/f100a92e-74a1-4050-95b9-974bef0ac861
