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
# Born-von Karman force constants of Zarestky and Stassis 1987). The note
# materialsproject.md was written by a search across materials and is kept
# with its entry.

from ncdataprep import fetch

ZARESTKY = 'J. Zarestky and C. Stassis, Phys. Rev. B 35 (1987) 4500'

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
''' ) }

def tables( p ):
    # Numbers of publications, transcribed as printed (see the headers).
    for fn, ( origin, doi, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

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
    p.write()

if __name__ == '__main__':
    main()
