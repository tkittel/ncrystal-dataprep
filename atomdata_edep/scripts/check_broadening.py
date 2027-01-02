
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

"""Average over the thermal motion of the atoms compared with NJOY (BROADR),
which is independent code: absorption and scattering at strong resonances, from
the sums over resonances in the files written by export_amplitudes.py. NJOY has
a tolerance of 0.1%. Also shows what a Gaussian distribution of the energy would
give, i.e. without the higher rate of collisions with atoms which move towards
the neutron. Needs the njoy command."""

import multiprocessing

import collect
import endfres
import numpy as np
import points
import run_njoy
from export_amplitudes import Table
from scipy.special import wofz

NUCLIDES = ( # with the energy of a resonance (eV)
    ( 62, 149, 0.0973 ), ( 48, 113, 0.178 ), ( 63, 151, 0.321 ),
    ( 77, 191, 0.654 ), ( 72, 177, 1.1 ), ( 45, 103, 1.257 ),
    ( 77, 193, 1.303 ), ( 49, 115, 1.457 ), ( 75, 185, 2.16 ),
    ( 74, 182, 4.15 ), ( 73, 181, 4.28 ), ( 79, 197, 4.89 ),
    ( 92, 238, 6.67 ), ( 74, 186, 18.8 ) )
TEMPERATURES = ( 20.0, 293.15, 1200.0 )
TOLERANCE = 3e-5 # of NJOY
EMAX = 30.0 # eV

def gaussian( e, table, temperature ):
    """Absorption*sqrt(E), with a Gaussian distribution of the energy"""
    d = collect.doppler_width( e, temperature, table.awr )[:,None]
    p = 1j * np.sqrt( np.pi ) / d * wofz( ( e[:,None] - table.p ) / d )
    return ( points.evaluate( table.points[0], e ) + p.real @ table.a[:,0]
             + p.imag @ table.a[:,1] )

def check( item ):
    *key, e0 = item
    key = tuple( key )
    table = Table( key )
    bound = ( 1 + 1/table.awr )**2
    res = []
    for t, xs in zip( TEMPERATURES, run_njoy.run(
            endfres.endf_files()[key], TEMPERATURES, relaxed = True,
            tolerance = TOLERANCE, ebroad = EMAX )[1:], strict = True ):
        w = 6*collect.doppler_width( e0, t, table.awr ) + 0.1*e0
        e = np.linspace( max( e0 - w, 0.2*e0 ), e0 + w, 400 )
        def njoy( *mts, e = e, xs = xs ):
            return sum( np.interp( e, xs[f'{mt}_E'], xs[f'{mt}_x'] )
                        for mt in mts if f'{mt}_E' in xs )
        absn, sca = table( e, t )[:2]
        # What NJOY has at low energy also without resonances
        a = endfres.KBOLTZ*t/table.awr
        sca = sca / bound * ( 1 + 0.5*a/e )
        ref = njoy( *endfres.MT_ABSORPTION ) * np.sqrt( e )
        res += [ np.abs( x ).max() for x in (
            absn/ref - 1, sca/njoy( 2 ) - 1, gaussian( e, table, t )/ref - 1 ) ]
    return key, e0, res

def main():
    with multiprocessing.Pool() as pool:
        res = pool.map( check, NUCLIDES, chunksize = 1 )
    print( 'Largest difference from NJOY around strong resonances:'
           ' absorption, scattering, and\n(in brackets) absorption with a'
           ' Gaussian distribution of the energy\n' )
    print( ' '*14 + ''.join( f'{t:g} K'.rjust( 26 ) for t in TEMPERATURES ) )
    for key, e0, x in res:
        print( f'{endfres.symbol( key[0] )}{key[1]}'.ljust( 6 )
               + f'{e0:6.3g} eV' + ''.join(
                   f'{x[i]:9.3%}{x[i+1]:8.3%} ({x[i+2]:.2%})'.rjust( 26 )
                   for i in range( 0, len( x ), 3 ) ) )

if __name__ == '__main__':
    main()
