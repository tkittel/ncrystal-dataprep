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
# structures compared (Gustafsson et al. 2001, neutron, cited by the file,
# and Cong et al. 2009, X-ray, both with anisotropic displacements), the
# phonons of phonondb (uij and the proposed VDOS curves), its files of
# 2018-04-17 (those of the VDOS curves of NCrystal 4.4.6, kept by the WMD
# group), measured total cross sections of Lu (EXFOR, from Lu2O3 samples
# with the O subtracted, and from Lu metal at cold neutron energies) to show
# where the 1/v absorption of NCrystal fails, the heat capacity measured
# by Cong et al. 2009 (values of the text), and the Young's modulus
# measured by Tian et al. 2015 (Table 3). NIST-JANAF has no table of
# Lu2SiO5, EXFOR no measurements of it, and the Materials Project no phonon
# DOS of mp-16969 (see README.md).

from ncdataprep import fetch

def phonondb_2018( p, name, note ):
    # The files of an entry of phonondb of 2018-04-17 (VASP inputs,
    # FORCE_SETS), as archived in https://github.com/WMD-group/phonondb.
    fn = f'materials-id-{name}.tar.lzma'
    url = ( 'https://raw.githubusercontent.com/WMD-group/phonondb/HEAD/'
            f'phonon_db_tarred/{fn}' )
    p.add( f'phonondb_2018_{fn}', origin = (
        'phonondb (A. Togo), version 2018-04-17, as archived by the WMD group'
        ' (Imperial College London)' ), url = url, terms = 'CC-BY-4.0',
           licence_stated_at = 'https://github.com/WMD-group/phonondb',
           note = note ).write_bytes( fetch.download( url ) )

# H. Cong et al., J. Appl. Cryst. 42 (2009) 284, section 3.3: Cp of a
# Lu2SiO5 single crystal (100.96 mg, Netzsch DSC 204 F1, 5 K/min, N2)
# from 293.15 to 673.15K, the fit of their Eq. 16 (J/(K mol), R^2 =
# 0.99916) and the values given in the text.
cong = {
    'fit_range_K' : [ 293.15, 673.15 ],
    'fit_cp_J_per_K_mol' : 'a + b T + c / T^2',
    'fit_a' : 160.39, 'fit_b' : 4.938e-2, 'fit_c' : -3.3145e6,
    'points_K' : [ 293.15, 303.15, 673.15 ],
    'points_cp_J_per_K_mol' : [ 137.46, 139.54, 184.87 ] }

# Z. Tian, L. Sun, J. Wang and J. Wang, J. Eur. Ceram. Soc. 35 (2015)
# 1923, Table 3 (both rows, as printed): Young's modulus of DFT (E_calc)
# and measured (E_expt, impulse excitation, ASTM E 1876, on hot-pressed
# polycrystalline Lu2SiO5 of 3 x 15 x 40 mm), and quantities derived from
# the DFT elastic constants (Poisson ratio, sound velocities, Debye
# temperature, Grueneisen parameter, mean atomic volume and mass). The
# density of the samples (Archimedes) is given in the text (p. 1930).
tian_table3 = '''\
material,E_calc (GPa),E_expt (GPa),v,vs (m/s),vl (m/s),vm (m/s),Theta_D (K),\
gamma,delta (AA),n,M (g)
Lu2SiO5,167,172,0.25,3002,5214,3334,423,1.5,2.34,32,57.25
Y2SiO5,150,155,0.25,3580,6196,3975,507,1.5,2.33,32,35.75
'''
tian_density = { 'Lu2SiO5' : 7.244, 'Y2SiO5' : 4.218 }

def text_values( p ):
    import json
    doi = '10.1107/S0021889809004269'
    p.add( 'cong2009_cp.json', origin = (
        'H. Cong, H. Zhang, J. Wang, W. Yu, J. Fan, X. Cheng, S. Sun, J. '
        'Zhang, Q. Lu, C. Jiang and R. I. Boughton, J. Appl. Cryst. 42 '
        '(2009) 284' ), url = f'https://doi.org/{doi}', doi = doi,
           terms = 'publication-values',
           note = 'values and fit of the text (section 3.3, Eq. 16)'
           ).write_text( json.dumps( cong, indent = 1 ) + '\n' )
    doi = '10.1016/j.jeurceramsoc.2015.01.001'
    origin = ( 'Z. Tian, L. Sun, J. Wang and J. Wang, J. Eur. Ceram. Soc. 35 '
               '(2015) 1923' )
    p.add( 'tian2015_table3.csv', origin = origin,
           url = f'https://doi.org/{doi}', doi = doi,
           terms = 'publication-values',
           note = ( 'Table 3, transcribed as printed. Only E_expt is '
                    'measured, the other columns follow from DFT elastic '
                    'constants' ) ).write_text( tian_table3 )
    p.add( 'tian2015_density.json', origin = origin,
           url = f'https://doi.org/{doi}', doi = doi,
           terms = 'publication-values',
           note = ( 'densities of the samples (Archimedes, g/cm3), text of '
                    'p. 1930' ) ).write_text(
                        json.dumps( tian_density, indent = 1 ) + '\n' )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Lu2SiO5_sg15.ncmat' )
    fetch.cod_cif( p, 2012009, note = ( 'Gustafsson et al. 2001, single '
                                        'crystal neutron diffraction at '
                                        '293K, structure of the file' ) )
    fetch.cod_cif( p, 2300211, note = ( 'Cong et al. 2009, single crystal '
                                        'X-ray diffraction at 293K, setting '
                                        'I2/a' ) )
    fetch.mp_cif( p, 16969, note = 'DFT relaxation (PBE)' )
    fetch.phonondb( p, 16969, '91bbc079-90b4-42dc-995c-f660b5808aca',
                    note = 'uij and proposed VDOS curves' )
    phonondb_2018( p, '16969-lu2sio5-c2-c-15', 'source of the VDOS curves '
                   'of NCrystal 4.4.6, compared with the NIMS entry' )
    fetch.exfor( p, [ '21025004', '14018002', '30224021' ],
                 note = ( 'total cross section of Lu from Lu2O3 samples, '
                          'with the O subtracted' ) )
    fetch.exfor( p, [ '21498012' ], note = ( 'total cross section of Lu '
                                             'at cold neutron energies' ) )
    text_values( p )
    p.write()

if __name__ == '__main__':
    main()
