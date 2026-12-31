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
# structures compared, the total cross sections of EXFOR shown in the
# README, and the values transcribed from tables of publications (heat
# capacity of Jennings et al. 1960, electronic heat capacity coefficient and
# Debye temperature of Tsang et al. 1985). NIST-JANAF has no Y, and the
# Materials Project no phonons of Y. input/materialsproject.md (search
# across materials) is kept, as is mp-112.cif when no Materials Project API
# key is set.

import os

from ncdataprep import fetch

JENNINGS = ( '10.1063/1.1731516', (
    'L. D. Jennings, R. E. Miller and F. H. Spedding, J. Chem. Phys. 33'
    ' (1960) 1849' ) )
TSANG = ( '10.1103/PhysRevB.31.235', (
    'T.-W. E. Tsang, K. A. Gschneidner, F. A. Schmidt and D. K. Thome, Phys.'
    ' Rev. B 31 (1985) 235, erratum Phys. Rev. B 31 (1985) 6095' ) )

# Tables of publications, transcribed (all rows, digits as printed).

TABLES = {
    'jennings1960_table1.csv' : ( *JENNINGS, '''\
# Jennings, Miller and Spedding, J. Chem. Phys. 33 (1960) 1849, Table I (p.
# 1850): smoothed thermodynamic functions of yttrium, J/(K g-atom), from
# smooth curves through the measured points (not printed, deposited as ADI
# Document No. 6320), extrapolated below about 13 K, corrected for 0.44% Ta
# and 0.97% yttrium oxyfluoride (net 0 to 0.6% of Cp, the oxyfluoride
# estimated). Sample: 214.79 g, up to about 0.5% of Dy, Gd, Ca, Mg and Cr
# (not corrected). Stated (p. 1851): Cp error not above about 0.3% above 30
# K, precision 2% at 15 K, 0.3% at 20 K and 350 K, entropy at room
# temperature within 0.25 J/(K g-atom). The abstract gives the Debye
# temperature reproducing the lattice entropy near room temperature, 213.7
# K, and gamma = 85e-4 J/(K^2 g-atom), chosen so that the lattice curves of
# La, Lu and Y coincide (not measured at low temperatures). The printed
# -(F-H0)/T at 200 K (17.057) and 300 K (24.640) are not S - (H-H0)/T
# (17.047 and 24.600): suspected misprints.
T_K,Cp,S,H_H0_over_T,minus_F_H0_over_T
5,0.06,0.064,0.026,0.038
10,0.23,0.150,0.081,0.069
15,0.79,0.322,0.197,0.125
20,1.89,0.693,0.476,0.217
30,5.29,2.063,1.479,0.584
40,8.95,4.121,2.892,1.229
50,12.19,6.478,4.439,2.039
60,14.80,8.953,5.965,2.988
70,16.84,11.398,7.379,4.019
80,18.43,13.757,8.664,5.093
90,19.71,16.006,9.822,6.184
100,20.71,18.136,10.862,7.274
120,22.14,22.054,12.631,9.423
140,23.17,25.541,14.065,11.476
160,23.98,28.686,15.255,13.431
180,24.63,31.547,16.259,15.288
200,25.10,34.169,17.122,17.057
220,25.46,36.577,17.862,18.715
240,25.78,38.805,18.508,20.297
260,26.05,40.880,19.079,21.801
273.15,26.24,42.169,19.422,22.747
280,26.31,42.820,19.587,23.233
298.15,26.52,44.476,20.005,24.471
300,26.54,44.643,20.043,24.640
320,26.74,46.362,20.455,25.907
340,26.92,47.989,20.830,27.159
''' ),
    'tsang1985_table7.csv' : ( *TSANG, '''\
# Tsang, Gschneidner, Schmidt and Thome, Phys. Rev. B 31 (1985) 235, Table
# VII (p. 239): electronic heat capacity coefficient gamma (mJ/(K^2 mol))
# and Debye temperature at 0 K (K) of electrotransport purified yttrium
# (this study, fit C/T = gamma + beta T^2, 1 to 20 K), then the other
# results listed there (reference numbers of the publication, a: from
# elastic constants, b: from neutron scattering). Estimated error limit of
# the intrinsic values +-2% (p. 243). Electron-phonon coupling (p. 242):
# the recommended enhancement factors of yttrium are lambda_total = 0.74
# and lambda_spin = 0.44, with lambda_e-ph = 0.30 (gamma = gamma_0 (1 +
# lambda_total)).
block,gamma_mJ_per_K2_mol,theta_D_K,reference
this study,7.878+-0.004,244.4+-0.5,this study
other,8.2+-0.1,248+-3,23
other,8.75+-1,276,24
other,9.4,232,25
other,10.5,330,26
other,10,235,27
other,10.2,300+-10,15
other,,258 (a),28
other,,245 (b),29
''' ),
}

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
               terms = 'publication-values', doi = doi,
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    if 'materialsproject.md' in p.old:
        p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Y_sg194.ncmat' )
    fetch.cod_cif( p, 9008521, note = ( 'Wyckoff 1963 (AMCSD 0011199), '
                                        'cited by the file' ) )
    fetch.cod_cif( p, 9010984, note = ( 'Spedding et al. 1956, structure of '
                                        'the file' ) )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        fetch.mp_cif( p, 112, note = 'DFT' )
    elif 'mp-112.cif' in p.old:
        p.entries['mp-112.cif'] = p.old['mp-112.cif']
    fetch.exfor( p, [ '11886007', '21842022', '11788005', '11634004' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
