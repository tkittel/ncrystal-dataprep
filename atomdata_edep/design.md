# Design: resonances in NCrystal

Status: the data and the calculation of the curves (section 2) are ready for review, the rest is under discussion. Results from a first look at the data are kept apart, in [first_findings.md](first_findings.md). Nothing in that file is a design decision.

## 1. Goal

Take energy dependent scattering lengths and cross sections (resonances) into account in NCrystal.

- The data is built into NCrystal and adds at most some 100s of kB to the size of the binary library, in total for all elements. The size of the source files is a separate and less important number.
- Values provided by users (`@ATOMDB` and `atomdb`) must keep working.
- It should apply to absorption, incoherent, inelastic and Bragg scattering.
- Changes to the ABI are allowed.

## 2. Agreed so far

- Nothing is implemented without an explicit go-ahead.
- Final NCrystal code and tests go to a development branch of NCrystal. Scripts and design notes are kept in ncrystal-dataprep, adding at most about 10 MB.
- Basis for the data format, per nuclide:
  - One complex scattering length per spin state of nucleus and neutron together (one state for nuclei without spin, otherwise two), and absorption times sqrt(E).
  - b and all scattering are calculated from these: the average of the scattering lengths, and 4 pi times the average of their squares. This replaces separate curves for all scattering and the real part of b, which could not separate elastic from inelastic scattering correctly. See section 8 of [process_study.md](process_study.md).
  - The imaginary part of b follows from absorption (optical theorem), which also covers absorption not in the resonance parameters, e.g. in He3 and B10. Scattering above its value at 2200 m/s is included as well, since it matters at strong resonances. So b at 2200 m/s has the imaginary part of published tables, which only follows from absorption.
  - Each curve is a smooth background plus a sum over resonances. A resonance has an energy and a width, common to all curves, and two numbers per curve: a symmetric peak and an antisymmetric interference part.
  - Scattering which is not from s-wave neutrons is added as a small extra part.
  - The numbers do not depend on temperature. Doppler broadening replaces the shape of the resonance by the Faddeeva function, as the exact average over a free gas (section 8 of [process_study.md](process_study.md)). In solids it uses the effective temperature of the atom, which includes zero-point motion, as the SCT extension does. The temperature of the material is used where no effective temperature is available.
  - The background of each curve is a cubic spline of sqrt(E) through a few points (section 8 of [process_study.md](process_study.md)).
- The data comes as generated C++ code in 16 files with up to 8 elements each, so a change of one element only changes one small file. The numbers are those of single isotopes only. Natural elements are mixed from them when loading.
- The existing atom data stays the reference at 2200 m/s in principle. Some of the numbers may need updating, to be consistent with both low energy neutron scattering and the ENDF world.
- All the data must be consistent with each other: coherent scattering is 4 pi |b|^2, with the imaginary part of b included, and never larger than all scattering. NCrystal keeps its values at 2200 m/s, for elements and isotopes alike:
  - Absorption at 2200 m/s is a sum of contributions: one from each level of the nuclei, including those below zero energy, and a rest which varies like 1/v. The mismatch is shared between them in proportion to what they contribute. So a low resonance which provides most of the absorption takes most of the change, and high resonances hardly change. This has no free parameter, and assumes that all contributions are equally uncertain relative to their size (section 8 of [process_study.md](process_study.md)).
  - The real part of b is shifted by a constant. Total scattering is changed by exactly what follows from the shift and from the new imaginary part, so the incoherent part is not affected by it.
  - Incoherent scattering is then adjusted through its cause, the spread between the scattering lengths of the spin states and isotopes. They are moved towards or away from their average by constants, which are the same at all energies. This does not change b(E), hardly changes strong resonances, and cannot give anything negative. A factor would remove most of some strong resonances.
  - Where the spread in ENDF is too small (H, Li, Be, B, N, Na, P, Rh), a constant cross section is added for what is missing.
  - The adjustments apply at all energies, i.e. NCrystal uses its own values with the energy dependence of ENDF. There is no gradual move to the values of ENDF at higher energy: this would give an artificial slope, and measurements at 1-20 eV often support the values of NCrystal rather than those of ENDF. Geant4 and OpenMC use their own data above 5 eV, so a step there remains for some elements.
  - Below 20 eV, only the resonances of ENDF are used, and nothing else changes with energy: the tables of cross sections, which ENDF adds to the resonances, are replaced there by constant scattering and 1/v absorption, continuing from their values at 20 eV. At low energy, only a resonance nearby can change either of them, but the tables of several elements change without one (`output/low_energy_tables.txt` and section 8 of [process_study.md](process_study.md)). Measurements of Na and Sr support this. Exceptions:
    - Sr88: a term which ENDF/B-VIII.1 adds to the resonances, and which goes to infinity at zero energy, is left out as well.
    - He3, Li6 and B10: the tables are kept, since their absorption is so strong that it really falls slightly below 1/v (He3 by 0.34% at 5 eV).
  - Ta180 in nature is not the ground state but a long-lived excited state, which has its own file in ENDF. That one is used.
  - Values of NCrystal are corrected where good measurements clearly disagree. Each correction is approved separately.
- Exact Bragg scattering in compounds is the eventual target (section 3).
- All nuclides are in the library, but expensive calculations are avoided for materials where they are not needed. For Bragg scattering, this is decided when a material is loaded:
  - If all sites have the same composition (elements, or random alloys on a single site), b(E) is a common factor and always used.
  - Otherwise, it is used if the extra calculation is cheap for that crystal. If not, only for the elements where it matters, with a tolerance tied to `elaslux`. Energies up to 5 eV count at the default `elaslux`.
  - b(E) is tabulated with the same Doppler broadening as the cross sections, for fast evaluation.
- The finished curves follow ENDF within 0.01% below 5 eV, 0.1% from 5 to 20 eV and 1% above, up to the end of the individual resonances. These limits are for all errors together: of the data, of the sums over resonances, and of the cubics. They apply to each isotope, and are relative to all scattering or to absorption. Exceptions, mostly where ENDF itself is too coarse, are listed in `output/check_ncrystal.txt`.
- Individual resonances are included up to 1 keV, or to where they end in ENDF if that is lower (46 nuclides, see [collection.md](collection.md)). U235 has them up to 100 eV only, and an average above: 217 resonances instead of 1826. Size and loading time are in [process_study.md](process_study.md) (sections 4, 6 and 8).
- Above 1 keV, the curves are described in much less detail, with numbers deduced from ENDF in that range. They need not follow simple laws such as 1/v. Absorption and scattering are smooth curves up to 16 MeV, with a flexible number of points: about 11 on average, and more where needed. The factors which adjust them to NCrystal at 1 keV change gradually to 1 at 100 keV, so ENDF is used as it is above (section 6 of [process_study.md](process_study.md)).
- Natural elements get their curves by mixing those of the isotopes. The natural abundances are those of IUPAC:
  - From the table of 2024 (CIAAW, "Isotopic compositions of the elements 2024", https://www.ciaaw.org/isotopic-abundances.htm), except for elements where it only has a range: H, Li, B, C, N, O, Mg, Si, S, Cl, Ar, Br, Tl and Pb. These are from the table of 2009 (M. Berglund and M. E. Wieser, Pure Appl. Chem. 83 (2011) 397-410, doi:10.1351/PAC-REP-10-06-02), which has representative values. So is He, since the table of 2024 only has 0.000002(2) for He3.
  - They are in `data/natural_abundances.csv` for the scripts, and in the table of isotopes in `NCAtomDB.cc`, which is the only place in NCrystal. The files with the data of the curves do not have them.
  - Tc, Pm and Ra do not have a natural composition. In NCrystal they consist of Tc99, Pm147 and Ra226 only.
- Values of natural elements and their isotopes should agree:
  - The masses of natural elements are calculated from those of the isotopes.
  - Published values at 2200 m/s are kept, for elements and isotopes alike. The exception is the absorption of natural He, Li and B, which is calculated from the isotopes.
  - Scattering lengths of isotopes which are only from ENDF are multiplied by one factor per element, so that the isotopes give the published value of the element: 0.867 for Kr, 0.911 for Ru, 0.972 for Xe and 1.242 for Hg.
- Callers in NCrystal see nothing of this data. `AtomData` objects provide the curves for a given temperature: absorption times sqrt(E), incoherent scattering, and both parts of the scattering length. This works in the same way for all atoms:
  - Elements and isotopes of the atom database.
  - Atoms with values provided by users: the same resonances are adjusted to these values instead.
  - Mixtures: the curves of the components are combined at each energy, with the same formulas as the values at 2200 m/s.
- Resonances are on by default. The keyword `constant` in `@ATOMDB` or `atomdb` turns them off, for all atoms of a material or a single one. Scattering lengths and incoherent cross sections are then constant and absorption follows 1/v, with the values at 2200 m/s.
- Absorption of a material is the sum over its atoms of fraction times curve divided by sqrt(E):
  - The curves are always used, no matter how little they change with energy. A single table describes the sum exactly, so evaluating it takes the same time for any number of atoms. Only if all curves are exactly constant, as with the keyword `constant`, is the process for pure 1/v absorption used.
  - The temperature of each curve is the effective temperature of that atom. It is calculated once per atom when a material is loaded, kept on its `DynamicInfo` object, and does not depend on `vdoslux`. Inelastic scattering uses the same value.
  - Materials with several phases are added up like for scattering. Code for a specific material, such as plugins, only needs to consider a single phase.
  - The absorption cross section on `Info` objects stays the one at 2200 m/s from the atom database, independent of temperature.
  - McStas components which only take a value at 2200 m/s assume 1/v. Creating input for them gives a warning if the absorption deviates by more than 5% from that below 0.5 eV.
- The atom database is extended with missing isotopes of natural elements. Published values are in [missing_nuclides.md](missing_nuclides.md). Where no scattering length is published, the one from ENDF is used (with the factors above) and marked as such in `NCAtomDB.cc`.

## 3. Exact Bragg scattering in compounds

b(E) of a resonant element cannot be taken outside the sum over planes as one common factor. But the sum splits into a few pieces, each with its own b factor outside. For one plane, collect the atoms by element:

    F = b(E)*G + N

- G: sum over the atoms of the resonant element of the phase and Debye-Waller factors.
- N: the same sum over all other atoms, including their constant scattering lengths.

G and N depend on the plane but not on the energy. Squaring gives

    |F|^2 = |b|^2*|G|^2 + 2*Re(b)*Re(G*conj(N)) - 2*Im(b)*Im(G*conj(N)) + |N|^2

- **Cross section:** each of the plane-dependent terms gets its own cumulative sum with the usual weights, made once at initialisation. At runtime, look up these numbers instead of one and combine them with b(E). The interference between the elements is kept exactly.
- **Three sums are enough** in powders and in centrosymmetric crystals. The term with Im(G*conj(N)) changes sign between a plane and its opposite one, and powders always have both. In centrosymmetric crystals it is zero.
- **Sampling a plane:** the same binary search as for constant b, where each step combines the numbers.
- **Several resonant elements:** n elements need (n+1)*(n+2)/2 sums, or (n+1)^2 for single crystals without a centre of symmetry. All other elements stay together in N, so Gd2SiO5 needs only three.
- **Check:** a toy GdN-like crystal agrees with direct summation to rounding error (`scripts/bragg_sums.py`).

The formula is the easy part. Most of the work is around it: the plane list must carry the split structure factors, and the powder, single crystal and layered crystal models must all use them.

**Extinction** is planned separately, and must not be prevented by this. It needs |F|^2 of each plane at the energy of the neutron, which follows from the terms above if they are kept for each plane. Planes with the same d-spacing but different terms must not be merged. (An aside for that work: large groups of planes with weak extinction can be recognised cheaply, from the largest |F|^2 in the group. There, a plane can be picked as without extinction, and accepted with its extinction factor as probability.)

**Number of sums.** It grows with the square of the number of resonant elements in the material, so in expensive cases only elements that matter should count (section 2). Whether one does can be estimated from how much the Bragg cross section of the material changes if b of the element is kept constant. The memory for the sums should count towards the existing `elaslux` limits.

## 4. Work plan: data collection

The aim is to see what each choice costs before making it.

1. **Collect the data** up to 2 keV for all nuclides, including the p-wave resonances, and judge the precision up to 1 keV. The first look ([first_findings.md](first_findings.md)) stopped at 100-200 eV. Results are in [collection.md](collection.md).
2. **Which nuclides need data** is a result, not an input: apply the same precision targets to all nuclides and see which ones cannot be described by the present constants.
3. **Size against precision.** Report the total size, as added to the binary library (and the source size separately), for different precision targets (e.g. 0.1%, 1%, 5% and 20%) in each energy region, with break points at 5, 20, 100 eV and 1 keV. Regions can have different targets, e.g. precise below 20 eV and crude up to 1 keV. The method in each region follows from its target. Keep an open mind on how to be crude.
4. **Precision measure:** the largest and the typical error of the Doppler broadened curves. Use many temperatures from about 1 K up to hot fuel, and keep those that matter. Check whether 0.1 K or 5 K gives a different picture than 1 K. Not exactly 0 K, which would be a special case in the code.
5. **Smoothness:** no steps, kinks or other sharp features at the break points, nor at the upper end of the table.
6. **Published values:**
   - Absorption at 2200 m/s where our values and ENDF disagree, to judge if some of our numbers should be updated. `STATUS.md` has related findings on Dy, Tm and Gd157.
   - Energy-dependent scattering lengths, e.g. Lynn and Seeger 1990 for the rare earths.

## 5. Still to be discussed

1. The choice of nuclides.
2. The thresholds for Bragg scattering at each `elaslux`: cost, tolerances and relevant energy range.
3. How incoherent, inelastic and Bragg scattering use the curves.

Postponed:

- Access to the curves in the Python interface.
- Faster integrals over phonon spectra, for the mean-squared displacement and the effective temperature.
- Giving the effective temperatures in the two water files of the standard library explicitly.
- The atom database should have all isotopes and elements, with curves for all of them (H3, U233 and the actinides have none).
- Is the picture from the chosen ENDF data consistent, with nothing counted twice and nothing left out? This concerns NCrystal on its own as well as in OpenMC and Geant4, and includes the cross sections which are left out above 1 keV.
- A search for papers, to see if these can be improved:
  - Hg: the isotopes give a scattering length 24% below that of the element (see the factors above).
  - Kr and Ru: the scattering lengths of most isotopes are not published.
  - Xe: the isotopes give 3.5 b of scattering, but 4.34 b is measured for the element.
  - Ru: the isotopes give 3.2 b of absorption, but 2.56(13) b is published for the element.
  - Ta180: ENDF has a resonance at 0.2 eV, which is not seen in measurements of natural Ta.
- Which values of NCrystal to correct against measurements at 1-20 eV (candidates: Co, Ti, Br, Nb, Sc, Ga, Na).
- Isotopes whose curves are above the limits of the errors compared with ENDF, 23 of 292 somewhere at 1, 20 or 293.15 K (`output/check_ncrystal.txt`). Among them are Ir191 with 0.035% at 0.541 eV and Dy161 with 0.029% at 2.62 eV, where the limit is 0.01%. The curves of these two follow the data built into NCrystal within 0.01%, so the rest is in that data.
- Isotopes which need large factors to agree with the constants at 2200 m/s. For scattering at 1 keV these are 10.8 for Ti49, 5.0 for Gd152 and 4.1 for Fe58 (`output/high_energy_factors.txt`). For absorption see the last point, where Cd111 needs 3.5.
- Too many digits are shown for the coherent cross section of Gd157 (651.904 b), since its absorption of 259000 b is taken as exact to 0.5 b.
- Code in NCrystal where a compiler can fuse a product with a sum, so that the last digits may depend on the compiler. Only the tables of cross sections, the absorption and `NCMath` were searched: `NCIsoMacroXSTable.cc`, `NCAbsOOV.cc`, in `NCMath.cc` the polynomials for sine and cosine and the two functions `reducePtsByEquidistribution` and `reducePtsByEquidistributionRobust`, and the Dawson function in `NCMath_FMA.hh`. The absorption of 381 materials was nevertheless identical with all compilers tried.
- `docs/data_browsing.md` of NCrystal describes `ncrystal browse --atomdb`, but the tool is `ncrystal atomdb` and has other options.
- The patch `wasm/patches/000100-vdos-gdos-query.patch` of ncrystal-datalib does not apply to the code with energy dependent atom data, which makes the CI job `plugindb` of NCrystal fail.
- Much later: go through the elements and isotopes where absorption at 2200 m/s differs most between NCrystal (mostly the values of Sears) and ENDF, to understand each difference and if possible find the actual mistake in one of them. The largest are listed in `output/adjust_absorption.txt` (P, S and Be are only there because of the tables replaced below 20 eV, and so is Hg204). Among elements these are O, Ru and Ce, and among isotopes with an abundance above 1% Mo94, Sr88, Mo92, Cd111, Te126, Sm144, Sn117, Pb208 and Mo100.
