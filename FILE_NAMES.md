# File names to fix

Misspelt names of data files of the standard library. They are not
renamed yet: the plan is to rename them all at once, with NCrystal's
standard library accepting the old names, with a warning, and using the
new ones.

| Current name | New name | Mistake |
|---|---|---|
| CaF2_sg225_CalciumFlouride.ncmat | CaF2_sg225_CalciumFluoride.ncmat | Flouride |
| KF_sg225_PotassiumFlouride.ncmat | KF_sg225_PotassiumFluoride.ncmat | Flouride |
| LiF_sg225_LithiumFlouride.ncmat | LiF_sg225_LithiumFluoride.ncmat | Flouride |
| MgF2_sg136_MagnesiumFlouride.ncmat | MgF2_sg136_MagnesiumFluoride.ncmat | Flouride |
| NaF_sg225_SodiumFlouride.ncmat | NaF_sg225_SodiumFluoride.ncmat | Flouride |
| PbF2-beta_sg225_BetaLeadFlouride.ncmat | PbF2-beta_sg225_BetaLeadFluoride.ncmat | Flouride |
| ZnF2_sg136_ZincFlouride.ncmat | ZnF2_sg136_ZincFluoride.ncmat | Flouride |
| UF6_sg62_UraniumHexaflouride.ncmat | UF6_sg62_UraniumHexafluoride.ncmat | Hexaflouride |
| TlBr_sg221_ThaliumBromide.ncmat | TlBr_sg221_ThalliumBromide.ncmat | Thalium |
| ZrF4-beta_sg84.ncmat | ZrF4-alpha_sg84.ncmat | beta: the tetragonal P4_2/m phase is alpha-ZrF4 (title of the cited Papiernik et al. 1982, NIST-JANAF), beta is monoclinic |

Not mistakes, but inconsistent with the other names (could be fixed at the
same time):

| Current name | Possible new name | Why |
|---|---|---|
| BeF2_sg152_Beryllium_Fluoride.ncmat | BeF2_sg152_BerylliumFluoride.ncmat | underscore in the name |
| Y2O3_sg206_Yttrium_Oxide.ncmat | Y2O3_sg206_YttriumOxide.ncmat | underscore in the name |
| Ca_sg229_Calcium-gamma.ncmat | Ca_sg229_Calcium-beta.ncmat | bcc Ca is beta-Ca in current use (e.g. Alcock et al., J. Phys. Chem. Ref. Data 22 (1993) 1). Gamma is from older studies with an hcp beta phase, since shown to be Ca with hydrogen |
| Y2SiO5_sg15_YSO.ncmat | Y2SiO5_sg15_YttriumOxyorthosilicate.ncmat | acronym instead of the name of the compound |
| Y3Al5O12_sg230_YAG.ncmat | Y3Al5O12_sg230_YttriumAluminiumGarnet.ncmat | acronym instead of the name of the compound |
| MgAl2O4_sg227_MAS.ncmat | MgAl2O4_sg227_MagnesiumAluminateSpinel.ncmat | acronym (MAS) instead of the name of the compound |
