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
# structures compared (Desgranges et al. 1993 used, with its uij), phonons of
# phonondb (the P-3m1 entry and a C2 one with H off the 3-fold axis) and the
# force constants of the Materials Project, the NIST-JANAF table of
# Ca(OH)2, and tables of publications (transcribed as printed, in CSV
# files).

from ncdataprep import fetch

BUSING = ( '10.1063/1.1743345',
           'W. R. Busing and H. A. Levy, J. Chem. Phys. 26 (1957) 563' )
XU = ( '10.1016/j.jssc.2007.03.004',
       'H. Xu, Y. Zhao, S. C. Vogel, L. L. Daemen and D. D. Hickmott, J. Solid'
       ' State Chem. 180 (2007) 1519' )

TABLES = {
    'busing1957_tableI.csv' : ( *BUSING, '''\
# Busing and Levy, J. Chem. Phys. 26 (1957) 563, Table I (p. 564): z of O
# and H, temperature factor coefficients B(x) (along a) and B(z) (along c)
# in Aa^2 (exp(-1/4 (B(x) h^2 a*^2 + B(z) l^2 c*^2)), only the h0l zone was
# measured) and scale factor, at 20 C and -140 C, with probable errors.
# Single crystal neutron diffraction (1.062 Aa), P-3m1, O and H at
# +-(1/3, 2/3, z). Columns: parameter, value and error at each temperature,
# unsure (0: read without doubt).
parameter,20 C,sd_20C,-140 C,sd_-140C,unsure
zO,0.2341,0.0003,0.2346,0.0002,0
zH,0.4248,0.0006,0.4280,0.0004,0
"B(Ca,x)",0.70,0.07,0.30,0.04,0
"B(Ca,z)",1.25,0.09,0.62,0.05,0
"B(O,x)",0.73,0.05,0.39,0.03,0
"B(O,z)",0.93,0.05,0.52,0.03,0
"B(H,x)",4.23,0.14,3.31,0.08,0
"B(H,z)",1.34,0.10,0.82,0.06,0
Scale factor,0.970,0.009,0.968,0.003,0
''' ),
    'busing1957_tableIII.csv' : ( *BUSING, '''\
# Busing and Levy, J. Chem. Phys. 26 (1957) 563, Table III (p. 566): cell
# (Aa) and distances (Aa) at 20 C and -140 C. The cell is not measured
# there: that of Bunn et al. (kX times 1.00206), brought to -140 C with the
# expansion of Megaw. O-H: the apparent distance c (zH - zO).
distance,20 C,sd_20C,-140 C,sd_-140C,unsure
a,3.5918,0.0003,3.5862,0.0006,0
c,4.9063,0.0007,4.8801,0.0017,0
Ca-O,2.371,0.001,2.366,0.001,0
O-O,3.333,0.002,3.316,0.002,0
H-H,2.202,0.002,2.186,0.001,0
O-H (a),0.936,0.003,0.944,0.002,0
''' ),
    'baddourhadjean1995_table2.csv' : ( '10.1016/0301-0104(95)00155-H', (
        'R. Baddour-Hadjean, F. Fillaux, N. Floquet, S. Belushkin, I.'
        ' Natkaniec, L. Desgranges and D. Grebille, Chem. Phys. 197 (1995)'
        ' 81' ), '''\
# Baddour-Hadjean et al., Chem. Phys. 197 (1995) 81, Table 2 (p. 85): band
# positions (cm-1) and assignments of Ca(OH)2: infrared at 300 K and Raman
# at 300 K and 13 K from the literature (reference numbers of the
# publication beside them), INS at 20 K of an oriented crystal (a, Q along
# c, TFXA) and of a powder (b, NERA-PR), with the intensities as printed (vs
# very strong, s strong, m medium, w weak, vw very weak, sh shoulder). The
# assignment A2u(OH) is printed beside 3632 and belongs to the group 3623,
# 3632, 3647. Columns as printed, unsure (0: read without doubt).
IR_300K,ref_IR,Raman_300K,ref_R300,Raman_13K,ref_R13,INS_20K_crystal_a,int_a,INS_20K_powder_b,int_b,assignment,unsure
,,,,,,,,56,m,acoustic,0
,,,,,,95,m,95,m,acoustic,0
,,247,"7,10",,,247,w,,,A1g(T),0
,,258,15,262,15,261,m,264,m,A1g(T),0
,,,,,,287,w,292,s,Eu(T),0
319,15,,,,,311,sh,310,vs,Eu(T),0
345,13,,,,,331,vs,330,vs,A2u(T),0
,,359,"7,10",,,,,,,Eg(T),0
,,362,15,367,15,372,w,371,m,Eg(T),0
368,15,,,,,,,,,acoust+A1g,0
431,15,,,,,,,,,acoust+Eu/A2u,0
474,15,,,,,,,,,acoust+Eg,0
561,15,,,,,560,w,560,vs,Eu(R),0
,,678,15,675,15,680,w,680,vs,Eg(R),0
,,,,,,,,1050,w,2Eu(R),0
,,,,,,,,1380,w,2Eg(R),0
,,3618,15,,,,,,,A1g(OH),0
3623,15,,,,,,,,,,0
3632,15,,,,,,,,,A2u(OH),0
3647,15,,,,,,,,,,0
,,,,,,3698,vs,,,nu OH,0
,,,,,,3980,m,,,nu OH+Eu(T),0
,,,,,,4270,w,,,nu OH+Eu(R),0
,,,,,,4390,vw,,,nu OH+Eg(R),0
''' ),
    'xu2007_table2.csv' : ( *XU, """\
# Xu et al., J. Solid State Chem. 180 (2007) 1519, Table 2 (p. 1522): cell of
# Ca(OD)2 (Aa, Aa^3) and agreement indices against temperature (K).
# Uncertainties in the sd columns. unsure: 0 read without doubt.
# Sample (p. 1520): Ca(OD)2 powder made from CaO (from CaCO3 heated at
# 1233 K) and D2O, dried at about 373 K in vacuum. Time-of-flight neutron
# powder diffraction (HIPPO, LANSCE) under vacuum at 308 K and from 343 to
# 643 K in steps of 30 K, Rietveld refinement with D over three sites
# (x, 2x, z) and isotropic displacements. CaO appears from 613 K (1.2 mol% at
# 613 K, p. 1521).
T (K),a (A),a (A) sd,c (A),c (A) sd,V (A^3),V (A^3) sd,Rwp (%),chi2,unsure
308,3.60045,0.00009,4.9113,0.0002,55.136,0.004,1.13,3.18,0
343,3.60214,0.00007,4.9189,0.0002,55.274,0.003,0.84,4.68,0
373,3.60352,0.00007,4.9269,0.0002,55.406,0.003,0.83,4.54,0
403,3.60483,0.00008,4.9345,0.0002,55.532,0.003,0.82,4.45,0
433,3.60600,0.00008,4.9415,0.0002,55.647,0.003,0.80,4.23,0
463,3.60725,0.00008,4.9491,0.0002,55.771,0.003,0.79,4.05,0
493,3.60822,0.00008,4.9560,0.0002,55.878,0.003,0.79,3.99,0
523,3.60966,0.00008,4.9642,0.0002,56.016,0.003,0.76,4.27,0
553,3.61096,0.00009,4.9723,0.0002,56.148,0.003,0.77,3.86,0
583,3.6122,0.0001,4.9809,0.0002,56.282,0.003,0.77,3.75,0
613,3.6136,0.0001,4.9894,0.0002,56.423,0.003,0.73,3.38,0
643,3.6150,0.0001,4.9978,0.0002,56.560,0.004,0.74,3.40,0
""" ),
    'xu2007_table3.csv' : ( *XU, """\
# Xu et al., J. Solid State Chem. 180 (2007) 1519, Table 3 (p. 1522): z of O,
# x and z of D (y = 2x) and Uiso of Ca, O and D in units of 0.01 Aa^2 against
# temperature T_K (K), Ca at the origin and O at (1/3, 2/3, z), P-3m1. z(D) at
# 493 K is printed 0.4080(3), between 0.4192 (463 K) and 0.4169 (523 K), while
# the distances of Table 4 at 493 K follow the trend: about 0.4180 is meant.
# Uncertainties in the _sd columns. unsure: 1 for z(D) at 493 K.
# Sample (p. 1520): Ca(OD)2 powder made from CaO (from CaCO3 heated at
# 1233 K) and D2O, dried at about 373 K in vacuum. Time-of-flight neutron
# powder diffraction (HIPPO, LANSCE) under vacuum at 308 K and from 343 to
# 643 K in steps of 30 K, Rietveld refinement with D over three sites
# (x, 2x, z) and isotropic displacements. CaO appears from 613 K (1.2 mol% at
# 613 K, p. 1521).
T_K,z(O),z(O)_sd,x(D),x(D)_sd,z(D),z(D)_sd,Uiso(Ca),Uiso(Ca)_sd,Uiso(O),Uiso(O)_sd,Uiso(D),Uiso(D)_sd,unsure
308,0.2339,0.0002,0.3665,0.0004,0.4252,0.0002,0.55,0.04,1.16,0.03,2.40,0.05,0
343,0.2334,0.0001,0.3677,0.0003,0.4232,0.0002,0.87,0.04,1.33,0.03,2.60,0.04,0
373,0.2330,0.0002,0.3688,0.0003,0.4221,0.0002,1.03,0.04,1.46,0.03,2.91,0.05,0
403,0.2327,0.0002,0.3694,0.0004,0.4208,0.0002,1.11,0.04,1.65,0.03,3.21,0.05,0
433,0.2326,0.0002,0.3700,0.0004,0.4200,0.0002,1.22,0.04,1.80,0.03,3.43,0.06,0
463,0.2322,0.0002,0.3703,0.0004,0.4192,0.0003,1.32,0.04,1.94,0.03,3.74,0.06,0
493,0.2318,0.0002,0.3709,0.0004,0.4080,0.0003,1.44,0.05,2.06,0.03,3.96,0.06,1
523,0.2314,0.0002,0.3715,0.0004,0.4169,0.0003,1.57,0.05,2.23,0.03,4.19,0.07,0
553,0.2311,0.0002,0.3717,0.0005,0.4163,0.0003,1.59,0.05,2.43,0.04,4.42,0.07,0
583,0.2305,0.0003,0.3729,0.0005,0.4148,0.0003,1.79,0.05,2.51,0.04,4.59,0.08,0
613,0.2301,0.0003,0.3728,0.0005,0.4140,0.0004,1.84,0.05,2.71,0.04,4.91,0.08,0
643,0.2298,0.0003,0.3736,0.0006,0.4131,0.0004,2.10,0.06,2.86,0.04,5.1,0.1,0
""" ),
    'xu2007_table4.csv' : ( *XU, """\
# Xu et al., J. Solid State Chem. 180 (2007) 1519, Table 4 (p. 1522):
# distances (Aa) against temperature T_K (K). O-O is the edge shared by two CaO6
# octahedra, D-D the distance between the three D sites around one O.
# Uncertainties in the _sd columns. unsure: 0 read without doubt.
# Sample (p. 1520): Ca(OD)2 powder made from CaO (from CaCO3 heated at
# 1233 K) and D2O, dried at about 373 K in vacuum. Time-of-flight neutron
# powder diffraction (HIPPO, LANSCE) under vacuum at 308 K and from 343 to
# 643 K in steps of 30 K, Rietveld refinement with D over three sites
# (x, 2x, z) and isotropic displacements. CaO appears from 613 K (1.2 mol% at
# 613 K, p. 1521).
T_K,Ca-O,Ca-O_sd,O-O,O-O_sd,D-D,D-D_sd,O-D,O-D_sd,D...D,D...D_sd,D...O,D...O_sd,unsure
308,2.3751,0.0004,3.099,0.001,0.358,0.004,0.962,0.001,2.115,0.001,2.511,0.002,0
343,2.3755,0.0004,3.098,0.001,0.371,0.003,0.958,0.001,2.120,0.001,2.517,0.002,0
373,2.3762,0.0004,3.098,0.001,0.383,0.004,0.957,0.001,2.123,0.001,2.519,0.002,0
403,2.3770,0.0004,3.099,0.001,0.390,0.004,0.955,0.001,2.127,0.001,2.523,0.002,0
433,2.3781,0.0004,3.101,0.001,0.397,0.004,0.954,0.001,2.130,0.001,2.526,0.002,0
463,2.3787,0.0005,3.102,0.001,0.400,0.004,0.954,0.001,2.133,0.001,2.531,0.002,0
493,2.3789,0.0005,3.101,0.002,0.406,0.004,0.953,0.001,2.137,0.002,2.536,0.003,0
523,2.3797,0.0005,3.102,0.002,0.413,0.005,0.951,0.001,2.141,0.002,2.541,0.003,0
553,2.3804,0.0006,3.103,0.002,0.415,0.005,0.952,0.002,2.144,0.002,2.545,0.003,0
583,2.3807,0.0006,3.102,0.002,0.429,0.005,0.951,0.002,2.148,0.002,2.549,0.003,0
613,2.3813,0.0006,3.102,0.002,0.428,0.005,0.950,0.002,2.153,0.002,2.557,0.003,0
643,2.3821,0.0008,3.103,0.002,0.437,0.006,0.951,0.002,2.156,0.002,2.560,0.004,0
""" ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'CaO2H2_sg164_CalciumHydroxide.ncmat' )
    fetch.cod_cif( p, 1001768, note = ( 'Desgranges et al. 1993, neutron, H '
                                        'on the 3-fold axis, structure and '
                                        'uij used' ) )
    fetch.cod_cif( p, 1001787, note = ( 'Desgranges et al. 1993, H '
                                        'disordered off the axis, compared' ) )
    fetch.cod_cif( p, 1008781, note = ( 'Busing and Levy 1957, neutron, '
                                        'compared' ) )
    fetch.cod_cif( p, 1000045, note = 'Busing and Levy 1957, compared' )
    fetch.cod_cif( p, 1529752, note = 'Chaix-Pluchery et al. 1987, compared' )
    fetch.cod_cif( p, 9000113, note = 'Henderson and Gutowsky 1962, compared' )
    fetch.cod_cif( p, 7020138, note = 'Nielsen et al. 2012, 298K, compared' )
    fetch.mp_cif( p, 23879, note = 'DFT' )
    fetch.mp_force_constants( p, 23879, note = ( 'DFT (VASP, pheasy), at '
                                                 'its relaxed cell' ) )
    fetch.mp_born( p, 23879 )
    fetch.phonondb( p, 23879, 'f5b9281b-dded-4072-9be7-00e15e28beb5',
                    note = 'P-3m1, compared' )
    fetch.phonondb( p, 626644, '5b9a8d57-0582-41cf-8eab-46698beb0ff2',
                    note = 'C2, H off the 3-fold axis, compared' )
    fetch.janaf( p, 'Ca-020', note = 'Ca(OH)2 crystal' )
    fetch.janaf( p, 'Ca-027', note = 'CaO crystal, for the decomposition' )
    fetch.janaf( p, 'H-064', note = 'H2O gas, for the decomposition' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
