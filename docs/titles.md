# Titles of the NCrystal stdlib data files

All 134 data files of 4.4.6 (`build/ncrystal-src/data`) were
read. For the 56 materials with a reworked file
(`materials/<name>/results/<name>.ncmat`) both titles were read and the
reworked one is judged (column "Read": R = reworked, 4.4.6 = released
file). Space groups were checked with spglib 2.8 on the structures as
loaded by NCrystal 4.4.7, at three tolerances: every @SPACEGROUP and every
title number and symbol that is given match the cell. All cells are in the
standard setting, except reworked aragonite (Pmcn, as its title says) and
the two triclinic files (any P-1 cell).

## Decided with the maintainer

- Sentence case: `Sodium chloride`, not `Sodium Chloride`.
- The name before the parenthesis is the usual name of the material in
  that phase: the chemical name in most cases (`Zinc sulfide`,
  `Zirconium dioxide`, `Tin`), the name of the phase where users know the
  material by it (`Corundum`, `Rutile`, `Anatase`, `Aragonite`,
  `Wollastonite`, `Forsterite`, `Cuprite`, `Alpha-quartz`, `Litharge`,
  `Massicot`), and the prefix where the phase is named by it and is not
  the ordinary form (`Alpha iron`, `Gamma iron`, `Beta silicon carbide`,
  `Beta lead fluoride`, `Alpha zirconium tetrafluoride`).
- The parenthesis starts with the formula, with the phase where there is
  one (`alpha-Fe`, `beta-Sn`), and gives mineral names wherever one
  exists.
- The 40 reworked files that needed it have their titles. Agreed titles of
  the 48 files without a reworked version:

| File | Title in 4.4.6 | Agreed title |
|---|---|---|
| AcrylicGlass_C5O2H8 | Polymethyl-methacrylate (PMMA). | Poly(methyl methacrylate) ((C5H8O2)n, PMMA, acrylic glass, amorphous solid) |
| AgBr_sg225_SilverBromide | Silver Bromide (AgBr, cubic, SG-225 / Fm-3m) | Silver bromide (AgBr, bromargyrite, cubic, SG-225 / Fm-3m) |
| AlN_sg186_AluminumNitride | Aluminum nitride (AlN, hexagonal, SG-186 / P6_3mc) | Aluminium nitride (AlN, hexagonal, SG-186 / P6_3mc) |
| Ar_Gas_STP | Argon gas. | Argon (Ar, gas at STP) |
| BaF2_sg225_BariumFluoride | Barium fluoride (BaF2, cubic, SG-225 / Fm-3m) | Barium fluoride (BaF2, frankdicksonite, cubic, SG-225 / Fm-3m) |
| Be3N2_sg206_BerylliumNitride | Alpha beryllium nitride (alpha-Be3N2, cubic, SG-206 / Ia-3) | Beryllium nitride (alpha-Be3N2, cubic, SG-206 / Ia-3) |
| BeO_sg186 | Beryllium Oxide (BeO, hexagonal, SG-186 / P6_3mc) | Beryllium oxide (BeO, bromellite, hexagonal, SG-186 / P6_3mc) |
| Be_sg194 | Beryllium | Beryllium (Be, hcp, hexagonal, SG-194 / P6_3/mmc) |
| CaF2_sg225_CalciumFlouride | Calcium Fluoride (CaF2, cubic, SG-225 / Fm-3m) | Calcium fluoride (CaF2, fluorite, cubic, SG-225 / Fm-3m) |
| CaH2_sg62_CalciumHydride | Calcium Hydride (CaH2, orthorhombic, SG-62 / Pnma) | Calcium hydride (CaH2, orthorhombic, SG-62 / Pnma) |
| CaO_sg225_CalciumOxide | Calcium oxide (CaO, cubic, SG-225 / Fm-3m) | Calcium oxide (CaO, lime, cubic, SG-225 / Fm-3m) |
| CeO2_sg225_CeriumOxide | Cerium oxide (CeO2, cubic, SG-225 / Fm-3m) | Cerium dioxide (CeO2, ceria, cerianite, cubic, SG-225 / Fm-3m) |
| Epoxy_Araldite506_C18H20O3 | Epoxy resin (Araldite 506) | Epoxy resin ((C18H20O3)n, Araldite 506, amorphous solid) |
| Ge3Bi4O12_sg220_BismuthGermanate | Bismuth germanate, (BGO, Ge3(BiO3)4, cubic, SG-220 / I-43d) | Bismuth germanate (Bi4Ge3O12, BGO, cubic, SG-220 / I-43d) |
| He_Gas_STP | Helium (aka "Helium-4" ) gas. | Helium (He, gas at STP) |
| KBr_sg225_PotassiumBromide | Potassium Bromide, (KBr, cubic, SG-225 / Fm-3m) | Potassium bromide (KBr, cubic, SG-225 / Fm-3m) |
| KF_sg225_PotassiumFlouride | Potassium Fluoride (KF, cubic, SG-225 / Fm-3m) | Potassium fluoride (KF, carobbiite, cubic, SG-225 / Fm-3m) |
| Kapton_C22H10N2O5 | Kapton polyimide film (HN type) | Kapton HN polyimide ((C22H10N2O5)n, amorphous solid) |
| Kr_Gas_STP | Krypton gas. | Krypton (Kr, gas at STP) |
| LiquidHeavyWaterD2O_T293.6K | Heavy water (D2O) based on ENDF/B-VIII.0 scattering kernels by J.I. Marquez | Heavy water (D2O, liquid at 293.6K) |
| LiquidWaterH2O_T293.6K | Water (H2O) based on ENDF/B-VIII.0 scattering kernels by J.I. Marquez Damian, | Water (H2O, liquid at 293.6K) |
| Lu2SiO5_sg15 | DilutetiumSiliconPentaoxide (Lu2SiO5, monoclinic, SG-15 / C2/c) | Lutetium oxyorthosilicate (Lu2SiO5, LSO, monoclinic, SG-15 / C2/c) |
| MgCO3_sg167_MagnesiumCarbonate | Magnesium carbonate (MgCO3, trigonal, SG-167 / R-3c) | Magnesium carbonate (MgCO3, magnesite, trigonal, SG-167 / R-3c) |
| MgH2_sg136_MagnesiumHydride | MagnesiumHydride (MgH2, tetragonal, SG-136 / P4_2/mnm) | Magnesium hydride (MgH2, tetragonal, SG-136 / P4_2/mnm) |
| NaBr_sg225_SodiumBromide | Sodium Bromide (NaBr, cubic, SG-225 / Fm-3m) | Sodium bromide (NaBr, cubic, SG-225 / Fm-3m) |
| NaCl_sg225_SodiumChloride | Sodium Chloride  (NaCl, cubic, SG-225 / Fm-3m) | Sodium chloride (NaCl, halite, cubic, SG-225 / Fm-3m) |
| Ne_Gas_STP | Neon gas. | Neon (Ne, gas at STP) |
| Nylon11_C11H21NO | Nylon 11 (also known as PA 11 or Rilsan). Polyamide. | Nylon 11 ((C11H21NO)n, PA 11, Rilsan, amorphous solid) |
| Nylon12_C12H23NO | Nylon 12 (also known as PA 2200 or PA 12). Polyamide. | Nylon 12 ((C12H23NO)n, PA 12, amorphous solid) |
| Nylon610_C16H30N2O2 | Nylon 6,10 (PA 610). Polyamide. | Nylon 6,10 ((C16H30N2O2)n, PA 610, amorphous solid) |
| Nylon66or6_C12H22N2O2 | Nylon 66 (aka "6,6", "6/6", or "6-6", PA 66). Polyamide. | Nylon 6,6 or 6 ((C12H22N2O2)n, PA 66, PA 6, amorphous solid) |
| PEEK_C19H12O3 | Polyether-ether-ketone (PEEK). Thermoplastic polymer. | Polyether ether ketone ((C19H12O3)n, PEEK, amorphous solid) |
| PbS_sg225_LeadSulfide | Lead sulfide (PbS, cubic, SG-225 / Fm-3m) | Lead sulfide (PbS, galena, cubic, SG-225 / Fm-3m) |
| Polycarbonate_C16O3H14 | Polycarbonate (PC). | Polycarbonate ((C16H14O3)n, PC, amorphous solid) |
| Polyester_C10H8O4 | Polyester (PET, polyethylene terephthalate) | Polyethylene terephthalate ((C10H8O4)n, PET, polyester, amorphous solid) |
| Polyethylene_CH2 | Polyethylene (PE). | Polyethylene ((CH2)n, PE, amorphous solid) |
| Polylactide_C3H4O2 | Polylactide (PLA). | Polylactide ((C3H4O2)n, PLA, amorphous solid) |
| Polypropylene_C3H6 | Polypropylene (PP). | Polypropylene ((C3H6)n, PP, amorphous solid) |
| Rubber_C5H8 | Rubber (polyisoprene, natural rubber) | Natural rubber ((C5H8)n, polyisoprene, amorphous solid) |
| SrH2_sg62_StrontiumHydride | Strontium Hydride (SrH2, orthorhombic, SG-62 / Pnma) | Strontium hydride (SrH2, orthorhombic, SG-62 / Pnma) |
| Th3N4_sg166_ThoriumNitride | Thorium nitride (Th3N4, trigonal, SG-166 / R-3m) | Trithorium tetranitride (Th3N4, trigonal, SG-166 / R-3m) |
| ThO2_sg225_ThoriumDioxide | Thorium dixoide (ThO2, cubic, SG-225 / Fm-3m) | Thorium dioxide (ThO2, thoria, thorianite, cubic, SG-225 / Fm-3m) |
| TlBr_sg221_ThaliumBromide | Thalium Bromide (TlBr, cubic, SG-221 / Pm-3m) | Thallium bromide (TlBr, cubic, SG-221 / Pm-3m) |
| Xe_Gas_STP | Xenon gas. | Xenon (Xe, gas at STP) |
| ZnF2_sg136_ZincFlouride | Zinc Fluoride (ZnF2, tetragonal, SG-136 / P4_2/mnm) | Zinc fluoride (ZnF2, tetragonal, SG-136 / P4_2/mnm) |
| ZrF4-beta_sg84 | Beta Zirconium tetrafluoride (beta-ZrF4, tetragonal, SG-84 / P4_2/m) | Alpha zirconium tetrafluoride (alpha-ZrF4, tetragonal, SG-84 / P4_2/m) |
| ZrO2_sg137_Zirconia | Zirconium dioxide (ZrO2, Zirconia, tetragonal, SG-137 / P4_2/nmc)) | Zirconium dioxide (ZrO2, zirconia, tetragonal, SG-137 / P4_2/nmc) |
| void | Special void material with ~0 density and with vanishing cross sections. | Void (special material with ~0 density and vanishing cross sections) |

The rest of this file is the review as it was written, before these
decisions.

## How the website shows the title

The website of ncrystal-datalib (`web/src/engine/core.ts`, `listMaterials`) takes the first non-empty line
of the header comments that NCrystal returns (`NCBrowseQuery.cc`,
`headerComments`: comment lines before the first `@` section, `#`
removed, dedented) and shows it as the description. Only that one line is
shown. A title that wraps onto a second line is cut at the line end on the
website (reworked B4C and CaCO3, 4.4.6 graphite and both liquid waters).
It is also weighted in the material search (`model/materials.ts`), so
words dropped from the title stay findable through the comments.

## Convention in force

From `docs/ncmat_style.md` (example `Aluminium (Al, fcc, cubic, SG-225 /
Fm-3m)`, "the name, with formula, common names, crystal system, and space
group number and symbol") and the majority of titles (most reworked files
follow it):

- One line, at most 80 characters with `# `, no full stop.
- `Name (formula, other names, structure type, crystal system, SG-N / HM)`.
  Formula first in the parentheses, then trivial, mineral or abbreviated
  names (`hafnia`, `periclase`, `YAG`), then for elements `fcc`, `bcc`,
  `hcp` or `diamond`, then the system in lower case, then `SG-N / HM` with
  the standard short symbol and `_` for screw axes (`P6_3/mmc`).
- Phases: for elements and recent reworks the phase goes in the formula
  (`Calcium (alpha-Ca, ...)`, `Tin (beta-Sn, ...)`, `alpha-Li3N`). Older
  compound titles put it before the name as well (`Alpha Lead Monoxide
  (alpha-PbO, ...)`). See question 2.
- Capitalisation: inorganic chemical names have each word capitalised
  (`Zinc Oxide`, `Yttrium Aluminium Garnet`): 37 of the 61 current
  compound titles, and the direction of the reworks (e.g. `Strontium
  fluoride` became `Strontium Fluoride`). Trivial names (minerals,
  polymers, water, gases) are in sentence case (`Alpha-quartz`, `Polyvinyl
  chloride`). The 4.4.6 majority was the other way (see question 1).
- Non-crystalline files (reworked PVC and polystyrene): `Name ((repeat
  unit)n, abbreviation, amorphous solid)`. No crystalline-type file exists
  yet for gases or liquids. Proposed by analogy: `Argon (Ar, gas at STP)`
  and `Water (H2O, liquid at 293.6K)` (question 7).
- British spelling (`Aluminium`), IUPAC `sulfide`, `fluoride`.

## Titles to change (83)

The proposals follow the convention above, so a different answer to
questions 1 or 2 changes many of them mechanically. Each proposal fits in
80 characters with `# `.

| File | Read | Title now | Proposed title | Reason |
|---|---|---|---|---|
| AcrylicGlass_C5O2H8 | 4.4.6 | Polymethyl-methacrylate (PMMA). | Poly(methyl methacrylate) ((C5H8O2)n, PMMA, amorphous solid) | name is poly(methyl methacrylate), no full stop, add formula and state as in reworked PVC and polystyrene |
| Ag_sg225 | 4.4.6 | Silver (Ag) | Silver (Ag, fcc, cubic, SG-225 / Fm-3m) | add structure type, system and space group |
| Al2O3_sg167_Corundum | R | Corundum (alpha alumina, alpha-Al2O3, trigonal, SG-167 / R-3c) | Corundum (alpha-Al2O3, alpha alumina, trigonal, SG-167 / R-3c) | formula first, as in all other titles |
| Al4C3_sg166_AluminiumCarbide | 4.4.6 | Aluminium carbide (Al4C3, trigonal, SG-166 / R-3m) | Aluminium Carbide (Al4C3, trigonal, SG-166 / R-3m) | capitalisation |
| AlN_sg186_AluminumNitride | 4.4.6 | Aluminum nitride (AlN, hexagonal, SG-186 / P6_3mc) | Aluminium Nitride (AlN, hexagonal, SG-186 / P6_3mc) | British spelling as in Al, Al4C3 and YAG (file name keeps Aluminum), capitalisation |
| Ar_Gas_STP | 4.4.6 | Argon gas. | Argon (Ar, gas at STP) | no full stop, symbol and state as for other non-crystalline files |
| Au_sg225 | 4.4.6 | Gold (Au, fcc) | Gold (Au, fcc, cubic, SG-225 / Fm-3m) | add system and space group |
| B4C_sg166_BoronCarbide | R | Boron Carbide (B4C as B12C3: B12 icosahedra and C-C-C chains, trigonal, | Boron Carbide (B4C, ideal B12C3 form, trigonal, SG-166 / R-3m) | title wraps to two lines and the website shows only the first, cut after 'trigonal,'. Structure details belong in the next paragraph, which already gives them |
| BO3H3_sg2_BoricAcid | R | Boric acid, B(OH)3 (orthoboric acid, sassolite, triclinic, SG-2 / P-1) | Boric Acid (B(OH)3, orthoboric acid, sassolite, triclinic, SG-2 / P-1) | formula inside the parentheses like all others, capitalisation |
| BaF2_sg225_BariumFluoride | 4.4.6 | Barium fluoride (BaF2, cubic, SG-225 / Fm-3m) | Barium Fluoride (BaF2, cubic, SG-225 / Fm-3m) | capitalisation |
| BaO_sg225_BariumOxide | 4.4.6 | Barium oxide (BaO, cubic, SG-225 / Fm-3m) | Barium Oxide (BaO, cubic, SG-225 / Fm-3m) | capitalisation |
| Be3N2_sg206_BerylliumNitride | 4.4.6 | Alpha beryllium nitride (alpha-Be3N2, cubic, SG-206 / Ia-3) | Alpha Beryllium Nitride (alpha-Be3N2, cubic, SG-206 / Ia-3) | capitalisation as in Alpha Lead Monoxide (see question on phase prefixes) |
| Be_sg194 | 4.4.6 | Beryllium | Beryllium (Be, hcp, hexagonal, SG-194 / P6_3/mmc) | add symbol, structure type, system and space group |
| C_sg227_Diamond | 4.4.6 | Diamond. | Diamond (C, cubic, SG-227 / Fd-3m) | no full stop, add formula, system and space group (as Graphite) |
| CaCO3_sg62_Aragonite | R | Aragonite (CaCO3, calcium carbonate, orthorhombic, SG-62 / Pnma, here in | Aragonite (CaCO3, calcium carbonate, orthorhombic, SG-62 / Pnma) | title wraps and the website cuts it after 'here in'. Move 'in the setting Pmcn' (correct: the cell is a=4.96, b=7.97, c=5.74 order of Pmcn) to the next paragraph |
| CaO2H2_sg164_CalciumHydroxide | R | Calcium hydroxide, Ca(OH)2 (portlandite, trigonal, SG-164 / P-3m1) | Calcium Hydroxide (Ca(OH)2, portlandite, trigonal, SG-164 / P-3m1) | formula inside the parentheses, capitalisation |
| CaO_sg225_CalciumOxide | 4.4.6 | Calcium oxide (CaO, cubic, SG-225 / Fm-3m) | Calcium Oxide (CaO, cubic, SG-225 / Fm-3m) | capitalisation |
| CeO2_sg225_CeriumOxide | 4.4.6 | Cerium oxide (CeO2, cubic, SG-225 / Fm-3m) | Cerium Dioxide (CeO2, ceria, cubic, SG-225 / Fm-3m) | dioxide as for HfO2, ThO2, UO2, ZrO2, trivial oxide name as hafnia, zirconia, yttria. Capitalisation |
| Cr_sg229 | 4.4.6 | Chromium (bcc) | Chromium (Cr, bcc, cubic, SG-229 / Im-3m) | add symbol, system and space group |
| Cu_sg225 | 4.4.6 | Copper (Cu, fcc). | Copper (Cu, fcc, cubic, SG-225 / Fm-3m) | no full stop, add system and space group |
| Epoxy_Araldite506_C18H20O3 | 4.4.6 | Epoxy resin (Araldite 506) | Epoxy resin ((C18H20O3)n, Araldite 506, amorphous solid) | add formula and state as for the other polymers |
| Fe_sg225_Iron-gamma | 4.4.6 | Gamma-iron (austenite, fcc Fe) | Iron (gamma-Fe, austenite, fcc, cubic, SG-225 / Fm-3m) | element name first with the phase in the formula, as reworked Ca and Sn. Add system and space group |
| Fe_sg229_Iron-alpha | 4.4.6 | Alpha-iron (bcc Fe) | Iron (alpha-Fe, ferrite, bcc, cubic, SG-229 / Im-3m) | as Fe_sg225. Ferrite is the metallurgical name of alpha-Fe |
| GaN_sg186_GalliumNitride | 4.4.6 | Gallium nitride (GaN, hexagonal, SG-186 / P6_3mc) | Gallium Nitride (GaN, hexagonal, SG-186 / P6_3mc) | capitalisation |
| GaSe_sg194_GalliumSelenide | R | Gallium selenide (GaSe, beta polytype, hexagonal, SG-194 / P6_3/mmc) | Gallium Selenide (beta-GaSe, hexagonal, SG-194 / P6_3/mmc) | capitalisation, phase in the formula as alpha-Li3N, beta-Sn (4.4.6 has the misspelling 'selinde', fixed in the rework) |
| Ge3Bi4O12_sg220_BismuthGermanate | 4.4.6 | Bismuth germanate, (BGO, Ge3(BiO3)4, cubic, SG-220 / I-43d) | Bismuth Germanate (Bi4Ge3O12, BGO, cubic, SG-220 / I-43d) | stray comma before '(', formula as usually written (Bi4Ge3O12, eulytite type) before the abbreviation as in YAG and MAS. Capitalisation |
| Ge_sg227 | 4.4.6 | Germanium (Ge) | Germanium (Ge, diamond, cubic, SG-227 / Fd-3m) | add structure type, system and space group (as reworked Si) |
| He_Gas_STP | 4.4.6 | Helium (aka "Helium-4" ) gas. | Helium (He, gas at STP) | odd quoting and spacing, no full stop, as other gases. Natural He is in effect He-4, which the next paragraph can say |
| KBr_sg225_PotassiumBromide | 4.4.6 | Potassium Bromide, (KBr, cubic, SG-225 / Fm-3m) | Potassium Bromide (KBr, cubic, SG-225 / Fm-3m) | stray comma before '(' |
| KOH_sg4_PotassiumHydroxide | R | Potassium hydroxide (KOH, monoclinic, SG-11 / P2_1/m) | Potassium Hydroxide (KOH, monoclinic, SG-11 / P2_1/m) | capitalisation. SG-11 matches the reworked file (the file name says sg4, explained in its header) |
| Kapton_C22H10N2O5 | 4.4.6 | Kapton polyimide film (HN type) | Kapton HN polyimide ((C22H10N2O5)n, amorphous solid) | add formula and state as for the other polymers |
| Kr_Gas_STP | 4.4.6 | Krypton gas. | Krypton (Kr, gas at STP) | as Argon |
| LaBr3_sg176_LanthanumBromide | 4.4.6 | Lanthanum bromide (LaBr3, hexagonal, SG-176 / P6_3/m) | Lanthanum Bromide (LaBr3, hexagonal, SG-176 / P6_3/m) | capitalisation |
| Li2O_sg225_LithiumOxide | 4.4.6 | Lithium oxide (Li2O, cubic, SG-225 / Fm-3m) | Lithium Oxide (Li2O, cubic, SG-225 / Fm-3m) | capitalisation |
| Li3N_sg191_LithiumNitride | R | Lithium Nitride (Li3N, alpha-Li3N, hexagonal, SG-191 / P6/mmm) | Lithium Nitride (alpha-Li3N, hexagonal, SG-191 / P6/mmm) | formula given twice (Li3N, alpha-Li3N) |
| LiquidHeavyWaterD2O_T293.6K | 4.4.6 | Heavy water (D2O) based on ENDF/B-VIII.0 scattering kernels by J.I. Marquez | Heavy water (D2O, liquid at 293.6K) | title runs over three lines into a sentence about ENDF/B-VIII.0, the website shows '... by J.I. Marquez'. Move the source to the next paragraph |
| LiquidWaterH2O_T293.6K | 4.4.6 | Water (H2O) based on ENDF/B-VIII.0 scattering kernels by J.I. Marquez Damian, | Water (H2O, liquid at 293.6K) | as heavy water, the website shows '... by J.I. Marquez Damian,' |
| Lu2SiO5_sg15 | 4.4.6 | DilutetiumSiliconPentaoxide (Lu2SiO5, monoclinic, SG-15 / C2/c) | Lutetium Oxyorthosilicate (Lu2SiO5, LSO, monoclinic, SG-15 / C2/c) | 'DilutetiumSiliconPentaoxide' is not a name, use the name of the scintillator as in reworked Y2SiO5 (YSO) |
| MgAl2O4_sg227_MAS | R | Magnesium Aluminate Spinel (MgAl2O4, MAS, spinel, cubic, SG-227 / Fd-3m) | Magnesium Aluminate (MgAl2O4, spinel, MAS, cubic, SG-227 / Fd-3m) | 'spinel' given twice |
| MgCO3_sg167_MagnesiumCarbonate | 4.4.6 | Magnesium carbonate (MgCO3, trigonal, SG-167 / R-3c) | Magnesium Carbonate (MgCO3, trigonal, SG-167 / R-3c) | capitalisation |
| MgD2_sg136_MagnesiumDeuteride | R | MagnesiumDeuteride (MgD2, tetragonal, SG-136 / P4_2/mnm) | Magnesium Deuteride (MgD2, tetragonal, SG-136 / P4_2/mnm) | missing space (still in the reworked file) |
| MgH2_sg136_MagnesiumHydride | 4.4.6 | MagnesiumHydride (MgH2, tetragonal, SG-136 / P4_2/mnm) | Magnesium Hydride (MgH2, tetragonal, SG-136 / P4_2/mnm) | missing space |
| MgO2H2_sg164_MagnesiumHydroxide | R | Magnesium hydroxide, Mg(OH)2 (brucite, trigonal, SG-164 / P-3m1) | Magnesium Hydroxide (Mg(OH)2, brucite, trigonal, SG-164 / P-3m1) | formula inside the parentheses, capitalisation |
| MgO_sg225_Periclase | R | Magnesium oxide (MgO, periclase, cubic, SG-225 / Fm-3m) | Magnesium Oxide (MgO, periclase, cubic, SG-225 / Fm-3m) | capitalisation |
| Mg_sg194 | 4.4.6 | Magnesium (hcp). | Magnesium (Mg, hcp, hexagonal, SG-194 / P6_3/mmc) | no full stop, add symbol, system and space group |
| Mo_sg229 | 4.4.6 | Molybdenum (bcc) | Molybdenum (Mo, bcc, cubic, SG-229 / Im-3m) | add symbol, system and space group |
| NaCl_sg225_SodiumChloride | 4.4.6 | Sodium Chloride  (NaCl, cubic, SG-225 / Fm-3m) | Sodium Chloride (NaCl, cubic, SG-225 / Fm-3m) | double space |
| NaI_sg225_SodiumIodide | 4.4.6 | Sodium iodide (NaI, cubic, SG-225 / Fm-3m) | Sodium Iodide (NaI, cubic, SG-225 / Fm-3m) | capitalisation |
| Na_sg229 | 4.4.6 | Sodium (bcc) | Sodium (Na, bcc, cubic, SG-229 / Im-3m) | add symbol, system and space group |
| Nb_sg229 | 4.4.6 | Niobium (bcc) | Niobium (Nb, bcc, cubic, SG-229 / Im-3m) | add symbol, system and space group |
| Ne_Gas_STP | 4.4.6 | Neon gas. | Neon (Ne, gas at STP) | as Argon |
| Ni_sg225 | 4.4.6 | Nickel (fcc) | Nickel (Ni, fcc, cubic, SG-225 / Fm-3m) | add symbol, system and space group |
| Nylon11_C11H21NO | 4.4.6 | Nylon 11 (also known as PA 11 or Rilsan). Polyamide. | Nylon 11 ((C11H21NO)n, PA 11, Rilsan, amorphous solid) | two sentences, no formula or state. 'Polyamide' is said by PA |
| Nylon12_C12H23NO | 4.4.6 | Nylon 12 (also known as PA 2200 or PA 12). Polyamide. | Nylon 12 ((C12H23NO)n, PA 12, amorphous solid) | as Nylon 11. PA 2200 is a laser-sintering product much less dense than the file (triage), so not in the title |
| Nylon610_C16H30N2O2 | 4.4.6 | Nylon 6,10 (PA 610). Polyamide. | Nylon 6,10 ((C16H30N2O2)n, PA 610, amorphous solid) | as Nylon 11 |
| Nylon66or6_C12H22N2O2 | 4.4.6 | Nylon 66 (aka "6,6", "6/6", or "6-6", PA 66). Polyamide. | Nylon 6,6 or 6 ((C12H22N2O2)n, PA 66, PA 6, amorphous solid) | the file is for nylon 6 as well (its name and second paragraph), the title names only 6,6. As Nylon 11 |
| PEEK_C19H12O3 | 4.4.6 | Polyether-ether-ketone (PEEK). Thermoplastic polymer. | Polyether ether ketone ((C19H12O3)n, PEEK, amorphous solid) | two sentences, usual spelling without hyphens, formula and state |
| PbS_sg225_LeadSulfide | 4.4.6 | Lead sulfide (PbS, cubic, SG-225 / Fm-3m) | Lead Sulfide (PbS, cubic, SG-225 / Fm-3m) | capitalisation |
| Pd_sg225 | 4.4.6 | Paladium (fcc) | Palladium (Pd, fcc, cubic, SG-225 / Fm-3m) | misspelling 'Paladium', add symbol, system and space group |
| Polycarbonate_C16O3H14 | 4.4.6 | Polycarbonate (PC). | Polycarbonate ((C16H14O3)n, PC, amorphous solid) | no full stop, formula (Hill order) and state |
| Polyester_C10H8O4 | 4.4.6 | Polyester (PET, polyethylene terephthalate) | Polyethylene terephthalate ((C10H8O4)n, PET, polyester, amorphous solid) | name of the polymer first (polyester is the class), formula and state. The file says it is amorphous PET |
| Polyethylene_CH2 | 4.4.6 | Polyethylene (PE). | Polyethylene ((CH2)n, PE, amorphous solid) | no full stop, formula and state (the file says amorphous) |
| Polylactide_C3H4O2 | 4.4.6 | Polylactide (PLA). | Polylactide ((C3H4O2)n, PLA, amorphous solid) | no full stop, formula and state |
| Polypropylene_C3H6 | 4.4.6 | Polypropylene (PP). | Polypropylene ((C3H6)n, PP, amorphous solid) | no full stop, formula and state. Its third line says 'amorphous polyethylene', a copy error to fix too |
| Polystyrene_C8H8 | R | Polystyrene ((C8H8)n, amorphous solid) | Polystyrene ((C8H8)n, PS, amorphous solid) | abbreviation as in the other polymer titles (PVC, PE, PP) |
| Pt_sg225 | 4.4.6 | Platinum (fcc) | Platinum (Pt, fcc, cubic, SG-225 / Fm-3m) | add symbol, system and space group |
| Rubber_C5H8 | 4.4.6 | Rubber (polyisoprene, natural rubber) | Natural rubber ((C5H8)n, polyisoprene, amorphous solid) | formula and state as for the other polymers |
| Sc_sg194 | 4.4.6 | Scandium (hcp) | Scandium (Sc, hcp, hexagonal, SG-194 / P6_3/mmc) | add symbol, system and space group |
| Sr_sg225 | 4.4.6 | Strontium. | Strontium (Sr, fcc, cubic, SG-225 / Fm-3m) | no full stop, add symbol, structure type, system and space group |
| Th3N4_sg166_ThoriumNitride | 4.4.6 | Thorium nitride (Th3N4, trigonal, SG-166 / R-3m) | Thorium Nitride (Th3N4, trigonal, SG-166 / R-3m) | capitalisation (see question on the name) |
| ThO2_sg225_ThoriumDioxide | 4.4.6 | Thorium dixoide (ThO2, cubic, SG-225 / Fm-3m) | Thorium Dioxide (ThO2, thoria, cubic, SG-225 / Fm-3m) | misspelling 'dixoide', capitalisation |
| Th_sg225 | 4.4.6 | Thorium (cubic, SG-225 / Fm-3m) | Thorium (Th, fcc, cubic, SG-225 / Fm-3m) | add symbol and structure type |
| Ti_sg194 | 4.4.6 | Titanium (hcp) | Titanium (Ti, hcp, hexagonal, SG-194 / P6_3/mmc) | add symbol, system and space group |
| TlBr_sg221_ThaliumBromide | 4.4.6 | Thalium Bromide (TlBr, cubic, SG-221 / Pm-3m) | Thallium Bromide (TlBr, cubic, SG-221 / Pm-3m) | misspelling 'Thalium' (also in the file name) |
| UF6_sg62_UraniumHexaflouride | 4.4.6 | Uranium hexafluoride (UF6, orthorhombic, SG-62 / Pnma) | Uranium Hexafluoride (UF6, orthorhombic, SG-62 / Pnma) | capitalisation (title spelling is right, the file name has 'Hexaflouride') |
| UO2_sg225_UraniumDioxide | 4.4.6 | Uraninite (UO2) | Uranium Dioxide (UO2, uraninite, cubic, SG-225 / Fm-3m) | the file is UO2 as used in fuel (file name UraniumDioxide), uraninite is the impure mineral. Add system and space group |
| V_sg229 | 4.4.6 | Vanadium. | Vanadium (V, bcc, cubic, SG-229 / Im-3m) | no full stop, add symbol, system and space group |
| Xe_Gas_STP | 4.4.6 | Xenon gas. | Xenon (Xe, gas at STP) | as Argon |
| Y_sg194 | 4.4.6 | Yttrium (hcp) | Yttrium (Y, hcp, hexagonal, SG-194 / P6_3/mmc) | add symbol, system and space group |
| ZrF4-beta_sg84 | 4.4.6 | Beta Zirconium tetrafluoride (beta-ZrF4, tetragonal, SG-84 / P4_2/m) | Alpha Zirconium Tetrafluoride (alpha-ZrF4, tetragonal, SG-84 / P4_2/m) | wrong phase: the cited paper (Papiernik 1982, 'ZrF4 alpha'), NIST-JANAF and Materials Project call the tetragonal P4_2/m form alpha, beta is monoclinic C2/c (as the triage found). File name keeps beta. Capitalisation |
| ZrO2_sg137_Zirconia | 4.4.6 | Zirconium dioxide (ZrO2, Zirconia, tetragonal, SG-137 / P4_2/nmc)) | Zirconium Dioxide (ZrO2, zirconia, tetragonal, SG-137 / P4_2/nmc) | double ')', capitalisation as reworked ZrO2_sg14 |
| Zr_sg194 | 4.4.6 | Zirconium (hcp) | Zirconium (Zr, hcp, hexagonal, SG-194 / P6_3/mmc) | add symbol, system and space group |
| void | 4.4.6 | Special void material with ~0 density and with vanishing cross sections. | Void (special material with ~0 density and vanishing cross sections) | name first and no full stop, as the other titles |

## Titles that are fine (51)

8 from 4.4.6 (AgBr, BeO, CaF2, CaH2, KF, NaBr, SrH2, ZnF2) and 43
reworked files. CaF2, KF and ZnF2 have correct titles but "Flouride" in the
file name.

The reworks have already fixed these 4.4.6 errors: `Ca(HO)2` (Ca(OH)2),
`Gallium selinde`, `SG-2, P -1` (BO3H3), B4C and aragonite without
symbol or system, graphite title over two lines, and the bare or partial
titles of Ba, Ca, K, Pb, Rb, Si, Sn, W, Zn, MgO, Na4Si3Al3O12Cl, Y2O3.

## File names that keep an error (can not change)

- `Flouride` for fluoride: CaF2, KF, LiF, MgF2, NaF, PbF2-beta
  (`BetaLeadFlouride`), ZnF2, and UF6 (`UraniumHexaflouride`).
- `Thalium` for thallium: TlBr.
- `Aluminum` (US) in AlN, against `Aluminium` in Al4C3.
- `ZrF4-beta_sg84`: the phase is alpha.
- `KOH_sg4`: the reworked structure is SG-11 (its header explains).
- `Ca_sg229_Calcium-gamma`: bcc Ca is beta-Ca today (its header says gamma
  is the older name).
- `Ge3Bi4O12`: usually written Bi4Ge3O12 or Bi4(GeO4)3.
- Mixed `Beryllium_Fluoride`, `Yttrium_Oxide` against `ZincOxide` etc.

## Questions (choices for the maintainer)

1. Capitalisation of chemical names. Proposed: `Zinc Oxide` (37 current
   compound titles and the reworks). Chemistry style and the 4.4.6
   majority are `Zinc oxide` (IUPAC names are common nouns). Choosing
   sentence case changes 37 titles instead of 24, and keeps `Polyvinyl
   chloride` and `Alpha-quartz` consistent without a separate rule.
2. Phase prefixes. Today: `Alpha Lead Monoxide (alpha-PbO, ...)`, `Beta
   Lead Fluoride`, `Beta Silicon Carbide`, `Alpha Beryllium Nitride`,
   `Alpha Zirconium Tetrafluoride`, but `Calcium (alpha-Ca, ...)`, `Tin
   (beta-Sn, ...)`, `Lithium Nitride (alpha-Li3N, ...)`, and proposed
   `Iron (alpha-Fe, ...)`. Putting the phase only in the formula (`Lead
   Monoxide (alpha-PbO, litharge, ...)`) says it once and gives one rule
   for all. `Alpha-quartz` and `Beta-quartz` can stay as names of their
   own.
3. Trivial or systematic name first. Mineral first: Corundum, Aragonite,
   Wollastonite, Cuprite, Rutile, Anatase, Sodalite, Alpha-quartz.
   Systematic first with the mineral in the parentheses: MgO (periclase,
   even though the file name says Periclase), ZnS (sphalerite), ZrO2
   (baddeleyite), Mg2SiO4 (forsterite), LiF, NaF, MgF2, ZnO, the
   hydroxides. A rule could be: mineral first only where it names one
   polymorph of a formula with several (TiO2, CaCO3, Al2O3, SiO2,
   CaSiO3) or the material has no simple systematic name (sodalite).
   Then `Cuprite` would become `Copper(I) Oxide (Cu2O, cuprite, ...)`.
4. Mineral names in titles. The reworks add them (griceite, villiaumite,
   sellaite, zincite, brucite, portlandite, sassolite, forsterite). Not
   yet in: CaF2 fluorite, BaF2 frankdicksonite, NaCl halite, KF
   carobbiite, KBr none, AgBr bromargyrite, PbS galena, CaO lime, BeO
   bromellite, CeO2 cerianite, ThO2 thorianite, MgCO3 magnesite. Add all
   or none.
5. Formulas: Hill order in the title (`(C5H8O2)n`, `(C16H14O3)n`, as
   proposed) or the order of the file name (`C5O2H8`, `C16O3H14`). BGO as
   `Bi4Ge3O12` (proposed) or `Bi4(GeO4)3` (orthogermanate, as the triage
   prefers). Hydroxides as `Ca(OH)2` (proposed) or `CaO2H2`.
6. `amorphous solid` for every polymer. The NCrystal model has no Bragg
   scattering, so it describes the model, but real PE, PP, nylons, PEEK
   and PET are partly crystalline. Alternative: `non-crystalline model`.
7. Gases and liquids: `gas at STP` (the header defines STP as 273.15K and
   1atm) or `gas, 273.15K, 1atm`. Liquids with their temperature (the
   files are valid only at 293.6K) or only `liquid`.
8. `Thorium Nitride` for Th3N4: "thorium nitride" usually means ThN.
   `Trithorium Tetranitride` is unambiguous. `Magnesium Silicate` for
   Mg2SiO4 could be `Magnesium Orthosilicate` (as `Yttrium
   Oxyorthosilicate`).
9. Structure-type words such as `C-type` (sesquioxides), `alpha-quartz
   type` (BeF2), `X2 form` (YSO) are in some titles. Wurtzite (AlN, GaN,
   ZnO, BeO), rock salt, fluorite, rutile type (MgF2, ZnF2, MgH2) and
   eulytite (BGO) could be added the same way, or all left to the next
   paragraph.
10. `void`: keep it as is (it is not a material) or `Void (special
    material ...)` as proposed.

## Summary

- The website shows only the first non-empty comment line. Four current
  titles wrap and are cut (reworked B4C and aragonite, both waters).
- All space group numbers and symbols given match the cells (spglib).
- Wrong content: ZrF4 is alpha not beta, Lu2SiO5 title is not a name, UO2
  is called uraninite, BGO has an odd formula and a stray comma.
- Misspelt titles: Paladium, Thalium, dixoide, MagnesiumHydride,
  MagnesiumDeuteride (still in the rework), `))` in tetragonal ZrO2.
- File names keep Flouride (8 files), Thalium and ZrF4-beta.
- 83 titles to change (70 from 4.4.6, 13 reworked), 51 fine. Most 4.4.6
  changes add formula, system and space group to elements and polymers.
- Choices needed: capitalisation, phase prefixes, trivial or systematic
  names, mineral names (questions 1 to 4).
