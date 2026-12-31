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
# structures compared, the structure of the Materials Project, the data
# file with the VDOS curves of Noguere et al. 2020 at 300K (ncrystal-extra),
# total cross sections of UO2 and U from EXFOR (see README.md), and the
# tables of publications used (transcribed). input/materialsproject.md is
# kept.

from ncdataprep import fetch

EXFOR = [ '30168002', '20161004', '30636004', '30636002' ]
extra = ( 'https://raw.githubusercontent.com/mctools/ncrystal-extra/HEAD/'
          'data/validated/' )
fn300 = 'UO2_sg225_UraniumOxide_vdos300K.ncmat'

# Tables of publications, transcribed (digits as printed): file name:
# (DOI, publication, note, text).
TABLES = {
    'butt1993_table1_uo2.csv' : ( '10.1107/S0108767392006974', (
        'N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993)'
        ' 171' ), 'values transcribed from the table', '''\
# Butt, Bashir and Khan, Acta Cryst. A49 (1993) 171, Table 1 (p. 172), row
# UO2: recommended temperature factors B (Aa^2) at room temperature (293 K)
# of the cation (U), the anion (O), their mass weighted mean, and the Debye
# temperature (K) from it, with esd in the last digits. Combined from all
# diffraction data of the sources (with and without correction for thermal
# diffuse scattering, p. 171), as means weighted by 1/sigma^2 (p. 174): [3]
# Ahmed, Beg, Butt, Khan and Aslam 1977 (J. Nucl. Mater. 68, 365), [45]
# Faber and Lander 1976 (Phys. Rev. B 14, 1151), [103] Rouse, Willis and
# Pryor 1968 (Acta Cryst. B24, 117).
quantity,value,esd
B+ (U),0.22,0.01
B- (O),0.43,0.01
B mean,0.25,0.01
Theta_K,400,8
''' ),
    'fink1982_298K.csv' : ( '10.2172/7086620', (
        'J. K. Fink, Tables of thermodynamic and transport properties of'
        ' UO2, Argonne National Laboratory report ANL-CEN-RSD-82-3 (1982)' ),
        'values transcribed from the table (first row)', '''\
# J. K. Fink, ANL-CEN-RSD-82-3 (1982), "Thermodynamic properties of solid
# uranium dioxide" in SI units, p. 1 of the tables, row 298 K:
# Cp and Cv (J/(K mol UO2)), density (kg/m3), volume expansion coefficient
# alphaP (1/K) and isothermal compressibility betaT (1/Pa), as printed (D
# exponents written as e). Calculated from the recommended equations of
# Fink et al. (an evaluation of measurements), no new measurements.
T_K,Cp_J_per_K_mol,Cv_J_per_K_mol,density_kg_per_m3,alphaP_per_K,betaT_per_Pa
298,6.3597e+01,6.2899e+01,1.0970e+04,2.1711e-05,4.9532e-12
''' ) }

def tables( p ):
    for fn, ( doi, origin, note, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values', note = note ).write_text( text )

def main():
    p = fetch.Provenance()
    # Written by a search across materials, kept as it is.
    p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'UO2_sg225_UraniumDioxide.ncmat' )
    fetch.cod_cif( p, 9009049, note = 'Wyckoff 1963 (AMCSD 0011728), cited' )
    fetch.cod_cif( p, 1541665, note = 'UO2, compared' )
    fetch.cod_cif( p, 2310001, note = 'UO2, compared' )
    fetch.mp_cif( p, 1597, note = 'DFT' )
    p.add( fn300, origin = ( 'ncrystal-extra: data file with the VDOS curves '
                             'of Noguere et al. 2020 at 300K' ),
           url = extra + fn300, terms = 'Apache-2.0',
           licence_stated_at = 'https://github.com/mctools/ncrystal-extra'
          ).write_bytes( fetch.download( extra + fn300 ) )
    fetch.exfor( p, EXFOR )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
