#!/usr/bin/env python3


################################################################################
##                                                                            ##
##  This file is part of NCrystal (see https://mctools.github.io/ncrystal/)   ##
##                                                                            ##
##  Copyright 2015-2026 NCrystal developers                                   ##
##                                                                            ##
##  Licensed under the Apache License, Version 2.0 (the "License");           ##
##  you may not use this file except in compliance with the License.          ##
##  You may obtain a copy of the License at                                   ##
##                                                                            ##
##      http://www.apache.org/licenses/LICENSE-2.0                            ##
##                                                                            ##
##  Unless required by applicable law or agreed to in writing, software       ##
##  distributed under the License is distributed on an "AS IS" BASIS,         ##
##  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  ##
##  See the License for the specific language governing permissions and       ##
##  limitations under the License.                                            ##
##                                                                            ##
################################################################################



# Fetches the input files: the data file as it was, CIF files of the
# structures compared (with measured displacements), the phonons of
# phonondb (the Materials Project has none for mp-3050), and the heat
# capacity of Sagi and Hayun 2016 (298 to 1600 K, ThermoML). Also the
# provenance of the heat capacities digitised once from the figures of
# Nikitov et al. 2024 (see the headers of the files), and the tables of
# Konings et al. 1998 (heat capacity), Sato and Taira 2021 (heat capacity),
# Sato et al. 2025 (thermal expansion), Goncharov et al. 2021 (elastic
# constants) and Nakatsuka et al. 1999 (cell and Beq at 296 K),
# transcribed. NIST-JANAF has no
# table of Y3Al5O12, and EXFOR no measurements of it (see README.md).

from ncdataprep import fetch

def digitised( p ):
    # Points digitised once from figures (see the headers of the files).
    for fn, fig in ( ( 'nikitov2024_fig3.csv', 'the lower panel of Fig. 3' ),
                     ( 'nikitov2024_fig4.csv', 'Fig. 4' ) ):
        f = p.add( fn, origin = ( 'S. A. Nikitov, A. V. Taranov, E. N.'
                                  ' Khazanov, E. V. Charnaya, M. V.'
                                  ' Likholetova and E. V. Shevchenko,'
                                  ' Acoust. Phys. 70 (2024) 259' ),
                   url = 'https://doi.org/10.1134/S1063771024601559',
                   doi = '10.1134/S1063771024601559',
                   terms = 'publication-values',
                   licence_stated_at = ( 'https://link.springer.com/article/'
                                         '10.1134/S1063771024601559' ),
                   retrieved = '2026-12-31', note = (
                       f'points digitised from {fig} (raster image of the'
                       ' open access PDF, CC BY 4.0) by a script, not by'
                       ' eye, see the header of the file' ) )
        assert f.exists(), f

# Tables of publications, transcribed (all rows needed, digits as printed).

KONINGS = ( '10.1016/S0040-6031(98)00261-5', (
    'R. J. M. Konings, R. R. van der Laan, A. C. G. van Genderen and J. C.'
    ' van Miltenburg, Thermochim. Acta 313 (1998) 201' ) )
SATO = ( '10.1364/OME.416480', (
    'Y. Sato and T. Taira, Opt. Mater. Express 11 (2021) 551' ) )
NAKATSUKA = ( '10.1107/S0108768198012567', (
    'A. Nakatsuka, A. Yoshiasa and T. Yamanaka, Acta Cryst. B 55 (1999)'
    ' 266' ) )
SATO2025 = ( '10.1364/OE.540655', (
    'Y. Sato, T. Taira and T. Takemasa, Opt. Express 33 (2025) 9479' ) )
GONCHAROV = ( '10.1111/jace.17679', (
    'V. G. Goncharov, N. Wei, M. L. Lau, S. M. Ennaceur, A. Migliori, H. Xu,'
    ' M. Long and X. Guo, J. Am. Ceram. Soc. 104 (2021) 3478' ) )
# Open copy of Goncharov et al. (accepted manuscript, Los Alamos report
# LA-UR-20-24352), from which the tables were transcribed.
URL = { GONCHAROV[0] : 'https://www.osti.gov/servlets/purl/1844148' }
nakatsuka1 = ( """\
# A. Nakatsuka, A. Yoshiasa, T. Yamanaka, 'Cation distribution and crystal
# chemistry of Y3Al5-xGaxO12 (0<=x<=5) garnet solid solutions', Acta Cryst.
# B55, 266-272 (1999)
# Table 1: Experimental details. Printed p. 267, PDF p. 2.
# Sample: single crystals grown from PbF2 flux, ground to spheres (radii in
# table 1); Mo Kalpha (0.71069 A) four-circle diffraction at 296 K. Cubic
# Ia-3d, Z=8.
# _esd: parenthesised value as printed, units of the last digit.
# Only the column of x = 0 (Y3Al5O12) is kept here (the others are of the Ga
# substituted garnets).
"""
         'parameter,x=0.0,x=0.0_esd,unsure\n'
         """Chemical formula,Y3Al5O12,,0
Chemical formula weight,593.613,,0
space group,Ia-3d,,0
a0 (A),12.0062,5,0
V (A^3),1730.7,2,0
Z,8,,0
Dx (Mg m^-3),4.56,,0
mu (mm^-1),21.21,,0
Temperature (K),296,,0
Crystal radius (mm),0.095,,0
No. of measured reflections,3294,,0
No. of observed independent reflections,294,,0
Rint,0.019,,0
R,0.029,,0
wR,0.026,,0
No. of reflections used in refinement,294,,0
""" )

nakatsuka2 = ( """\
# A. Nakatsuka, A. Yoshiasa, T. Yamanaka, 'Cation distribution and crystal
# chemistry of Y3Al5-xGaxO12 (0<=x<=5) garnet solid solutions', Acta Cryst.
# B55, 266-272 (1999)
# Table 2: Fractional atomic coordinates and equivalent isotropic
# displacement parameters (A^2). Beq=(4/3) sum_i sum_j beta^ij a_i.a_j.
# Printed p. 268, PDF p. 3. No Uij/anisotropic values printed. No e.s.d.
# printed for Beq.
# Sample: single crystals grown from PbF2 flux, ground to spheres (radii in
# table 1); Mo Kalpha (0.71069 A) four-circle diffraction at 296 K. Cubic
# Ia-3d, Z=8.
# (1/8,0,1/4) dodecahedral; (0,0,0) octahedral; (3/8,0,1/4) tetrahedral. Site
# occupancies Al:Ga from the table footnotes (esd in units of last digit,
# printed for the octahedral site only).
# Only the rows of x = 0 (Y3Al5O12) are kept here (the others are of the Ga
# substituted garnets).
"""
         'composition x,site,occupancy Al:Ga,occupancy_esd,x,x_esd,y,'
         'y_esd,z,z_esd,Beq (A^2),unsure\n'
         """0.0,Y,,,1/8,,0,,1/4,,0.32,0
0.0,Al1,,,0,,0,,0,,0.37,0
0.0,Al2,,,3/8,,0,,1/4,,0.39,0
0.0,O,,,-0.0318,3,0.0511,3,0.1498,3,0.31,0
""" )

TABLES = {
    'konings1998_table1.csv' : ( *KONINGS, '''\
# Konings, van der Laan, van Genderen and van Miltenburg, Thermochim. Acta
# 313 (1998) 201, Table 1 (pp. 203-204): heat capacity Cp (J/(K mol
# Y3Al5O12)) by adiabatic calorimetry (CAL V, Utrecht), runs 2 to 10 (run 1,
# somewhat lower, excluded by the authors, p. 204), in the order printed.
# Sample (p. 201): Cerac lot 87513-A-1, specified 99.9% (Ca<0.01%, Cu<0.01%,
# Fe 0.02%, Mg<0.01%, Si 0.01%), heated at 573 K in purified argon, only
# cubic YAG by X-ray diffraction, 10.368 g (p. 202). Sample form,
# temperature scale and uncertainty not stated. Cp = alpha T^3 fitted up to
# 18 K, alpha = 0.219e-3 J/(K^4 mol) (p. 204).
run,T_K,Cp_J_per_K_mol
2,226.23,284.4
2,228.69,287.0
2,231.67,290.3
2,234.64,293.2
2,237.60,296.1
2,240.56,299.6
2,243.52,302.4
2,246.48,305.3
2,249.44,308.2
2,252.41,310.8
2,255.37,312.4
2,258.34,314.3
2,261.31,317.3
2,264.28,320.0
2,267.24,322.5
2,270.20,325.1
2,273.16,328.3
2,276.10,330.4
2,279.03,332.7
2,281.95,335.1
2,284.86,337.5
2,287.76,339.9
2,290.65,342.5
2,293.52,344.6
2,296.39,346.9
2,299.25,348.8
2,302.10,350.7
2,304.94,352.3
2,307.77,354.2
2,310.60,356.2
2,313.41,358.1
2,316.22,360.0
2,319.02,361.9
2,321.82,363.6
2,324.61,365.6
2,327.39,367.2
2,330.16,368.9
2,332.94,370.5
2,335.70,372.0
2,338.47,373.7
2,341.22,375.4
2,343.97,376.5
2,346.71,378.6
2,349.44,379.8
2,352.17,381.4
2,354.89,382.8
2,357.61,384.3
2,360.33,385.6
2,363.04,386.9
2,365.74,388.2
2,368.44,389.4
2,371.14,390.6
2,373.83,391.8
2,376.52,393.0
2,379.20,394.1
2,381.88,395.4
2,384.56,396.7
2,387.23,397.6
2,389.91,398.3
2,392.57,399.5
2,395.24,400.7
2,397.90,401.7
2,400.56,402.7
2,403.22,403.8
2,405.87,404.6
2,408.52,405.4
2,411.18,406.1
2,413.82,406.7
2,416.47,407.5
2,419.11,408.2
3,9.54,0.277
3,10.21,0.325
3,11.68,0.412
3,12.91,0.460
3,14.29,0.501
3,15.76,0.707
3,17.23,1.09
3,18.78,1.12
3,20.31,1.37
3,21.85,1.73
3,23.42,2.20
3,25.00,2.95
3,26.62,3.53
3,28.30,3.73
4,6.15,0.071
4,9.57,0.256
4,11.95,0.403
4,13.57,0.457
4,14.89,0.831
4,16.26,1.12
4,17.73,1.18
4,19.22,1.25
4,20.86,1.53
4,22.43,1.80
4,24.02,2.58
4,25.62,3.09
4,27.27,3.64
5,29.47,4.665
5,32.02,6.062
5,34.13,7.756
5,36.01,9.190
5,37.91,10.10
5,39.87,11.57
5,41.86,13.53
5,43.87,15.43
5,45.91,17.37
5,47.98,19.46
5,50.08,22.13
5,52.20,25.03
5,54.35,27.62
5,56.52,30.32
5,58.72,33.21
5,60.93,36.52
5,63.16,39.68
5,65.41,42.81
5,67.67,45.97
5,69.95,49.39
5,72.24,53.10
5,74.54,56.54
5,76.85,60.06
5,79.18,63.13
5,81.51,67.52
5,83.86,71.25
5,86.21,75.06
5,88.57,78.79
5,90.94,82.95
5,93.31,86.94
5,95.69,90.95
5,98.07,94.83
5,100.45,99.17
6,5.65,0.0546
6,7.93,0.2877
6,11.00,0.3160
6,12.96,0.4508
6,14.36,0.7966
6,15.73,1.038
6,17.22,1.145
6,18.79,1.414
6,20.38,1.570
6,21.99,1.991
6,23.63,2.580
6,25.31,3.109
6,27.04,3.641
6,28.81,4.061
7,6.36,0.0640
7,8.95,0.1790
7,11.63,0.3500
7,13.31,0.5320
7,14.76,0.6640
7,16.30,0.9872
7,17.90,1.024
7,19.52,1.315
7,21.12,1.589
7,22.77,2.048
7,24.45,2.641
7,26.14,3.002
7,27.89,3.524
7,29.69,4.310
7,31.51,5.709
7,33.33,7.266
7,35.19,8.911
8,38.04,10.01
8,39.69,11.44
8,41.79,13.50
8,43.82,15.56
8,45.87,17.49
8,47.96,19.61
8,50.07,22.30
8,52.20,25.10
8,54.36,27.61
8,56.54,30.19
8,58.73,33.17
8,60.95,36.62
8,63.18,39.71
8,65.43,42.84
8,67.69,46.03
8,69.97,49.46
8,72.27,53.06
8,74.57,56.66
8,76.89,60.07
8,79.21,63.26
8,81.55,67.69
8,83.89,71.34
8,86.25,75.14
8,88.61,78.98
8,90.98,83.03
9,93.04,86.88
9,94.07,88.46
9,95.79,91.18
9,98.21,95.08
9,100.60,99.51
9,102.99,103.9
9,105.38,107.9
9,107.78,112.1
9,110.19,116.0
9,112.60,120.2
9,115.01,124.2
9,117.43,128.3
9,119.85,132.4
9,122.27,136.4
9,124.70,140.6
9,127.12,145.4
9,129.56,149.2
9,131.99,153.1
9,134.43,157.4
9,136.86,161.3
9,139.30,165.2
9,141.75,169.2
9,144.19,172.8
9,146.62,176.9
9,149.06,180.8
9,151.51,184.9
9,153.95,188.9
9,156.40,192.7
9,158.85,196.3
9,161.30,200.1
9,163.75,203.7
9,166.20,207.4
9,168.65,211.1
9,171.11,214.6
9,173.56,218.0
9,176.03,221.7
9,178.49,225.3
9,180.95,228.6
9,183.41,232.0
9,185.88,235.3
9,188.34,238.6
9,190.81,242.1
9,193.27,244.8
9,195.74,247.8
9,198.20,251.3
9,200.67,254.5
9,203.14,257.5
9,205.61,260.5
9,208.08,263.6
9,210.55,266.3
9,213.02,269.3
9,215.49,272.2
9,217.96,274.9
9,220.44,277.7
9,222.92,280.3
9,225.39,283.0
9,227.87,285.9
9,230.34,288.6
9,232.82,291.3
9,235.29,293.9
9,237.77,296.5
9,240.25,298.9
9,242.74,301.2
9,245.22,303.9
9,247.70,306.2
10,255.78,312.0
10,258.25,314.9
10,260.73,317.3
10,263.20,319.3
10,265.67,321.7
10,268.14,324.0
10,270.61,326.1
10,273.09,328.5
10,275.57,330.1
10,278.05,332.0
10,280.54,333.5
10,283.02,335.1
10,285.52,337.8
10,288.02,340.1
10,290.49,342.5
10,292.97,344.5
10,295.45,346.3
10,297.93,348.3
10,300.41,349.9
10,302.89,351.6
10,305.38,353.2
10,307.86,354.7
10,310.35,356.5
10,312.83,358.2
10,315.32,359.9
10,317.80,361.5
10,320.29,363.1
10,322.78,364.6
10,325.26,366.2
10,327.75,367.9
10,330.24,369.3
10,332.73,370.8
10,335.22,372.3
10,337.71,373.7
10,340.21,375.2
10,342.70,376.5
10,345.19,378.0
10,347.68,379.3
10,350.18,380.6
''' ),
    'konings1998_table3.csv' : ( *KONINGS, '''\
# Konings, van der Laan, van Genderen and van Miltenburg, Thermochim. Acta
# 313 (1998) 201, Table 3 (p. 206): thermodynamic functions of Y3Al5O12 per
# mol, from the low temperature measurements up to 300 K (with Cp = alpha
# T^3 below 10 K, p. 204) and from drop calorimetry above. The entropy
# column is headed "S0 (298.15 K)" but holds S(T). Phi = -(G(T) - H(0))/T,
# H = H(T) - H(0) in J/mol (unit not printed). Stated: S(298.15 K) =
# 284.8(9) and Cp(298.15 K) = 348.1(3) J/(K mol) (p. 204).
T_K,Cp_J_per_K_mol,S_J_per_K_mol,Phi_J_per_K_mol,H_J_per_mol
10,0.219,0.073,0.0183,0.547
20,1.520,0.555,0.138,8.325
30,4.932,1.656,0.435,36.61
40,12.12,3.980,1.002,119.1
50,22.34,7.731,1.949,289.1
60,35.00,12.89,3.324,574.0
80,65.33,26.99,7.381,1569
100,100.0,45.18,13.06,3212
120,135.3,66.57,20.16,5569
140,168.1,89.92,28.44,8607
160,198.5,114.4,37.65,12277
180,226.5,139.4,47.56,16531
200,252.2,164.6,58.00,21321
220,275.8,189.8,68.84,26605
240,297.2,214.7,79.96,32337
260,316.5,239.3,91.27,38478
280,334.0,263.4,102.7,44986
298.15,348.1,284.8,113.2,51178
300,349.5,287.0,114.2,51823
400,404.8,396.0,171.3,89873
500,435.1,489.9,225.9,131986
600,455.7,571.1,276.8,176576
700,471.6,642.6,324.1,222965
800,485.1,706.5,368.0,270813
900,497.1,764.3,408.8,319931
''' ),
    'sato2021_table3.csv' : ( *SATO, '''\
# Sato and Taira, Opt. Mater. Express 11 (2021) 551, Table 3 (p. 556, its
# caption, "Unit cell length and density of relaxed crystal structures",
# does not match the content): Cp measured by DSC (exp, 129 to 573 K), and
# Cp, Cv and the Debye temperature of their first-principles calculation
# (calc, PBEsol), in J/(g K) and K. "-" as printed. Samples (p. 552):
# undoped single crystals and ceramics and a 1 at.% Nd:YAG single crystal,
# which of them the exp column holds is not stated. Standard uncertainty of
# the measurement u = 0.015 J/(g K) (p. 555).
T_K,Cp_exp_J_per_g_K,Cp_calc_J_per_g_K,Cv_calc_J_per_g_K,ThetaD_calc_K
25,-,0.0057,0.0055,615.8
50,-,0.0432,0.0418,579.6
75,-,0.1065,0.1041,626.0
100,-,0.1796,0.1763,669.9
125,-,0.2540,0.2499,705.2
129,0.2462,0.2656,0.2615,710.3
150,0.3061,0.3242,0.3195,733.4
175,0.3683,0.3876,0.3822,755.5
200,0.4244,0.4440,0.4378,773.2
225,0.4731,0.4929,0.4860,786.9
250,0.5169,0.5356,0.5279,797.8
275,0.5553,0.5722,0.5638,806.5
300,0.5851,0.6041,0.5947,813.5
325,0.6145,0.6314,0.6212,818.9
350,0.6391,0.6553,0.6442,823.2
375,0.6610,0.6760,0.6640,826.7
400,0.6794,0.6941,0.6812,829.4
425,0.6961,0.7100,0.6961,831.5
450,0.7102,0.7240,0.7092,833.2
475,0.7238,0.7364,0.7206,834.2
500,0.7357,0.7475,0.7307,835.0
525,0.7464,0.7574,0.7396,835.4
550,0.7559,0.7663,0.7476,835.6
573,0.7635,0.7738,0.7541,835.5
575,-,0.7744,0.7546,835.5
600,-,0.7818,0.7609,835.2
700,-,0.8055,0.7805,832.2
800,-,0.8233,0.7937,826.8
900,-,0.8374,0.8030,819.6
990,-,0.8480,0.8093,811.7
''' ),
    'sato2025_table6.csv' : ( *SATO2025, '''\
# Sato, Taira and Takemasa, Opt. Express 33 (2025) 9479, Table 6 (p. 9487):
# linear thermal expansion coefficient alpha(T) = a0 + a1 T + a2 T^2 + a3 T^3
# (Eq. (8), p. 9486), their first-principles values scaled by 0.862 to
# their measurements (123 to 973 K, single crystal and ceramics), from 50 to
# 700 K within 1%. Units 1e-6/K, 1e-8/K^2, 1e-11/K^3, 1e-14/K^4. Eq. (7)
# uses a molar mass of 593.62 (g/mol).
a0,a1,a2,a3,Tmin_K,Tmax_K
-1.43,4.25,-6.82,4.04,50,700
''' ),
    'goncharov2021_tables2_3.csv' : ( *GONCHAROV, '''\
# Goncharov et al., J. Am. Ceram. Soc. 104 (2021) 3478, Tables 2 and 3 of
# the accepted manuscript (pp. 20-21, Los Alamos report LA-UR-20-24352):
# elastic constants at room temperature by resonant ultrasound
# spectroscopy of vacuum sintered transparent ceramics of Y(3-x)Ce(x)Al5O12,
# fitted with a cubic tensor, the sound velocities V11 and V44 (Table 2),
# and the bulk modulus B_H and the density (Table 3). Columns of 0.025 and
# 0.1 at.% Ce, values as printed (GPa, m/s, g/cm^3), with their +-
# uncertainty.
quantity,Ce_0.025,Ce_0.025_unc,Ce_0.1,Ce_0.1_unc
C11,320.68,1.95,325.55,1.86
C12,110.61,0.67,110.48,0.63
C44,108.02,0.66,110.70,0.63
V11,8535.64,51.90,8549.86,48.91
V44,4953.89,30.12,4985.66,28.52
B_H,180.41,0.60,182.16,0.57
rho,4.46,0.04,4.45,0.04
''' ),
    'nakatsuka1999_table1.csv' : ( *NAKATSUKA, nakatsuka1 ),
    'nakatsuka1999_table2.csv' : ( *NAKATSUKA, nakatsuka2 ),
}

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin,
               url = URL.get( doi, f'https://doi.org/{doi}' ),
               terms = 'publication-values', doi = doi,
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Y3Al5O12_sg230_YAG.ncmat' )
    fetch.cod_cif( p, 2003066, note = 'Nakatsuka et al. 1999, used' )
    fetch.cod_cif( p, 4312142, note = ( 'Dobrzycki et al. 2004, pure YAG '
                                        '(block y100), a=11.990' ) )
    fetch.cod_cif( p, 4312143, note = ( 'Dobrzycki et al. 2004, pure YAG '
                                        '(block y100), a=12.0003' ) )
    fetch.cod_cif( p, 1529037, note = 'Yoder and Keith 1950, cell only' )
    fetch.mp_cif( p, 3050, note = 'DFT' )
    fetch.phonondb( p, 3050, 'f100a92e-74a1-4050-95b9-974bef0ac861',
                    note = 'uij used' )
    fetch.thermoml( p, '10.1016/j.jct.2015.09.035', 'sagi2016_thermoml.json',
                    'Sagi and Hayun, J. Chem. Thermodyn. 93 (2016) 123:'
                    ' Cp of spark plasma sintered Y3Al5O12 (99.995%, as'
                    ' stated by the supplier) by DSC, 298 to 1600 K,'
                    ' smoothed values of a fit, data sets 1 and 2 of the two'
                    ' samples listed (purification "high temperature'
                    ' treatment" and "treated with oxygen"), with expanded'
                    ' uncertainties evaluated by NIST TRC.' )
    digitised( p )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
