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
# structures compared (Hill 1985 used), the phonons of phonondb (uij) and
# of the Materials Project, the NIST-JANAF table of yellow PbO, and the
# values transcribed from tables of publications.

from ncdataprep import fetch

# Tables of publications, transcribed (all rows needed, digits as printed).

king = ( '10.1021/ja01543a014', 'E. G. King, J. Am. Chem. Soc. 80 (1958)'
         ' 2400' )

TABLES = {
    'king1958_table1_yellow.csv' : ( *king, '''\
# E. G. King, J. Am. Chem. Soc. 80 (1958) 2400, Table I (p. 2400), yellow
# PbO (rhombic): heat capacity Cp (cal/(K mol), per mol of PbO, M =
# 223.21) measured by adiabatic calorimetry at temperatures T (K), in the
# order printed. Defined calorie: 1 cal = 4.1840 J (p. 2400). Sample:
# 487.04 g made from lead carbonate, quenched from 725 C, 92.84% Pb (theory
# 92.83%). The value at 298.15 K, printed in brackets (10.95), is not a
# measured point and is left out. No uncertainty of Cp is printed.
T_K,Cp_cal_per_K_mol
54.13,4.353
58.39,4.590
62.59,4.806
66.82,5.041
71.12,5.260
75.57,5.472
81.03,5.734
85.21,5.924
94.91,6.363
105.01,6.793
114.74,7.184
124.80,7.568
135.95,7.958
145.71,8.292
155.95,8.599
165.87,8.868
176.28,9.118
185.83,9.337
196.21,9.547
206.23,9.747
216.48,9.915
226.22,10.08
236.04,10.24
245.94,10.37
256.39,10.50
266.26,10.61
276.22,10.72
286.42,10.82
296.11,10.94
''' ),
    'king1958_table2_yellow.csv' : ( *king, '''\
# E. G. King, J. Am. Chem. Soc. 80 (1958) 2400, Table II (p. 2401), row
# PbO (yellow): entropies (cal/(K mol), per mol of PbO, 1 cal = 4.1840 J).
# S51 extrapolated below 51 K with the function D(145/T) + E(473/T),
# fitted to the measurements from 51 to 250 K within 1.0% (p. 2401),
# S298.15 - S51 from the measurements (the header prints 298.51), and
# S298.15 with its uncertainty.
quantity,value,err
S51 (extrap.),2.78,
S298.15 - S51 (meas.),13.33,
S298.15,16.1,0.2
''' ) }

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'PbO-beta_sg57_Massicot.ncmat' )
    fetch.cod_cif( p, 9007710, note = ( 'Hill 1985, neutron powder, '
                                        'structure used' ) )
    fetch.cod_cif( p, 2311040, note = 'Kay 1961, cited by the old file' )
    fetch.cod_cif( p, 2310433, note = 'Leciejewicz 1961, compared only' )
    fetch.mp_cif( p, 20878, note = 'DFT' )
    fetch.phonondb( p, 20878, 'b6ebd37d-2db1-4e84-bd23-a7ac956f39ad',
                    note = 'uij used' )
    fetch.mp_phonon_dos( p, 20878, note = 'total phonon DOS' )
    fetch.janaf( p, 'O-006', note = 'yellow PbO (massicot)' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
