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
# structures compared (Ruh and Corfield 1970 for the cell), the phonons of
# phonondb (positions and uij) and of the Materials Project, and measured
# total cross sections of Hf metal (for the absorption), and the heat
# capacities and entropies measured by Zhou et al. (2011) from the ThermoML
# archive of NIST TRC, and writes the values of the heat capacity and
# entropy tables of Todd (1953). NIST-JANAF has no table of HfO2.

from ncdataprep import fetch

# Tables of publications, transcribed (all rows of HfO2, digits as
# printed).

TODD = ( '10.1021/ja01108a520', 'S. S. Todd, J. Am. Chem. Soc. 75 (1953)'
         ' 3035' )
TODD_SAMPLE = '''\
# Sample (p. 3035): HfO2 from the Bureau of Mines, Albany, Oregon, 339.96 g,
# with 1.66% ZrO2 and 0.37% other impurities. Results corrected for the
# ZrO2 content with the data of Kelley (0.09 to 0.99% of Cp, p. 3036).
# Adiabatic calorimetry. Defined calorie: 1 cal = 4.1840 absolute joules.
# Mol. wt. 210.60 (1951 atomic weights).
'''
TABLES = {
    'todd1953_table1_hfo2.csv' : ( *TODD, '''\
# S. S. Todd, J. Am. Chem. Soc. 75 (1953) 3035, Table I (p. 3036), block
# HfO2: measured heat capacity Cp (cal/(deg mol) of HfO2) from 52.47 to
# 296.34 K, and the value at 298.16 K, printed in parentheses (from the
# smooth curve, parenthesised = 1). The block of HfCl4 is not used.
# unsure: 0 read without doubt.
''' + TODD_SAMPLE + '''\
T_K,Cp_cal_per_deg_mole,parenthesised,unsure
52.47,2.216,0,0
56.55,2.499,0,0
60.70,2.818,0,0
65.29,3.177,0,0
70.13,3.525,0,0
74.90,3.853,0,0
80.36,4.237,0,0
85.12,4.562,0,0
94.99,5.220,0,0
104.57,5.845,0,0
114.60,6.507,0,0
124.63,7.153,0,0
136.02,7.843,0,0
146.13,8.435,0,0
156.02,9.000,0,0
166.07,9.523,0,0
176.11,10.04,0,0
187.91,10.61,0,0
196.35,10.98,0,0
206.35,11.42,0,0
216.37,11.82,0,0
226.34,12.21,0,0
236.13,12.53,0,0
245.94,12.89,0,0
256.36,13.21,0,0
266.38,13.51,0,0
276.25,13.81,0,0
286.50,14.11,0,0
296.34,14.33,0,0
298.16,14.40,1,0
''' ),
    'todd1953_table2.csv' : ( *TODD, '''\
# S. S. Todd, J. Am. Chem. Soc. 75 (1953) 3035, Table II (p. 3036),
# column HfO2: entropy at 298.16 K (cal/(deg mol) of HfO2), the part from
# 0 to 51 K extrapolated with D(266/T) + E(479/T) + E(794/T) (Debye and
# Einstein functions, p. 3036, which fit the measured Cp within 1.0% up to
# 200 K and 3.2% up to 298.16 K), and the measured part from 51 to 298.16
# K (Simpson integration of Cp against log T). The column of HfCl4 is not
# used. unsure: 0 read without doubt.
''' + TODD_SAMPLE + '''\
row,HfO2_cal_per_deg_mole,HfO2_uncertainty,unsure
0-51 K (extrap.),0.89,,0
51-298.16 K (meas.),13.29,,0
S298.16,14.18,0.10,0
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
    fetch.upstream_ncmat( p, 'HfO2_sg14_HafniumOxide.ncmat' )
    fetch.cod_cif( p, 9013470, note = ( 'Ruh and Corfield 1970, single '
                                        'crystal, cell used' ) )
    fetch.cod_cif( p, 1528988, note = ( 'cited by the old file, positions '
                                        'used' ) )
    fetch.cod_cif( p, 4001331, note = ( 'Henderson et al. 2007, compared '
                                        'only' ) )
    fetch.mp_cif( p, 352, note = 'DFT' )
    fetch.phonondb( p, 352, 'cf4daeab-4022-461b-927b-d8a2b08666d9',
                    note = 'positions and uij used' )
    fetch.mp_phonon_dos( p, 352, note = 'total phonon DOS' )
    fetch.exfor( p, [ '11635007', '12083004' ], note = (
        'Joki et al. 1961 and Moore 1961, natural Hf metal' ) )
    fetch.thermoml( p, '10.1016/j.jct.2011.02.002', 'zhou2011_thermoml.json',
                    'Zhou et al., J. Chem. Thermodyn. 43 (2011) 970,'
                    ' monoclinic HfO2 (99.95%, purity stated by the'
                    ' supplier), relaxation calorimetry (PPMS): data set 1'
                    ' the measured Cp (59 points, 1.92 to 302.51 K), 2 to 4'
                    ' the smoothed Cp, enthalpy and entropy (2 to 298.15 K),'
                    ' per mol of HfO2, with expanded uncertainties (95%)'
                    ' evaluated by NIST TRC.' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
