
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

"""Measured cross sections which show whether two choices in the use of ENDF are
right: no tables of cross sections below 20 eV (see flat_tables in collect.py),
with Na and Sr, and the excited state of Ta180 instead of the ground state.
The measured values are taken from EXFOR (https://nds.iaea.org/EXFOR/)."""

import concurrent.futures
import warnings

import collect
import endfres
import NCrystal as nc
import numpy as np
import run_njoy
from endfres import abundances
from scipy.special import erf

# Total cross sections (barn) at 1.26 and 5.19 eV, EXFOR entries 21660018 and
# 21842021. The papers are L. Koester, K. Knopf and W. Waschkowski, Z. Phys. A
# 292 (1979) 95 for Na, and Z. Phys. A 301 (1981) 215 for Sr.
KOESTER_EKIN = np.array( [ 1.26, 5.19 ] )
KOESTER = { 'Na' : ( 11, ( 3.10, 3.06 ), ( 0.03, 0.03 ) ),
            'Sr' : ( 38, ( 6.43, 6.54 ), ( 0.02, 0.06 ) ) }

# Energy (eV), capture cross section of natural Ta and its uncertainty (barn),
# EXFOR entry 20437012: F. Widder, report 217 of Eidg. Inst. fuer
# Reaktorforschung, Wuerenlingen (1975).
WIDDER = """
0.1478 8.74 0.24  0.1618 8.49 0.22  0.1779 8.20 0.21  0.1966 7.95 0.20
0.2184 7.49 0.19  0.2440 7.15 0.19  0.2711 6.94 0.18  0.2744 6.72 0.18
0.2794 6.78 0.18  0.2881 6.75 0.18  0.2973 6.45 0.17  0.3069 6.59 0.17
0.3109 6.46 0.17  0.3169 6.51 0.17  0.3275 6.49 0.17  0.3385 6.25 0.17
0.3502 6.29 0.18  0.3551 6.11 0.18  0.3625 6.07 0.17  0.3754 6.32 0.17
0.3890 6.18 0.17  0.4034 6.54 0.18  0.4186 6.75 0.19  0.4347 6.58 0.17
0.4517 6.40 0.18  0.4698 5.96 0.18  0.4889 5.73 0.18  0.5093 5.33 0.17
0.5309 5.18 0.16  0.5540 5.19 0.16  0.5785 5.15 0.16  0.6048 4.95 0.14
0.6329 4.91 0.13  0.6630 4.94 0.13  0.6952 4.87 0.13  0.7299 4.71 0.13
"""

def thermal( e, mass ):
    # Increase of a constant free cross section by the thermal motion.
    a2 = mass * e / ( endfres.KBOLTZ * 293.15 )
    a = np.sqrt( a2 )
    return ( 1 + 0.5/a2 ) * erf( a ) + np.exp( -a2 ) / ( a * np.sqrt( np.pi ) )

def scattering( z ):
    """Scattering of a natural element without bound atoms at the energies of
    KOESTER, with all tables of ENDF and without those below 20 eV. Both have
    the value of NCrystal at 2200 m/s."""
    e = np.append( endfres.E_THERMAL, KOESTER_EKIN )
    both, mass = np.zeros( ( 2, len( e ) ) ), 0.0
    for a, w in abundances( z ).items():
        x, *old = collect.endf_0k( ( z, a ) )
        new = collect.flat_tables( ( z, a ), x, *old )
        both += [ w * np.interp( e, x, v[1] ) for v in ( old, new ) ]
        mass += w * endfres.mass_ratio( ( z, a ) )
    ref = nc.atomDB( z )
    both *= ( ( mass / ( mass + 1 ) )**2 * ref.scatteringXS()
              / both[:,:1] )
    absorption = ref.captureXS() * np.sqrt( endfres.E_THERMAL / KOESTER_EKIN )
    return both[:,1:] * thermal( KOESTER_EKIN, mass ), absorption

def capture( path, e ):
    """Capture cross section at 293.15 K."""
    d = run_njoy.run( path, ( 293.15, ), ebroad = 5.0 )[1]
    return np.interp( e, d['102_E'], d['102_x'] )

def main():
    warnings.filterwarnings( 'ignore' ) # parts of the files not read by endf
    print( 'Scattering (barn) at 1.26 and 5.19 eV: measured total cross section'
           ' minus the\nabsorption of NCrystal, and ENDF for free atoms at'
           ' 293.15 K with the value of\nNCrystal at 2200 m/s, with all tables'
           ' of cross sections and without those below\n20 eV.\n\n'
           '            measured           with tables   without' )
    for name, ( z, total, unc ) in KOESTER.items():
        calc, absorption = scattering( z )
        for i, e in enumerate( KOESTER_EKIN ):
            print( f'{name} {e:5.2f} eV  {total[i]-absorption[i]:.2f} +- '
                   f'{unc[i]:.2f}   {calc[0][i]:11.2f}{calc[1][i]:10.2f}' )

    e, meas, unc = np.array( WIDDER.split(), float ).reshape( -1, 3 ).T
    files = endfres.endf_files()
    isomer = files[( 73, 180 )]
    ground = isomer.with_name( 'n-073_Ta_180.endf' )
    w = abundances( 73 )
    with concurrent.futures.ThreadPoolExecutor() as ex:
        a181, *a180 = ex.map( lambda f : capture( f, e ),
                              ( files[( 73, 181 )], ground, isomer ) )
    res = [ w[181] * a181 + w[180] * x for x in a180 ]
    print( '\nCapture of natural Ta (barn) at 293.15 K, with Ta180 in the'
           ' ground state or in the\nexcited state, which is the one in'
           ' nature.\n\n    eV      measured   ground  excited' )
    for row in zip( e, meas, unc, *res, strict = True ):
        print( '{:.4f}  {:.2f} +- {:.2f}  {:7.2f}{:9.2f}'.format( *row ) )
    peak = ( e > 0.36 ) & ( e < 0.52 )
    for name, r in zip( ( 'ground', 'excited' ), res, strict = True ):
        d = ( r / meas - 1 )[peak]
        print( f'{name}: average {d.mean():+.1%}, largest'
               f' {d[np.abs( d ).argmax()]:+.1%} at 0.36-0.52 eV' )

if __name__ == '__main__':
    main()
