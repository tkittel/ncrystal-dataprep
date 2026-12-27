# Cu_sg225

Header only: the data lines of `results/Cu_sg225.ncmat` are those of
Cu_sg225.ncmat of NCrystal 4.4.6 (written with `matutils.with_header`).

## Summary

Changes against Cu_sg225.ncmat of NCrystal 4.4.6:

- **Header**: title with "cubic, SG-225 / Fm-3m", phase range 0 to 1358K
  (NIST-JANAF Cu-001), the structure source cited once (COD 9008468,
  Wyckoff 1963, which is AMCSD 0011145), compatible COD entries 5000216
  (Swanson and Tatge 1953) and 9013014 (Suh et al. 1988) and Materials
  Project mp-30, full author list of Nicklow et al. 1967 and what its
  Fig. 4 is (a calculation from force constants fitted to phonons at
  298K), the msd against the measured value, the entropy check against
  NIST-JANAF, the isotropic site.
- Data lines: unchanged. Cross sections and Bragg edges are unchanged.

## Review of the existing file

- Cell a=3.61496 Aa, density 8.935 g/cm3: agrees with COD 5000216 (3.615
  Aa) and 9013014 (3.613 Aa at 293K), Bragg cross sections within 0.1%
  (`results/plots/structures.svg`). mp-30 (PBE) is 1.0% smaller. No quick
  fix needed.
- Fig. 4 of Nicklow et al. 1967 shows g(nu) calculated from sixth
  neighbour axially symmetric force constant models fitted at 49 and 298K,
  not a measured DOS. The header says the 298K curve was digitised.
- Triage gave the mp-30 msd at 293.15K as 0.006744 Aa^2 (file 1.6% above).
  Recomputed from the fetched DOS, both with NCrystal and directly from
  the DOS: 0.006492 Aa^2, so the file is 5.6% above mp-30 (and 5.0% below
  Butt et al. 1988). The other triage claims hold.
- COD 5000216 gives the NBS Circular 539 as volume 359 (misprint, see
  Open issues).

## Sources

- COD 9008468, 5000216, 9013014 (CC0), mp-30 structure and phonons (CC BY
  4.0), NIST-JANAF table Cu-001, EXFOR subentries in `scripts/fetch.py`.
- R. M. Nicklow, G. Gilat, H. G. Smith, L. J. Raubenheimer and M. K.
  Wilkinson, Phys. Rev. 164 (1967) 922,
  https://doi.org/10.1103/PhysRev.164.922: source of the VDOS (Fig. 4).
- G. K. White and S. J. Collocott, J. Phys. Chem. Ref. Data 13 (1984)
  1251, https://doi.org/10.1063/1.555728 (free NIST reprint): electronic
  coefficient 0.69434 mJ/(K^2 mol) (Eq. (1), A1), used to remove gamma T
  from NIST-JANAF.
- N. M. Butt et al., Acta Cryst. A44 (1988) 396,
  https://doi.org/10.1107/S0108767387011929: B=0.57(1) Aa^2 at 293K.
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model B (Table 1).

## Structure

One site, Cu on 4a with site symmetry m-3m: isotropic by symmetry, no
uij. Unchanged.

## Dynamics

Not re-evaluated. At 293.15K: msd 0.006855 Aa^2, 5.0% below Butt et al.
(2.9 standard deviations), 2.6% below the Sears and Shelley model, 5.6%
above mp-30. Against NIST-JANAF less gamma T: Cv/Cp-1 +0.8% at 100K,
-1.6% at 200K, -2.6% at 298K, and the entropy implies phonon energies
+0.9%, +0.6% and -0.2% from those of the file at 100, 200 and 298K, -2.9%
at 600K where the phonons soften (`results/plots/thermo.svg`). The 298K
curve is thus about 1% too soft at 100K, as expected.

## Validation

`results/plots/xs_exfor.svg`, `msd.svg`, `thermo.svg`, `vdos.svg`. On the
validation page: total cross sections of polycrystals (Kropff et al. 1977,
Havens et al. 1948, Skoy et al. 2002, Dilg and Mannhart 1974, Knorr 1966
by default, five more and the 77K curve on request), single crystals of
Harvey et al. 1982 against bragg=0, Cp and entropy of NIST-JANAF, msd
against Butt et al. 1988. Palevsky 1955 below the Bragg cut-off at 100,
300 and 1008K (EXFOR 11782005, three temperatures in one subentry, 0.98,
0.99 and 0.92 of the file in triage) is left out for now.

## Open issues

- COD 5000216: `_journal_volume 359` should be 539 (NBS Circular 539, vol.
  I, 1953). For `UPSTREAM_ERRORS.md`.
