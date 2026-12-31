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
# structures compared (with the only one giving displacements, COD
# 3500146), the phonons of phonondb and the force constants of the
# Materials Project (VDOS candidates), the heat capacity and entropy of
# NIST-JANAF, the EXFOR subentries of the epithermal cross sections of Br
# and Na (Koester et al.) and of liquid bromine (Egelstaff 1950), and
# values of publications.

from ncdataprep import fetch

# Values of publications, transcribed as printed, in CSV files.

krishna = """\
# P. Geeta Krishna, K. G. Subhadra and D. B. Sirdeshmukh, Acta Cryst. A54
# (1998) 253, abstract (and Table 1, experimental columns): Debye-Waller
# factors B (Aa^2) of NaBr at room temperature (295(3) K, text p. 253),
# from integrated X-ray powder intensities (Cu Ka), corrected for thermal
# diffuse scattering. B+ is that of Na, B- that of Br.
element,B_AA2
Na,1.55(15)
Br,1.14(10)
"""

reid1 = """\
# J. S. Reid, T. Smith and W. J. L. Buyers, Phys. Rev. B 1 (1970) 1833,
# Table I (p. 1837): phonon frequencies (1e12 Hz) of NaBr along the radial
# symmetry directions, measured at 295 K, with their errors. Wave vector
# in units of 2 pi/d (d the cubic lattice parameter). Rows in printed
# order. The zone centre (000) has only LO and TO. No (1.0,0,0) row.
q,LA,LA_err,LO,LO_err,TA,TA_err,TO,TO_err
"(0.1,0.1,0.1)",1.005,0.025,6.20,0.10,0.706,0.015,4.05,0.05
"(0.2,0.2,0.2)",1.805,0.03,6.12,0.10,1.255,0.02,4.04,0.05
"(0.3,0.3,0.3)",2.54,0.035,5.98,0.10,1.70,0.02,3.98,0.07
"(0.4,0.4,0.4)",3.02,0.035,5.82,0.10,2.01,0.03,3.85,0.06
"(0.5,0.5,0.5)",3.15,0.03,5.73,0.10,2.13,0.03,3.81,0.05
"(0.2,0.2,0)",1.49,0.04,5.89,0.15,0.86,0.015,4.05,0.07
"(0.4,0.4,0)",2.54,0.04,5.54,0.15,1.65,0.03,4.10,0.08
"(0.6,0.6,0)",2.76,0.11,5.00,0.15,2.20,0.03,4.20,0.09
"(0.8,0.8,0)",2.31,0.07,4.48,0.10,2.63,0.03,4.25,0.10
"(1.0,1.0,0)",1.72,0.03,4.20,0.10,2.74,0.03,4.17,0.10
"(0.2,0,0)",1.26,0.015,6.09,0.14,0.591,0.01,4.03,0.06
"(0.4,0,0)",2.26,0.03,5.40,0.15,1.06,0.025,4.04,0.06
"(0.6,0,0)",2.85,0.03,4.55,0.08,1.44,0.03,4.06,0.08
"(0.8,0,0)",2.92,0.03,4.24,0.08,1.70,0.03,4.16,0.08
"(0,0,0)",,,6.22,0.12,,,4.04,0.06
"""

reid2 = """\
# J. S. Reid, T. Smith and W. J. L. Buyers, Phys. Rev. B 1 (1970) 1833,
# Table II (p. 1838): parameters of the shell models of NaBr fitted to the
# frequencies measured at 295 K (model I to the triple-axis measurements,
# II to V to all). Short-range forces A, B (nearest neighbours) and A2, B2
# (A'', B'': Br-Br second neighbours) in e^2/2V, ionic charge Z in e,
# electrical polarisabilities alpha (1e-24 cm^3) and short-range
# polarisabilities d (e) of Na (p, plus) and Br (m, minus), goodness of
# fit chi2.
# Errors only for the fitted parameters (empty: fixed). II D is the
# deformable-shell model equivalent to II with the additional fitted
# parameter S = 4.7(1) (caption), in column S.
model,A,A_err,B,B_err,A2,A2_err,B2,B2_err,Z,Z_err,alpha_p,alpha_p_err,d_p,d_p_err,alpha_m,alpha_m_err,d_m,d_m_err,chi2,S,S_err
I,11.05,0.06,-0.98,0.03,0,,0,,1,,1.86,0.3,-0.17,0.01,3.89,0.15,0.14,0.01,1.19,,
II,11.39,0.06,-1.04,0.02,0,,0,,1,,0.91,0.11,-0.16,0.01,3.94,0.05,0.19,0.01,1.80,,
III,11.49,0.10,-1.04,0.05,-0.22,0.07,0.05,0.04,1,,0.96,0.16,-0.18,0.02,3.73,0.11,0.16,0.02,1.69,,
IV,10.33,0.65,-0.78,0.13,0.20,0.22,-0.02,0.04,0.92,0.04,0.38,0.27,-0.09,0.04,3.57,0.16,0.15,0.02,1.72,,
V,10.91,0.16,-0.88,0.05,0,,0,,0.96,0.01,0.64,0.11,-0.13,0.01,3.62,0.11,0.16,0.01,1.64,,
""" + ( 'II D,11.42,0.06,-1.05,0.02,0,,0,,1,,0.89,0.11,-0.16,0.01,3.92,0.05,'
        '0.19,0.01,1.81,4.7,0.1\n' ) # one row, split for the line length

reid3 = """\
# J. S. Reid, T. Smith and W. J. L. Buyers, Phys. Rev. B 1 (1970) 1833,
# Table III (p. 1839): macroscopic parameters derived from the fitted shell
# models: optical frequencies at q=0 (1e12 Hz), high-frequency dielectric
# constant and elastic constants (1e11 dyn/cm^2). Experiment: the two
# lines printed in a brace (see Table V), zero sound: Eq. (8).
model,nu_TO,nu_LO,eps_inf,C11,C12,C44
I,4.03,6.14,3.29,4.31,0.87,1.14
II,4.04,6.01,2.66,4.55,0.92,1.10
III,4.05,6.06,2.61,4.50,0.76,1.07
IV,4.06,6.06,2.28,4.50,0.81,1.05
V,4.06,6.05,2.41,4.51,0.79,1.06
Experiment 1,4.05,6.26,2.62,4.006,1.045,0.996
Experiment 2,4.04,6.22,,,,
Zero sound,,,,4.406,0.940,0.996
"""

reid5 = """\
# J. S. Reid, T. Smith and W. J. L. Buyers, Phys. Rev. B 1 (1970) 1833,
# Table V (p. 1844): experimental data for NaBr at 295 K and 4 K, with the
# footnotes of the sources (a: Wyckoff, Crystal Structures vol. I, 1951,
# b: their Reference 3, c: Lewis, Lehoczky and Briscoe, Phys. Rev. 161
# (1967) 877, d: Haussuhl, Z. Physik 159 (1960) 223, e: their Reference 2,
# f: Martin, Advan. Phys. 14 (1965) 39, g: Tessman, Kahn and Shockley,
# Phys. Rev. 92 (1953) 890, h: this work, i: Lyddane-Sachs-Teller
# relation). The lattice parameter is printed as d. nu_TO and nu_LO have
# two lines each.
quantity,unit,T295K,note295,T4K,note4
d,AA,5.97324,a,5.926,b
C11,1e11 dyn/cm2,4.006,"c,d",4.800,c
C12,1e11 dyn/cm2,1.045,"c,d",0.986,c
C44,1e11 dyn/cm2,0.996,"c,d",1.070,c
eps0,,6.28,e,5.78,e
eps_inf,,2.62,f,,
alpha_plus,1e-24 cm3,0.255,g,,
alpha_minus,1e-24 cm3,4.130,g,,
nu_TO,1e12 Hz,4.05,f,,
nu_TO,1e12 Hz,4.04,h,,
nu_LO,1e12 Hz,6.26,i,,
nu_LO,1e12 Hz,6.22,h,,
rho,g/cm3,3.204,c,3.299,c
"""

birch1b = """\
# J. A. Birch, J. G. Collins and G. K. White, Aust. J. Phys. 32 (1979)
# 463, Table 1(b) (p. 464): measured heat capacities Cp of NaBr (single
# crystal, 45.79 g), mJ/(mol K) per mol of NaBr, in printed order (down
# the first, second and third column pairs). Kept as printed: T = 2.893 K
# appears twice (Cp 8.38 and 8.26), and Cp falls from 16.129 to 16.138 K
# and from 19.260 to 19.390 K.
T_K,Cp_mJ_per_K_mol
2.666,6.48
2.735,7.09
2.767,7.16
2.893,8.38
2.893,8.26
3.013,9.33
3.087,10.33
3.293,12.44
3.434,13.95
3.556,15.57
3.709,17.87
3.997,21.94
4.023,22.76
4.376,29.41
4.551,32.50
4.717,36.76
4.877,40.69
5.125,49.3
5.295,54.6
7.423,164.0
8.621,263.4
9.055,323.4
10.121,484.5
11.808,849.8
11.940,883.3
12.255,946.5
12.450,1013.6
13.115,1190.9
13.368,1256.3
14.921,1878.6
15.167,1952.7
15.348,2071.3
15.674,2214.5
15.886,2316.6
15.948,2326.4
16.129,2413.1
16.138,2360.6
16.314,2530.0
16.498,2558.0
16.679,2691.3
17.349,3011.6
17.543,3093.4
17.702,3116.6
18.060,3330.7
18.536,3642.3
18.698,3731.6
18.873,3840.2
19.260,3946.2
19.390,3856.5
"""

lowndes = '''\
# Lowndes and Martin, Proc. R. Soc. Lond. A 308 (1969) 473, NaBr: static
# dielectric constant eps0 (Table 2, p. 481, capacitance of single
# crystals, accurate to better than 0.5%), transverse optic frequency
# omega0 (cm^-1) from the transmission minimum of thin evaporated films
# (Table 3, p. 482, uncertainty about 0.5%) and high frequency dielectric
# constant eps_inf (Table 6, p. 483), at 2 K and 290 K. The eps_inf at 290 K
# is from refractive indices of the literature (Landolt-Bornstein 1962),
# that at 2 K (marked * in Table 6) derived from it with a correction for
# thermal expansion.
T_K,eps0,omega_TO_invcm,eps_inf
2,5.78,146,2.64
290,6.27,134,2.60
'''

def tables( p ):
    reid = ( 'J. S. Reid, T. Smith and W. J. L. Buyers, Phys. Rev. B 1 '
             '(1970) 1833', '10.1103/PhysRevB.1.1833' )
    birch = ( 'J. A. Birch, J. G. Collins and G. K. White, Aust. J. Phys. '
              '32 (1979) 463', '10.1071/PH790463' )
    lowndes1969 = ( 'R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A '
                    '308 (1969) 473', '10.1098/rspa.1969.0021' )
    notes = { 'lowndes1969_nabr.csv' : 'values transcribed from Tables 2, '
              '3 and 6',
              'birch1979_table1b.csv' : (
        'values transcribed from the table, kept as printed: T = 2.893 K '
        'appears twice (Cp 8.38 and 8.26), and Cp falls from 16.129 to '
        '16.138 K and from 19.260 to 19.390 K' ) }
    for fn, text, ( origin, doi ) in (
            ( 'reid1970_table1.csv', reid1, reid ),
            ( 'reid1970_table2.csv', reid2, reid ),
            ( 'reid1970_table3.csv', reid3, reid ),
            ( 'reid1970_table5.csv', reid5, reid ),
            ( 'birch1979_table1b.csv', birch1b, birch ),
            ( 'lowndes1969_nabr.csv', lowndes, lowndes1969 ),
            ( 'krishna1998.csv', krishna,
              ( 'P. Geeta Krishna, K. G. Subhadra and D. B. Sirdeshmukh, '
                'Acta Cryst. A54 (1998) 253', '10.1107/S0108767397017388' ) ),
            ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = notes.get( fn, 'values transcribed from the tables '
                                 'and text' ) ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'NaBr_sg225_SodiumBromide.ncmat' )
    fetch.cod_cif( p, 9008677, note = ( 'Wyckoff 1963, cited by the data '
                                        'file' ) )
    fetch.cod_cif( p, 9007464, note = 'Deshpande 1961, at 31.5C' )
    fetch.cod_cif( p, 1011315, note = 'Ievins et al. 1938 (kX units)' )
    fetch.cod_cif( p, 1010045, note = 'Ott 1926 (kX units)' )
    fetch.cod_cif( p, 3500146, note = ( 'Chen 2025, single crystal X-ray at '
                                        '297K, with Uiso' ) )
    fetch.phonondb( p, 22916, '40b6c9b7-07a5-4426-9133-2ae72cd3f9bb' )
    fetch.mp_cif( p, 22916, note = 'DFT, cited by the data file' )
    fetch.mp_force_constants( p, 22916 )
    fetch.mp_born( p, 22916 )
    fetch.janaf( p, 'Br-027', note = ( 'Cp and S of crystalline NaBr, per '
                                       'mol of NaBr' ) )
    fetch.exfor( p, [ '21842019' ], note = (
        'Koester et al. 1981, total cross section of Br (from liquid Br2 '
        'and bromide powders, NaBr among them)' ) )
    fetch.exfor( p, [ '21660017', '21660018' ], note = (
        'Koester et al. 1979, total cross section of Na (from NaCl and '
        'Na2SO4 powders)' ) )
    fetch.exfor( p, [ '21376002' ], note = ( 'Egelstaff 1950, liquid '
                                             'bromine' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
