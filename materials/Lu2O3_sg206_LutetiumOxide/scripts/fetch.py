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
# structures compared, the phonons of phonondb and the phonon DOS of the
# Materials Project. The cell used (Zeler et al. 2014) is not in COD (see
# README.md). Also measured total cross sections of Lu from Lu2O3 samples
# (EXFOR, oxygen subtracted). NIST-JANAF has no table of Lu2O3, and EXFOR no
# total cross sections of Lu2O3 itself (see README.md). And, in TABLES,
# the single crystal refinements of Guzik et al. 2014, and the thermal cross
# sections and the Lu-176 resonance of Zimmerman et al. 1967, transcribed.

from ncdataprep import fetch

GUZIK = ( '10.1021/cg500225v',
          'M. Guzik, J. Pejchal, A. Yoshikawa, A. Ito, T. Goto, M. Siczek, T.'
          ' Lis and G. Boulon, Cryst. Growth Des. 14 (2014) 3327' )

ZIMMERMAN = ( '10.1016/0375-9474(67)90861-5',
              'R. L. Zimmerman, L. Q. Amaral, R. Fulfaro, M. C. Mattos, M.'
              ' Abreu and R. Stasiulevicius, Nucl. Phys. A 95 (1967) 683' )

TABLES = {
    'zimmerman1967_table1.csv' : ( *ZIMMERMAN, '''\
# R. L. Zimmerman, L. Q. Amaral, R. Fulfaro, M. C. Mattos, M. Abreu and R.
# Stasiulevicius, "Neutron cross sections of Pr, Yb, Lu, Er, Ho and Tm",
# Nucl. Phys. A 95 (1967) 683, Table 1 (p. 692): thermal (0.025 eV) total
# cross section measured by transmission on high purity oxide powders at
# room temperature, with the absorption and nuclear scattering derived from
# its energy dependence (0.001 to 1 eV), in barn per rare earth atom
# (natural element, O subtracted). The rest of the total, for Ho, Tm, Er and
# Yb, is paramagnetic scattering. The Er scattering, printed in brackets, is
# assumed (scattering_assumed 1, p. 689). The partial cross sections have
# larger errors, and the scattering includes interference with resonance
# scattering, so it is not necessarily the potential scattering (p. 691).
element,total_b,total_err,absorption_b,absorption_err,scattering_b,scattering_err,scattering_assumed
Pr,17.6,0.5,11.5,1.0,3,1,0
Yb,64,2,37,5,22,5,0
Lu,82,3,74,3,8,2,0
Er,192,6,150,8,15,5,1
Ho,98,2,60,2,10,2,0
Tm,134,2,106,3,12,2,0
''' ),
    'zimmerman1967_lu176_resonance.csv' : ( *ZIMMERMAN, '''\
# R. L. Zimmerman et al., Nucl. Phys. A 95 (1967) 683, text of p. 690 and
# Fig. 7: Breit-Wigner parameters of the resonance of Lu-176 fitted to the
# total cross section of natural Lu (Lu2O3 powder) from 0.001 to 1 eV:
# resonance energy E0, total width Gamma and reduced neutron width
# Gamma_n^0. S-wave, interference with potential scattering negligible,
# nuclear scattering taken constant (8(2) barn, Table 1). Of the thermal
# absorption of Lu, 74(3) barn, about 11 barn come from bound states (p.
# 691).
parameter,value,error,unit
E0,0.145,0.001,eV
Gamma,63,2,meV
Gamma_n^0,0.225,0.005,meV
''' ),
    'guzik2014_table2.csv' : ( *GUZIK, '''\
# M. Guzik et al., Cryst. Growth Des. 14 (2014) 3327, Table 2 (p. 3332):
# atomic parameters of two Lu2O3 single crystals, single crystal X-ray at
# 298(2) K, Mo K-alpha, Ia-3 (Table 1: crystal 1 grown by micro-pulling-
# down, yellow, a = 10.364(2) Aa, R1 0.0420, mu = 70.28/mm, crystal 2 a
# laser heated pedestal growth fibre, colourless, a = 10.403(2) Aa, R1
# 0.0350, mu = 69.49/mm). Ueq in Aa^2 (unit not printed). Errors in units
# of the last digits, as printed.
crystal,atom,Wyckoff,x,x err,y,y err,z,z err,Ueq,Ueq err,unsure
1,Lu1,8b,0.25,,0.25,,0.25,,0.00524,5,0
1,Lu2,24d,0.46682,2,0,,0.25,,0.00462,3,0
1,O,48e,0.3917,2,0.1532,2,0.3799,2,0.0064,3,0
2,Lu1,8b,0.25,,0.25,,0.25,,0.00429,3,0
2,Lu2,24d,0.46683,2,0,,0.25,,0.00394,3,0
2,O,48e,0.39134,18,0.15256,19,0.38008,17,0.0060,2,0
''' ),
    'guzik2014_table3.csv' : ( *GUZIK, '''\
# M. Guzik et al., Cryst. Growth Des. 14 (2014) 3327, Table 3 (p. 3333):
# cubic lattice constants of the two single crystals, of crystal 1 ground
# (powder X-ray) and of a transparent ceramic (spark plasma sintered), at
# 298 K. The volume unit is printed as cm^3 (for Aa^3). Errors in units of
# the last digits, as printed.
sample,a (A),a (A) err,V (cm^3 as printed),V (cm^3 as printed) err,unsure
single crystal 1,10.364,2,1113.2,6,0
single crystal 2,10.403,2,1125.8,6,0
grinded crystal 1,10.3636,1,1113.09,3,0
transparent ceramic,10.39120,6,1122.01,2,0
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
    fetch.upstream_ncmat( p, 'Lu2O3_sg206_LutetiumOxide.ncmat' )
    fetch.cod_cif( p, 1548517, note = ( 'Pavlik et al. 2017, at 1123K, cited '
                                        'by the old file' ) )
    fetch.cod_cif( p, 1537844, note = 'Bommer 1939, no refined positions' )
    fetch.mp_cif( p, 1427, note = 'DFT, positions used' )
    fetch.phonondb( p, 1427, '11b3d71d-b553-461d-89de-b3c05486374d' )
    fetch.mp_phonon_dos( p, 1427, note = ( 'DFT (VASP, pheasy), at its '
                                           'relaxed cell' ) )
    fetch.exfor( p, [ '21025004', '30224021' ],
                 note = ( 'Brunner and Widder 1967 and Zimmerman et al. '
                          '1967, Lu2O3 powders, O subtracted' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
