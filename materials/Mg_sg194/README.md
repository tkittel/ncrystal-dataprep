# Mg_sg194

Header only: the data lines of NCrystal 4.4.6 are kept.

## Summary

Changes of `results/Mg_sg194.ncmat` against Mg_sg194.ncmat of NCrystal
4.4.6: only the header. No effect on cross sections or Bragg edges.

- Title with formula, lattice system and space group, phase range 0 to
  923K (melting point, NIST-JANAF Mg-002).
- Structure: one reference, COD 9008506 (Wyckoff 1963, the same entry as
  AMCSD 0011183, which 4.4.6 cited twice, once as "Additonal reference"),
  with the source of its cell: Straumanis, J. Appl. Phys. 20 (1949) 726,
  Table VI at 25C (3.20280, 5.19983 kX, times 1.00202 gives the cell of
  the file, 3.20927, 5.21033 Aa). Compatible: COD 9012001 (Straumanis
  1949) and mp-153.
- VDOS: the Mg section of Landolt-Boernstein III/13A (Schober and
  Dederichs, pp. 82-86, DOI 10.1007/10201666_26), instead of the volume
  with editors and ISBN.
- Notes with numbers: msd at 300K against Pathak and Desai 1981 and Gopi
  Krishna and Sirdeshmukh 1998, heat capacity against NIST-JANAF at 100K,
  why the site is isotropic. Lines within 80 characters.

## Review

Triage (`triage.json`) found no physics problem, checked here:

- Cell and density (1.7369 g/cm3) are those of Straumanis 1949 at 25C.
  mp-153 (PBE) is 1% smaller, same pattern (`plots/structures.svg`).
- VDOS (290K, 4.1 to 30.2 meV, mean 20.7 meV): Cv at 100, 200, 298.15K
  15.75, 22.02, 23.56 J/(K mol) against NIST-JANAF Cp 15.76, 22.72, 24.87,
  less gamma T with gamma 1.265 mJ/(K^2 mol) (Alcock, Chase and Itkin,
  J. Phys. Chem. Ref. Data 22 (1993) 1): +0.7%, -2.0%, -3.8%. Entropy at
  298.15K within 0.6%. Own phonopy run on the mp-153 force constants
  (`scripts/phonons.py`, no imaginary modes): msd at 293.15K 0.01477 Aa^2
  against 0.01551 (file 5% larger), Cv 15.39, 21.86, 23.48.
- Debye-Waller factors, now held: Pathak and Desai, phys. stat. sol. (a)
  64 (1981) 741, Table 2, B 1.278 Aa^2 at 300K, equal along a and c (file
  1.251, -2.1%). The whole table (300 to 900K, B_a, B_c and their mean,
  transcribed and checked against the page) shows B/T rising by 57% from
  300 to 900K (B_c 2.8% above B_a at 900K), while a harmonic crystal keeps
  it nearly constant. The file (phonons of 290K, cell of room temperature,
  at all temperatures) gives 0.979, 0.927, 0.855, 0.780, 0.725, 0.667 and
  0.606 of their mean B at 300 to 900K in steps of 100K: it can not follow
  the softening and thermal expansion of Mg on heating, which a fixed VDOS
  in NCrystal can not describe. Not changed in a header-only pass. Gopi Krishna and Sirdeshmukh, Acta Cryst. A54 (1998) 513,
  Table 1, recommend B_a 1.34, B_c 1.58, mean 1.42 Aa^2 at 295(3)K (file
  1.232, -13%), from older X-ray studies, without uncertainties. The
  model of Sears and Shelley 1991 (1.86 at 300K, from the 1964 model
  spectrum of Young and Koppel) is far above all and inconsistent with
  Cp, as the triage said. The file is kept: it fits Cp at 100K and the
  most precise B.
- Anisotropy: Pathak and Desai equal at 300K, Gopi Krishna 18% larger
  along c, mp-153 5% smaller along c (0.047, below 0.05). With either
  shape the Bragg cross section changes by under 0.1% on average, the
  total by under 0.25% (293.15K). No uij added.

## Sources

COD 9008506, 9012001 (CC0), mp-153 structure and force constants (CC BY
4.0), NIST-JANAF Mg-002, EXFOR (see `input/provenance.json`), and the
publications cited in the header and validation.

## Validation data (`results/datalib/`)

- Total cross sections: Koester and Knopf 1979 (21660014, within 0.3% at
  1.26 and 5.19 eV), Rainwater et al. 1948 (11145004), Rayburn and Wollan
  1965 (11026008), Singh et al. 1974 (10500008, on request). Palevsky 1955
  (11782003) below the Bragg cut-off at 298K (+0.7% median), 101K (+11%)
  and 781K (+6.5%) on request (`plots/xs_cold.svg`). Steyerl (20582002,
  ultracold neutrons) not shown.
- Heat capacity and entropy: NIST-JANAF Mg-002 with gamma from Alcock et
  al. 1993 (studies 1.224 to 1.360 mJ/(K^2 mol)).
- Debye-Waller factors: Pathak and Desai 1981 (mean of B_a and B_c, 300
  to 900K, B_a and B_c separately in `plots/msd.svg`), Gopi Krishna and
  Sirdeshmukh 1998.
- Missing: Cp below 100K (Alcock et al. 1993 tables, to transcribe).

## Open issues

None for the maintainer. The conflicting room temperature B (1.278 and
1.42 Aa^2) is stated in the header.
Above room temperature the B of the file falls below Pathak and Desai 1981
(39% at 900K), as for any fixed phonon spectrum of a strongly anharmonic
metal: shown on the validation page, not changed.
