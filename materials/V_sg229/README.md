# V_sg229

## Summary

- Data unchanged: the data lines are those of the file of NCrystal 4.4.6
  (bcc, a=3.024 Aa, density 6.1179 g/cm3, VDOS curve). Hence no
  `nctest_reason`.
- Header rewritten to docs/ncmat_style.md: title with formula and space
  group, phase range 0 to 2201K (Arblaster 2017), its use for
  normalisation, structure reference in the usual form with its address,
  COD 9012770 and mp-146 as compatible entries, title and full author list
  of the VDOS reference, the inconsistency of the VDOS with the measured
  heat capacity and entropy and its (small) effect on cross sections, with
  numbers.

## Review of the existing file

The triage found the VDOS thermodynamically inconsistent. Checked and
confirmed, against Arblaster 2017 (Table 17, Cp and S with the electronic
part, gamma 9.67 mJ/(K^2 mol)):

| T (K) | Cv file | Cp | Cp - gamma T | Cv/Cp - 1 | Cv/(Cp - gamma T) - 1 | S file | S |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 50 | 4.654 | 4.064 | 3.581 | +14.5% | +30.0% | 1.725 | 1.833 |
| 100 | 14.235 | 13.440 | 12.473 | +5.9% | +14.1% | 8.135 | 7.739 |
| 150 | 19.076 | 19.130 | 17.679 | -0.3% | +7.9% | 14.949 | 14.373 |
| 200 | 21.358 | 22.086 | 20.152 | -3.3% | +6.0% | 20.788 | 20.340 |
| 298.15 | 23.226 | 24.390 | 21.507 | -4.8% | +8.0% | 29.730 | 29.644 |

(J/(K mol).) The harmonic Cv exceeds even the total Cp from 35 to 145K,
and the entropy exceeds the measured one from 60 to 298K. The entropy
implies phonon energies 1.6% (electronic part left in) to 5.5% (gamma T
removed) higher than the curve at 100K, 0.3% to 11.9% at 298K. The
triage's numbers against NIST-JANAF V-002 (+8.5% at 100K) agree in sign:
Arblaster 2017 has Cp 13.440 at 100K where JANAF has 13.12, and S(298.15)
29.644 where JANAF has 28.94.

The curve has a tail from 33.5 to 49.3 meV (2.5% of the modes) beyond the
highest phonon energy of vanadium (8.10 THz, 33.5 meV, Sears and Shelley
1991), probably resolution or multiphonon scattering in the measured
spectrum. Its mean energy is 23.1 meV.

Yet the msd at 293K, 0.00696 Aa^2 (B 0.550), equals B=0.55(3) of Butt et
al. 1988, and is 5.4% below the model of Sears and Shelley 1991 (fitted
to the spectrum of Page 1967). Phonon energies 12% higher (all scaled, as
the entropy at 298K implies with gamma T removed) would lower the msd at
293K by 19%, and change the total cross section by less than 0.15% from
0.5 to 12 Aa (-0.07% at 4 Aa, -0.14% at 12 Aa), since vanadium scatters
almost only incoherently and elastically. So the VDOS is kept (decided
with the maintainer), and the inconsistency is stated in the header with
numbers.

Other checks: cell 3.024 Aa as COD 9008557 (Wyckoff 1963, = AMCSD
0011235) and COD 9012770 (W. J. James and M. E. Straumanis, J.
Electrochem. Soc. 107 (1960) 69, 3.0241 at 298.15K).
mp-146: 2.9824 (-1.4%, Bragg cross sections 6% apart). The VDOS is the
bottom panel of Fig. 1 of Munoz et al., Phys. Rev. Lett. 107 (2011)
115501 (pure V, ARCS at SNS, incident energy 80 meV, cold-rolled V of
99.8% purity, temperature not stated). The paper gives a vibrational
entropy of 3.64(1) kB/atom for pure V (30.26 J/(K mol), temperature not
stated).

## Sources

- COD 9008557 and 9012770 (CC0), Materials Project mp-146 (CC BY 4.0,
  `input/materialsproject.md`, cell ratio 0.986). Its phonons (pheasy) are
  not used, as the dynamics are not re-evaluated.
- J. A. Munoz, M. S. Lucas, O. Delaire, M. L. Winterrose, L. Mauger, C. W.
  Li, A. O. Sheets, M. B. Stone, D. L. Abernathy, Y. Xiao, P. Chow and B.
  Fultz, Phys. Rev. Lett. 107 (2011) 115501 (authors checked).
- J. W. Arblaster, "Thermodynamic Properties of Vanadium", J. Phase
  Equilib. Diffus. 38 (2017) 51-64, doi 10.1007/s11669-016-0514-7:
  melting point 2201(6)K, gamma 9.67 (9.64 to 9.82 in its Table 1),
  superconducting below 5.4K, Table 17 (Cp, S from 6 to 298.15K) in
  `input/arblaster2017_table17.csv`.
- N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
  (1988) 396, https://doi.org/10.1107/S0108767387011929, and V. F. Sears
  and S. A. Shelley, Acta Cryst. A47 (1991) 441,
  https://doi.org/10.1107/S0108767391002970 (tables in `input/*.csv`).
- NIST-JANAF V-002 (fetched, superseded by Arblaster 2017 below 298K).
- EXFOR search (`ncdataprep exfor '23-V-0' --emax 10` and `'23-V-51'`,
  EXFOR of 2026-09-08): 16 and 12 subentries. Used: 40294002 (Vertebnyi
  et al. 1973), 11634003 (Schmunk et al. 1960), 21278002 (Egelstaff 1953),
  20965003 (Dilg and Mannhart 1974), 12840002 (Polo and Robson 1983), and
  on request 11663002 (Palevsky 1953), 11653002 (Brockhouse 1953),
  11652002 (Bendt 1953), 20369004 (Ceulemans and Poortmans 1970),
  22241012 (Koester et al. 1993). Not used: single points (thermal values,
  1.44 and 2 eV), resonance parameters and empty subentries.

## Structure

![Structures compared](results/plots/structures.svg)

Bragg scattering is tiny in vanadium (0.01 barn at 1 to 1.8 Aa).

## Dynamics

![VDOS](results/plots/vdos.svg)

Grid from 2.50 to 49.32 meV. The 0.06% of modes below the grid carry 7.9%
of the msd at 293K.

![msd](results/plots/msd.svg)

## Validation

![Heat capacity and entropy](results/plots/thermo.svg)

Total cross sections (median ratio data/file): Vertebnyi et al. 1973:
0.996 (7-100 meV), 0.980 (0.1-1 eV), 0.982 (1-10 eV). Schmunk et al.
1960: 1.011, 1.016, 1.014. Egelstaff 1953: 1.060 below 5 meV, 1.029 at
5-72 meV. Dilg and Mannhart 1974: 1.002 (8 to 470 micro-eV). Polo and
Robson 1983: 1.011 (0.1 to 1.3 micro-eV). Palevsky 1953: 0.989, 0.990.
Brockhouse 1953: 1.030, 1.035, 1.013. Bendt 1953: 1.031, 1.022, 1.012.
Ceulemans and Poortmans 1970: 0.991, 0.992. Koester et al. 1993: 0.983
(1.26 and 5.19 eV), 0.981 (18.6 eV). The triage traces the 2% offset at
1 to 20 eV to the free scattering cross section (4.81 b from Koester et
al. against 4.90 b in NCrystal), element data rather than the file.

Delivered to ncrystal-datalib (`results/datalib/`): total cross sections
(5 sets shown, 5 on request, from 0.1 micro-eV), heat capacity and
entropy (Arblaster 2017, with gamma), msd (Butt et al., Sears and
Shelley). Missing: a measured phonon spectrum as data (the curve is digitised
from a figure of Munoz et al.), heat capacity over 298K (not transcribed).

## Open issues

- The VDOS has too many modes at low energies (see the table). Replacing
  it (e.g. with DFT phonons of mp-146 or a fit to the measured dispersion)
  would make the heat capacity consistent, at an effect on the total cross
  section of less than 0.15%. Decided with the maintainer: kept, not on
  the shortlist for a further round, as the effect is negligible.
