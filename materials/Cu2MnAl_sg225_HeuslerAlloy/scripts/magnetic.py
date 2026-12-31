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



# Magnetic Bragg scattering, which NCrystal leaves out: for the main
# reflections, the magnetic over the nuclear Bragg intensity for
# unpolarised neutrons, with the whole moment on Mn (the measured
# magnetisation of Neubauer et al. 2012: 3.2 Bohr magnetons per formula unit
# at 300K, 3.6 at 4K) and the <j0> form factor of Mn2+ (Brown,
# International Tables for Crystallography C, table 4.4.5.1, as listed in
# the periodictable package). Magnetic amplitude p = gamma_n r_e / 2 per
# Bohr magneton times f(Q). Orientation factor <q^2> = 2/3 for moments in
# random directions (no field), 1 for moments saturated perpendicular to Q
# (a monochromator in a field). Debye-Waller factors are left out (they
# change the ratio only through the different msd of Mn and the other
# atoms). Writes results/magnetic.json.

import itertools
import json

import NCrystal as NC
import numpy as np
from scipy.constants import physical_constants as pc

from ncdataprep import matutils

A = 5.95  # Aa, COD 5910083
MOMENTS = { '300K' : 3.2, '4K' : 3.6 }  # Bohr magnetons per formula unit
# <j0> coefficients A a B b C c D, f(s) = A exp(-a s^2) + B exp(-b s^2)
# + C exp(-c s^2) + D with s = sin(theta)/lambda = 1/(2d).
J0 = { 'Mn2+' : ( 0.4220, 17.6840, 0.5948, 6.0050, 0.0043, -0.6090,
                  -0.0219 ),
       'Mn' : ( 0.2438, 24.9629, 0.1472, 15.6728, 0.6189, 6.5403,
                -0.0105 ) }
# L2_1 in the conventional cell: Al 4a, Mn 4b, Cu 8c.
FCC = np.array( [ ( 0, 0, 0 ), ( 0, 0.5, 0.5 ), ( 0.5, 0, 0.5 ),
                  ( 0.5, 0.5, 0 ) ] )
BASIS = { 'Al' : [ ( 0, 0, 0 ) ], 'Mn' : [ ( 0.5, 0.5, 0.5 ) ],
          'Cu' : [ ( 0.25, 0.25, 0.25 ), ( 0.75, 0.75, 0.75 ) ] }

def j0( ion, s ):
    a, alpha, b, beta, c, gamma, d = J0[ion]
    return ( a * np.exp( -alpha * s**2 ) + b * np.exp( -beta * s**2 )
             + c * np.exp( -gamma * s**2 ) + d )

def amplitude( hkl, lengths ):
    # Structure factor of the conventional cell (fm) for scattering lengths
    # per element.
    return sum( lengths[el] * np.exp( 2j * np.pi * np.dot( hkl, f + p ) )
                for el, ps in BASIS.items() for p in ps for f in FCC )

def main():
    b = { el : NC.atomDB( el ).coherentScatLen() * 10.0 for el in BASIS }
    p0 = -pc['neutron mag. mom. to nuclear magneton ratio'][0] \
        * pc['classical electron radius'][0] * 1e15 / 2  # fm per muB
    refl = {}
    for hkl in itertools.product( range( 7 ), repeat = 3 ):
        key = tuple( sorted( hkl, reverse = True ) )
        if hkl == ( 0, 0, 0 ) or len( { x % 2 for x in hkl } ) > 1:
            continue
        refl.setdefault( key, 0 )
    rows = []
    for key in sorted( refl, key = lambda h: sum( x * x for x in h ) ):
        mult = len( { tuple( s * x for s, x in zip( sg, perm, strict = True ) )
                      for perm in itertools.permutations( key )
                      for sg in itertools.product( ( 1, -1 ), repeat = 3 ) } )
        d = A / np.sqrt( sum( x * x for x in key ) )
        if d < 1.0:
            break
        fn = amplitude( key, b )
        row = { 'hkl' : ''.join( str( x ) for x in key ),
                'd_aa' : round( float( d ), 4 ), 'multiplicity' : mult,
                'F_nuclear_fm' : round( float( abs( fn ) ), 2 ) }
        for ion in J0:
            for t, mu in MOMENTS.items():
                mag = { 'Al' : 0.0, 'Cu' : 0.0,
                        'Mn' : p0 * mu * j0( ion, 1 / ( 2 * d ) ) }
                r = abs( amplitude( key, mag ) )**2 / abs( fn )**2
                row[f'ratio_{ion}_{t}_random'] = round( float( 2 / 3 * r ), 4 )
                row[f'ratio_{ion}_{t}_saturated'] = round( float( r ), 4 )
        rows.append( row )
    res = { 'a_aa' : A, 'p_fm_per_muB' : round( p0, 4 ),
            'scattering_lengths_fm' : { k : round( v, 4 )
                                        for k, v in b.items() },
            'moments_muB_per_fu' : MOMENTS, 'reflections' : rows }
    out = matutils.subdir( 'results', create = True )
    ( out / 'magnetic.json' ).write_text( json.dumps( res, indent = 1 )
                                          + '\n' )
    print( f'p = {p0:.3f} fm per muB, b = ' + ', '.join(
        f'{k} {v:.3f}' for k, v in b.items() ) + ' fm' )
    print( 'hkl d mult |F_N| magnetic/nuclear (Mn2+, 300K, random; '
           'saturated; 4K random; neutral Mn 300K random)' )
    for r in rows:
        print( f"{r['hkl']} {r['d_aa']:.3f} {r['multiplicity']} "
               f"{r['F_nuclear_fm']:.1f} {r['ratio_Mn2+_300K_random']:.3f} "
               f"{r['ratio_Mn2+_300K_saturated']:.3f} "
               f"{r['ratio_Mn2+_4K_random']:.3f} "
               f"{r['ratio_Mn_300K_random']:.3f}" )

if __name__ == '__main__':
    main()
