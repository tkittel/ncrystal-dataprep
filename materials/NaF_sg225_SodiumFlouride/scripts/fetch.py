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
# structures compared, the phonons of phonondb, the heat capacity from the
# NIST-JANAF tables, and the tables of publications used (transcribed).
# EXFOR has no total cross sections of NaF in the thermal range (see
# README.md).

from ncdataprep import fetch

# Tables of publications, transcribed (all rows needed, digits as printed):
# file name: (DOI, publication, note, text).
TABLES = {
    'howard1977_table3.csv' : ( '10.1107/S0567739477001922', (
        'C. J. Howard and R. D. G. Jones, Acta Cryst. A33 (1977) 776' ),
        'values transcribed from the table and the text', '''\
# C. J. Howard and R. D. G. Jones, Acta Cryst. A33 (1977) 776,
# https://doi.org/10.1107/S0567739477001922, Table 3 (p. 780): isotropic
# thermal parameters B (Aa^2, printed x1e3) of NaF from X-ray diffraction on
# a single crystal (Ag Ka and Mo Ka data refined together), all measurements
# at about 20 C (p. 778, taken as 293 K), lattice parameter 4.630 Aa (p.
# 778). Intensities corrected for first order thermal diffuse scattering
# (p. 778), Zachariasen extinction correction refined. One refinement per
# set of scattering factors (AM2, AM1, HF, PD, DS, HF0, see the paper): the
# authors find AM2, AM1 and HF acceptable (AM2 the best fit), PD, DS and HF0
# untenable (p. 781). Their result (abstract, pp. 780 and 783) is the mean
# Bbar = (B_Na + B_F)/2 = 0.905 +- 0.025 Aa^2, the error a 95% confidence
# limit which allows for the choice among AM2, AM1 and HF, while the
# difference (B_F - B_Na)/2 is not determined (zero not rejected with AM2).
# With a type II extinction correction and AM2 (p. 781): B_Na 0.911(5), B_F
# 0.912(5). B = 8 pi^2 <u^2>, <u^2> the mean squared displacement along a
# direction (F_c with exp(-B sin^2 theta / lambda^2), p. 778). Esd in the
# last digits in brackets. The row "Bbar" holds the result of the authors.
# Columns: scattering factors, scale, B_Na, B_F (x1e3), sum of w Delta^2.
scattering_factors,scale,B_Na,B_F,sum_wD2
AM2,1000(1),901(5),908(4),373
AM1,996(1),893(5),911(4),406
HF,1008(2),925(5),872(4),537
PD,1001(2),914(6),915(5),1105
DS,964(1),885(5),946(5),1415
HF0,993(2),891(7),853(7),4577
Bbar,,905(25),905(25),
''' ),
    'butt1993_table1_naf.csv' : ( '10.1107/S0108767392006974', (
        'N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993)'
        ' 171' ), 'values transcribed from the table', '''\
# Butt, Bashir and Khan, Acta Cryst. A49 (1993) 171, Table 1 (p. 172), row
# NaF: recommended temperature factors B (Aa^2) at room temperature (293 K)
# of the cation (Na), the anion (F), their mass weighted mean, and the Debye
# temperature (K) from it, with esd in the last digits. Combined from all
# diffraction data of the sources (with and without correction for thermal
# diffuse scattering, p. 171), as means weighted by 1/sigma^2 (p. 174): [59]
# Howard and Jones 1977, [80] Meisalo and Merisalo 1966, [93] Pathak and
# Trivedi 1974, [110] Sharma 1974.
quantity,value,esd
B+ (Na),0.91,0.01
B- (F),0.91,0.01
B mean,0.91,0.01
Theta_K,426,2
''' ),
    'sharma1975_text.csv' : ( '10.1107/S0567739475000307', (
        'V. C. Sharma, Acta Cryst. A31 (1975) 157, erratum to Acta Cryst.'
        ' A30 (1974) 299' ), 'values transcribed from the text', '''\
# V. C. Sharma, Acta Cryst. A30 (1974) 299, https://doi.org/10.1107/
# S0567739474000659, as corrected by the erratum Acta Cryst. A31 (1975)
# 157, https://doi.org/10.1107/S0567739475000307 (values in the text):
# isotropic temperature factors B (Aa^2) of Na and F in NaF from X-ray
# diffraction (Mo Ka, 61 independent reflections up to sin(theta) = 0.94)
# on a sphere (radius about 0.10 mm) ground from a single crystal at room
# temperature (not stated further, taken as 293 K), corrected for
# extinction (Zachariasen) and thermal diffuse scattering (Cooper and
# Rouse), R 0.0135 (1974, p. 300). The erratum replaces the B of 1974 (Na
# 0.860(10), F 0.880(50) Aa^2) and the rms displacements, now 0.184(2) and
# 0.186(5) Aa, sqrt(3 B/(8 pi^2)). Esd in the last digits in brackets.
element,B_AA2
Na,0.893(21)
F,0.912(54)
''' ),
    'lowndes1969_naf.csv' : ( '10.1098/rspa.1969.0021', (
        'R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969)'
        ' 473' ), 'values transcribed from Tables 2, 3 and 6', '''\
# Lowndes and Martin, Proc. R. Soc. Lond. A 308 (1969) 473, NaF: static
# dielectric constant eps0 (Table 2, p. 481, capacitance of single
# crystals, accurate to better than 0.5%), transverse optic frequency
# omega0 (cm^-1) from the transmission minimum of thin evaporated films
# (Table 3, p. 482, uncertainty about 0.5%) and high frequency dielectric
# constant eps_inf (Table 6, p. 483, from the refractive indices of their
# Table 4, measured at 4 K and 290 K), at 2 K and 290 K.
T_K,eps0,omega_TO_invcm,eps_inf
2,4.73,262,1.75
290,5.08,246.5,1.74
''' ),
    'birch1979_table1a.csv' : ( '10.1071/PH790463', (
        'J. A. Birch, J. G. Collins and G. K. White, Aust. J. Phys. 32'
        ' (1979) 463' ), 'values transcribed from the table', '''\
# J. A. Birch, J. G. Collins and G. K. White, Aust. J. Phys. 32 (1979)
# 463, Table 1(a) (p. 464): measured heat capacities Cp of NaF (single
# crystal from Harshaw, 40.78 g, addenda 10% of the total), mJ/(mol K) per
# mol of NaF, 2.3 to 20 K, in printed order (down the first, second and
# third column pairs). Scatter of the Debye temperatures below 0.5%, so of
# Cp below 1.5% (p. 465). Limiting Debye temperature 488(2) K (Table 2).
T_K,Cp_mJ_per_K_mol
2.308,0.413
2.636,0.615
2.750,0.705
2.975,0.893
3.084,0.996
3.614,1.588
3.850,1.922
3.966,2.106
4.090,2.280
4.215,2.504
4.342,2.742
4.470,2.957
5.193,4.605
5.530,5.60
6.330,8.46
6.352,8.56
6.653,9.64
6.718,10.06
6.858,10.87
7.506,14.27
7.718,15.44
7.934,16.59
8.185,18.02
8.412,20.05
8.639,21.59
8.886,23.36
9.329,27.09
9.851,31.76
10.106,34.17
10.196,35.40
10.432,37.52
10.641,39.59
11.510,51.5
11.702,53.0
12.219,61.7
12.395,63.4
12.590,66.7
13.029,74.1
13.144,77.0
13.378,81.6
13.620,85.8
13.769,88.9
14.175,98.2
14.433,102.4
14.688,107.8
14.806,110.3
15.234,121.1
15.754,136.3
16.012,143.9
16.019,145.0
16.574,162.2
18.494,230.0
18.798,243.5
19.112,254.8
19.419,266.9
19.733,280.9
20.05,296.7
''' ) }

def tables( p ):
    for fn, ( doi, origin, note, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values', note = note ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'NaF_sg225_SodiumFlouride.ncmat' )
    fetch.cod_cif( p, 9007457, note = ( 'Deshpande 1961 (via AMCSD), at '
                                        '29.6C, used' ) )
    fetch.cod_cif( p, 9008679, note = ( 'Wyckoff 1963, cited by the old '
                                        'file, a=4.62' ) )
    fetch.cod_cif( p, 1562978, note = ( 'Shirako et al. 2012, NaF at 300K '
                                        'with Uiso' ) )
    fetch.cod_cif( p, 1011141, note = 'Barth and Lunde 1927, villiaumite' )
    fetch.mp_cif( p, 682, note = 'DFT' )
    fetch.phonondb( p, 682, '5cd3f5f6-cf68-4b2e-a68c-260039764f96' )
    fetch.janaf( p, 'F-033', note = 'Cp of crystalline NaF, per mol of NaF' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
