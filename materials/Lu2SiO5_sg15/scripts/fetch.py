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
# measured by Tian et al. 2015 (Table 3). In TABLES: the cell and the
# thermal expansion of Cong et al. 2009 (for Cp - Cv), and the Young's
# modulus of LYSO along b of Davi and Rinaldi 2012. NIST-JANAF has no table of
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

# H. Cong et al., J. Appl. Cryst. 42 (2009) 284, section 3.6: Cp of a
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
           note = 'values and fit of the text (section 3.6, Eq. 16)'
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

CONG = ( '10.1107/S0021889809004269',
         'H. Cong, H. Zhang, J. Wang, W. Yu, J. Fan, X. Cheng, S. Sun, J.'
         ' Zhang, Q. Lu, C. Jiang and R. I. Boughton, J. Appl. Cryst. 42'
         ' (2009) 284' )
DAVI = ( '10.1109/TNS.2012.2185512',
         'F. Davi and D. Rinaldi, IEEE Trans. Nucl. Sci. 59 (2012) 2106' )
JUSTICE = ( '10.1021/j100722a010',
            'B. H. Justice, E. F. Westrum Jr., E. Chang and R. Radebaugh,'
            ' J. Phys. Chem. 73 (1969) 333' )

TABLES = {
    'cong2009_table1.csv' : ( *CONG, '''\
# H. Cong et al., J. Appl. Cryst. 42 (2009) 284, Table 1 (p. 286), cell
# part only: single crystal X-ray diffraction of Lu2SiO5 (Czochralski),
# setting I2/a, 293(2) K, Mo Ka. esd in units of the last digit.
quantity,value,esd (last digit),unsure
Mr,458.03,,0
a (A),10.2550,2,0
b (A),6.6465,2,0
c (A),12.3626,4,0
beta (deg),102.422,1,0
V (A^3),822.91,4,0
Z,8,,0
Dx (Mg m^-3),7.394,,0
T (K),293,2,0
''' ),
    'cong2009_table4.csv' : ( *CONG, '''\
# H. Cong et al., J. Appl. Cryst. 42 (2009) 284, Table 4 (p. 289):
# least-squares fits y = A + B T + C T^2 of the thermal expansion of a
# Lu2SiO5 single crystal (TMA), T in K, 303.15 to 768.15K. dL/L0 rows in
# units of 1e-5 (the axis of their Fig. 4, not stated in the table), beta
# in degrees, V in nm^3.
quantity,A,B,C,R^2,unsure
dL/L0 (a),-5.6192e1,7.9510e-2,3.2629e-4,0.99957,0
dL/L0 (b),-9.3138e1,2.3276e-1,2.7765e-4,0.99982,0
dL/L0 (c),-2.3377e2,7.3675e-1,8.4326e-5,0.99992,0
dL/L0 (c*),-1.0414e2,2.5777e-1,3.2915e-4,0.99961,0
beta (deg),1.0208e2,1.2300e-3,-6.2999e-7,0.99412,0
V (nm^3),8.2082e-1,4.6817e-6,7.7256e-9,0.99992,0
''' ),
    'cong2009_eq_fits.csv' : ( *CONG, '''\
# H. Cong et al., J. Appl. Cryst. 42 (2009) 284, fits and values of the
# text: Eq. 16, Cp = c0 + c1 T + c2 T^-2 (J/(K mol), DSC 293.15 to
# 673.15K, p. 291), Eq. 15, density = d0 + d1 T + d2 T^2 (g/cm3, T in K,
# p. 290), and the mean expansion coefficients, the tensor and its
# principal values of Eq. 11 (p. 289), printed as 10^6 K^-1 or K^-1 but
# evidently in 10^-6 K^-1.
quantity,value,unsure
Cp c0,1.6039e2,0
Cp c1,4.938e-2,0
Cp c2,-3.3145e6,0
density d0,7.4128,0
density d1,-4.3519e-5,0
density d2,-6.7230e-8,0
mean alpha a (10^-6 K^-1),3.4013,0
mean alpha b,4.9119,0
mean alpha c,7.8692,0
mean alpha c*,5.6857,0
alpha11,1.2178,0
alpha22,4.9119,0
alpha33,7.8692,0
alpha13,-4.4644,0
principal I,-1.0235,0
principal II,4.9119,0
principal III,10.1105,0
rotation angle from c (deg),26.66,0
Cp at 303.15 K (J mol^-1 K^-1),139.54,0
Cp at 293.15 K (J mol^-1 K^-1),137.46,0
Cp at 673.15 K (J mol^-1 K^-1),184.87,0
density fit R^2,0.99993,0
Cp fit R^2,0.99916,0
''' ),
    'davi2012_measured_LYSO.csv' : ( *DAVI, '''\
# F. Davi and D. Rinaldi, IEEE Trans. Nucl. Sci. 59 (2012) 2106, text
# (p. 2109): extensional (Young's) modulus of prisms of LYSO
# (Lu1.8Y0.2SiO5:Ce, 5 x 5 x 100 mm, prism axis along the monoclinic b
# axis) from 4-point bending, measured in their ref. 1, in N/mm^2 as
# printed. Temperature and density not stated.
quantity,value(N/mm^2),uncertainty(N/mm^2),unsure
Young modulus E,1.81e5,5.95e3,0
''' ),
}

TABLES['justice1969_table2.csv'] = ( *JUSTICE, '''\
# B. H. Justice et al., J. Phys. Chem. 73 (1969) 333, Table II (p. 336),
# Lu2O3 rows used only: Cp and S (cal/(K mol), smoothed from adiabatic
# calorimetry) of Lu2O3, for a Neumann-Kopp estimate of Lu2SiO5 with
# quartz (NIST-JANAF O-037).
T (K),Cp (cal/(K mol)),S (cal/(K mol)),unsure
100,10.569,7.054,0
200,19.65,17.452,0
298.15,24.32,26.281,0
''' )

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Lu2SiO5_sg15.ncmat' )
    fetch.cod_cif( p, 2012009, note = ( 'Gustafsson et al. 2001, single '
                                        'crystal neutron diffraction at '
                                        '293K, structure of the file' ) )
    fetch.cod_cif( p, 2300211, note = ( 'Cong et al. 2009, single crystal '
                                        'X-ray diffraction at 293K, setting '
                                        'I2/a' ) )
    fetch.mp_cif( p, 16969, note = 'DFT relaxation' )
    fetch.phonondb( p, 16969, '91bbc079-90b4-42dc-995c-f660b5808aca',
                    note = 'uij and proposed VDOS curves' )
    phonondb_2018( p, '16969-lu2sio5-c2-c-15', 'source of the VDOS curves '
                   'of NCrystal 4.4.6, compared with the NIMS entry' )
    fetch.exfor( p, [ '21025004', '14018002', '30224021' ],
                 note = ( 'total cross section of Lu from Lu2O3 samples, '
                          'with the O subtracted' ) )
    fetch.exfor( p, [ '21498012' ], note = ( 'total cross section of Lu '
                                             'at cold neutron energies' ) )
    fetch.janaf( p, 'O-037', note = ( 'Cp and S of quartz, for a '
                                      'Neumann-Kopp estimate of Lu2SiO5' ) )
    text_values( p )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
