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



# Phonons of the shell model VI of W. J. L. Buyers, Phys. Rev. 153 (1967) 923,
# fitted to his inelastic neutron scattering data of NaF at room temperature
# (parameters from his Table III), with ncdataprep.rocksalt: frequencies at
# the symmetry points, at the wave vectors of his Table V (to check against the
# model values there) and at those of the measured frequencies in his text, VDOS
# per element and msd. Also phonondb at the same points.

import numpy as np

from ncdataprep import matutils, rocksalt

# Table III, model VI (A2, B2: F-F forces), polarisabilities given in Aa^3,
# here in units of v. With a=4.62Aa (not the measured 4.634Aa) the model
# gives the frequencies of Table V within 0.01 THz.
a = 4.62
v = a**3 / 4
model = { 'el1' : 'Na', 'el2' : 'F', 'a' : a, 'A' : 9.26, 'B' : -0.77,
          'A1' : 0.0, 'B1' : 0.0, 'A2' : 0.34, 'B2' : -0.02, 'Z' : 0.907,
          'alpha1' : round( 0.27 / v, 6 ), 'd1' : 0.01,
          'alpha2' : round( 0.70 / v, 6 ), 'd2' : 0.116, 'm1' : 22.98977,
          'm2' : 18.998403 }

# Wave vectors (units 2pi/a) of Table V, and of the measured frequencies
# given in the text (p. 925).
table5 = ( ( 0.0849, 0.5081 ), ( 0.1350, 0.9881 ), ( 0.1718, 0.5564 ),
           ( 0.2050, 0.3902 ), ( 0.3847, 0.6676 ), ( 0.2670, 0.3222 ),
           ( 0.4393, 0.5295 ), ( 0.3058, 0.2631 ), ( 0.5042, 0.4384 ),
           ( 0.2715, 0.2118 ), ( 0.5220, 0.3531 ), ( 0.6081, 0.2594 ),
           ( 0.4064, 0.0600 ) )
text = { '(0,0,0.984)' : ( 0, 0, 0.984 ), '(0,0,0.972)' : ( 0, 0, 0.972 ),
         '(0.488,0.488,0.488)' : ( 0.488, 0.488, 0.488 ),
         '(0.988,0.988,0)' : ( 0.988, 0.988, 0 ) }

def main():
    qs = rocksalt.symmetry_points( a )
    for z, x in table5:
        qs[f'({z},{z},{x})'] = 2 * np.pi / a * np.array( [ z, z, x ] )
    for k, q in text.items():
        qs[k] = 2 * np.pi / a * np.array( q, float )
    rocksalt.write( model, 'buyers',
                    'NaF from shell model VI of Buyers 1967',
                    matutils.subdir( 'input' )
                    / 'phonondb_mp-682_phonopy_params.yaml.xz', qs )

if __name__ == '__main__':
    main()
