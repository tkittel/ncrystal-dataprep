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
# structures compared (Boher et al. 1985 used), the phonons of phonondb
# (VDOS curves and uij: the Materials Project has no phonons of mp-19921),
# the NIST-JANAF table of red PbO, and the values transcribed from tables
# of publications. EXFOR has no thermal cross sections of PbO (see
# README.md).

from ncdataprep import fetch

# Tables of publications, transcribed (all rows needed, digits as printed).

king = ( '10.1021/ja01543a014', 'E. G. King, J. Am. Chem. Soc. 80 (1958)'
         ' 2400' )

TABLES = {
    'king1958_table1_red.csv' : ( *king, '''\
# E. G. King, J. Am. Chem. Soc. 80 (1958) 2400, Table I (p. 2400), red PbO
# (tetragonal): heat capacity Cp (cal/(K mol), per mol of PbO, M = 223.21)
# measured by adiabatic calorimetry at temperatures T (K), in the order
# printed. Defined calorie: 1 cal = 4.1840 J (p. 2400). Sample: 407.98 g
# made by heating PbO2 in vacuo, 92.69% Pb (theory 92.83%), with a small
# amount of the yellow form seen by X-ray diffraction. The value at 298.15
# K, printed in brackets (10.95), is not a measured point and is left out.
# No uncertainty of Cp is printed.
T_K,Cp_cal_per_K_mol
53.40,4.095
58.07,4.354
62.71,4.608
67.26,4.851
71.67,5.088
76.13,5.311
81.30,5.559
85.97,5.777
94.64,6.179
104.71,6.627
114.78,7.039
124.89,7.440
135.91,7.841
145.79,8.183
155.84,8.494
165.83,8.773
176.34,9.039
186.35,9.283
195.99,9.479
206.38,9.702
216.27,9.878
226.09,10.05
236.73,10.21
245.91,10.32
256.39,10.47
266.62,10.60
276.58,10.71
286.79,10.82
296.27,10.94
''' ),
    'king1958_table2_red.csv' : ( *king, '''\
# E. G. King, J. Am. Chem. Soc. 80 (1958) 2400, Table II (p. 2401), row
# PbO (red): entropies (cal/(K mol), per mol of PbO, 1 cal = 4.1840 J). S51
# extrapolated below 51 K with the function D(156/T) + E(481/T), fitted to
# the measurements from 51 to 250 K within 1.3% (p. 2401), S298.15 - S51
# from the measurements (the header prints 298.51), and S298.15 with its
# uncertainty.
quantity,value,err
S51 (extrap.),2.48,
S298.15 - S51 (meas.),13.11,
S298.15,15.6,0.2
''' ) }

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'PbO-alpha_sg129_Litharge.ncmat' )
    fetch.cod_cif( p, 9012701, note = ( 'Boher et al. 1985, 295K, X-ray '
                                        'powder, structure used' ) )
    fetch.cod_cif( p, 9012700, note = ( 'Boher et al. 1985, 295K, powder, '
                                        'compared' ) )
    fetch.cod_cif( p, 9012697, note = ( 'Boher et al. 1985, 300K, neutron, '
                                        'in Cmma, displacements compared' ) )
    fetch.cod_cif( p, 2310434, note = ( 'Leciejewicz 1961, cited by the old '
                                        'file' ) )
    fetch.mp_cif( p, 19921, note = 'DFT' )
    fetch.phonondb( p, 19921, 'f4723f6f-8050-49d9-909c-68196ed68b1b',
                    note = 'VDOS curves and uij' )
    fetch.janaf( p, 'O-005', note = 'red PbO (litharge)' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
