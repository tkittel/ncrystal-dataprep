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
# structures compared and of measured displacements, the phonons of
# phonondb and the force constants of the Materials Project (VDOS
# candidates), the NIST-JANAF table, EXFOR total cross sections and
# tables of publications.

from ncdataprep import fetch

# Tables of publications, transcribed as printed (decimal points printed
# raised are written "."), in CSV files.

sangster1 = """\
# M. J. L. Sangster, G. Peckham and D. H. Saunderson, J. Phys. C 3 (1970)
# 1026, Table 1 (p. 1031): experimental and calculated LO frequencies (THz)
# of MgO at room temperature, measured by inelastic neutron scattering
# (triple-axis spectrometer with the DIDO hot source, 28 cm^3 single
# crystal). q in units of 2 pi/a along (q00), (qq0) and (qqq). Models A to
# G of Tables 2 and 3.
direction,q,experiment_THz,experiment_err_THz,A,B,C,D,E,F,G
(q00),0.40,19.82,0.25,19.8,19.5,19.6,19.5,19.5,19.8,19.6
(q00),0.60,18.07,0.15,17.9,17.4,17.8,17.5,17.5,18.1,17.9
(q00),0.80,16.78,0.20,16.1,15.7,16.2,16.1,16.2,16.8,16.6
(q00),1.00,16.61,0.20,15.4,15.2,15.7,15.9,16.0,16.5,16.4
(qq0),1.0,13.29,0.20,12.8,12.8,14.2,13.4,13.4,13.5,13.5
(qq0),0.97,13.42,0.07,12.8,12.8,14.2,13.4,13.4,13.5,13.6
(qq0),0.90,13.56,0.20,12.8,13.1,14.1,13.7,13.7,13.7,13.8
(qq0),0.80,14.30,0.20,13.2,13.7,13.9,14.2,14.3,14.4,14.4
(qq0),0.70,15.18,0.10,13.9,14.3,14.5,14.9,14.9,15.2,15.2
(qq0),0.60,16.16,0.15,16.7,16.2,16.3,16.2,16.2,16.5,16.4
(qq0),0.40,19.05,0.15,19.8,19.4,19.4,19.2,19.2,19.4,19.3
(qq0),0.20,20.87,0.10,21.2,21.1,21.1,21.0,21.0,21.1,21.0
(qq0),0.10,21.00,0.20,21.5,21.5,21.4,21.4,21.4,21.5,21.4
(qqq),0.05,22.12,0.20,21.5,21.5,21.5,21.5,21.5,21.5,21.5
(qqq),0.10,21.73,0.25,21.5,21.5,21.5,21.4,21.4,21.5,21.4
(qqq),0.20,20.72,0.20,21.3,21.2,21.1,21.1,21.1,21.1,21.0
(qqq),0.30,19.87,0.20,21.0,20.6,20.5,20.4,20.4,20.4,20.3
(qqq),0.40,18.40,0.15,20.5,19.8,19.6,19.3,19.3,19.2,19.0
"""

sangster3 = """\
# M. J. L. Sangster, G. Peckham and D. H. Saunderson, J. Phys. C 3 (1970)
# 1026, Tables 2 and 3 (p. 1032): parameters of the shell models of MgO.
# A, B (nearest neighbours), A1, B1, D1 (A', B', D': O-O second
# neighbours) in e^2/2V, K2 (core-shell spring of O) and G2 (breathing of
# O) in e^2/V (footnote: "in I the units of k are incorrectly specified as
# e^2/2V"), Z and Y2 (shell charge of O) in e, residual error in 1e-2. G2
# printed as infinity (no breathing) is written inf. N: parameters fitted
# to the neutron results (Table 2), the others to the elastic constants,
# the dielectric constants and the infrared frequency. Mg is rigid.
# Assumptions of the models (Table 2): A: Z = 2, D' = B', G2 infinite. B:
# D' = B', G2 infinite. C: D' = B' = 0, B = -(2/3) alpha_M Z^2 (central
# forces). D: D' = B'. E: D' = B', B + 2B' = -(2/3) alpha_M Z^2 (central
# forces). F: G2 infinite, not fitted to the macroscopic constants. G:
# none, not fitted to the macroscopic constants.
model,A,B,A1,B1,D1,K2,G2,Z,Y2,residual,N
A,32.43,-4.26,-2.490,0.370,0.370,60.00,inf,2.0,-2.81,0.603,0
B,29.13,-3.51,-1.353,0.256,0.256,75.97,inf,1.885,-3.04,0.477,1
C,33.58,-4.72,-0.722,0.0,0.0,58.89,345.2,2.013,-2.80,0.427,0
D,30.74,-4.08,0.061,-0.055,-0.055,70.69,367.8,1.918,-2.96,0.200,2
E,30.81,-4.11,0.228,-0.089,-0.089,70.69,339.8,1.918,-2.96,0.201,1
F,24.85,-2.67,0.913,0.017,0.093,88.70,inf,1.713,-2.72,0.130,8
G,25.93,-2.91,0.870,-0.036,0.060,85.04,639.6,1.749,-2.81,0.110,9
"""

sangster4 = """\
# M. J. L. Sangster, G. Peckham and D. H. Saunderson, J. Phys. C 3 (1970)
# 1026, Table 4 (p. 1034): macroscopic parameters of MgO, elastic
# constants in 1e12 dyn/cm^2 (100 GPa), static and high frequency
# dielectric constants.
source,C11,C12,C44,eps0,eps_inf
Experiment,2.8917,0.8796,1.5461,9.86,2.9565
Model F,3.1619,1.0752,1.5790,7.3108,2.2082
Model G,2.9341,0.8566,1.5797,7.7690,2.3770
"""

zuo = """\
# J. M. Zuo, M. O'Keeffe, P. Rez and J. C. H. Spence, Phys. Rev. Lett. 78
# (1997) 4777: Debye-Waller factors B (Aa^2) of Mg and O in MgO at room
# temperature, from convergent beam electron diffraction (low orders) with
# the X-ray structure factors of Lawrence (1973) from (511) up. Text p.
# 4777, and Table II (p. 4779) for the experimental structure factors
# (Expt.) and the multipole model fitted to them (m = 9, n = 6). Text p.
# 4779: "The averaged Debye-Waller factor is 0.319 A^2, slightly larger
# than 0.308(3) obtained from thermodynamic measurement". Uncertainties of
# the last digits in brackets.
where,B_Mg_AA2,B_O_AA2,note
text p. 4777,0.305(2),0.340(3),Bav = 0.319
Table II Expt.,0.306,0.340,
"Table II m = 9, n = 6",0.306,0.339,
"""

tsirelson = """\
# V. G. Tsirelson, A. S. Avilov, Yu. A. Abramov, E. L. Belokoneva, R.
# Kitaneh and D. Feil, Acta Cryst. B54 (1998) 8: displacements U (Aa^2) of
# Mg and O in MgO from X-ray diffraction (Mo Ka, single crystal, 293 K)
# and electron diffraction. Table 1 (p. 9, spherical ions, high orders,
# sin(theta)/lambda > 0.7 1/Aa), text p. 9 (all reflections), Table 2 (p.
# 10, kappa model), text p. 11 (electron diffraction, high orders) and
# text p. 13 (values of others quoted). Uncertainties of the last digits
# in brackets.
where,U_Mg_AA2,U_O_AA2,note
Table 1,0.0040(7),0.0043(8),X-ray high orders
text p. 9,0.0034(2),0.0037(2),X-ray all reflections (R = 0.01)
Table 2 Experiment,0.0040(1),0.0042(1),X-ray kappa model
text p. 11,0.0042(2),0.0044(2),electron diffraction high orders (R = 0.047)
text p. 13,0.0038,0.0042,quoted: shell model of Gupta and Haridasan (1973)
text p. 13,0.0038(1),0.0043(1),quoted: X-ray of Lawrence (1973a)
text p. 13,0.0039(1),0.0046(1),quoted: X-ray of Sasaki et al. (1979)
"""

sasaki = """\
# S. Sasaki, K. Fujino and Y. Takeuchi, Proc. Japan Acad. B 55 (1979) 43:
# X-ray diffraction (Mo Ka) on a sphere of synthetic MgO at 23.5(5) C,
# a = 4.217(1) Aa (p. 43), isotropic B (Aa^2) refined with scale and
# extinction (p. 44), no correction for thermal diffuse scattering.
# Uncertainties of the last digits in brackets.
where,B_Mg_AA2,B_O_AA2
p. 44,0.312(7),0.362(8)
"""

def tables( p ):
    sangster = ( 'M. J. L. Sangster, G. Peckham and D. H. Saunderson, J. '
                 'Phys. C 3 (1970) 1026', '10.1088/0022-3719/3/5/017' )
    for fn, text, ( origin, doi ) in (
            ( 'sangster1970_table1.csv', sangster1, sangster ),
            ( 'sangster1970_table3.csv', sangster3, sangster ),
            ( 'sangster1970_table4.csv', sangster4, sangster ),
            ( 'zuo1997.csv', zuo, ( 'J. M. Zuo, M. O\'Keeffe, P. Rez and '
                                    'J. C. H. Spence, Phys. Rev. Lett. 78 '
                                    '(1997) 4777',
                                    '10.1103/PhysRevLett.78.4777' ) ),
            ( 'tsirelson1998.csv', tsirelson,
              ( 'V. G. Tsirelson, A. S. Avilov, Yu. A. Abramov, E. L. '
                'Belokoneva, R. Kitaneh and D. Feil, Acta Cryst. B54 (1998) '
                '8', '10.1107/S0108768197008963' ) ),
            ( 'sasaki1979.csv', sasaki, ( 'S. Sasaki, K. Fujino and Y. '
                                          'Takeuchi, Proc. Japan Acad. B 55 '
                                          '(1979) 43', '10.2183/pjab.55.43' ) )
            ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the tables and text'
               ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'MgO_sg225_Periclase.ncmat' )
    fetch.cod_cif( p, 9000490, note = ( 'Hazen 1976, 24C, cited by the '
                                        'data file (AMCSD 0000501)' ) )
    fetch.cod_cif( p, 9000500, note = 'Hazen 1976, 77K' )
    fetch.cod_cif( p, 9000501, note = 'Hazen 1976, 23C, another mount' )
    fetch.cod_cif( p, 9000493, note = ( 'Hazen 1976, 300C, listed as '
                                        'compatible by the data file' ) )
    fetch.cod_cif( p, 1011117, note = 'Wyckoff 1925' )
    fetch.cod_cif( p, 1000053, note = 'Sasaki et al. 1979' )
    fetch.cod_cif( p, 9005513, note = 'Boiocchi et al. 2001' )
    fetch.cod_cif( p, 9007058, note = 'Merli et al. 2002' )
    fetch.cod_cif( p, 9006456, note = 'Dubrovinsky and Saxena 1997, 298K' )
    fetch.mp_cif( p, 1265, note = 'DFT' )
    fetch.phonondb( p, 1265, 'ff262e33-6acb-4d33-b084-7764a54eca35' )
    fetch.mp_force_constants( p, 1265 )
    fetch.janaf( p, 'Mg-008', note = 'Cp and S of crystalline MgO, per mol '
                 'of MgO' )
    fetch.exfor( p, [ '13761005', '13761004' ],
                 note = 'Harvey et al. 1977, single crystals of MgO' )
    fetch.exfor( p, [ '11026035' ], note = 'Rayburn and Wollan 1965' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
