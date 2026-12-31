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
# structures compared (Catti et al. 1995 used), phonons of phonondb (the
# P-3m1 entry and a C2 one with H off the 3-fold axis), and the NIST-JANAF
# table of Mg(OH)2, and tables of publications (transcribed as printed, in
# CSV files). The Materials Project has no phonons of brucite.

from ncdataprep import fetch

XU = ( '10.1007/s00269-013-0614-4',
       'H. Xu, Y. Zhao, D. D. Hickmott, N. J. Lane, S. C. Vogel, J. Zhang and'
       ' L. L. Daemen, Phys. Chem. Minerals 40 (2013) 799' )

TABLES = {
    'xu2013_table1.csv' : ( *XU, '''\
# Xu et al., Phys. Chem. Minerals 40 (2013) 799, Table 1 (p. 801): cell a, c
# (Aa), V (Aa^3) and agreement indices Rwp, Rp (%) and chi2 of Mg(OD)2 against
# temperature T_K (K), for both models of D. Uncertainties in the _sd
# columns. unsure: 0 read without doubt.
# Sample (p. 801): Mg(OD)2 powder made hydrothermally from MgO and D2O
# (548 K, 20 h). Time-of-flight neutron powder diffraction (HIPPO, LANSCE)
# under vacuum from 313 to 583 K in steps of 30 K, Rietveld refinement with
# D on the 3-fold axis and anisotropic displacements (single-site) or D over
# three sites (x, 2x, z) and isotropic displacements (three-site). MgO
# appears at 583 K (p. 803).
T_K,model,a,a_sd,c,c_sd,V,V_sd,Rwp,Rp,chi2,unsure
313,single-site,3.15545,0.00004,4.77185,0.00010,41.147,0.001,1.03,0.86,3.28,0
313,three-site,3.15541,0.00004,4.77159,0.00011,41.144,0.002,1.12,0.93,3.86,0
343,single-site,3.15700,0.00002,4.78311,0.00007,41.285,0.001,1.09,0.88,4.52,0
343,three-site,3.15700,0.00002,4.78303,0.00008,41.284,0.001,1.14,0.93,4.92,0
373,single-site,3.15844,0.00002,4.79362,0.00008,41.413,0.001,1.11,0.89,4.68,0
373,three-site,3.15844,0.00002,4.79356,0.00008,41.413,0.001,1.16,0.95,5.11,0
403,single-site,3.15977,0.00002,4.80313,0.00008,41.530,0.001,1.10,0.87,4.42,0
403,three-site,3.15976,0.00002,4.80308,0.00009,41.530,0.001,1.15,0.92,4.84,0
433,single-site,3.16082,0.00002,4.81096,0.00008,41.626,0.001,1.09,0.86,3.93,0
433,three-site,3.16081,0.00002,4.81092,0.00009,41.625,0.001,1.15,0.93,4.33,0
463,single-site,3.16200,0.00002,4.81969,0.00009,41.732,0.001,1.06,0.84,4.06,0
463,three-site,3.16198,0.00002,4.81969,0.00009,41.732,0.001,1.12,0.91,4.50,0
493,single-site,3.16315,0.00002,4.82846,0.00009,41.839,0.001,1.05,0.83,3.93,0
493,three-site,3.16313,0.00002,4.82849,0.00009,41.838,0.001,1.11,0.89,4.38,0
523,single-site,3.16419,0.00002,4.83668,0.00009,41.937,0.001,1.06,0.81,3.94,0
523,three-site,3.16416,0.00002,4.83674,0.00010,41.937,0.001,1.12,0.88,4.40,0
553,single-site,3.16511,0.00002,4.84483,0.00010,42.033,0.001,1.10,0.84,4.17,0
553,three-site,3.16508,0.00002,4.84492,0.00011,42.033,0.001,1.16,0.91,4.67,0
583,single-site,3.16583,0.00002,4.85215,0.00012,42.114,0.001,1.17,0.92,4.62,0
583,three-site,3.16584,0.00002,4.85211,0.00012,42.115,0.001,1.17,0.93,4.66,0
''' ),
    'xu2013_table2.csv' : ( *XU, '''\
# Xu et al., Phys. Chem. Minerals 40 (2013) 799, Table 2 (p. 804): z of O,
# x and z of D (y = 2x in the three-site model, D at (1/3, 2/3, z) in the
# single-site one) and displacements in units of 0.01 Aa^2 against
# temperature T_K (K): U11 and U33 in the single-site model, Uiso in the
# three-site one. Mg at the origin, O at (1/3, 2/3, z), P-3m1. The page prints
# two blocks of columns, merged here into one row per temperature and model.
# Uncertainties in the _sd columns, blank where nothing is printed. unsure: 0
# read without doubt.
# Sample (p. 801): Mg(OD)2 powder made hydrothermally from MgO and D2O
# (548 K, 20 h). Time-of-flight neutron powder diffraction (HIPPO, LANSCE)
# under vacuum from 313 to 583 K in steps of 30 K, Rietveld refinement with
# D on the 3-fold axis and anisotropic displacements (single-site) or D over
# three sites (x, 2x, z) and isotropic displacements (three-site). MgO
# appears at 583 K (p. 803).
T_K,model,z(O),z(O)_sd,x(D),x(D)_sd,z(D),z(D)_sd,Uiso(Mg),Uiso(Mg)_sd,U11(Mg),U11(Mg)_sd,U33(Mg),U33(Mg)_sd,Uiso(O),Uiso(O)_sd,U11(O),U11(O)_sd,U33(O),U33(O)_sd,Uiso(D),Uiso(D)_sd,U11(D),U11(D)_sd,U33(D),U33(D)_sd,unsure
313,single-site,0.2206,0.0001,,,0.4176,0.0001,,,0.09,0.03,0.39,0.03,,,0.96,0.03,1.27,0.04,,,3.70,0.03,1.20,0.03,0
313,three-site,0.2197,0.0001,0.3678,0.0002,0.4173,0.0001,0.40,0.03,,,,,0.65,0.02,,,,,1.69,0.02,,,,,0
343,single-site,0.2202,0.0001,,,0.4161,0.0001,,,0.14,0.03,0.49,0.04,,,1.00,0.03,1.30,0.05,,,4.19,0.04,1.41,0.04,0
343,three-site,0.2195,0.0001,0.3694,0.0002,0.4160,0.0001,0.50,0.03,,,,,0.83,0.02,,,,,1.96,0.03,,,,,0
373,single-site,0.2199,0.0002,,,0.4147,0.0002,,,0.16,0.03,0.65,0.04,,,1.17,0.04,1.44,0.05,,,4.56,0.04,1.64,0.05,0
373,three-site,0.2194,0.0001,0.3703,0.0002,0.4147,0.0001,0.56,0.03,,,,,0.98,0.02,,,,,2.20,0.03,,,,,0
403,single-site,0.2192,0.0002,,,0.4132,0.0002,,,0.28,0.04,0.91,0.06,,,1.20,0.04,1.40,0.06,,,4.98,0.05,1.97,0.06,0
403,three-site,0.2191,0.0001,0.3707,0.0003,0.4135,0.0002,0.66,0.03,,,,,1.06,0.02,,,,,2.48,0.03,,,,,0
433,single-site,0.2182,0.0002,,,0.4116,0.0002,,,0.36,0.04,1.31,0.06,,,1.25,0.03,1.21,0.05,,,5.33,0.05,2.34,0.06,0
433,three-site,0.2189,0.0002,0.3714,0.0003,0.4126,0.0002,0.72,0.03,,,,,1.14,0.02,,,,,2.64,0.03,,,,,0
463,single-site,0.2178,0.0002,,,0.4102,0.0002,,,0.46,0.03,1.50,0.06,,,1.27,0.03,1.28,0.05,,,5.69,0.05,2.55,0.06,0
463,three-site,0.2186,0.0002,0.3717,0.0003,0.4113,0.0002,0.83,0.03,,,,,1.19,0.02,,,,,2.90,0.03,,,,,0
493,single-site,0.2171,0.0002,,,0.4087,0.0002,,,0.46,0.04,1.81,0.06,,,1.40,0.03,1.23,0.04,,,5.94,0.05,2.90,0.06,0
493,three-site,0.2183,0.0002,0.3719,0.0003,0.4101,0.0002,0.90,0.03,,,,,1.27,0.02,,,,,3.12,0.04,,,,,0
523,single-site,0.2162,0.0002,,,0.4072,0.0002,,,0.48,0.04,2.05,0.06,,,1.49,0.04,1.22,0.04,,,6.14,0.05,3.28,0.06,0
523,three-site,0.2174,0.0002,0.3709,0.0004,0.4086,0.0002,0.97,0.03,,,,,1.33,0.02,,,,,3.46,0.04,,,,,0
553,single-site,0.2158,0.0002,,,0.4059,0.0002,,,0.52,0.04,2.32,0.06,,,1.52,0.03,1.20,0.04,,,6.51,0.06,3.70,0.07,0
553,three-site,0.2171,0.0002,0.3702,0.0005,0.4073,0.0002,1.02,0.03,,,,,1.38,0.02,,,,,3.84,0.05,,,,,0
583,single-site,0.2160,0.0002,,,0.4054,0.0003,,,0.69,0.04,2.48,0.07,,,1.53,0.04,1.27,0.05,,,6.93,0.07,3.94,0.08,0
583,three-site,0.2172,0.0002,0.3707,0.0005,0.4066,0.0003,1.11,0.04,,,,,1.48,0.03,,,,,3.88,0.06,,,,,0
''' ),
    'xu2013_table3.csv' : ( *XU, '''\
# Xu et al., Phys. Chem. Minerals 40 (2013) 799, Table 3 (p. 805): distances
# (Aa) against temperature T_K (K), for both models of D. O-O is the edge
# shared by two MgO6 octahedra, D-D the distance between the three D sites
# around one O (three-site model only). Uncertainties in the _sd columns.
# unsure: 0 read without doubt.
# Sample (p. 801): Mg(OD)2 powder made hydrothermally from MgO and D2O
# (548 K, 20 h). Time-of-flight neutron powder diffraction (HIPPO, LANSCE)
# under vacuum from 313 to 583 K in steps of 30 K, Rietveld refinement with
# D on the 3-fold axis and anisotropic displacements (single-site) or D over
# three sites (x, 2x, z) and isotropic displacements (three-site). MgO
# appears at 583 K (p. 803).
T_K,model,Mg-O,Mg-O_sd,O-O,O-O_sd,D-D,D-D_sd,O-D,O-D_sd,D...D,D...D_sd,D...O,D...O_sd,unsure
313,single-site,2.1042,0.0003,2.7845,0.0009,,,0.9396,0.0005,1.9844,0.0004,2.5099,0.0007,0
313,three-site,2.1020,0.0003,2.7778,0.0008,0.327,0.002,0.9613,0.0005,1.9063,0.0006,2.381,0.001,0
343,single-site,2.1051,0.0003,2.786,0.001,,,0.9370,0.0006,1.9916,0.0005,2.5196,0.0008,0
343,three-site,2.1035,0.0003,2.7808,0.0009,0.341,0.002,0.9600,0.0005,1.9100,0.0007,2.384,0.001,0
373,single-site,2.1062,0.0004,2.787,0.001,,,0.9339,0.0006,1.9985,0.0006,2.5286,0.0009,0
373,three-site,2.1051,0.0003,2.7837,0.0009,0.350,0.002,0.9579,0.0006,1.9146,0.0007,2.388,0.001,0
403,single-site,2.1062,0.0004,2.786,0.001,,,0.9319,0.0006,2.0059,0.0007,2.539,0.001,0
403,three-site,2.1060,0.0003,2.785,0.001,0.354,0.003,0.9560,0.0006,1.9202,0.0008,2.395,0.002,0
433,single-site,2.1054,0.0004,2.782,0.001,,,0.9302,0.0006,2.0134,0.0007,2.550,0.001,0
433,three-site,2.1071,0.0004,2.787,0.001,0.361,0.003,0.9547,0.0006,1.9237,0.0009,2.399,0.002,0
463,single-site,2.1059,0.0004,2.782,0.001,,,0.9274,0.0006,2.0202,0.0008,2.559,0.001,0
463,three-site,2.1078,0.0004,2.788,0.001,0.364,0.003,0.9523,0.0006,1.930,0.001,2.406,0.002,0
493,single-site,2.1057,0.0004,2.780,0.001,,,0.9254,0.0006,2.0278,0.0008,2.569,0.001,0
493,three-site,2.1086,0.0004,2.789,0.001,0.366,0.003,0.9500,0.0007,1.936,0.001,2.414,0.002,0
523,single-site,2.1050,0.0005,2.777,0.001,,,0.9237,0.0007,2.0355,0.0009,2.580,0.001,0
523,three-site,2.1079,0.0005,2.786,0.001,0.357,0.004,0.9471,0.0007,1.946,0.001,2.429,0.002,0
553,single-site,2.1052,0.0005,2.777,0.002,,,0.9210,0.0007,2.042,0.001,2.588,0.001,0
553,three-site,2.1085,0.0005,2.787,0.002,0.350,0.004,0.9433,0.0008,1.954,0.002,2.440,0.003,0
583,single-site,2.1068,0.0006,2.781,0.002,,,0.9193,0.0009,2.045,0.001,2.592,0.002,0
583,three-site,2.1097,0.0006,2.790,0.002,0.355,0.005,0.9416,0.0009,1.957,0.002,2.443,0.003,0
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
    fetch.upstream_ncmat( p, 'MgO2H2_sg164_MagnesiumHydroxide.ncmat' )
    fetch.cod_cif( p, 9006330, note = ( 'Catti et al. 1995, neutron powder, '
                                        'structure used' ) )
    fetch.cod_cif( p, 2101438, note = ( 'Desgranges et al. 1996, neutron, '
                                        '298K, H disordered, compared' ) )
    fetch.cod_cif( p, 2101439, note = ( 'Desgranges et al. 1996, neutron, '
                                        '70K, compared' ) )
    fetch.cod_cif( p, 1000054, note = ( 'Zigan and Rothbauer 1967, neutron, '
                                        'compared' ) )
    fetch.mp_cif( p, 30247, note = 'DFT' )
    fetch.phonondb( p, 30247, '0cd371ad-3813-43ea-ba14-8aae0c0872b0',
                    note = 'P-3m1, compared' )
    fetch.phonondb( p, 626143, 'fd71244d-b8f1-48b8-908c-21e598d29d8b',
                    note = 'C2, H off the 3-fold axis, compared' )
    fetch.janaf( p, 'H-057', note = 'Mg(OH)2 crystal' )
    fetch.janaf( p, 'Mg-008', note = 'MgO crystal, for the decomposition' )
    fetch.janaf( p, 'H-064', note = 'H2O gas, for the decomposition' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
