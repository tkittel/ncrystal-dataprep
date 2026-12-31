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




# Fetches the input files: the data file as it was, the CIF files of the
# structures compared, the phonons of phonondb and of the Materials Project
# (VDOS candidates), EXFOR subentries used in README.md, and the values of
# publications used (tables transcribed, values from the text). NIST-JANAF
# has no table of CeO2. The Materials Project files need an API key:
# without one, earlier copies and their provenance are kept.

import os

from ncdataprep import fetch

# Values printed in the text of publications (not tables).

morrison = """\
# T. D. Morrison et al., J. Chem. Phys. 151 (2019) 044202, values from the
# text: Debye temperature of the T^3 law fitted to C/T against T^2 of their
# heat capacity of sintered polycrystalline CeO2 below 10 K (p. 044202-6,
# with 3 atoms per CeO2, "no indication of magnetic or electronic
# contributions"), estimated error of their heat capacity (p. 044202-6),
# and the Raman F2g peak of their samples at room temperature (p.
# 044202-4).
quantity,value,unit
theta_D_below_10K,455,K
cp_error_bars,5,percent
raman_F2g,465,cm-1
"""

konings = """\
# R. J. M. Konings et al., J. Phys. Chem. Ref. Data 43 (2014) 013101,
# section 3.2 (CeO2(cr,l)), values from the text: entropy at 298.15 K
# (adopted from Westrum and Beale 1961), heat capacity equation Cp = a +
# b T + c / T^2 (J/(K mol), 298 to 3083 K, constrained to Cp(298.15 K) =
# 61.63 J/(K mol) of the low temperature data), selected melting point of
# stoichiometric CeO2 (its uncertainty assigned by the authors), and the
# melting point of Mordovin et al. heating in argon (Table 4, ITS-90
# column).
quantity,value,uncertainty,unit
S298,62.29,0.07,J/(K mol)
cp_a,74.4814,,J/(K mol)
cp_b,5.83682e-3,,J/(K2 mol)
cp_c,-1.29710e6,,J K/mol
cp_tmax,3083,,K
T_fus,3083,50,K
T_fus_Mordovin_argon,2673,30,K
"""

khanolkar = """\
# A. Khanolkar et al., Appl. Phys. Lett. 128 (2026) 051902, value from
# the text of its author manuscript INL/JOU-25-86247 (OSTI 3024424): the
# T2g Raman peak of a flux grown CeO2 single crystal at room temperature,
# "approximately 465 cm-1".
quantity,value,unit
raman_T2g_room_temperature,465,cm-1
"""

def texts( p ):
    for fn, text, origin, doi, url in (
            ( 'morrison2019_text.csv', morrison, 'T. D. Morrison, E. S. Wood,'
              ' P. F. Weck, E. Kim, S. O. Woo, A. T. Nelson and D. G. Naugle,'
              ' J. Chem. Phys. 151 (2019) 044202', '10.1063/1.5110178',
              'https://digitalscholarship.unlv.edu/physastr_fac_articles/'
              '433' ),
            ( 'konings2014_ceo2.csv', konings, 'R. J. M. Konings, O. Benes,'
              ' A. Kovacs, D. Manara, D. Sedmidubsky, L. Gorokhov, V. S.'
              ' Iorish, V. Yungman, E. Shenyavskaya and E. Osina, J. Phys.'
              ' Chem. Ref. Data 43 (2014) 013101', '10.1063/1.4825256',
              'https://doi.org/10.1063/1.4825256' ),
            ( 'khanolkar2026_text.csv', khanolkar, 'A. Khanolkar, S. Adnan,'
              ' M. Minaruzzaman, L. Malakkal, D. B. Thomson, D. B. Turner,'
              ' J. M. Mann, D. H. Hurley and M. Khafizov, Appl. Phys. Lett.'
              ' 128 (2026) 051902',
              '10.1063/5.0297396', 'https://www.osti.gov/biblio/3024424' ) ):
        p.add( fn, origin = origin, url = url, doi = doi,
               terms = 'publication-values',
               note = 'values from the text' ).write_text( text )

# Tables transcribed (values as printed, checked against the page images).

westrum1 = """\
# E. F. Westrum Jr. and A. F. Beale Jr., J. Phys. Chem. 65 (1961) 353,
# Table I (p. 354), heat capacities of CeO2 (block "Cerium dioxide", mole
# weight 172.13 g), adiabatic calorimetry of 244.27 g of granular powder
# ignited at 1000 C. Cp in thermochemical cal/(deg mol) (1 cal = 4.1840
# J), corrected for curvature. Probable error (text): below 0.1% above
# 25 K, 1% at 10 K, 5% below. Rows in the printed order (Series I, then
# Series II), 56.66 K is printed before 55.32 K. The third column of the
# block (129.59 to 301.69 K) has no series header and continues Series
# II. The value at 4.81 K is clearly printed and lies well above a T^3
# curve through the points from 10 K.
T_K,Cp_cal_per_deg_mol,series
4.81,0.009,I
6.14,0.008,I
7.97,0.011,I
9.40,0.019,I
9.94,0.023,I
10.70,0.026,I
11.74,0.032,I
13.15,0.041,I
14.38,0.053,I
15.66,0.066,I
17.16,0.088,I
19.00,0.119,I
21.10,0.171,I
23.26,0.238,I
25.49,0.323,I
27.84,0.429,I
30.37,0.561,I
32.82,0.703,I
35.37,0.865,I
38.85,1.106,I
42.85,1.395,I
47.02,1.717,I
51.65,2.083,I
56.66,2.485,I
55.32,2.376,I
60.96,2.849,I
66.86,3.335,I
73.12,3.847,I
80.15,4.429,I
88.36,5.100,I
96.76,5.758,I
121.27,7.569,I
84.27,4.767,II
92.55,5.431,II
101.64,6.130,II
110.92,6.821,II
120.31,7.497,II
129.59,8.135,II
138.75,8.731,II
147.95,9.302,II
157.15,9.840,II
166.34,10.34,II
175.63,10.81,II
185.01,11.25,II
194.26,11.66,II
203.32,12.03,II
212.20,12.37,II
220.94,12.68,II
229.62,12.97,II
238.51,13.26,II
247.55,13.52,II
256.58,13.77,II
265.54,14.00,II
274.58,14.23,II
283.63,14.43,II
292.64,14.63,II
301.69,14.80,II
"""

westrum2 = """\
# E. F. Westrum Jr. and A. F. Beale Jr., J. Phys. Chem. 65 (1961) 353,
# Table II (pp. 354-355), thermodynamic properties of CeO2 (block "Cerium
# dioxide"): smoothed Cp, S and -(F-H0)/T in thermochemical cal/(deg
# mol) and H-H0 in cal/mol. Below 5 K from a Debye T^3 extrapolation with
# S(0) = 0, no nuclear spin or isotope mixing contributions. Probable
# error (text): below 0.1% above 100 K. At 298.15 K the table prints 6.59
# for -(F-H0)/T, where S-(H-H0)/T gives 6.579 and the abstract -6.58.
T_K,Cp,S,H_minus_H0,minus_G_minus_H0_over_T
10,0.022,0.007,0.05,0.002
15,0.059,0.022,0.24,0.006
20,0.142,0.049,0.72,0.013
25,0.303,0.096,1.80,0.024
30,0.541,0.172,3.88,0.042
35,0.842,0.277,7.32,0.068
40,1.186,0.411,12.38,0.102
45,1.559,0.572,19.23,0.145
50,1.951,0.757,28.00,0.197
60,2.765,1.184,51.56,0.325
70,3.593,1.672,83.34,0.482
80,4.419,2.206,123.42,0.664
90,5.228,2.774,171.67,0.866
100,6.004,3.365,227.88,1.086
110,6.750,3.973,291.74,1.321
120,7.475,4.592,362.94,1.568
130,8.162,5.218,441.16,1.825
140,8.812,5.847,526.1,2.089
150,9.426,6.476,617.3,2.361
160,9.999,7.103,714.5,2.638
170,10.53,7.725,817.1,2.919
180,11.02,8.341,924.9,3.203
190,11.47,8.949,1037.4,3.489
200,11.90,9.549,1154.3,3.777
210,12.29,10.139,1275.2,4.066
220,12.65,10.719,1399.9,4.356
230,12.99,11.289,1528.1,4.645
240,13.30,11.848,1659.6,4.933
250,13.59,12.397,1794.1,5.221
260,13.86,12.936,1931.4,5.507
270,14.11,13.464,2071.3,5.792
280,14.35,13.981,2213.6,6.075
290,14.57,14.489,2358.3,6.357
300,14.77,14.986,2505.0,6.636
273.15,14.19,13.63,2116,5.88
298.15,14.73,14.89,2478,6.59
"""

yashima = """\
# M. Yashima, S. Kobayashi and T. Yasui, Solid State Ionics 177 (2006)
# 211, Table 1 (p. 212), Rietveld refinements of neutron powder
# diffraction of CeO2 (HERMES, 1.8207 Aa) from 40 to 1497 C, space group
# Fm-3m. B in Aa^2, esd in brackets. O is split over O1 (8c, occupancy
# g_O1) and O2 (32f at x,x,x, occupancy g_O2) with B(O2) = B(O1) (B_O)
# and 8 g(O1) + 32 g(O2) = 8.0 (footnotes), the printed values at 285 C
# sum to 8.096. a is the cell edge (Aa), R factors in percent.
T_C,B_Ce,g_O1,B_O,g_O2,x_O2,a,Rwp,Rp,GoF,RI,RF
40,0.72(6),0.954(5),0.68(8),0.012(1),0.36(1),5.4070(2),11.85,8.56,2.64,4.05,2.23
285,1.12(7),0.952(6),0.95(7),0.015(1),0.36(1),5.4207(2),11.92,8.99,2.22,4.89,2.86
502,1.28(6),0.954(6),1.29(7),0.011(2),0.35(1),5.4342(2),9.96,7.79,1.95,4.18,2.47
703,1.50(6),0.954(6),1.68(7),0.011(2),0.35(1),5.4464(2),10.08,7.94,2.06,4.18,2.36
905,1.66(6),0.946(8),1.96(8),0.014(2),0.35(1),5.4631(2),9.19,7.20,1.96,3.91,2.60
1005,1.77(6),0.941(10),2.16(10),0.015(3),0.34(1),5.4708(2),8.88,6.95,1.96,3.58,2.50
1105,2.06(6),0.923(15),2.35(12),0.019(4),0.33(1),5.4785(2),8.30,6.21,1.91,3.18,2.36
1204,2.16(6),0.922(18),2.59(13),0.019(4),0.32(1),5.4865(2),8.07,6.28,1.92,3.09,2.26
1302,2.40(6),0.915(18),2.82(13),0.021(4),0.33(1),5.4944(2),7.65,5.82,1.88,3.10,2.09
1400,2.53(6),0.90(2),2.97(15),0.026(6),0.33(1),5.5032(2),7.55,5.64,1.91,3.42,2.14
1497,2.78(6),0.89(3),3.34(16),0.027(6),0.33(1),5.5138(4),6.82,5.22,1.77,2.38,1.55
"""

clausen = """\
# K. Clausen, W. Hayes, J. E. Macdonald, R. Osborn, P. G. Schnabel, M. T.
# Hutchings and A. Magerl, J. Chem. Soc., Faraday Trans. 2 83 (1987)
# 1109, Table 1 (p. 1111), CeO2 column: parameters of the shell model
# fitted to their inelastic neutron scattering dispersion at 293 K, with
# the elastic constants, LO and TO energies and dielectric constants
# calculated from it (footnote a). Errors in brackets are from the fit
# and overestimate the accuracy (footnote a). Z_cat fixed (footnote b).
# The unit e^2/v (v the primitive cell volume) is printed on A1 only.
parameter,value,unit,footnote
A1,56.6 (7),e^2/v,
B1,-9.5 (3),e^2/v,
A2,-1.0 (3),e^2/v,
B2,-0.8 (2),e^2/v,
A3,-4.9 (5),e^2/v,
B3,0.5 (2),e^2/v,
A4,0.4 (2),e^2/v,
B4,0.37 (4),e^2/v,
alpha_M,3.6 (3),A^3,
alpha_O,0.056 (1),A^3,
d_M,-1.11 (15),e,
d_O,0.10 (1),e,
Z_cat,4.0,e,b
chi^2,5.4,,
Y_M,8.2,e,
Y_O,-0.68,e,
k_M,646,e^2/v,
k_O,280,e^2/v,
c11,45.0,10^10 N m^-2,
c12,11.7,10^10 N m^-2,
c44,5.7,10^10 N m^-2,
omega_LO,81.5,meV,
omega_TO,34.2,meV,
eps_inf,2.85,,
eps_0,16.6,,
"""

butt = """\
# N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171,
# Table 1 (p. 172), row CeO2: recommended mass weighted mean temperature
# factor Bbar (Aa^2) at room temperature (293 K), and the Debye temperature
# (K) from it, with esd in the last digits. B+ and B- are not given
# (dashes). Single source: [120] Suryanarayana and Sadanandam 1976 (Indian
# J. Pure Appl. Phys.). Eq. 4 (p. 174) is printed for one atom of each
# kind, (m+ B+ + m- B-)/(m+ + m-). The rows of CaF2, SrF2, BaF2 and UO2
# follow (m+ B+ + 2 m- B-)/(m+ + 2 m-), the mean over the atoms of the
# formula unit, taken here for CeO2.
quantity,value,esd
B mean,0.49,0.04
Theta_K,354,15
"""

def tables( p ):
    for fn, text, origin, doi in (
            ( 'westrum1961_table1.csv', westrum1, 'E. F. Westrum Jr. and A. F.'
              ' Beale Jr., J. Phys. Chem. 65 (1961) 353',
              '10.1021/j100820a041' ),
            ( 'westrum1961_table2.csv', westrum2, 'E. F. Westrum Jr. and A. F.'
              ' Beale Jr., J. Phys. Chem. 65 (1961) 353',
              '10.1021/j100820a041' ),
            ( 'yashima2006_table1.csv', yashima, 'M. Yashima, S. Kobayashi'
              ' and T. Yasui, Solid State Ionics 177 (2006) 211',
              '10.1016/j.ssi.2005.10.033' ),
            ( 'clausen1987_table1.csv', clausen, 'K. Clausen, W. Hayes, J. E.'
              ' Macdonald, R. Osborn, P. G. Schnabel, M. T. Hutchings and A.'
              ' Magerl, J. Chem. Soc., Faraday Trans. 2 83 (1987) 1109',
              '10.1039/f29878301109' ),
            ( 'butt1993_table1_ceo2.csv', butt, 'N. M. Butt, J. Bashir and'
              ' M. Nasir Khan, Acta Cryst. A49 (1993) 171',
              '10.1107/S0108767392006974' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'CeO2_sg225_CeriumOxide.ncmat' )
    fetch.cod_cif( p, 4343161, note = ( 'Artini et al. 2015, synchrotron '
                                        'X-ray powder at 295K, used' ) )
    fetch.cod_cif( p, 1562989, note = ( 'Artini et al. 2012, X-ray powder at '
                                        '298K' ) )
    fetch.cod_cif( p, 9009008, note = 'Wyckoff 1963' )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        fetch.mp_cif( p, 20194, note = 'DFT' )
        fetch.mp_force_constants( p, 20194, note = 'VDOS candidate' )
        fetch.mp_born( p, 20194 )
    else:
        for f in ( 'mp-20194.cif', 'mp-20194_force_constants.json.xz',
                   'mp-20194_born.json' ):
            if f in p.old:
                p.entries[f] = p.old[f]
    fetch.phonondb( p, 20194, 'bc026437-ba6c-4125-87ff-b9c8f16c8260',
                    note = 'VDOS candidate' )
    fetch.exfor( p, [ '21922009' ], note = ( 'Ce total cross section of '
                                            'Knopf and Waschkowski 1982' ) )
    texts( p )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
