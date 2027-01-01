# Au_sg225

Header only: the data lines of `results/Au_sg225.ncmat` are those of
Au_sg225.ncmat of NCrystal 4.4.6 (written with `matutils.with_header`).

## Summary

Changes against Au_sg225.ncmat of NCrystal 4.4.6:

- **Header**: title with formula, "cubic, SG-225 / Fm-3m", phase range 0 to
  1337K (melting point 1337.33K, ITS-90, Arblaster 2016), the structure
  source cited once (COD 9008463, Wyckoff 1963, which is AMCSD 0011140),
  compatible COD entries 9012430 (Jette and Foote 1935) and 9013035 (Suh et
  al. 1988) and Materials Project mp-81, the VDOS source as the chapter Au
  of Landolt-Boernstein III/13a with its DOI (Table 4, calculated from the
  force constants of Lynn et al. 1973 fitted to phonons at 296K), checks of
  the curve against calorimetry and the measured Debye-Waller factor, the
  isotropic site, and the missing 4.9eV resonance of Au-197. Also the
  check of the curve against the force constants and phonons of Lynn et al.
  1973 (the spectrum of M1 above 3.1 meV, branches within 3.0% rms).
- Data lines: unchanged. Cross sections and Bragg edges are unchanged.
- Validation page: phonon dispersion of Lynn et al. 1973 with the branches
  of their models M1 and M2.

## Review of the existing file

- Cell a=4.07825 Aa, density 19.288 g/cm3: agrees with COD 9008463 and with
  Jette and Foote 1935 (4.0704 kX = 4.0786 Aa at 25C) and Suh et al. 1988
  (4.072 Aa at 293K). Bragg cross sections of these entries differ by
  0.4 to 0.5% on average (`results/plots/structures.svg`). mp-81 (DFT) is
  2.3% larger. No quick fix needed.
- The VDOS is exactly Table 4 of the Landolt-Boernstein chapter (0.75 to
  4.65 THz in steps of 0.05 THz, 79 points), the M1 model of Lynn et al.
  1973 at 295 K. The header of NCrystal 4.4.6 cited only the volume (ISBN, book DOI).
- Triage said the Materials Project has no phonons for Au: mp-81 has
  pheasy phonons (fetched, `input/mp-81_phonon_dos.json`). Its curve is 7%
  softer (mean energy 10.79 against 11.59 meV, at its relaxed cell
  a=4.099 Aa) and gives msd 0.00931 Aa^2 at 293.15K, 19% above the file
  and 29% above Butt et al. 1988, so it is shown as a comparison only.
- The other triage claims were checked and hold (msd, EXFOR ratios).

## Sources

- COD 9008463, 9012430, 9013035 (CC0), mp-81 structure and phonons
  (CC BY 4.0), EXFOR subentries listed in `scripts/fetch.py`.
- H. R. Schober and P. H. Dederichs, "Au", Landolt-Boernstein III/13a
  (1981) 18, https://doi.org/10.1007/10201666_5: Table 4 is the VDOS.
- J. W. Lynn, H. G. Smith and R. M. Nicklow, "Lattice dynamics of gold",
  Phys. Rev. B 8 (1973) 3493, https://doi.org/10.1103/PhysRevB.8.3493:
  phonons of a 99.999% Au crystal at 296K (Table I, p. 3494, 114 rows,
  errors from reproducibility, no resolution corrections), zone boundary
  frequencies against those scaled from Cu and Ag (Table II, p. 3496), and
  the force constants of the fourth neighbour general model M1 and the
  fifth neighbour mixed axially symmetric model M2 (Table III, p. 3496),
  transcribed into `input/lynn1973_table*.csv` (rows checked against the
  pages). Table III prints the first neighbour constants as alpha1,
  alpha2 and beta3, while its matrix makes alpha2 the yy element, equal
  to alpha1 for the neighbour (1,1,0): the printed alpha2 is the zz
  element (alpha3), the only reading allowed by symmetry, confirmed by the
  branches. The printed constants of M2 satisfy its restrictions within
  rounding.
- J. W. Arblaster, "Thermodynamic Properties of Gold", J. Phase Equilib.
  Diffus. 37 (2016) 229, https://doi.org/10.1007/s11669-016-0449-z: Cp
  and S from 5 to 298.15K (Table 17) and the electronic coefficient
  0.689(1) mJ/(K^2 mol) (Table 1), typed into `scripts/plots.py`.
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929: B=0.57(4) Aa^2 at
  293K (Table 1).
- V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970: model B from the DOS of Lynn
  et al. 1973 (Table 1), not independent of the file.

## Structure

One site, Au on 4a with site symmetry m-3m: isotropic by symmetry, no
uij. Unchanged.

## Dynamics

At 293.15K: msd 0.00781 Aa^2 (B 0.617 Aa^2), 8.2% above Butt et al. (1.2
standard deviations), equal to the Sears and Shelley model (0.00782).
Against Arblaster 2016 less gamma T, Cv/Cp-1 is +0.7% at 10K, +1.8% at 15K,
+1.8% at 20K, +0.7% at 50K, -0.3% at 100K (Cp exceeds Cv above by
expansion: -2.4% at 298K), and the entropy implies phonon energies within
0.8% from 10 to 298K (`results/plots/thermo.svg`).

### Force constants of Lynn et al. 1973

The curve of the file is said to be from the model M1 of Lynn et al. Both
models of their Table III were computed here with `ncdataprep.bvk`
(jittered 128^3 mesh, `scripts/plots.py`) to test this and the branches:

![Phonon dispersion](results/plots/dispersion.svg)

Branches against Table I (rms of calculated/measured-1, chi^2 per point
with the printed errors, rms from x=0.15 where the resolution matters
less):

| model | points | rms | mean | chi^2 | rms from x=0.15 | worst branch |
| --- | --- | --- | --- | --- | --- | --- |
| M1 | 114 | 3.0% | -0.6% | 0.39 | 1.6% (96) | L [zzz] 4.9%, L [00z] 4.8% |
| M2 | 114 | 3.3% | -0.4% | 0.50 | 1.8% (96) | L [zzz] 5.1%, L [00z] 5.0% |

The largest differences are at the smallest wave vectors of the L
branches (up to 16% at x=0.05), within the printed errors.

Spectra, and against Arblaster 2016 less gamma T (Cv/(Cp - gamma T) - 1,
and the phonon energies implied by the entropy, positive where the
measured ones are higher):

| | file | M1 | M2 |
| --- | --- | --- | --- |
| Debye temperature at 0K | 166.8K | 158.3K | 161.1K |
| mean energy (meV) | 11.59 | 11.59 | 11.64 |
| msd at 293.15K (Aa^2) | 0.00781 | 0.00795 | 0.00786 |
| S of the file against it, 10K | | -3.9% | -1.9% |
| at 50K | | -0.2% | +0.5% |
| at 298K | | -0.0% | +0.2% |
| Cv at 5K | -2.4% | +4.1% | +1.2% |
| Cv at 10K | +0.7% | +2.7% | +1.4% |
| Cv at 20K | +1.8% | +2.1% | +1.2% |
| Cv at 50K | +0.7% | +0.7% | +0.3% |
| Cv at 100K | -0.3% | -0.4% | -0.5% |
| energies from S, 20K | +0.5% | +0.9% | +0.5% |
| energies from S, 100K | +0.6% | +0.7% | +0.3% |
| energies from S, 298K | -0.8% | -0.8% | -1.2% |

The file is the spectrum of M1 within 0.2% in entropy from 50 to 298K.
Below 3.1 meV (0.75 THz, the start of Table 4 of Landolt-Boernstein)
NCrystal extends it as E^2, with fewer modes than M1 at the lowest
energies: its Debye temperature at 0K is 8.5K higher. This happens to
bring its heat capacity closer to the measured one at 10 to 20K than M1
(the electronic part is 22% of Cp at 10K, so gamma, 0.689(1) mJ/(K^2 mol),
matters little). M2 is within 1.6% from 5 to 30K, but 1.2% too stiff at
298K by the entropy. The differences in msd are under 2%, against 7% for
the uncertainty of Butt et al.

Decision: the file agrees with the measured dispersion through M1, and
no candidate is clearly better (M2 better below 10K by 1 to 3% in Cv,
worse at room temperature). The curve is kept. No candidate file is
written, the choice is asked in `open.json`.

## Validation

`results/plots/xs_exfor.svg`, `msd.svg`, `thermo.svg`, `vdos.svg`,
`dispersion.svg`. On the
validation page: total cross sections (Dilg et al. 1973, Carter et al.
1953, Herdade et al. 1967, Steyerl and Vonach 1972, Fulfaro and
Stasiulevicius 1968 by default, nine more on request), Cp and entropy of
Arblaster 2016, msd against Butt et al. 1988, phonon dispersion of Lynn et
al. 1973 with the branches of M1 (that of the file) and M2 (on request).
Absorption dominates below 0.1eV, so EXFOR does not test the VDOS. No
measured DOS is shown (none held).

## Open issues

- The dispersion is known only at 296K: the curve can not be tested
  against phonons at low temperatures (Cv within 2.4% of the assessment
  from 5 to 100K all the same). Question in `open.json`.

- Absorption is 1/v: the 4.9eV resonance and the rise from 0.3eV are
  missing (NCrystal feature, not this file).
