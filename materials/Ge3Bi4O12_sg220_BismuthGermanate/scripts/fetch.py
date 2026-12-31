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




# Fetches the input files: the data file as it is in NCrystal, CIF files of
# the structures compared, the elastic constants of the Materials Project
# for mp-23560 and the phonons of phonondb. Also writes values from
# publications: the anisotropic displacements of the single crystal X-ray
# refinements of Serebrennikova et al. 2026 at ten temperatures (read from
# the CIF files of their supplementary data). EXFOR has no cross sections
# of Bi4Ge3O12 (see README.md). And, transcribed from tables, the heat
# capacity of Popov et al. 2010 and the structure parameters of Fischer and
# Waldner 1982, and (in TABLES) the heat capacities of Junod and Roulet 1984
# and Denisov et al. 2010.

import json
import os

from ncdataprep import fetch

# P. S. Serebrennikova, V. N. Shlegel and S. A. Gromilov, CrystEngComm 28
# (2026) 130: the CIF files of the refinements of their crystal 1, deposited
# at the CCDC (numbers below).
serebrennikova = """\
# P. S. Serebrennikova, V. N. Shlegel and S. A. Gromilov, CrystEngComm 28
# (2026) 130, https://doi.org/10.1039/d5ce00563a: single crystal X-ray
# diffraction (Bruker D8 Venture, MoKa, crystal of about 50 microns,
# multi-scan absorption correction, extinction refined, 327 independent
# reflections, sin(theta)/lambda up to 0.73/Aa, R1 0.011 to 0.015) of one
# crystal at 140 to 480 K. Cell (Aa), position and anisotropic
# displacements (Aa^2, as in CIF files, relative to the normalised
# reciprocal axes) of each site, with standard uncertainties in the last
# digits, as in the CIF files deposited at the CCDC (numbers in the second
# column). Each refinement has its own choice of representative positions
# and origin. Their Ueq agree with Table S2 of the supplementary
# information.
T_K,ccdc,a_AA,site,x,y,z,U11,U22,U33,U12,U13,U23
140,2428455,10.5123(3),Bi,0.33736(2),0.33736(2),0.33736(2),0.00392(15),0.00392(15),0.00392(15),-0.00008(7),-0.00008(7),-0.00008(7)
140,2428455,10.5123(3),Ge,0.500000,0.250000,0.625000,0.0035(4),0.0035(4),0.0025(6),0.000,0.000,0.000
140,2428455,10.5123(3),O,0.3763(5),0.3196(5),0.5381(5),0.0057(19),0.007(2),0.0067(19),0.0039(16),-0.0001(17),0.0010(18)
180,2428456,10.5145(2),Bi,0.33740(2),0.33740(2),0.33740(2),0.00448(15),0.00448(15),0.00448(15),-0.00009(7),-0.00009(7),-0.00009(7)
180,2428456,10.5145(2),Ge,0.500000,0.250000,0.625000,0.0037(3),0.0037(3),0.0033(5),0.000,0.000,0.000
180,2428456,10.5145(2),O,0.3764(5),0.3196(5),0.5378(4),0.0066(19),0.010(2),0.0044(18),0.0037(16),-0.0015(16),0.0000(17)
220,2428457,10.5129(4),Bi,0.33745(2),0.33745(2),0.33745(2),0.00524(15),0.00524(15),0.00524(15),-0.00011(7),-0.00011(7),-0.00011(7)
220,2428457,10.5129(4),Ge,0.500000,0.250000,0.625000,0.0044(3),0.0044(3),0.0038(5),0.000,0.000,0.000
220,2428457,10.5129(4),O,0.3765(5),0.3198(5),0.5379(4),0.0067(19),0.015(2),0.0057(18),0.0044(17),-0.0018(17),0.0015(18)
260,2428458,10.51690(12),Bi,0.33747(2),0.33747(2),0.33747(2),0.00623(15),0.00623(15),0.00623(15),-0.00004(7),-0.00004(7),-0.00004(7)
260,2428458,10.51690(12),Ge,0.500000,0.250000,0.625000,0.0053(3),0.0053(3),0.0042(5),0.000,0.000,0.000
260,2428458,10.51690(12),O,0.3763(5),0.3193(5),0.5377(4),0.0068(19),0.017(2),0.0059(18),0.0056(17),-0.0006(16),0.0017(18)
300,2388565,10.51930(10),Bi,0.33753(2),0.33753(2),0.33753(2),0.00705(14),0.00705(14),0.00705(14),-0.00013(7),-0.00013(7),-0.00013(7)
300,2388565,10.51930(10),Ge,0.500000,0.250000,0.625000,0.0060(3),0.0060(3),0.0049(5),0.000,0.000,0.000
300,2388565,10.51930(10),O,0.3765(5),0.3195(5),0.5377(4),0.0087(18),0.021(2),0.0067(17),0.0062(17),-0.0009(16),0.0030(18)
320,2428450,10.52070(10),Bi,0.58752(2),0.58752(2),0.58752(2),0.00746(15),0.00746(15),0.00746(15),-0.00020(7),-0.00020(7),-0.00020(7)
320,2428450,10.52070(10),Ge,0.750000,0.875000,0.500000,0.0062(3),0.0050(5),0.0062(3),0.000,0.000,0.000
320,2428450,10.52070(10),O,0.6266(5),0.7874(4),0.5694(5),0.0097(19),0.0077(18),0.020(3),-0.0005(17),0.0066(18),0.0022(19)
360,2428451,10.52360(10),Bi,0.58757(2),0.58757(2),0.58757(2),0.00841(14),0.00841(14),0.00841(14),-0.00020(6),-0.00020(6),-0.00020(6)
360,2428451,10.52360(10),Ge,0.500000,0.750000,0.875000,0.0069(3),0.0069(3),0.0056(5),0.000,0.000,0.000
360,2428451,10.52360(10),O,0.5695(5),0.6266(4),0.7873(4),0.023(2),0.0109(17),0.0081(16),0.0067(16),0.0034(17),-0.0019(15)
400,2428453,10.5236(2),Bi,0.58760(2),0.58760(2),0.58760(2),0.00929(14),0.00929(14),0.00929(14),-0.00025(6),-0.00025(6),-0.00025(6)
400,2428453,10.5236(2),Ge,0.750000,0.875000,0.500000,0.0074(3),0.0061(5),0.0074(3),0.000,0.000,0.000
400,2428453,10.5236(2),O,0.6268(4),0.7874(4),0.5694(5),0.0104(16),0.0095(16),0.027(2),-0.0017(15),0.0088(16),0.0034(18)
440,2428454,10.5281(2),Bi,0.58763(2),0.58763(2),0.58763(2),0.01029(16),0.01029(16),0.01029(16),-0.00025(7),-0.00025(7),-0.00025(7)
440,2428454,10.5281(2),Ge,0.500000,0.750000,0.875000,0.0083(3),0.0083(3),0.0070(5),0.000,0.000,0.000
440,2428454,10.5281(2),O,0.5691(5),0.6268(5),0.7875(4),0.030(3),0.0125(19),0.0102(18),0.0083(19),0.004(2),-0.0001(17)
480,2428452,10.53210(10),Bi,0.33765(2),0.33765(2),0.33765(2),0.01130(16),0.01130(16),0.01130(16),-0.00035(7),-0.00035(7),-0.00035(7)
480,2428452,10.53210(10),Ge,0.500000,0.250000,0.625000,0.0092(4),0.0092(4),0.0077(5),0.000,0.000,0.000
480,2428452,10.53210(10),O,0.3763(5),0.3189(6),0.5375(5),0.013(2),0.031(3),0.012(2),0.009(2),-0.0008(18),0.004(2)
"""

# P. A. Popov, N. V. Moiseev, V. N. Shlegel and N. V. Ivannikova, Fiz. Tverd.
# Tela 52 (2010) 1729 (Phys. Solid State 52 (2010) 1855): the table on p.
# 1731 of the Russian original, transcribed.
popov = """\
# P. A. Popov, N. V. Moiseev, V. N. Shlegel and N. V. Ivannikova, Fiz.
# Tverd. Tela 52 (2010) 1729, table of smoothed values on p. 1731 (Phys.
# Solid State 52 (2010) 1855, https://doi.org/10.1134/S1063783410090118):
# heat capacity Cp (J/(K mol Bi4Ge3O12), adiabatic calorimetry with step
# heating on the crushed single crystal, 56 to 300 K, stated uncertainty
# 1%), and H(T)-H(60 K) (kJ/mol) and S(T)-S(60 K) (J/(K mol)), integrals of
# Cp computed by the authors. Values as printed (the thermal conductivity,
# mean free path and Debye temperature columns are left out). The row at
# 50 K is below the range measured. dH agrees with the integral of Cp
# within 0.03 kJ/mol at every step. dS does not: dS(80 K) is 1.0 below the
# integral (probably a misprint for 38.73), the printed step from 170 to
# 180 K is 32.4 against 16.4, and from 180 to 290 K dS is 10 to 27 above
# the integral, while dS(300 K) = 389.3 agrees with it (389.5). Only Cp
# is used.
T_K,cp_J_per_K_mol,dH_kJ_per_mol,dS_J_per_K_mol
50,90,,
60,114.0,0,0
70,136.5,1.252,19.25
80,155.5,2.713,37.73
90,173.8,4.362,58.12
100,192.0,6.191,77.38
110,207.0,8.181,96.33
120,221.7,10.32,115.0
130,234.6,12.61,133.2
140,247.0,15.00,151.1
150,259.3,17.54,168.6
160,271.5,20.17,185.6
170,281.5,22.93,202.3
180,292.0,25.79,234.7
190,300.3,28.76,250.3
200,309.2,31.79,265.6
210,317.5,34.93,280.5
220,325.4,38.13,295.1
230,332.5,41.42,309.5
240,339.4,44.78,323.5
250,345.7,48.21,350.6
260,352.3,51.69,354.8
270,358.8,55.25,363.8
280,364.5,58.86,376.6
290,369.0,62.53,387.0
300,374.0,66.25,389.3
"""

# P. Fischer and F. Waldner, Solid State Commun. 44 (1982) 657: Table 1,
# column Ge/N, transcribed.
fischer = """\
# P. Fischer and F. Waldner, Solid State Commun. 44 (1982) 657, Table 1,
# column Ge/N (https://doi.org/10.1016/0038-1098(82)90575-0): Rietveld
# refinement of neutron powder diffraction on Bi4Ge3O12 at room
# temperature, 43 reflections, R_wp 0.108, R 0.033. Standard deviations
# in the err columns. a_X_AA is the X-ray value they quote (their ref. 5).
# B_GeO_AA2 is one B for Ge and O together.
compound,a_AA,a_err_AA,a_X_AA,x_Bi,x_Bi_err,B_Bi_AA2,B_Bi_err_AA2,x_O,y_O,\
z_O,xyz_O_err,B_GeO_AA2,B_GeO_err_AA2
Bi4Ge3O12,10.513,0.005,10.495,0.0876,0.0002,0.43,0.08,0.0689,0.1277,\
0.2875,0.0003,0.69,0.05
"""

JUNOD = ( '10.1016/0022-0248(84)90020-4',
          'A. Junod and C. Roulet, J. Cryst. Growth 69 (1984) 138' )
DENISOV = ( '10.1134/S1063783410070073',
            'V. M. Denisov, L. T. Denisova, L. A. Irtyugo and V. S. Biront,'
            ' Fiz. Tverd. Tela 52 (2010) 1274, Phys. Solid State 52 (2010)'
            ' 1362' )

TABLES = {
    'junod1984_eq1.csv' : ( *JUNOD, '''\
# A. Junod and C. Roulet, J. Cryst. Growth 69 (1984) 138, Eq. 1 and text
# (p. 139): cubic fit C = a0 + a1 T + a2 T^2 + a3 T^3 (J/(kg K), T in K)
# of the specific heat of a single crystal (Harshaw, 2.17 g, aluminised),
# adiabatic calorimetry from 100 to 360K, RMS deviation 0.3%, valid only
# from 100 to 360K. The measured points are in Fig. 1 only. Mass per
# gram-atom 65.56 g. Also the approximate Debye temperatures of the text.
quantity,value,unit,unsure
a0,-16.118,J kg^-1 K^-1,0
a1,2.2150,J kg^-1 K^-2,0
a2,-5.2018e-3,J kg^-1 K^-3,0
a3,4.6176e-6,J kg^-1 K^-4,0
Debye temperature at 100 K (approx.),460,K,0
Debye temperature at 360 K (approx.),670,K,0
''' ),
    'junod1984_table1.csv' : ( *JUNOD, '''\
# A. Junod and C. Roulet, J. Cryst. Growth 69 (1984) 138, Table 1 (p. 140):
# characteristic data of Bi4Ge3O12 at room temperature.
quantity,value,uncertainty,unit,unsure
specific mass,7076,,kg m^-3,0
temperature,20,,degC,0
specific heat,303,3,J kg^-1 K^-1,0
thermal diffusivity,0.84,0.05,10^-6 m^2 s^-1,0
thermal conductivity,1.80,0.10,W m^-1 K^-1,0
''' ),
    'denisov2010_eq1.csv' : ( *DENISOV, '''\
# V. M. Denisov et al., Fiz. Tverd. Tela 52 (2010) 1274 (Russian original of
# Phys. Solid State 52 (2010) 1362), Eq. 1 (p. 1274): fit of the heat
# capacity of single crystals (DSC, STA 449 C, 400 to 1100K), Cp = a + b
# 1e-3 T - c 1e5 T^-2 (J/(K mol Bi4Ge3O12)). r: correlation coefficients.
coefficient,value,r,unsure
a,408.79,0.9943,0
b,86.20,0.9893,0
c,26.77,0.9584,0
''' ),
    'denisov2010_table1.csv' : ( *DENISOV, '''\
# V. M. Denisov et al., Fiz. Tverd. Tela 52 (2010) 1274, unnumbered table
# of thermodynamic functions (p. 1274): Cp (Eq. 1) and Cv in J/(K mol
# Bi4Ge3O12), H(T)-H(298) in J/mol. Cv is computed by the authors from Cp
# with a Grueneisen constant of 1.18 and the expansion. '-' as printed.
# Cv at 500K (424.25) is clearly printed but breaks the smooth sequence:
# probably a misprint for about 434.
T (K),Cp (J/(mol K)),Cv (J/(mol K)),H_T - H_298 (J/mol),unsure
298.15,404.31,-,-,0
400,426.51,422.18,42471.35,0
500,441.15,424.25,85887.85,1
600,453.04,445.47,130612.55,0
700,463.64,454.63,176454.15,0
800,473.53,463.04,223317.10,0
900,483.03,471.02,271148.29,0
1000,492.28,478.72,319915.85,0
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def mp_elastic( prov, mpid ):
    # Elastic tensor (GPa, Voigt notation, IEEE convention) of a Materials
    # Project entry, needs MATERIALSPROJECT_USER_API_KEY (see
    # docs/sources.md).
    from mp_api.client import MPRester
    with MPRester( os.environ['MATERIALSPROJECT_USER_API_KEY'] ) as m:
        d = m.materials.elasticity.search( material_ids = [ f'mp-{mpid}' ] )
    out = { 'material_id' : f'mp-{mpid}',
            'elastic_tensor_GPa' : [ list( r ) for r in
                                     d[0].elastic_tensor.ieee_format ] }
    prov.add( f'mp-{mpid}_elasticity.json', origin = (
        f'Materials Project elastic constants of mp-{mpid} (PBE)' ),
              url = f'{fetch._mp}mp-{mpid}', terms = 'CC-BY-4.0',
              licence_stated_at = fetch._mp_terms ).write_text(
                  json.dumps( out, indent = 1 ) + '\n' )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Ge3Bi4O12_sg220_BismuthGermanate.ncmat' )
    fetch.cod_cif( p, 1536787, note = ( 'Radaev et al. 1990, neutron'
                                        ' diffraction on single crystals,'
                                        ' a=10.524, cited by the data file' ) )
    fetch.cod_cif( p, 1007142, note = ( 'Durif and Averbuch-Pouchot 1982,'
                                        ' X-ray, a=10.497, compared' ) )
    fetch.cod_cif( p, 2017362, note = ( 'Grzechnik 2009, X-ray at high'
                                        ' pressure, a=10.168, compared' ) )
    fetch.mp_cif( p, 23560, note = 'DFT, compared' )
    mp_elastic( p, 23560 )
    fetch.phonondb( p, 23560, '95605119-d1d4-4788-9a00-73bb0b6ee38b' )
    doi = '10.1039/d5ce00563a'
    p.add( 'serebrennikova2026_uij.csv', origin = (
        'P. S. Serebrennikova, V. N. Shlegel and S. A. Gromilov, CrystEngComm'
        ' 28 (2026) 130' ), url = f'https://doi.org/{doi}', doi = doi,
           terms = 'publication-values',
           note = ( 'values of the CIF files of the supplementary data, CCDC'
                    ' 2388565 and 2428450 to 2428458' ) ).write_text(
                        serebrennikova )
    doi = '10.1134/S1063783410090118'
    p.add( 'popov2010_table.csv', origin = (
        'P. A. Popov, N. V. Moiseev, V. N. Shlegel and N. V. Ivannikova, Fiz.'
        ' Tverd. Tela 52 (2010) 1729, Phys. Solid State 52 (2010) 1855' ),
           url = f'https://doi.org/{doi}', doi = doi,
           terms = 'publication-values',
           note = ( 'table of smoothed values (p. 1731 of the Russian'
                    ' original), transcribed. The printed S(T)-S(60 K) is'
                    ' inconsistent with Cp at 80 K and from 180 to 290 K'
                    ' (see the comment of the file), only Cp is used' )
           ).write_text( popov )
    doi = '10.1016/0038-1098(82)90575-0'
    p.add( 'fischer1982_table1.csv', origin = (
        'P. Fischer and F. Waldner, Solid State Commun. 44 (1982) 657' ),
           url = f'https://doi.org/{doi}', doi = doi,
           terms = 'publication-values',
           note = 'Table 1, column Ge/N, transcribed' ).write_text( fischer )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
