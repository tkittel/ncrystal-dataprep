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
  isotropic site, and the missing 4.9eV resonance of Au-197.
- Data lines: unchanged. Cross sections and Bragg edges are unchanged.

## Review of the existing file

- Cell a=4.07825 Aa, density 19.288 g/cm3: agrees with COD 9008463 and with
  Jette and Foote 1935 (4.0704 kX = 4.0786 Aa at 25C) and Suh et al. 1988
  (4.072 Aa at 293K). Bragg cross sections of these entries differ by
  0.4 to 0.5% on average (`results/plots/structures.svg`). mp-81 (PBE) is
  2.3% larger. No quick fix needed.
- The VDOS is exactly Table 4 of the Landolt-Boernstein chapter (0.75 to
  4.65 THz in steps of 0.05 THz, 79 points), the M1 model of Lynn et al.
  1973 at 295 K. The old header cited only the volume (ISBN, book DOI).
- Triage said the Materials Project has no phonons for Au: mp-81 has
  pheasy phonons (fetched, `input/mp-81_phonon_dos.json`). Its curve is 7%
  softer (mean energy 10.79 against 11.59 meV, at its relaxed cell
  a=4.099 Aa) and gives msd 0.00931 Aa^2 at 293.15K, 19% above the file.
  PBE is known to underbind gold, so it is shown as a comparison only.
- The other triage claims were checked and hold (msd, EXFOR ratios).

## Sources

- COD 9008463, 9012430, 9013035 (CC0), mp-81 structure and phonons
  (CC BY 4.0), EXFOR subentries listed in `scripts/fetch.py`.
- H. R. Schober and P. H. Dederichs, "Au", Landolt-Boernstein III/13a
  (1981) 18, https://doi.org/10.1007/10201666_5: Table 4 is the VDOS.
- J. W. Lynn, H. G. Smith and R. M. Nicklow, Phys. Rev. B 8 (1973) 3493:
  the phonons behind the curve (not read).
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

Not re-evaluated. At 293.15K: msd 0.00781 Aa^2 (B 0.617 Aa^2), 8.2%
above Butt et al. (1.2 standard deviations), equal to the Sears and
Shelley model (0.00782). Against Arblaster 2016 less gamma T, Cv/Cp-1 is
+0.7% at 10K, +1.7% at 20K, +0.7% at 50K, -0.3% at 100K (Cp exceeds Cv
above by expansion: -2.4% at 298K), and the entropy implies phonon energies
within 0.8% from 10 to 298K (`results/plots/thermo.svg`).

## Validation

`results/plots/xs_exfor.svg`, `msd.svg`, `thermo.svg`, `vdos.svg`. On the
validation page: total cross sections (Dilg et al. 1973, Carter et al.
1953, Herdade et al. 1967, Steyerl and Vonach 1972, Fulfaro and
Stasiulevicius 1968 by default, nine more on request), Cp and entropy of
Arblaster 2016, msd against Butt et al. 1988. Absorption dominates below
0.1eV, so EXFOR does not test the VDOS. No measured DOS or dispersion is
shown (none in a free source or a table held).

## Open issues

- Absorption is 1/v: the 4.9eV resonance and the rise from 0.3eV are
  missing (NCrystal feature, not this file).
- The Arblaster values were taken from the text layer of the publication
  and checked by second differences, not by the table transcription step.
