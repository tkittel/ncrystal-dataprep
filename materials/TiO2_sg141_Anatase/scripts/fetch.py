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
# structures compared (Horn et al. 1972 used), the phonons of phonondb and the
# force constants of the Materials Project (VDOS curves and uij), the
# NIST-JANAF table of anatase, and the values transcribed from tables of
# Shomate 1947 (measured heat capacity and entropy), Howard et al. 1991,
# Burdett et al. 1987 and Horn et al. 1972 (measured displacements).

from ncdataprep import fetch

# Tables of publications, transcribed (all rows needed, digits as printed).

SHOMATE = ( '10.1021/ja01194a008', 'C. H. Shomate, J. Am. Chem. Soc. 69'
            ' (1947) 218' )
SHOMATE_SAMPLE = '''\
# Sample (p. 218): anatase precipitated from a solution of titanium metal,
# heated for a day at 400C and at 550C in vacuo, 99.3% TiO2 (water under
# 0.3%), -60 mesh powder, 82.29 g, very hygroscopic. Results corrected for
# 0.3% water, weights to vacuum. Mol. wt. 79.90. Defined calorie: 1 cal =
# 4.1833 international joules (p. 218, after Mueller and Rossini 1944), the
# unit that King, J. Phys. Chem. 59 (1955) 218 gives as 4.1840 absolute
# joules. Maximum precision uncertainty 0.3% (p. 219).
'''

TABLES = {
    'shomate1947_table1_anatase.csv' : ( *SHOMATE, '''\
# Shomate, J. Am. Chem. Soc. 69 (1947) 218, Table I (p. 218), anatase
# columns: heat capacity Cp (cal per mol of TiO2 and K, "cal./deg.") at T
# (K, scale not stated), adiabatic calorimetry, 52 to 298 K. The last row,
# printed in parentheses, is read from a smooth curve through the points
# (not measured), marked smooth=1.
''' + SHOMATE_SAMPLE + '''\
T_K,Cp_cal_per_K_mol,smooth
52.5,1.345,0
56.2,1.598,0
60.1,1.870,0
63.9,2.108,0
68.7,2.416,0
72.9,2.703,0
77.2,2.995,0
84.8,3.517,0
95.2,4.259,0
104.5,4.894,0
115.2,5.587,0
125.3,6.210,0
134.9,6.775,0
145.7,7.374,0
155.5,7.914,0
165.6,8.436,0
175.6,8.942,0
185.6,9.378,0
195.9,9.827,0
205.8,10.25,0
216.3,10.68,0
226.3,11.00,0
235.8,11.35,0
246.2,11.65,0
256.1,11.97,0
266.3,12.30,0
276.5,12.62,0
286.0,12.88,0
295.8,13.17,0
298.16,13.22,1
''' ),
    'shomate1947_table2_anatase.csv' : ( *SHOMATE, '''\
# Shomate, J. Am. Chem. Soc. 69 (1947) 218, Table II (p. 219), anatase
# column: entropy (cal per mol of TiO2 and K, "E.U./mole") from 0 to 52.00 K
# (extrapolated with the function D(343/T) + E(497/T) + E(950/T) of p. 219,
# D and E Debye and Einstein functions, which fits all measured points
# within 0.8%), from 52.00 to 298.16 K (from the measured points), and the
# sum S(298.16 K) with its uncertainty.
''' + SHOMATE_SAMPLE + '''\
part,S_cal_per_K_mol,err_cal_per_K_mol
0-52.00K extrapolated,0.50,
52.00-298.16K measured,11.43,
S298.16,11.93,0.07
''' ),
    'howard1991_table4.csv' : ( '10.1107/S010876819100335X', 'C. J. Howard,'
                                ' T. M. Sabine, F. Dickson, Acta Cryst. B 47'
                                ' (1991) 462', '''\
# Howard, Sabine and Dickson, Acta Cryst. B 47 (1991) 462, Table 4 (p. 466),
# column "Powder, present work": anisotropic displacements (1e-3 Aa^2) of
# anatase at room temperature (295 K in Table 5), Rietveld refinement of
# neutron powder diffraction, in the setting of the publication (origin at
# -4m2, O at 0,0,z). U22 = U11 for Ti, off-diagonal terms 0 by symmetry.
# The columns of Burdett et al. and Horn et al. of the table are left out
# (taken from their own publications).
site,U11,U11_err,U22,U22_err,U33,U33_err
Ti,5.2,0.3,5.2,0.3,7.0,0.4
O,11.7,0.4,2.7,0.3,7.2,0.3
''' ),
    'burdett1987_table2_anatase.csv' : ( '10.1021/ja00246a021', 'J. K.'
                                         ' Burdett et al., J. Am. Chem. Soc.'
                                         ' 109 (1987) 3639', '''\
# Burdett, Hughbanks, Miller, Richardson and Smith, J. Am. Chem. Soc. 109
# (1987) 3639, Table II(b) (p. 3641): anisotropic displacements (1e-3 Aa^2)
# of anatase at 295 and 15 K, Rietveld refinement of neutron time-of-flight
# powder diffraction, in the setting of the publication (O at 0,1/4,z, U11
# and U22 of O swapped against Howard et al. 1991, Table 4 footnote).
# Ti is constrained isotropic (U11 = U22 = U33, printed once), inadvertently
# as Howard et al. 1991 note (Table 4 footnote). Off-diagonal terms 0.
T_K,site,U11,U11_err,U22,U22_err,U33,U33_err
295,Ti,3.8,0.2,3.8,0.2,3.8,0.2
295,O,4.3,0.2,11.0,0.3,5.8,0.1
15,Ti,0.9,0.1,0.9,0.1,0.9,0.1
15,O,2.3,0.1,4.8,0.2,3.3,0.1
''' ),
    'horn1972_table2.csv' : ( '10.1524/zkri.1972.136.3-4.273', 'M. Horn,'
                              ' C. F. Schwerdtfeger, E. P. Meagher, Z.'
                              ' Kristallogr. 136 (1972) 273', '''\
# Horn, Schwerdtfeger and Meagher, Z. Kristallogr. 136 (1972) 273, Table 2
# (p. 276): O parameter z and isotropic equivalents B (Aa^2) of the
# anisotropic temperature factors of O and Ti, X-ray diffraction on a natural
# single crystal (Binntal, Wallis, Switzerland) at T (C, accurate to 5 C,
# p. 275). The first row of the table (Cromer and Herrington 1955, room
# temperature) is left out.
T_C,z,z_err,B_O,B_O_err,B_Ti,B_Ti_err
25,0.2081,0.0002,0.613,0.090,0.390,0.063
300,0.2079,0.0002,0.951,0.090,0.636,0.058
600,0.2078,0.0002,1.483,0.101,1.030,0.060
800,0.2076,0.0003,1.870,0.137,1.323,0.078
''' ) }

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'TiO2_sg141_Anatase.ncmat' )
    fetch.cod_cif( p, 9008213, note = ( 'Horn et al. 1972, 25C, structure '
                                        'used' ) )
    fetch.cod_cif( p, 9015929, note = ( 'Howard et al. 1991, neutron, '
                                        'displacements compared (the uij '
                                        'columns are mixed up)' ) )
    fetch.cod_cif( p, 5000223, note = 'Horn et al. 1972, 300C, compared' )
    fetch.cod_cif( p, 7206075, note = 'Rezaee et al. 2011, compared' )
    fetch.mp_cif( p, 390, note = 'DFT' )
    fetch.mp_force_constants( p, 390, note = ( 'DFT (VASP, pheasy), at its '
                                               'relaxed cell' ) )
    fetch.mp_born( p, 390 )
    fetch.phonondb( p, 390, 'a241b2c3-70d6-4e0a-9230-952b44c6acf1',
                    note = 'compared' )
    fetch.janaf( p, 'O-042', note = 'anatase' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
