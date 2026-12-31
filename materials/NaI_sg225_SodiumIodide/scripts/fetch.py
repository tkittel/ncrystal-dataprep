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
# structures compared, the phonons of phonondb, the heat capacity and
# entropy from the NIST-JANAF tables, and total cross sections of iodine
# and sodium from EXFOR, to check the scattering lengths of NCrystal (EXFOR
# has no total cross sections of NaI, see README.md). Also values from the
# texts and tables of publications (written below, as they were read), with
# their provenance.

from ncdataprep import fetch

# P. Geeta Krishna, K. G. Subhadra and D. B. Sirdeshmukh, Acta Cryst. A54
# (1998) 253, abstract and text.
krishna = """\
# Geeta Krishna, Subhadra and Sirdeshmukh, Acta Cryst. A54 (1998) 253, values
# in the abstract: Debye-Waller factors B (Aa^2) of NaI from integrated X-ray
# powder intensities (Cu Ka, all-even and all-odd reflections), measured at
# room temperature, 295(3)K (text), corrected for thermal diffuse scattering
# (raising B by about 2%, text). Esd in the last digits in brackets, as in
# Table 1 of the publication (the abstract prints the esd of B(Na) as 0.20
# Aa^2).
# Columns: element, B.
element,B
Na,2.63(25)
I,1.81(15)
"""

# R. N. Claytor and B. J. Marshall, Phys. Rev. 120 (1960) 332, abstract.
claytor = """\
# Claytor and Marshall, Phys. Rev. 120 (1960) 332, values in the abstract:
# Debye temperature for T -> 0 from the specific heat measured from 2.4 to 8K
# and from the elastic constants, and the elastic constants of single
# crystals of NaI at 4.2K (1e11 dyn/cm2 = 10 GPa). Esd as printed (empty if
# none).
# Columns: quantity, value, esd, unit.
quantity,value,esd,unit
theta0_specific_heat,163,1,K
theta0_elastic,167,1.5,K
C11,3.761,,1e11 dyn/cm2
C12,0.798,,1e11 dyn/cm2
C44,0.781,,1e11 dyn/cm2
"""

# M. E. Manley et al., Phys. Rev. B 79 (2009) 134304, text.
manley = """\
# Manley, Sievers, Lynn, Kiselev, Agladze, Chen, Llobet and Alatas, Phys. Rev.
# B 79 (2009) 134304 (also arXiv:0810.2823), values in the text: energy of the
# LA mode at the zone boundary along [111] (L) of single crystals of NaI
# (+0.002 Tl), measured by inelastic neutron scattering (triple-axis
# spectrometer BT-7 at NIST, fixed final energy 14.7meV, longitudinal
# geometry at Q = (2.5,2.5,2.5) and (1.5,1.5,1.5)), uncertainty 0.2meV for
# all, at four temperatures.
# Columns: T (K), E_LA_L (meV).
T,E_LA_L
300,9.7
555,8.8
660,8.6
768,8.4
"""

# W. T. Berg and J. A. Morrison, Proc. R. Soc. A 242 (1957) 467, Table 2.
berg = """\
# Berg and Morrison, Proc. R. Soc. A 242 (1957) 467, Table 2 (p. 471): smoothed
# Cp and Cp - Cv of sodium iodide at rounded temperatures, in cal/(mole deg)
# (thermochemical calorie, 4.184 J, text p. 472). The value at 2.5K is printed
# in brackets (below the lowest measurement, 2.8K). Cp - Cv is printed as a
# dash below 20K (empty here). Limits of error 2% at 3K, 0.5% from 10 to 20K,
# 0.2% above 20K (p. 474).
# Columns: T (K), Cp, Cp - Cv.
T,Cp_NaI,CpmCv_NaI
2.5,(0.00336),
3,0.00587,
5,0.0294,
10,0.3352,
15,1.120,
20,2.112,0.002
25,3.088,0.006
30,3.994,0.012
40,5.626,0.026
50,6.951,0.044
60,7.998,0.068
80,9.427,0.128
100,10.285,0.192
125,10.950,0.274
150,11.400,0.356
175,11.695,0.436
200,11.915,0.516
225,12.095,0.594
250,12.245,0.670
270,12.360,0.730
"""

# R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods, Phys. Rev.
# 131 (1963) 1030, Tables I, III, IV and VI.
cowley1 = """\
# Cowley, Cochran, Brockhouse and Woods, Phys. Rev. 131 (1963) 1030, Table I
# (p. 1032): the parameters of each shell model, F varied in the fit, 0 or 1
# fixed, C the crystal polarizability of Born and Huang (NaI: alpha1 =
# 0.28e-24 cm^3), alpha1*d2/alpha2 tied. A, B'': nearest neighbour forces
# (B'' non-central), A', B': second neighbour forces between the negative
# ions (text p. 1031).
# Columns: model, A, B'', A', B', Z, alpha1, alpha2, d1, d2.
model,A,B'',A',B',Z,alpha1,alpha2,d1,d2
I,F,0,0,0,1,0,F,0,F
II,F,F,F,F,1,C,F,0,F
III,F,F,F,F,F,C,F,0,F
IV,F,F,F,F,F,F,F,alpha1*d2/alpha2,F
V,F,F,F,F,F,C,F,F,F
VI,F,F,F,F,F,F,F,F,F
"""
cowley3 = """\
# Cowley, Cochran, Brockhouse and Woods, Phys. Rev. 131 (1963) 1030, Table
# III (p. 1032): least-squares results for NaI at 100K, fitted to the
# dispersion of Woods et al. 1963, the elastic constants and eps_inf (no
# model V). A, B'', A', B' in e^2/2v (v = 2 r0^3), Z, d1, d2 in units of e,
# alpha1, alpha2 in 1e-24 cm^3, with their errors. Empty: not varied (see
# Table I). error_ratio: error of the model over the estimated
# experimental error.
# Columns: model, then per parameter value and error, error_ratio.
model,A,A_err,Bpp,Bpp_err,Ap,Ap_err,Bp,Bp_err,Z,Z_err,alpha1,alpha1_err,\
alpha2,alpha2_err,d1,d1_err,d2,d2_err,error_ratio
I,11.43,0.12,,,,,,,,,,,6.59,0.39,,,0.322,0.037,15.4
II,11.12,0.18,-0.171,0.213,0.440,0.287,0.037,0.150,,,,,6.30,0.36,,,0.315,\
0.033,11.0
III,8.93,0.25,-0.102,0.110,1.058,0.157,-0.164,0.077,0.806,0.023,,,5.87,0.20,\
,,0.201,0.024,2.92
IV,7.77,0.19,-0.051,0.076,1.33,0.112,-0.371,0.061,0.662,0.02,2.74,0.33,3.30,\
0.28,,,0.116,0.027,1.40
VI,9.94,1.03,-0.026,0.068,0.618,0.379,-0.041,0.064,0.890,0.077,1.98,0.32,\
4.34,0.14,-0.112,0.076,0.136,0.021,0.97
"""
cowley4 = """\
# Cowley, Cochran, Brockhouse and Woods, Phys. Rev. 131 (1963) 1030, Table IV
# (p. 1034), NaI columns: measured (from the literature, their refs. 8 to 10
# and 14) and model VI dielectric and elastic constants, polarizabilities,
# and the volume of the primitive cell v = 2 r0^3.
# Columns: quantity, measured, model VI.
quantity,measured,model_VI
C11_1e12_dyn_per_cm2,0.353,0.353
C12_1e12_dyn_per_cm2,0.0825,0.0797
C44_1e12_dyn_per_cm2,0.0767,0.0767
eps_inf,2.91,2.85
alpha1_1e-24_cm3,0.28,1.98
alpha2_1e-24_cm3,6.41,4.34
v_1e-24_cm3,66.0,
"""
cowley6 = """\
# Cowley, Cochran, Brockhouse and Woods, Phys. Rev. 131 (1963) 1030, Table VI
# (p. 1035), NaI column: specific heat (cal/(g atom K)) of NaI at 100K of
# models I, II, III and VI, and the measured value (their ref. 14, Berg and
# Morrison 1957).
# Columns: model, Cv.
model,Cv
I,5.0474
II,5.0867
III,5.0773
VI,5.0665
measured,5.0465
"""

# A. D. B. Woods, B. N. Brockhouse, R. A. Cowley and W. Cochran, Phys. Rev.
# 131 (1963) 1025, Tables I and II.
woods = """\
# Woods, Brockhouse, Cowley and Cochran, Phys. Rev. 131 (1963) 1025, Table I
# (p. 1027): frequencies (1e12 cps, THz) of some selected modes in NaI at 100K
# (from smoothed curves, measured at temperatures within 10K of 100K, text).
# The +- values are not defined in the publication, taken as uncertainties
# (in the last digits in brackets here). Wave vectors (0,0,0) = Gamma,
# (0,0,1) = X and (1/2,1/2,1/2) = L in units of 2 pi/a.
# Columns: point, branch, frequency.
point,branch,frequency
Gamma,TO,3.60(10)
Gamma,LO,5.17(10)
X,TA,1.24(3)
X,LA,1.87(4)
X,TO,3.80(10)
X,LO,3.91(10)
L,TA,1.58(5)
L,LA,2.31(5)
L,TO,3.50(10)
L,LO,5.17(10)
"""

woods2 = """\
# Woods, Brockhouse, Cowley and Cochran, Phys. Rev. 131 (1963) 1025, Table II
# (p. 1027), NaI column: frequencies (THz) of the optical modes at q = 0 and
# dielectric constants (both estimated from Table XVII of Born and Huang 1954,
# eps0 also from S. Roberts 1949, eps_inf also from the change in unit cell
# dimensions with temperature, footnotes a and b), with the +- values of the
# table.
# Columns: quantity, value, esd.
quantity,value,esd
nu_LO,5.17,0.1
nu_TO,3.60,0.1
nu_LO/nu_TO,1.44,0.05
eps0,6.16,0.2
eps_inf,2.94,0.03
sqrt(eps0/eps_inf),1.45,0.03
"""

# G. J. Kemerink, N. Ravi and H. de Waard, J. Phys. C 19 (1986) 4897, Tables
# 3 and 4.
kemerink = """\
# Kemerink, Ravi and de Waard, J. Phys. C 19 (1986) 4897, Table 4 (p. 4907),
# NaI columns: recoilless fraction f of the 27.77keV line of 129I in NaI
# against the temperature (absorber at T, SnTe source at 4.2K). At 4.2K the
# best value of Table 3 (p. 4906, methods (iii) and (iv) both 0.60) with its
# total uncertainty, at other temperatures the uncertainty relative to the
# 4.2K value only (caption of Fig. 9: the total uncertainty adds it
# quadratically to the full relative uncertainty at 4.2K at low T and to about
# half of it at high T). Table 3 gives Theta_D = 114(2)K from a Debye model
# fit. As printed: f at 12K is below that at 30K.
# Columns: T (K), f (uncertainty in the last digits in brackets).
T,f
4.2,0.60(4)
12,0.478(12)
30,0.481(13)
45,0.441(13)
60,0.319(10)
78,0.246(8)
92,0.192(7)
105,0.133(5)
125,0.098(4)
145,0.078(3)
160,0.057(2)
180,0.040(3)
205,0.034(2)
225,0.017(1)
"""

COWLEY = ( 'R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods,'
           ' Phys. Rev. 131 (1963) 1030' )

def tables( p ):
    # The tables above, with their provenance.
    for fn, text, doi, origin in (
            ( 'berg1957_table2.csv', berg, '10.1098/rspa.1957.0189',
              'W. T. Berg and J. A. Morrison, Proc. R. Soc. A 242 (1957)'
              ' 467' ),
            ( 'woods1963_table1.csv', woods, '10.1103/PhysRev.131.1025',
              'A. D. B. Woods, B. N. Brockhouse, R. A. Cowley and W.'
              ' Cochran, Phys. Rev. 131 (1963) 1025' ),
            ( 'woods1963_table2.csv', woods2, '10.1103/PhysRev.131.1025',
              'A. D. B. Woods, B. N. Brockhouse, R. A. Cowley and W.'
              ' Cochran, Phys. Rev. 131 (1963) 1025' ),
            ( 'cowley1963_table1.csv', cowley1, '10.1103/PhysRev.131.1030',
              COWLEY ),
            ( 'cowley1963_table3.csv', cowley3, '10.1103/PhysRev.131.1030',
              COWLEY ),
            ( 'cowley1963_table4.csv', cowley4, '10.1103/PhysRev.131.1030',
              COWLEY ),
            ( 'cowley1963_table6.csv', cowley6, '10.1103/PhysRev.131.1030',
              COWLEY ),
            ( 'kemerink1986_table4.csv', kemerink,
              '10.1088/0022-3719/19/25/009', 'G. J. Kemerink, N. Ravi and'
              ' H. de Waard, J. Phys. C 19 (1986) 4897' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def texts( p ):
    # The values from texts above, with their provenance.
    for fn, text, doi, origin, where in (
            ( 'krishna1998_text.csv', krishna, '10.1107/S0108767397017388',
              'P. Geeta Krishna, K. G. Subhadra and D. B. Sirdeshmukh, Acta'
              ' Cryst. A54 (1998) 253', 'abstract and text' ),
            ( 'claytor1960_text.csv', claytor, '10.1103/PhysRev.120.332',
              'R. N. Claytor and B. J. Marshall, Phys. Rev. 120 (1960) 332',
              'abstract' ),
            ( 'manley2009_text.csv', manley, '10.1103/PhysRevB.79.134304',
              'M. E. Manley et al., Phys. Rev. B 79 (2009) 134304', 'text' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = f'values transcribed from the {where}' ).write_text(
                   text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'NaI_sg225_SodiumIodide.ncmat' )
    fetch.cod_cif( p, 9008681, note = ( 'Wyckoff 1963 (via AMCSD), cited by '
                                        'the file' ) )
    fetch.mp_cif( p, 23268, note = 'DFT' )
    fetch.phonondb( p, 23268, 'b7d4b9cc-2889-44ae-9d62-bb87943802b4' )
    fetch.janaf( p, 'I-015', note = ( 'Cp and S of crystalline NaI, per mol '
                                      'of NaI' ) )
    fetch.exfor( p, [ '22001022' ], note = ( 'Koester et al. 1986, iodine '
                                             'at 1.26 and 5.19 eV' ) )
    fetch.exfor( p, [ '14691019' ], note = ( 'Jones 1947, iodine crystals, '
                                             '31 g/cm2' ) )
    fetch.exfor( p, [ '11751006' ], note = ( 'Wu et al. 1947, iodine, '
                                             '18.86 g/cm2' ) )
    fetch.exfor( p, [ '21660017' ], note = ( 'Koester and Knopf 1979, Na '
                                             'from NaCl, 1.26 and 5.19 eV' ) )
    fetch.exfor( p, [ '21281003' ], note = 'Hodgson et al. 1952, Na metal' )
    texts( p )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
