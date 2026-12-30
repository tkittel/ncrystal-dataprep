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
# the structures compared, the phonons of phonondb and the force constants of
# the Materials Project (VDOS candidates and uij), the NIST-JANAF table of
# ZrO2 and the EXFOR data of Koester et al. (1981) on Zr (a check of the
# element data of NCrystal). Also writes the values transcribed from tables
# of Igawa et al. (1993), Igawa and Ishii (2001) and Kuwabara et al. (2005).

from ncdataprep import fetch

# Values from independent transcriptions of the tables, checked against the
# page images.

# N. Igawa, Y. Ishii, T. Nagasaki, Y. Morii, S. Funahashi and H. Ohno, J.
# Am. Ceram. Soc. 76 (1993) 2673, Table I (p. 2674, model 2) and Table II
# (p. 2675, temperature 298 K of the present work).
igawa1993 = """\
# N. Igawa et al., J. Am. Ceram. Soc. 76 (1993) 2673, Table I, model 2:
# neutron powder diffraction at room temperature (298 K in Table II), Zr
# (with 1 at.% Hf) at 2a (0,0,0), O at 4d (0,1/2,z) of P4_2/nmc (origin
# choice 1), equivalent B in Aa^2, anisotropic temperature factors beta_ij
# (dimensionless). beta12 = beta23 = 0 for both sites and beta13 = 0 for
# Zr, as printed. The uncertainties of the beta_ij are printed as e.g.
# "3.84 x 10^-3 +- 0.001": read as absolute (0.001), since a share of the
# power of ten would give 0.03%, far below what a powder refinement gives.
quantity,value,err
a_nm,0.3591,0.0001
c_nm,0.5169,0.0001
Zr_B,0.40,
Zr_b11,3.84e-3,0.001
Zr_b22,3.84e-3,0.001
Zr_b33,7.60e-3,0.001
O_z,0.204,0.004
O_B,0.44,
O_b11,5.66e-3,0.002
O_b22,6.23e-3,0.002
O_b33,6.71e-3,0.001
O_b13,4.54e-3,0.002
Rwp,8.0,
Rp,6.3,
RB,1.9,
"""

# N. Igawa and Y. Ishii, J. Am. Ceram. Soc. 84 (2001) 1169, Table I.
igawa2001 = """\
# N. Igawa and Y. Ishii, J. Am. Ceram. Soc. 84 (2001) 1169, Table I
# (p. 1170): Zr (with 1 at.% Hf) at 2a (0,0,0), O at 4d (0,1/2,z),
# equivalent isotropic B in Aa^2 (printed without uncertainties).
T_K,a_nm,a_err,c_nm,c_err,O_z,O_z_err,Zr_B,O_B,Rwp,Rp,RB
773,0.3612,0.0001,0.5212,0.0001,0.201,0.004,0.993,1.840,13.2,9.7,6.1
973,0.3626,0.0002,0.5235,0.0004,0.199,0.010,1.027,2.152,12.9,9.4,5.4
1273,0.3642,0.0001,0.5275,0.0001,0.198,0.005,1.680,2.423,13.8,10.1,6.7
1473,0.3646,0.0001,0.5285,0.0001,0.196,0.003,1.950,3.090,13.7,9.9,6.5
"""

# A. Kuwabara, T. Tohei, T. Yamamoto and I. Tanaka, Phys. Rev. B 71 (2005)
# 064301, Tables II and III, rows of t-ZrO2.
kuwabara2 = """\
# A. Kuwabara et al., Phys. Rev. B 71 (2005) 064301, Table II, t-ZrO2:
# frequencies (cm-1) of the IR active modes, the present calculation, the
# calculations a, b, c and the experiment d (Pecharroman et al. 1996), the
# LO modes in the row after their TO mode. Footnotes of Table II: a Ref.
# 47 (Zhao and Vanderbilt 2002), b Ref. 51 (Rignanese et al. 2001), c Ref.
# 54 (Mirgorodsky et al. 1999), d Ref. 55 (Pecharroman et al., J. Appl.
# Phys. 80, 15 (1996)).
present_invcm,present_sym,calc_a,calc_b,calc_c,expt_d
76,Eu,154,152.7,146,164
,,,270.5 (LO),,232 (LO)
325,A2u,334,338.5,274,339
,,,663.8 (LO),,354 (LO)
435,Eu,437,449.4,446,467
,,,734.1 (LO),,650 (LO)
"""

kuwabara3 = """\
# A. Kuwabara et al., Phys. Rev. B 71 (2005) 064301, Table III, t-ZrO2:
# frequencies (cm-1) of the Raman active modes, the present calculation,
# the calculations a and b and the experiments c (Merle et al. 2002), d
# (Bouvier and Lucazeau 2000) and e (Kjerulf-Jensen et al. 1996), other
# assignments in brackets. Footnotes of Table III: a Ref. 51 (Rignanese
# et al. 2001), b Ref. 54 (Mirgorodsky et al. 1999), c Ref. 58, d Ref. 59,
# e Ref. 60.
present_invcm,present_sym,calc_a,calc_b,expt_c,expt_d,expt_e
126,Eg,146.7,191,146,149,148
286,B1g,259.1 (A1g),242,318,269 (Eg),265
290,A1g,330.5 (B1g),282,270,319 (B1g),322
411,Eg,473.7,483,458,461,466
569,B1g,607.0,589,602,602 (A1g),609
625,Eg,659.2,659,648,648 (B1g),642
"""

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'ZrO2_sg137_Zirconia.ncmat' )
    fetch.cod_cif( p, 2300612, note = ( 'Lutterotti and Scardi 1990, X-ray'
                                        ' powder, cited by the data file' ) )
    fetch.cod_cif( p, 1526427, note = ( 'Igawa and Ishii 2001, neutron'
                                        ' powder at 773K, compared' ) )
    fetch.cod_cif( p, 1539831, note = ( 'Bondars et al. 1995, compared' ) )
    fetch.cod_cif( p, 9015117, note = ( 'Howard et al. 1988, Y-doped'
                                        ' tetragonal zirconia, compared' ) )
    fetch.mp_cif( p, 2574, note = 'DFT, compared' )
    fetch.phonondb( p, 2574, 'c83522d9-dd7e-4f0c-991c-f8e4c90cf312',
                    note = 'VDOS candidate and uij' )
    fetch.mp_phonon_dos( p, 2574, note = 'total phonon DOS' )
    fetch.mp_force_constants( p, 2574, note = ( 'force constants (pheasy),'
                                                ' VDOS candidate and uij' ) )
    fetch.mp_born( p, 2574 )
    fetch.janaf( p, 'O-052', note = ( 'ZrO2, monoclinic to 1478K, then'
                                      ' tetragonal (phase II)' ) )
    fetch.exfor( p, [ '21842023', '21842032' ], note = ( 'Koester et al.'
                                                         ' 1981, Zr at 1.26'
                                                         ' and 5.19 eV' ) )
    for fn, text, origin, doi in (
            ( 'igawa1993_table1.csv', igawa1993, 'N. Igawa et al., J. Am.'
              ' Ceram. Soc. 76 (1993) 2673',
              '10.1111/j.1151-2916.1993.tb03999.x' ),
            ( 'igawa2001_table1.csv', igawa2001, 'N. Igawa and Y. Ishii,'
              ' J. Am. Ceram. Soc. 84 (2001) 1169',
              '10.1111/j.1151-2916.2001.tb00808.x' ),
            ( 'kuwabara2005_table2.csv', kuwabara2, 'A. Kuwabara et al.,'
              ' Phys. Rev. B 71 (2005) 064301', '10.1103/PhysRevB.71.064301' ),
            ( 'kuwabara2005_table3.csv', kuwabara3, 'A. Kuwabara et al.,'
              ' Phys. Rev. B 71 (2005) 064301',
              '10.1103/PhysRevB.71.064301' ) ):
        note = 'values transcribed from the tables'
        if fn == 'igawa1993_table1.csv':
            note += ( ', uncertainties of beta_ij read as absolute (see the'
                      ' header of the file)' )
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values', note = note ).write_text( text )
    p.write()

if __name__ == '__main__':
    main()
