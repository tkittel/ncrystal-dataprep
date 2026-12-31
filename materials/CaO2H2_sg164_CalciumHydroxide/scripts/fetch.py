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
