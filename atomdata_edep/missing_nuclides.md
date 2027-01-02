# Nuclides missing in the atom database

Published values for nuclides which `NCAtomDB.cc` lacks. Where no scattering length is published, the one from ENDF is to be used, marked as such in `NCAtomDB.cc`. All values, with sources and uncertainties, are in `output/missing_nuclides.txt`, made by `scripts/missing_nuclides.py`.

## Which ones

- **For natural elements:** 30 isotopes, i.e. all of Ru, Xe and Ir, most of Kr and Hg, Th230 and Pa231. And Tc99, Pm147 and Ra226, which NCrystal has only as elements.
- **Actinides:** U236, Np237, Pu238-242, Am241, Am243, Cm244, Cm246 and Cm248.

## What is published

- **Absorption:** all of them except Ru98 (only known to be below 8 b) and Hg200 (measured to be below 60 b, calculated as 1.4 b). Mostly from the Atlas of Neutron Resonances (Mughabghab 2006), which EXFOR has in numerical form.
- **Scattering length:** 21 of 45. Of the 33 for natural elements, 11 have one: Kr84 (as a scattering cross section), Tc99, Ru101, Ru102, Pm147, Ir191, Ir193, Hg198, Hg202, Ra226 and Pa231. Of the actinides, only Pu241 and Am241 have none.
- **No published scattering length:** Kr78, Kr80, Kr82, Kr83, Ru96, Ru98-100, Ru104, all Xe isotopes, Hg200, Hg201, Hg204, Th230, Pu241 and Am241.

## ENDF as a substitute for b

- For the isotopes above Zn which NCrystal has, b from ENDF is within 0.2 fm for half of them, 0.6 fm for 68% and 2.1 fm for 90%.
- The isotopes should add up to b of the element. With ENDF where nothing is published, Kr gives 8.16 fm (NCrystal: 7.81) and Hg 11.60 fm (12.69). So the values from ENDF are multiplied by one factor per element, which gives the published value of the element: 0.867 for Kr, 0.911 for Ru, 0.972 for Xe and 1.242 for Hg. Ir needs none, as both isotopes have published values.
- Pu238 is an outlier: 35 fm from the ENDF resonances, 13.2 and 14.1 fm published.
- Ru96 and Ru98 have no s-wave resonances in ENDF, and so no b in the table. Their scattering cross sections give 6.4 fm for both. For the absorption of Ru98, the 8.0 b of ENDF is used, which is the published upper limit.

## Findings on existing elements

- **Xe:** the incoherent cross section of 1.30 b in NCrystal is what the coherent one of 3.04 b (b = 4.92 fm) leaves of the measured bound total scattering cross section, 4.344(17) b (Haddock et al., Phys. Rev. C 100 (2019) 064002). It was 1.16 b up to NCrystal 4.4.6, from reading 3.04 as an incoherent scattering length in fm. The recommended b differs too: 4.69(4) fm in the 2001 Vienna tables, 4.88(3) fm in the Atlas.
- **Ru:** absorption is 2.56(13) b in all tables, but the isotopes add up to 3.1 b.
- **Tc and Pm:** the masses in NCrystal are 98 and 145 u, while the other values are those of Tc99 and Pm147.
- **Rare earths:** Gehlhaar et al., J. Phys.: Condens. Matter 38 (2026) 035701, have new scattering lengths of isotopes of Pr, Nd, Sm, Eu and Yb. Not compared yet.

## Open

- Am241 absorption: 590(12) b in the Atlas, 687 b in ENDF. Measurements after 2006 should be looked at.
- The Ir values are from the abstract of Hannon et al. 2018. The paper itself should be checked.
- The size of the resonance data for the actinides, up to 100 eV: about 25 kB for Np237, Pu238-242, Am241 and Am243, mostly Np237, Am241, Am243 and Pu241.
