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
# the structures compared, the phonons of phonondb and the heat capacity
# and entropy from the NIST-JANAF tables. Also writes the values of KF
# transcribed from tables of publications: the dielectric constants and
# transverse optical frequency at Gamma (Lowndes and Martin 1969) and the
# temperature factor (Butt et al. 1993). EXFOR has no total cross sections
# of KF in the thermal range (see README.md).

from ncdataprep import fetch

# R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969) 473,
# Tables 2, 3 and 6 (pp. 481-483), row F, column K.
lowndes = """\
# R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969) 473:
# static dielectric constant e0 (Table 2, p. 481), frequency w0 of the
# transverse optical mode at Gamma (cm-1, Table 3, p. 482, uncertainty
# about 0.5%) and high-frequency dielectric constant einf (Table 6, p. 483,
# the value at 2K derived from that at 290K, marked * there) of KF.
T_K,e0,w0_invcm,einf
2,5.11,201.5,1.86
290,5.50,194,1.85
"""

# N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171,
# Table 1 (p. 172), row KF.
butt = """\
# N. M. Butt, J. Bashir and M. Nasir Khan, Acta Cryst. A49 (1993) 171,
# Table 1 (p. 172): recommended temperature factors of KF at room
# temperature (293K). Only the mass-weighted average of those of K and F,
# Bbar (Aa^2, with its uncertainty), and the Debye temperature (K) are
# given, from their references [16] (Beg et al., Phys. Status Solidi B 106
# (1981) K43) and [23] (Buhrer, Phys. Status Solidi 41 (1970) 789).
compound,T_K,Bbar_AA2,Bbar_err_AA2,Theta_K,Theta_err_K
KF,293,1.21,0.02,316,3
"""

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'KF_sg225_PotassiumFlouride.ncmat' )
    fetch.cod_cif( p, 9008652, note = ( 'Wyckoff 1963 (AMCSD), cited by the'
                                        ' data file, a=5.347' ) )
    fetch.cod_cif( p, 1010978, note = ( 'Broch, Oftedal and Pabst 1929,'
                                        ' a=5.3437, compared' ) )
    fetch.mp_cif( p, 463, note = 'DFT, compared' )
    fetch.phonondb( p, 463, '9f410c8e-1a31-4e42-b083-bd3c4b0834e8' )
    fetch.janaf( p, 'F-017', note = ( 'Cp and S of crystalline KF, per mol'
                                      ' of KF' ) )
    for fn, text, origin, doi in (
            ( 'lowndes1969_tables.csv', lowndes, 'R. P. Lowndes and D. H.'
              ' Martin, Proc. R. Soc. Lond. A 308 (1969) 473',
              '10.1098/rspa.1969.0021' ),
            ( 'butt1993_table1.csv', butt, 'N. M. Butt, J. Bashir and M.'
              ' Nasir Khan, Acta Cryst. A49 (1993) 171',
              '10.1107/S0108767392006974' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the tables' ).write_text( text )
    p.write()

if __name__ == '__main__':
    main()
