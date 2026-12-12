# Errors in external sources

Mistakes found in databases and other sources we use (COD, AMCSD,
Materials Project, ...), to report to them in one go later. Give the
entry, what is wrong, the evidence, and the material where it was found.

| Source and entry | Error | Evidence | Found for |
|---|---|---|---|
| COD 2310000 (Zachariasen et al., Acta Cryst. 16 (1963) 352, MgD2) | Wrong cell: a=4.5618, c=3.0205 is the cell of MgH2 (Ellinger 1955, COD 4124639: a=4.5168, c=3.0205) with two digits of a swapped. Also named "Magnesium hydride", and has anisotropic displacements for a label "H" which is not a site | Abstract of the paper and COD 2310994 (same paper): a=4.5025, c=3.0123 | MgD2_sg136_MagnesiumDeuteride |
| COD 9007534 (Baur and Khan, Acta Cryst. B 27 (1971) 2133, MgF2, via AMCSD 0009407, which may have the same error) | c=3.0159, two digits swapped (3.0519) | All other sources have c/a=0.656-0.661 (this entry 0.653): NBS Circular 539 vol. IV (c=3.052), COD 9007434 and 9009075 (3.052), Materials Project. The NBS powder lines d(002) and d(101) fit 3.0519 | MgF2_sg136_MagnesiumFlouride |
| COD 9008667 (Wyckoff, Crystal Structures vol. 1, 1963, LiF, via AMCSD) | a=4.0173, apparently in kX units given as Aa (4.0254 Aa) | Measurements at 25C give 4.0255-4.0286 Aa (NBS Circular 539 vol. I: 4.0269, Straumanis et al. 1939: 4.0262, Hutchison and Johnston 1940: 4.0255, the last one is 4.0174 kX). The book was not checked | LiF_sg225_LithiumFlouride |
| COD 9008679 (Wyckoff, Crystal Structures vol. 1, 1963, NaF, via AMCSD) | a=4.62, apparently in kX units given as Aa (4.629 Aa) | Measurements give 4.633-4.635 Aa near 25C (NBS Circular 539 vol. I: 4.6342, Straumanis et al. 1939: 4.62345 kX = 4.6328 Aa, Deshpande 1961, COD 9007457: 4.634 at 29.6C). The book was not checked | NaF_sg225_SodiumFlouride |
| COD 9008530 (Wyckoff, Crystal Structures vol. 1, 1963, bcc Ca at 773K, via AMCSD 0011208, which may have the same error) | a=4.38, probably a digit error for 4.48 | It gives 42.01 Aa^3 per atom, less than fcc Ca at room temperature (43.63, COD 9011033). Measured bcc cells: 4.480 at 740K (Bernstein and Smith 1959, COD 9011034), 4.488 at 888K (COD 9012732), 4.48 at 716K (Pearson's Handbook, in Alcock et al., J. Phys. Chem. Ref. Data 22 (1993) 1, Table 1-1). The book was not checked | Ca_sg229_Calcium-gamma |
