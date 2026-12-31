# Pt_sg225

Header only: the data lines of `results/Pt_sg225.ncmat` are those of
Pt_sg225.ncmat of NCrystal 4.4.6 (written with `matutils.with_header`).

## Summary

Changes against Pt_sg225.ncmat of NCrystal 4.4.6:

- **Header**: title with formula and "cubic, SG-225 / Fm-3m", phase range 0
  to 2041K (melting point, ITS-90 secondary fixed point), the structure
  source cited once (COD 9008480, Wyckoff 1963, which is AMCSD 0011157),
  compatible COD entry 9012957 (Owen and Yates 1933) and Materials Project
  mp-126, the VDOS source as the chapter Pt of Landolt-Boernstein III/13a
  with its DOI (90K curve of Fig. 3, from the sixth neighbour force
  constants fitted by Dutton et al. 1972), the softening to 473K, the msd
  against the measured value, the isotropic site, and the missing
  interference with the 11.9eV resonance of Pt-195.
- Data lines: unchanged. Cross sections and Bragg edges are unchanged.

## Review of the existing file

- Cell a=3.9231 Aa, density 21.460 g/cm3: agrees with Owen and Yates 1933
  (3.9158 kX = 3.9237 Aa at 18C), Bragg cross sections within 1%
  (`results/plots/structures.svg`, the 1% from 3.9158 read as Aa). mp-126
  (DFT, a=3.943 Aa) is 0.5% larger. No quick fix needed.
- The VDOS was digitised from Fig. 3 (90K) of the chapter, calculated
  from the sixth neighbour force constants fitted to the phonons of
  Dutton, Brockhouse and Miiller 1972. Table 5 of the chapter tabulates
  the same spectrum: point by point the curve differs from it by about 5
  to 13%. The chapter also states the 2% softening from 90 to 473K.
- msd at 293.15K 0.004396 Aa^2: 8.5% above Butt et al. 1988 (0.00405(25),
  1.4 standard deviations), 6.3% below the Sears and Shelley model (from
  the DOS of Ohrlich and Drexel 1968) and 6.4% below mp-126 pheasy phonons
  (0.004696). Mean energies: file 15.06 meV, mp-126 15.19 meV.
- Heat capacity and entropy against Furukawa, Reilly and Gallagher 1974
  (Table 10, 28 rows from 2 to 298.15K, less gamma T with their selected
  gamma 6.55(5) mJ/(K^2 mol), p. 185): Cv/(Cp - gamma T) - 1 is +0.023,
  +0.022, +0.038, +0.042, +0.018, +0.018, +0.008 and +0.009 at 2, 10,
  20, 25, 50, 100, 200 and 298.15K (stated uncertainty of Cp 1% at 1K,
  0.4% at 50K, 0.3% at 300K). The entropy gives phonon energies too low
  by 0.6, 1.4, 2.1 and 2.4% at 50, 100, 200 and 298.15K. Scaled by 1.0239
  (the entropy at 298.15K), the msd at 293.15K is 0.004197 Aa^2, 3.6%
  above Butt et al. 1988. The curve is thus slightly too soft. Caveat:
  gamma includes the electron-phonon enhancement measured at low
  temperatures, which fades towards room temperature, so gamma T may
  remove too much there and the 1% excess near 298K is less certain than
  the 2 to 4% below 35K.
- Havens et al. 1947: the cross sections of EXFOR 12184003 are 3 to 5%
  above those from the transmissions of 12184009 (as triage found). The
  validation page shows 12184003.

## Sources

- COD 9008480, 9012957 (CC0), mp-126 structure and phonons (CC BY 4.0),
  EXFOR subentries in `scripts/fetch.py`.
- H. R. Schober and P. H. Dederichs, "Pt", Landolt-Boernstein III/13a
  (1981) 117, https://doi.org/10.1007/10201666_33: Fig. 3 (source of the
  VDOS).
- D. H. Dutton, B. N. Brockhouse and A. P. Miiller, Can. J. Phys. 50
  (1972) 2915: the phonons and force constants behind the curve (not
  read).
- G. T. Furukawa, M. L. Reilly and J. S. Gallagher, J. Phys. Chem. Ref.
  Data 3 (1974) 163, https://doi.org/10.1063/1.3253137: Table 10 (Cp and
  S, selected values), gamma 6.55(5) mJ/(K^2 mol) (p. 185).
- N. M. Butt et al., Acta Cryst. A44 (1988) 396,
  https://doi.org/10.1107/S0108767387011929: B=0.32(2) Aa^2 at 293K.
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model B (Table 1).

## Structure

One site, Pt on 4a with site symmetry m-3m: isotropic by symmetry, no
uij. Unchanged.

## Dynamics

Not re-evaluated. msd 0.000868, 0.001672 and 0.004396 Aa^2 at 20, 100 and
293.15K. The curve is for 90K: the header states the softening of about 2%
to 473K.

## Validation

`results/plots/xs_exfor.svg`, `msd.svg`, `vdos.svg`, `thermo.svg`. On the
validation page: total cross sections (Duggal and Thaper 1962, Havens et
al. 1947, with bragg=0, Seth et al. 1958 and Carter 1955 on request), msd
against Butt et al. 1988, heat capacity and entropy from 2 to 298.15K
against Furukawa et al. 1974 (an evaluation, shown as calculated), less
gamma T.

## Open issues

- Interference with the 11.9eV resonance missing (NCrystal feature).
