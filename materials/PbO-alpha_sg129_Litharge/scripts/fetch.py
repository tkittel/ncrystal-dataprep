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

boher = ( '10.1016/0022-4596(85)90197-5', 'P. Boher, P. Garnier, J. R.'
          ' Gavarri and A. W. Hewat, J. Solid State Chem. 57 (1985) 343' )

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
''' ),
    'boher1985_table2_neutron.csv' : ( *boher, '''\
# P. Boher, P. Garnier, J. R. Gavarri and A. W. Hewat, J. Solid State
# Chem. 57 (1985) 343, Tableau II (p. 346): neutron powder refinements of
# alpha-PbO (ILL D1A, 1.909 Aa) in Cmma (Pb 4g, O 4a, a and b along the
# diagonals of the tetragonal cell) at 2, 30, 77 and 300 K: a, b, c (Aa), V
# (Aa^3), z(Pb), B11 (= B22, constrained) and B33 of Pb and O (Aa^2),
# profile parameters U, V, W and R factors (%), with the errors printed
# (decimal commas as points). Counting time halved at 30 and 77 K. At 300 K
# the group is P4/nmm (constraints imposed in Cmma). R(profil) from 47
# reflections (a residue of beta-PbO removed).
quantity,2 K,sd_2K,30 K (a),sd_30K,77 K (a),sd_77K,300 K (b),sd_300K,unsure
a (A),5.6124,0.0004,5.6112,0.0008,5.6118,0.0008,5.6253,0.0001,0
b (A),5.6089,0.0004,5.6091,0.0008,5.6114,0.0003,5.6253,0.0001,0
c (A),4.9924,0.0001,4.9935,0.0001,4.9988,0.0001,5.0259,0.0001,0
V (A^3),157.16,0.01,157.16,0.01,157.41,0.01,159.04,0.01,0
z(Pb),0.2358,0.0003,0.2360,0.0005,0.2358,0.0002,0.2345,0.0002,0
Pb B11,0.72,0.05,0.61,0.06,0.82,0.04,1.48,0.04,0
Pb B33,0.24,0.06,0.28,0.09,0.45,0.05,1.42,0.05,0
O B11,1.05,0.07,0.88,0.11,1.07,0.06,1.45,0.05,0
O B33,0.89,0.11,0.78,0.14,1.10,0.09,2.70,0.10,0
U,1848,60,1877,78,1827,48,1802,43,0
V,-4479,141,-4587,185,-4472,112,-4541,96,0
W,3877,74,3983,95,3856,58,3828,48,0
R(profil) (%) (c),11.34,,11.80,,11.97,,9.64,,0
R(nucleaire) (%),6.01,,5.42,,5.56,,3.25,,0
''' ),
    'boher1985_table1_xray.csv' : ( *boher, '''\
# P. Boher, P. Garnier, J. R. Gavarri and A. W. Hewat, J. Solid State
# Chem. 57 (1985) 343, Tableau I (p. 345): X-ray powder refinements of
# alpha-PbO in P4/nmm: a, c (Aa) with errors, number of independent data,
# z(Pb), the isotropic B of O and Pb (Aa^2, fixed, not refined, p. 345, O
# printed above Pb) and R_x (%). "295 four" was measured in the furnace,
# "295 cryostat" in the cryostat. Footnote b: refined without the
# orthorhombic distortion (below 200 K).
T_K,a,a_sd,c,c_sd,n_independent,z_Pb,z_sd,B_O,B_Pb,R_x,footnote,unsure
77.6,3.9645,0.0008,4.9956,0.0008,22,0.2368,0.0006,0.6,0.4,4.4,b,0
182,3.9634,0.0008,5.0088,0.0008,20,0.2364,0.0006,0.9,0.6,4.3,b,0
295 cryostat,3.9744,0.0005,5.0220,0.0005,21,0.2351,0.0006,1.2,0.8,3.3,,0
295 four,3.9744,0.0005,5.0219,0.0005,23,0.2356,0.0008,1.2,0.8,2.9,,0
473,3.9854,0.0005,5.0435,0.0005,23,0.2355,0.0008,1.4,1.0,3.6,,0
673,3.9998,0.0005,5.0654,0.0005,22,0.2342,0.0008,1.6,1.2,4.1,,0
723,4.0039,0.0005,5.0712,0.0005,21,0.2336,0.0008,1.7,1.3,3.2,,0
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
