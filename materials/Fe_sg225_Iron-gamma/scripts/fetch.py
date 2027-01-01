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


# Fetches the input files: the data file as it was, the CIF files of two
# compatible measurements at high temperature (COD) and of the Materials
# Project entry, and the heat capacity of gamma-Fe from the NIST-JANAF
# tables. EXFOR has no measurements of gamma-Fe (see README.md). Also writes
# the values of tables of publications (the phonon energies at 1428K and the
# Born-von Karman force constants of Zarestky and Stassis 1987, the lattice
# parameters and formulae of Seki and Nagata 2005), and the provenance of
# the points digitised once from a figure of Mauger et al. 2014 (kept in
# input/). The note
# materialsproject.md was written by a search across materials and is kept
# with its entry.

from ncdataprep import fetch

ZARESTKY = 'J. Zarestky and C. Stassis, Phys. Rev. B 35 (1987) 4500'
SEKI = 'I. Seki and K. Nagata, ISIJ International 45 (2005) 1789'

TABLES = {
    'zarestky1987_tableI.csv' : (
        ZARESTKY, '10.1103/PhysRevB.35.4500', '''\
# J. Zarestky and C. Stassis, "Lattice dynamics of gamma-Fe", Phys. Rev. B
# 35 (1987) 4500, Table I (p. 4500): phonon energies (meV) with their errors
# measured by inelastic neutron scattering at 1428K on single crystals of
# gamma-Fe grown in situ (triple axis, constant Q). Branches along [00xi],
# [xixixi] and [xixi0] (xi in units of 2pi/a), as printed (T1[110] is the
# soft transverse branch, polarised along [1-10]).
branch,xi,E_meV,E_err_meV
T[001],0.15,5.47,0.03
T[001],0.20,7.11,0.04
T[001],0.30,10.43,0.03
T[001],0.40,14.22,0.09
T[001],0.50,16.55,0.19
T[001],0.60,18.80,0.14
T[001],0.70,20.74,0.10
T[001],0.80,22.20,1.00
T[001],0.90,22.50,1.00
T[001],1.00,22.28,0.14
L[001],0.10,5.40,0.13
L[001],0.20,9.96,0.12
L[001],0.30,14.77,0.10
L[001],0.40,19.09,1.50
L[001],0.50,20.71,0.47
L[001],0.60,25.70,1.50
L[001],0.70,29.51,1.20
L[001],0.80,28.80,1.00
L[001],1.00,30.86,1.00
T[111],0.10,4.18,0.06
T[111],0.15,6.79,0.08
T[111],0.20,8.40,0.06
T[111],0.25,10.62,0.09
T[111],0.30,11.38,0.15
T[111],0.35,13.08,0.10
T[111],0.40,13.68,0.15
T[111],0.45,14.93,0.27
T[111],0.50,14.26,0.37
L[111],0.05,5.95,0.10
L[111],0.10,11.39,0.14
L[111],0.15,16.48,0.26
L[111],0.20,20.15,0.46
L[111],0.25,24.51,1.18
L[111],0.30,27.93,0.22
L[111],0.35,29.51,0.65
L[111],0.40,29.50,0.85
L[111],0.45,29.96,0.68
L[111],0.50,28.50,0.71
T2[110],0.10,4.97,0.04
T2[110],0.15,7.73,0.06
T2[110],0.20,10.34,0.11
T2[110],0.25,13.30,0.04
T2[110],0.30,15.81,0.11
T2[110],0.35,18.04,0.10
T2[110],0.40,20.09,0.11
T2[110],0.45,22.24,0.14
T2[110],0.50,23.54,0.10
T2[110],0.55,25.62,0.23
T2[110],0.60,26.71,0.44
T2[110],0.65,27.67,0.24
T2[110],0.70,28.68,0.32
T2[110],0.75,29.08,0.16
T2[110],0.80,29.90,0.41
T2[110],0.85,30.12,0.55
T2[110],0.90,30.90,0.80
T2[110],0.95,30.13,0.16
T2[110],1.00,30.86,1.0
T1[110],0.10,2.40,0.03
T1[110],0.15,3.62,0.04
T1[110],0.20,4.89,0.02
T1[110],0.25,6.35,0.06
T1[110],0.30,7.75,0.04
T1[110],0.35,9.59,0.06
T1[110],0.40,10.85,0.05
T1[110],0.50,14.02,0.10
T1[110],0.55,16.00,0.10
T1[110],0.60,17.06,0.11
T1[110],0.65,18.74,0.10
T1[110],0.70,19.47,0.06
T1[110],0.75,19.91,0.13
T1[110],0.80,20.31,0.16
T1[110],0.85,21.65,0.36
T1[110],0.90,21.95,0.26
T1[110],1.00,22.28,0.14
L[110],0.10,7.93,0.14
L[110],0.15,11.90,0.11
L[110],0.20,15.67,0.20
L[110],0.30,21.82,0.30
L[110],0.40,25.60,0.60
L[110],0.50,29.05,2.00
L[110],0.60,28.79,0.35
L[110],0.70,27.59,0.35
L[110],0.80,24.42,1.16
L[110],0.90,22.95,0.16
L[110],1.00,22.28,0.14
''' ),
    'zarestky1987_tableII.csv' : (
        ZARESTKY, '10.1103/PhysRevB.35.4500', '''\
# J. Zarestky and C. Stassis, Phys. Rev. B 35 (1987) 4500, Table II (p.
# 4501): atomic force constants of the six-neighbour Born-von Karman model
# fitted to Table I (1428K), notation of Svensson et al. (neighbours at a/2
# (1,1,0), (2,0,0), (2,1,1), (2,2,0), (3,1,0), (2,2,2)), with two axial
# conditions on the fifth neighbour: 5XX - 9(5YY) + 8(5ZZ) = 0 and 3(5XX) -
# 3(5YY) - 8(5XY) = 0. The header of the table prints the unit as 10^4
# dyn/cm: the values are in dyn/cm (they reproduce Table I and the elastic
# constants only so). Elastic constants C11, C44, C12 of the same fit.
constant,value,error,unit
1XX,12234,140,dyn/cm
1ZZ,486,360,dyn/cm
1XY,14683,197,dyn/cm
2XX,-730,322,dyn/cm
2YY,309,182,dyn/cm
3XX,204,201,dyn/cm
3YY,267,75,dyn/cm
3YZ,1338,121,dyn/cm
3XZ,384,68,dyn/cm
4XX,1055,83,dyn/cm
4ZZ,265,159,dyn/cm
4XY,230,114,dyn/cm
5XX,-35,88,dyn/cm
5YY,-125,18,dyn/cm
5ZZ,-137,21,dyn/cm
5XY,34,33,dyn/cm
6XX,-651,68,dyn/cm
6YZ,-434,72,dyn/cm
C11,1.54,0.14,1e12 dyn/cm2
C44,0.77,0.08,1e12 dyn/cm2
C12,1.22,0.13,1e12 dyn/cm2
''' ),
    'seki2005_table1.csv' : (
        SEKI, '10.2355/isijinternational.45.1789', '''\
# I. Seki and K. Nagata, "Lattice constant of iron and austenite including
# its supersaturation phase of carbon", ISIJ International 45 (2005) 1789,
# Table 1 (p. 1791): diffraction angles (degree) and lattice constant (nm)
# of gamma-iron at constant temperature (K). The text gives the nominal
# temperatures 1275, 1354, 1452 and 1550 K. The column printed [110] is the
# fcc reflection (111) (text and angles).
# Electrolytic iron powder (purity over 99.5 mass%, C below 0.01 mass%),
# Co K-alpha (0.17889 nm), R-type thermocouple (temperature to 0.1 K),
# lattice constant to 0.00001 nm (text, p. 1791).
T_K,a_nm,2theta_110,2theta_200,2theta_220,2theta_311,2theta_222
1256.6,0.36520,50.2133,58.6683,87.6985,108.6650,116.0963
1354.3,0.36600,50.0940,58.5308,87.4528,108.3165,115.6960
1452.0,0.36681,49.9845,58.3933,87.2175,107.9668,115.3010
1549.7,0.36761,49.8658,58.2495,86.9808,107.6193,114.9138
''' ),
    'seki2005_table2.csv' : (
        SEKI, '10.2355/isijinternational.45.1789', '''\
# I. Seki and K. Nagata, "Lattice constant of iron and austenite including
# its supersaturation phase of carbon", ISIJ International 45 (2005) 1789,
# Table 2 (p. 1791): diffraction angles (degree) and lattice constant (nm,
# Nelson-Riley extrapolation) of gamma-iron during heating, each reflection
# with its own temperature (K), the lattice constant at that of (220). The
# column printed (110) is the fcc reflection (111) (text and angles).
# Electrolytic iron powder (purity over 99.5 mass%, C below 0.01 mass%),
# Co K-alpha (0.17889 nm), R-type thermocouple (temperature to 0.1 K),
# lattice constant to 0.00001 nm (text, p. 1791).
T_K,a_nm,T_110_K,2theta_110,T_200_K,2theta_200,T_220_K,2theta_220
1246.4,0.36519,1229.4,50.2530,1233.3,58.7061,1246.4,87.7372
1268.7,0.36530,1251.7,50.2160,1255.5,58.6681,1268.7,87.6862
1290.8,0.36551,1273.9,50.1900,1277.7,58.6401,1290.8,87.6262
1313.0,0.36566,1296.0,50.1580,1299.9,58.6081,1313.0,87.5732
1335.0,0.36589,1318.1,50.1360,1321.9,58.5781,1335.0,87.5122
1357.1,0.36605,1340.1,50.1080,1344.0,58.5451,1357.1,87.4613
1379.3,0.36624,1362.4,50.0810,1366.2,58.5091,1379.3,87.4063
1401.5,0.36641,1384.6,50.0580,1388.4,58.4772,1401.5,87.3563
1423.5,0.36660,1406.7,50.0320,1410.5,58.4442,1423.5,87.3013
1445.6,0.36680,1428.7,50.0070,1432.5,58.4182,1445.6,87.2453
1467.4,0.36696,1450.7,49.9720,1454.5,58.3872,1467.4,87.1873
1489.5,0.36710,1472.7,49.9460,1476.5,58.3512,1489.5,87.1423
1511.8,0.36731,1495.0,49.9260,1498.8,58.3252,1511.8,87.0883
1534.0,0.36749,1517.1,49.8920,1521.0,58.2922,1534.0,87.0273
''' ),
    'seki2005_equations.csv' : (
        SEKI, '10.2355/isijinternational.45.1789', '''\
# I. Seki and K. Nagata, "Lattice constant of iron and austenite including
# its supersaturation phase of carbon", ISIJ International 45 (2005) 1789,
# Eq. 3 (p. 1791, gamma-iron) and Eq. 5 (p. 1792, austenite), also in the
# abstract (p. 1789) and the conclusions (p. 1794): a0 = intercept + T_coef
# T + C_coef C, a0 in nm, T in K, C in mass% (Eq. 5 range printed as
# "masss%"). Eq. 3 lies 0.00017 to 0.00024 nm above every point of Tables 1
# and 2, so the intercept is probably misprinted (about 0.35498 fits them).
equation,phase,intercept_nm,T_coef_nm_per_K,C_coef_nm_per_mass_pct,T_range_K,C_range_mass_pct
3,gamma-iron,0.35519,8.1593e-6,,1183 to 1550,
5,austenite,0.35519,8.1593e-6,1.7341e-3,1452 to 1550,0 to 3.35
''' ) }

def tables( p ):
    # Numbers of publications, transcribed as printed (see the headers).
    for fn, ( origin, doi, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def digitised( p ):
    # Points digitised once from figures (see the headers of the files).
    doi = '10.1103/PhysRevB.90.064303'
    f = p.add( 'mauger2014_fig11.csv', origin = (
        'L. Mauger, M. S. Lucas, J. A. Munoz, S. J. Tracy, M. Kresch, Y. Xiao,'
        ' P. Chow and B. Fultz, Phys. Rev. B 90 (2014) 064303' ),
               url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values', retrieved = '2027-01-01',
               note = 'points digitised from Fig. 11 (vertices of the curves'
               ' extracted from the vector graphics of the PDF by a script),'
               ' see the header of the file' )
    assert f.exists(), f

def main():
    p = fetch.Provenance()
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Fe_sg225_Iron-gamma.ncmat' )
    fetch.cod_cif( p, 9012706, note = ( 'Basinski, Hume-Rothery and Sutton '
                                        '1955, 1189K' ) )
    fetch.cod_cif( p, 9012714, note = ( 'Basinski, Hume-Rothery and Sutton '
                                        '1955, 1661K' ) )
    fetch.mp_cif( p, 150, note = 'DFT' )
    fetch.janaf( p, 'Fe-005', note = 'Cp of gamma-Fe' )
    tables( p )
    digitised( p )
    p.write()

if __name__ == '__main__':
    main()
