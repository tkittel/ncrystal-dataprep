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
# structures compared, the phonons of phonondb and of the Materials Project,
# the heat capacity from the NIST-JANAF tables (beta and alpha SiC), and the
# heat capacity of Kelley 1941 and the phonon frequencies of Serrano et al.
# 2002 transcribed from their tables. EXFOR has no thermal cross sections of
# SiC (see README.md).

from ncdataprep import fetch

# Tables of publications, transcribed (all rows needed, digits as printed).

KELLEY = ( '10.1021/ja01849a072', (
    'K. K. Kelley, J. Am. Chem. Soc. 63 (1941) 1137' ) )
SERRANO = ( '10.1063/1.1484241', (
    'J. Serrano et al., Appl. Phys. Lett. 80 (2002) 4360' ) )
TABLES = {
    'serrano2002_tableI.csv' : ( *SERRANO, '''\
# J. Serrano, J. Strempfer, M. Cardona, M. Schwoerer-Bohning, H. Requardt,
# M. Lorenzen, B. Stojetz, P. Pavone and W. J. Choyke, "Determination of the
# phonon dispersion of zinc blende (3C) silicon carbide by inelastic x-ray
# scattering", Appl. Phys. Lett. 80 (2002) 4360, Table I (p. 4362):
# frequencies (cm^-1) of phonons of 3C-SiC at high symmetry points, measured
# by inelastic X-ray scattering at 300K on a single crystal (IXS, with its
# error IXS_sd), from other experiments (footnote c: Raman at 300K, e:
# photoluminescence at 2K, f: Raman of 6H-SiC at 300K) and calculated (DFPT,
# LDA, 0K). The notes are the footnotes of the table. Footnote d: values at
# K interpolated from those at q=0.7 [110] and -0.8 [110]. Nonequivalent
# transverse phonons at K ordered by frequency. Text (p. 4361): frequencies
# determined within 2 cm^-1, cell measured from several Bragg reflections
# a=4.360(2) Aa.
point,mode,IXS,IXS_sd,IXS_note,other,other_sd,other_note,theory,theory_note
Gamma,TO,793,2,,796,1,c,793.1,
Gamma,LO,,,,971,1,c,974.8,
K,TA1,368,1,d,,,,355.7,d
K,TA2,450,2,d,,,,445.3,d
K,LA,565,2,d,,,,569.3,d
K,TO1,758,2,d,,,,758.4,d
K,TO2,,,,,,,762.1,d
K,LO,849,3,d,,,,862.0,d
X,TA,373,1,,372.6,,e,370.2,
X,LA,644,6,,639.6,,e,635.1,
X,TO,759,2,,763.0,,e,763.8,
X,LO,,,,829.9,,e,834.4,
L,TA,265,1,,265,1,f,263.6,
L,LA,615,2,,,,,615.9,
L,TO,758,2,,766,1,f,767.1,
L,LO,,,,,,,845.6,
''' ),
    'kelley1941_sic.csv' : ( *KELLEY, '''\
# Kelley, J. Am. Chem. Soc. 63 (1941) 1137, Table I (p. 1138), the SiC part:
# heat capacity Cp of crystalline SiC in defined calories (4.1833
# international joules) per K and gram formula mass (40.07 g). SiC of the
# Norton Company, light green and semitransparent, reported as 99% SiC,
# the main impurity 0.6% SiO2, 220.4 g (p. 1137). The polytype is not
# stated. The values are corrected for the SiO2 (taken as quartz, by 3.60%
# at 54.3 K and 0.08% at 295 K), average error believed not above 0.5%
# apart from that correction (p. 1138). Temperature scale not stated.
T_K,Cp_cal_per_K_mol
54.3,0.139
58.2,0.186
62.1,0.238
66.2,0.303
70.6,0.376
75.2,0.462
80.7,0.573
85.4,0.674
94.9,0.894
104.6,1.134
114.7,1.410
124.7,1.691
135.1,1.993
145.2,2.284
155.4,2.577
165.7,2.883
176.0,3.193
185.6,3.467
195.8,3.758
205.4,4.040
215.6,4.332
225.9,4.619
235.8,4.882
245.6,5.141
255.7,5.393
265.7,5.616
276.1,5.908
284.8,6.084
294.6,6.283
''' ),
    'kelley1941_table2.csv' : ( *KELLEY, '''\
# Kelley, J. Am. Chem. Soc. 63 (1941) 1137, Table II (p. 1139), the SiC
# column: entropy at 298.16 K in defined calories per K and gram formula
# mass, below 53.1 K extrapolated with a T^3 law, from 53.1 K by graphical
# integration of the measurements.
part,S_cal_per_K_mol,uncertainty
0-53.1 K extrapolated,0.043,
53.1-298.16 K graphical,3.905,
S(298.16 K),3.95,0.04
''' ),
}

def tables( p ):
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}',
               terms = 'publication-values', doi = doi,
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'SiC-beta_sg216_BetaSiliconCarbide.ncmat' )
    fetch.cod_cif( p, 1010995, note = 'Braekken 1930, cited by the old file' )
    fetch.cod_cif( p, 1011031, note = 'Burdick and Owen 1918' )
    fetch.cod_cif( p, 9008856, note = 'Wyckoff 1963' )
    fetch.mp_cif( p, 8062, note = 'DFT' )
    fetch.mp_phonon_dos( p, 8062, note = ( 'DFT (VASP, pheasy), at its '
                                           'relaxed cell' ) )
    fetch.phonondb( p, 8062, '0c24827c-bfb1-4e50-8312-c054ec2069cb' )
    fetch.janaf( p, 'C-101', note = ( 'Cp and S of crystalline beta-SiC, per '
                                      'mol of SiC' ) )
    fetch.janaf( p, 'C-100', note = ( 'Cp and S of crystalline alpha-SiC, '
                                      'per mol of SiC' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
