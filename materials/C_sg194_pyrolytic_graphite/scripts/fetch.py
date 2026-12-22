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
# structures compared, the force constants of the Materials Project (VDOS
# and uij candidate), the SG15 pseudopotential of C (own DFPT), the
# NIST-JANAF table, EXFOR total cross sections, and tables of publications
# (transcribed as printed, in CSV files). Keeps the entries of the inputs
# written once by others: the Materials Project note of ncdataprep
# mpsearch and the points digitised from Fig. 6 of Nicklow et al. (1972).

import json

from ncdataprep import fetch

# W. DeSorbo and W. W. Tyler, J. Chem. Phys. 21 (1953) 1660, Table I.
desorbo = """\
# DeSorbo and Tyler, J. Chem. Phys. 21 (1953) 1660, Table I (p. 1661):
# specific heat of high-purity Acheson graphite (National Carbon Company,
# grade CS, polycrystalline, crystallite size about 230 Aa along c), all
# measured points. Accuracy (p. 1662): about 0.1% above the liquid hydrogen
# temperatures, 2-3% in the hydrogen region.
# Columns: mean temperature (K), temperature step of the measurement (K),
# Cp (cal/(g-atom K), thermochemical calorie 4.184 J).
T,dT,Cp
"""

# A. Ludsteck, Acta Cryst. A28 (1972) 59, Table 1.
ludsteck = """\
# Ludsteck, Acta Cryst. A28 (1972) 59, Table 1 (p. 63): effective Debye
# temperatures of the changes of the mean squared displacements between two
# temperatures (Eq. 6 and 7 of the publication), measured by neutron
# diffraction (002, 004 and 110 reflections) on extruded polycrystalline
# Iso-AMT graphite. par: displacements along c (from 00l), perp: in the
# basal plane (from 110). min, max: extremes from the statistical errors.
# Columns: T1, T2 (K), theta_par, its max and min, theta_perp, its max and
# min (K).
T1,T2,theta_par,theta_par_max,theta_par_min,theta_perp,theta_perp_max,\
theta_perp_min
300,1150,670,770,600,1300,1510,1190
300,1750,690,770,640,1250,1320,1120
300,2150,650,720,590,1100,1200,1030
1150,1750,750,1200,550,1150,1500,950
1750,2150,530,800,450,890,1100,750
"""

# R. Chen and P. Trucano, Acta Cryst. A34 (1978) 979, Table 1.
chen = """\
# Chen and Trucano, Acta Cryst. A34 (1978) 979, Table 1 (p. 980): mean
# squared displacements of graphite at 300K in the basal plane (U11) and
# along c (U33), with the Debye temperatures of the publication. X-ray rows:
# charge density refinements of Chen, Trucano and Stewart (Acta Cryst. A33
# (1977) 823) on small natural single crystals, without and with extinction
# corrections, per site. Ludsteck (1972): from his Debye temperatures of
# 300-1150K. Young and Koppel (1965): from a model frequency spectrum fitted
# to heat capacities. Esd in the last digits in brackets.
# Columns: source, site, U11 (Aa^2), theta11 (K), U33 (Aa^2), theta33 (K).
source,site,U11,theta11,U33,theta33
Chen 1977 no extinction,C1,0.0030(2),1330(60),0.0137(4),533(8)
Chen 1977 no extinction,C2,0.0033(2),1240(60),0.0138(4),531(8)
Chen 1977 with extinction,C1,0.0030(2),1330(60),0.0140(3),527(6)
Chen 1977 with extinction,C2,0.0033(1),1240(30),0.0140(3),527(6)
Ludsteck 1972,,0.0031(6),1300(+210-110),0.0090(20),670(+100-70)
Young and Koppel 1965,,0.0032,1266,0.0098,642
"""

# P. Trucano and R. Chen, Nature 258 (1975) 136, Table 2.
trucano = """\
# Trucano and Chen, Nature 258 (1975) 136, Table 2 (p. 137): neutron
# diffraction on a small natural single crystal (temperature not stated),
# four refinements (in P-1 with free positions and with the layers planar,
# in P2_1/m, and in P6_3/mmc: the table heads the first column P1, the text
# says P-1, with a centre of symmetry at the origin). U11 was not refined
# but fixed at 0.0031 Aa^2 (from Ludsteck 1972), U22 = U11, U12 = U11/2,
# U13 = U23 = 0. C1 at 0,0,1/4 and C2 at 1/3,2/3,1/4 in P6_3/mmc.
# Columns: refinement, R (%), U11 (Aa^2, fixed), U33 of C1, U33 of C2
# (Aa^2, esd in brackets).
refinement,R,U11,U33_C1,U33_C2
P-1 positions free,4.6,0.0031,0.017(1),0.017(1)
P-1 z=1/4,4.6,0.0031,0.017(1),0.017(1)
P2_1/m,4.9,0.0031,0.016(1),0.017(1)
P6_3/mmc,4.2,0.0031,0.016(2),0.017(2)
"""

# R. Nicklow, N. Wakabayashi and H. G. Smith, Phys. Rev. B 5 (1972) 4951,
# Tables II and III, and values stated in the text.
nicklow = """\
# Nicklow, Wakabayashi and Smith, Phys. Rev. B 5 (1972) 4951, Table II (p.
# 4957): force constants of the fourth-neighbour axially symmetric model
# fitted to their phonon frequencies of pyrolytic graphite (neighbours of
# an atom A with atoms above and below it: n = 1, 2, 3 in the basal plane at
# a/sqrt(3), a and 2a/sqrt(3), n = 4 at c/2 along c, with a = 2.45 and
# c = 6.70 Aa, Fig. 7), phi_r radial, phi_t tangential, with the
# uncertainty in percent.
# Columns: neighbour, phi_r, its uncertainty, phi_t, its uncertainty (1e5
# dyn/cm = 100 N/m, %).
n,phi_r,phi_r_err,phi_t,phi_t_err
1,3.62,25,1.99,3
2,1.33,30,-0.520,3
3,-0.037,100,0.288,3
4,0.058,2,0.0077,5
"""

nicklow_elastic = """\
# Nicklow, Wakabayashi and Smith, Phys. Rev. B 5 (1972) 4951, Table III (p.
# 4959): elastic constants of graphite calculated from their force model
# and measured by the velocity of sound (E. S. Seldin, cited there).
# Columns: constant, from the model, its error, measured, its error (1e11
# dyn/cm^2 = 10 GPa).
constant,model,model_err,measured,measured_err
C11,144,20,106,2
C33,3.71,0.05,3.65,0.1
C44,0.46,0.02,0.40,0.04
C66,46,,44,2
"""

def desorbo_table():
    # The rows of Table I of DeSorbo and Tyler, as printed (two columns of
    # the table, in order of temperature).
    rows = """\
12.92,1.744,0.0076 13.77,1.190,0.0091 15.15,1.361,0.0121 16.06,3.186,0.0122
16.20,1.359,0.0142 17.88,1.596,0.0159 18.73,2.130,0.0181 19.93,2.071,0.0198
20.77,1.882,0.0204 22.67,1.895,0.0253 24.47,1.807,0.0283 26.29,1.727,0.0338
30.56,2.327,0.0443 33.57,2.578,0.0583 36.33,2.900,0.0655 39.36,3.351,0.0767
42.48,3.204,0.0920 49.44,3.505,0.116 52.95,3.544,0.132 56.48,3.650,0.153
60.20,3.811,0.165 64.16,3.836,0.186 67.90,3.585,0.205 71.49,3.799,0.231
75.17,3.580,0.251 78.80,3.673,0.278 82.39,3.506,0.295 89.52,5.693,0.340
94.23,6.320,0.368 100.39,6.370,0.412 106.59,6.103,0.433 112.49,5.822,0.473
118.14,5.525,0.528 123.88,5.257,0.567 129.43,5.855,0.607 135.19,5.641,0.654
140.57,5.445,0.690 146.37,6.187,0.742 152.42,5.947,0.802 158.23,5.770,0.841
163.93,5.450,0.906 169.40,5.388,0.946 177.55,6.102,1.004 183.68,5.956,1.035
189.63,5.709,1.110 195.24,5.547,1.157 200.81,5.367,1.207 206.11,4.762,1.243
211.10,5.221,1.304 215.80,4.670,1.319 220.40,4.545,1.388 225.30,5.200,1.398
230.44,5.075,1.456 235.55,4.944,1.503 240.48,4.824,1.549 245.20,4.753,1.587
249.33,4.640,1.618 254.34,5.315,1.666 259.69,5.188,1.705 264.92,5.037,1.768
269.89,4.924,1.809 271.49,4.381,1.816 275.53,4.301,1.847 279.94,4.222,1.886
282.37,3.881,1.907 284.07,4.139,1.923 286.99,4.074,1.950 291.21,4.286,1.991
293.22,3.690,1.982 294.71,4.275,1.984 296.95,3.621,2.021 299.02,4.148,2.043
300.57,3.562,2.057"""
    return desorbo + '\n'.join( rows.split() ) + '\n'

def tables( p ):
    # The tables above, with their provenance.
    for fn, text, doi, origin in (
            ( 'desorbo1953_table1.csv', desorbo_table(), '10.1063/1.1698640',
              'W. DeSorbo and W. W. Tyler, J. Chem. Phys. 21 (1953) 1660' ),
            ( 'ludsteck1972_table1.csv', ludsteck,
              '10.1107/S0567739472000130',
              'A. Ludsteck, Acta Cryst. A28 (1972) 59' ),
            ( 'chen1978_table1.csv', chen, '10.1107/S0567739478002004',
              'R. Chen and P. Trucano, Acta Cryst. A34 (1978) 979' ),
            ( 'trucano1975_table2.csv', trucano, '10.1038/258136a0',
              'P. Trucano and R. Chen, Nature 258 (1975) 136' ),
            ( 'nicklow1972_table2.csv', nicklow, '10.1103/PhysRevB.5.4951',
              'R. Nicklow, N. Wakabayashi and H. G. Smith, Phys. Rev. B 5 '
              '(1972) 4951' ),
            ( 'nicklow1972_table3.csv', nicklow_elastic,
              '10.1103/PhysRevB.5.4951',
              'R. Nicklow, N. Wakabayashi and H. G. Smith, Phys. Rev. B 5 '
              '(1972) 4951' ) ):
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

exfor_sets = (
    # polycrystalline graphites:
    '11782002', '14181002', '13733003', '11359002', '11361002', '23721003',
    '23721004', '23721005',
    # pyrolytic graphite and oriented samples:
    '13761003', '21149003', '21016002' )

def main():
    p = fetch.Provenance()
    # keep the entries of the inputs written once by others:
    pf = p.d / 'provenance.json'
    if pf.exists():
        old = json.loads( pf.read_text() )
        for k in ( 'materialsproject.md', 'nicklow1972_fig6.csv' ):
            if k in old:
                p.entries[k] = old[k]
    fetch.upstream_ncmat( p, 'C_sg194_pyrolytic_graphite.ncmat' )
    for c, note in (
            ( 9011577, 'Trucano and Chen 1975 (neutron), structure and uij '
              'of the file' ),
            ( 9000046, 'compared' ), ( 9008569, 'compared' ),
            ( 1200017, 'compared' ) ):
        fetch.cod_cif( p, c, note = note )
    fetch.mp_cif( p, 48, note = 'DFT, compared' )
    fetch.mp_force_constants( p, 48, note = ( 'DFT (pheasy), at its relaxed '
                                              'cell, VDOS and uij candidate' ) )
    fetch.sg15( p, 'C' )
    fetch.janaf( p, 'C-002', note = 'graphite' )
    fetch.exfor( p, exfor_sets )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
