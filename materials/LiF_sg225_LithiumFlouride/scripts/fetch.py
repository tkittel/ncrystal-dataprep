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
# NIST-JANAF tables, total cross sections from EXFOR, and the tables of
# publications used (transcribed).

from ncdataprep import fetch

# Tables of publications, transcribed (all rows needed, digits as printed):
# file name: (DOI, publication, text).
TABLES = {
    'howard1974_text.csv' : ( '10.1107/S0567739474000623', (
        'C. J. Howard and R. G. Khadake, Acta Cryst. A30 (1974) 296' ), '''\
# C. J. Howard and R. G. Khadake, Acta Cryst. A30 (1974) 296,
# https://doi.org/10.1107/S0567739474000623, values in the text (p. 296, right
# column, also in the abstract): isotropic thermal parameters B (Aa^2) of
# LiF from X-ray diffraction (Mo Ka, 285 reflections up to theta = 40 deg)
# on a sphere of radius 0.14 mm cut from a single crystal, very nearly free
# of extinction. Temperature not stated: taken as room temperature (293 K).
# No absorption or thermal diffuse scattering corrections (the latter
# lowers B). The paper gives no formula for B: the usual B = 8 pi^2 <u^2>,
# <u^2> the mean squared displacement along a direction. Fits with the
# scattering factors of Li+ and F- of International Tables (1968), R 0.003,
# preferred by the authors, and of Cromer and Waber (1965), R 0.012, "a
# relatively poor fit". Esd in the last digits in brackets.
# Columns: scattering factors, B_Li, B_F, R.
scattering_factors,B_Li,B_F,R
International Tables 1968,1.011(6),0.683(3),0.003
Cromer and Waber 1965,0.90(1),0.67(1),0.012
''' ),
    'butt1993_table1_lif.csv' : ( '10.1107/S0108767392006974', (
        'N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993)'
        ' 171' ), '''\
# Butt, Bashir and Khan, Acta Cryst. A49 (1993) 171, Table 1 (p. 172), row
# LiF: recommended temperature factors B (Aa^2) at room temperature (293 K)
# of the cation (Li), the anion (F), their mass weighted mean, and the Debye
# temperature (K) from it, with esd in the last digits. Combined from all
# diffraction data of the sources (with and without correction for thermal
# diffuse scattering, p. 171), as means weighted by 1/sigma^2 (p. 174): [60]
# Howard and Khadake 1974, [77] Martin and O'Connor 1978, [81] Merisalo and
# Inkinen 1966, [135] Witte and Woelfel 1958, [137] Zachariasen 1968.
quantity,value,esd
B+ (Li),1.05,0.01
B- (F),0.65,0.01
B mean,0.76,0.01
Theta_K,594,4
''' ),
    'lowndes1969_lif.csv' : ( '10.1098/rspa.1969.0021', (
        'R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969)'
        ' 473' ), '''\
# Lowndes and Martin, Proc. R. Soc. Lond. A 308 (1969) 473, LiF: static
# dielectric constant eps0 (Table 2, p. 481, capacitance of single
# crystals, accurate to better than 0.5%), transverse optic frequency
# omega0 (cm^-1) from the transmission minimum of thin evaporated films
# (Table 3, p. 482, uncertainty about 0.5%) and high frequency dielectric
# constant eps_inf (Table 6, p. 483, from the refractive indices of their
# Table 4, measured at 4 K and 290 K), at 2 K and 290 K.
T_K,eps0,omega_TO_invcm,eps_inf
2,8.50,318,1.93
290,9.00,305,1.93
''' ) }

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = ( 'values transcribed from the text' if 'text' in fn
                        else 'values transcribed from the table' )
               ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'LiF_sg225_LithiumFlouride.ncmat' )
    fetch.cod_cif( p, 9008667, note = ( 'Wyckoff 1963, cited by the old '
                                        'file, a=4.0173 agrees with no '
                                        'measurement' ) )
    fetch.cod_cif( p, 1010990, note = 'Ott 1926' )
    fetch.mp_cif( p, 1138, note = 'DFT' )
    fetch.phonondb( p, 1138, 'adb93835-7a78-4d2b-9817-ed2efcc0bbb4' )
    fetch.janaf( p, 'F-021', note = 'Cp of crystalline LiF, per mol of LiF' )
    fetch.exfor( p, [ '11139013', '11139015', '11139003', '11139014' ],
                 note = ( 'Havens and Rainwater 1946, LiF powder in Al, '
                          'from figures (by the EXFOR compiler)' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
