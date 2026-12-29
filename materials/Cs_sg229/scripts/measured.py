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



# Measured and evaluated data typed in from publications, for
# scripts/produce.py and scripts/plots.py.

import numpy as np

# C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
# the group IA elements", J. Phys. Chem. Ref. Data 23 (1994) 385, Table 6.5
# (adopted Cp and S of Cs, J/(K mol)) and Table 6.1 (adopted electronic heat
# capacity coefficient gamma, 3.60(10) mJ/(K^2 mol)). The entropy printed at
# 250K, 79.552, is left out: it breaks the smooth course of the column
# (S(240K) + the integral of Cp/T gives 79.73, NIST-JANAF Cs-002 79.784).
alcock = { 'doi' : '10.1063/1.555945',
           'url' : 'https://srd.nist.gov/jpcrdreprint/1.555945.pdf',
           'table' : 'Table 6.5', 'gamma' : 3.60e-3 }
alcock_T = [ 5, 10, 15, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130,
             140, 150, 160, 170, 180, 190, 200, 210, 220, 230, 240, 250, 260,
             270, 280, 290, 298.15 ]
alcock_cp = [ 3.475, 10.958, 16.393, 19.466, 22.426, 23.710, 24.386, 24.795,
              25.126, 25.520, 25.657, 25.813, 25.989, 26.193, 26.420, 26.656,
              26.884, 27.083, 27.232, 27.306, 27.544, 27.798, 28.039, 28.259,
              28.483, 28.760, 29.159, 29.762, 30.132, 30.712, 31.465, 32.199 ]
alcock_S = [ 1.3712, 6.1460, 11.6971, 16.889, 25.440, 32.089, 37.460, 41.944,
             45.791, 49.171, 52.183, 54.894, 57.363, 59.632, 61.738, 63.704,
             65.551, 67.293, 68.940, 70.499, 71.982, 73.401, 74.763, 76.073,
             77.334, 78.552, None, 80.888, 82.017, 83.123, 84.213, 85.095 ]

# L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, "Debye-Waller factors
# and absorptive scattering factors of elemental crystals", Acta Cryst. A52
# (1996) 456, Table 36 (Cs), column B (Aa^2): calculated from the phonon
# density of states of Nuecker and Buchenau 1985 compiled by Sears and
# Shelley 1991.
peng_T = [ 75, 77, 80, 100, 150, 200, 250, 290, 293, 295 ]
peng_B = [ 4.6623, 4.7859, 4.9711, 6.2027, 9.2455, 12.2181, 15.0971,
           17.3172, 17.4803, 17.5888 ]

def alcock_entropy():
    T = [ t for t, s in zip( alcock_T, alcock_S, strict = True ) if s ]
    return np.array( T, dtype = float ), np.array( [ s for s in alcock_S
                                                     if s ] )

# V. F. Sears and S. A. Shelley, "Debye-Waller factor for elemental
# crystals", Acta Cryst. A47 (1991) 441, Table 1, Cs: coefficients of the
# phonon density of states of U. Nuecker and U. Buchenau (Phys. Rev. B 31
# (1985) 5479), from Born-von Karman fits to their time-of-flight spectra of
# polycrystals: the largest frequency nu_m (THz), T_m = h nu_m / k (K), and
# the moments f_n of x^n (x = nu/nu_m) and the coefficient alpha of
# f(x) = alpha x^2 at low x.
sears = { 'nu_m' : 1.09, 'T_m' : 52.3, 'alpha' : 8.845, 'f_m2' : 5.835,
          'f_m1' : 1.980, 'f_2' : 0.446 }
