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
# structures compared, the phonon DOS of the Materials Project, the heat
# capacity from the NIST-JANAF tables, total cross sections from EXFOR, and
# tables of publications (transcribed as printed, in CSV files). phonondb
# has no entry for Ca (see README.md).

from ncdataprep import fetch

STASSIS = ( '10.1103/PhysRevB.27.3303',
            'C. Stassis, J. Zaretsky, D. K. Misemer, H. L. Skriver, B. N. '
            'Harmon and R. M. Nicklow, Phys. Rev. B 27 (1983) 3303' )

TABLES = {
    'stassis1983_table1.csv' : ( *STASSIS, '''\
# Stassis, Zaretsky, Misemer, Skriver, Harmon and Nicklow, Phys. Rev. B 27
# (1983) 3303, Table I (p. 3305): phonon frequencies (THz) of fcc Ca
# measured by inelastic neutron scattering on a single crystal at room
# temperature (295K in Figs. 1 and 3), with the errors printed. xi in units
# of 2pi/a. The branches along [0xi1] are labelled Lambda and Pi as
# printed. Columns: direction, xi, branch, frequency, error, unsure (0:
# read without doubt).
direction,xi,branch,nu_THz,err_THz,unsure
[00xi],0.2,L,1.50,0.04,0
[00xi],0.3,L,2.28,0.06,0
[00xi],0.4,L,3.17,0.08,0
[00xi],0.5,L,3.66,0.10,0
[00xi],0.6,L,4.13,0.08,0
[00xi],0.7,L,4.35,0.08,0
[00xi],0.8,L,4.40,0.06,0
[00xi],0.9,L,4.59,0.08,0
[00xi],1.0,L,4.52,0.08,0
[00xi],0.15,T,0.83,0.04,0
[00xi],0.2,T,1.07,0.10,0
[00xi],0.3,T,1.69,0.10,0
[00xi],0.4,T,2.28,0.04,0
[00xi],0.5,T,2.54,0.05,0
[00xi],0.6,T,2.92,0.06,0
[00xi],0.7,T,3.29,0.04,0
[00xi],0.8,T,3.42,0.04,0
[00xi],0.9,T,3.61,0.03,0
[00xi],1.0,T,3.63,0.06,0
[xixixi],0.1,L,1.60,0.08,0
[xixixi],0.15,L,2.32,0.06,0
[xixixi],0.2,L,2.90,0.10,0
[xixixi],0.25,L,3.34,0.06,0
[xixixi],0.3,L,3.90,0.14,0
[xixixi],0.4,L,4.51,0.12,0
[xixixi],0.5,L,4.61,0.08,0
[xixixi],0.2,T,1.26,0.04,0
[xixixi],0.3,T,1.81,0.05,0
[xixixi],0.4,T,2.16,0.04,0
[xixixi],0.5,T,2.36,0.06,0
[xixi0],0.1,L,1.29,0.04,0
[xixi0],0.15,L,1.78,0.04,0
[xixi0],0.2,L,2.44,0.03,0
[xixi0],0.3,L,3.22,0.04,0
[xixi0],0.4,L,3.94,0.04,0
[xixi0],0.5,L,4.14,0.10,0
[xixi0],0.6,L,4.19,0.05,0
[xixi0],0.7,L,4.04,0.04,0
[xixi0],0.8,L,3.84,0.06,0
[xixi0],0.9,L,3.68,0.06,0
[xixi0],0.3,T2,2.42,0.09,0
[xixi0],0.4,T2,2.91,0.03,0
[xixi0],0.5,T2,3.50,0.07,0
[xixi0],0.6,T2,4.14,0.04,0
[xixi0],0.7,T2,4.39,0.04,0
[xixi0],0.8,T2,4.61,0.03,0
[xixi0],0.9,T2,4.70,0.03,0
[xixi0],1.0,T2,4.62,0.04,0
[xixi0],0.2,T1,0.80,0.04,0
[xixi0],0.3,T1,1.15,0.04,0
[xixi0],0.4,T1,1.64,0.04,0
[xixi0],0.5,T1,2.01,0.08,0
[xixi0],0.6,T1,2.63,0.03,0
[xixi0],0.7,T1,3.02,0.03,0
[xixi0],0.8,T1,3.14,0.10,0
[xixi0],0.9,T1,3.30,0.08,0
[xixi0],1.0,T1,3.63,0.06,0
[0xi1],0.1,Lambda,3.64,0.06,0
[0xi1],0.2,Lambda,3.50,0.06,0
[0xi1],0.3,Lambda,3.29,0.06,0
[0xi1],0.4,Lambda,3.09,0.06,0
[0xi1],0.5,Lambda,2.89,0.09,0
[0xi1],0.2,Pi,4.62,0.04,0
[0xi1],0.4,Pi,4.42,0.06,0
[0xi1],0.6,Pi,4.16,0.08,0
[0xi1],0.8,Pi,3.79,0.03,0
''' ),
    'stassis1983_table2.csv' : ( *STASSIS, '''\
# Stassis et al., Phys. Rev. B 27 (1983) 3303, Table II (p. 3306): atomic
# force constants (dyn/cm) of an eight-neighbour Born-von Karman fit to the
# phonons of Table I, with four axially symmetric constraints, and the
# elastic constants of the fit (10^12 dyn/cm^2, no errors printed). The
# first constraint is printed 8(5ZZ)=9(5YY)-5YX: it is 8(5ZZ)=9(5YY)-5XX,
# which the printed values obey (-862.4 against -862.6). Neighbours 1 to 8
# are at (110), (200), (211), (220), (310), (222), (321) and (400), in
# units of a/2. Columns: constant, value, error, units, unsure.
constant,value,err,units,unsure
1XX,3865.4,67,dyn/cm,0
1ZZ,-19.9,120.3,dyn/cm,0
1XY,3918.6,117.6,dyn/cm,0
2XX,-1043.2,109.7,dyn/cm,0
2YY,71.6,66,dyn/cm,0
3XX,327.0,77.3,dyn/cm,0
3YY,-68.6,42.8,dyn/cm,0
3YZ,169.3,57.1,dyn/cm,0
3XZ,124.0,24.3,dyn/cm,0
4XX,76.3,35.0,dyn/cm,0
4ZZ,105.7,56.5,dyn/cm,0
4XY,-210.6,122.5,dyn/cm,0
5XX,-30.2,66.6,dyn/cm,0
5YY,-99.2,34.1,dyn/cm,0
5ZZ,-107.8,43.2,dyn/cm,0
5XY,25.9,33.3,dyn/cm,0
6XX,34.2,29.1,dyn/cm,0
6YZ,89.1,64.9,dyn/cm,0
7XX,-52.7,32.1,dyn/cm,0
7YY,104.4,37.4,dyn/cm,0
7ZZ,14.3,20.1,dyn/cm,0
7YZ,-4.7,8.3,dyn/cm,0
7XZ,-7.0,12.5,dyn/cm,0
7XY,-14.0,18.6,dyn/cm,0
8XX,-25.0,104.3,dyn/cm,0
8YY,-42.6,63.8,dyn/cm,0
c11,0.27801,,1e12 dyn/cm^2,0
c44,0.16304,,1e12 dyn/cm^2,0
c12,0.18225,,1e12 dyn/cm^2,0
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Ca_sg225.ncmat' )
    fetch.cod_cif( p, 9011033, note = 'Bernstein and Smith 1959, 26C, used' )
    fetch.cod_cif( p, 9008464, note = ( 'Wyckoff 1963, cited by the old '
                                        'file, no temperature' ) )
    fetch.cod_cif( p, 9012731, note = 'Schottmiller et al. 1958, 25C' )
    fetch.mp_cif( p, 45, note = 'DFT' )
    fetch.mp_phonon_dos( p, 45, note = ( 'DFT (VASP, pheasy), at its relaxed '
                                         'cell' ) )
    fetch.janaf( p, 'Ca-002', note = 'Cp of crystalline alpha-Ca (fcc)' )
    fetch.exfor( p, [ '30467002', '23531002' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
