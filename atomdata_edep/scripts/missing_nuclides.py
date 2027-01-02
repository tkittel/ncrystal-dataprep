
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

"""Published values at 2200 m/s for nuclides missing in the atom database of
NCrystal, next to those from ENDF."""

import pathlib

import endfres
import NCrystal as nc
import numpy as np

SOURCES = {
    'A' : 'S. F. Mughabghab, Atlas of Neutron Resonances, 5th ed. (2006),'
          ' through EXFOR V1001 and V1002',
    'V' : 'H. Rauch, W. Waschkowski, tables of the Atominstitut Vienna (2001)',
    'S' : 'V. F. Sears, Neutron News 3 (1992) 26',
    'H' : 'A. C. Hannon et al., J. Appl. Cryst. 51 (2018) 854',
    'L' : 'H. Lu et al., Phys. Rev. C 109 (2024) L011001 (from b_i)',
    '0' : 'zero nuclear spin',
}
# b (fm), incoherent and absorption (capture plus fission) cross sections
# (barn), each with uncertainty and source.
_0 = ( 0, 0, '0' )
PUBLISHED = {
    ( 36, 78 ) : ( None, _0, ( 6.35, 0.9, 'A' ) ),
    ( 36, 80 ) : ( None, _0, ( 11.5, 0.5, 'A' ) ),
    ( 36, 82 ) : ( None, _0, ( 19.0, 4.0, 'A' ) ),
    ( 36, 83 ) : ( None, None, ( 197, 10, 'A' ) ),
    # From the scattering cross section of 6.6 b, sign as in ENDF
    ( 36, 84 ) : ( ( 7.25, None, 'S' ), _0, ( 0.11, 0.015, 'A' ) ),
    ( 43, 99 ) : ( ( 6.8, 0.3, 'V' ), ( 0.5, 0.5, 'V' ), ( 22.8, 1.3, 'A' ) ),
    ( 44, 96 ) : ( None, _0, ( 0.29, 0.02, 'A' ) ),
    ( 44, 98 ) : ( None, _0, None ), # absorption only known to be below 8 b
    ( 44, 99 ) : ( None, None, ( 7.24, 1.0, 'A' ) ),
    ( 44, 100 ) : ( None, _0, ( 5.8, 0.4, 'A' ) ),
    ( 44, 101 ) : ( ( 6.9, 0.3, 'A' ), None, ( 5.2, 0.3, 'A' ) ),
    ( 44, 102 ) : ( ( 8.5, 0.3, 'A' ), _0, ( 1.27, 0.04, 'A' ) ),
    ( 44, 104 ) : ( None, _0, ( 0.491, 0.010, 'A' ) ),
    ( 54, 124 ) : ( None, _0, ( 150, 20, 'A' ) ),
    ( 54, 126 ) : ( None, _0, ( 3.5, 0.8, 'A' ) ),
    ( 54, 128 ) : ( None, _0, ( 5.2, 1.3, 'A' ) ),
    ( 54, 129 ) : ( None, ( 0.0043, 0.001, 'L' ), ( 21, 3, 'A' ) ),
    ( 54, 130 ) : ( None, _0, ( 4.8, 1.2, 'A' ) ),
    ( 54, 131 ) : ( None, ( 0.55, 0.16, 'L' ), ( 87, 10, 'A' ) ),
    ( 54, 132 ) : ( None, _0, ( 0.45, 0.06, 'A' ) ),
    ( 54, 134 ) : ( None, _0, ( 0.265, 0.020, 'A' ) ),
    ( 54, 136 ) : ( None, _0, ( 0.26, 0.02, 'A' ) ),
    ( 61, 147 ) : ( ( 12.6, 0.4, 'V' ), ( 1.3, 2.0, 'V' ),
                    ( 168.4, 3.5, 'A' ) ),
    ( 77, 191 ) : ( ( 12.1, 0.9, 'H' ), None, ( 954, 10, 'A' ) ),
    ( 77, 193 ) : ( ( 9.71, 0.18, 'H' ), None, ( 111, 5, 'A' ) ),
    ( 80, 198 ) : ( ( 8.8, 0.4, 'A' ), _0, ( 2.0, 0.3, 'A' ) ),
    ( 80, 200 ) : ( None, _0, ( 1.4, None, 'A' ) ),
    ( 80, 201 ) : ( None, None, ( 4.9, 0.6, 'A' ) ),
    ( 80, 202 ) : ( ( 11.002, 0.043, 'V' ), _0, ( 4.89, 0.05, 'A' ) ),
    ( 80, 204 ) : ( None, _0, ( 0.43, 0.10, 'A' ) ),
    ( 88, 226 ) : ( ( 10.0, 1.0, 'V' ), _0, ( 12.8, 1.5, 'A' ) ),
    ( 90, 230 ) : ( None, _0, ( 22.9, 0.3, 'A' ) ),
    ( 91, 231 ) : ( ( 9.1, 0.3, 'V' ), ( 0.1, 3.3, 'V' ),
                    ( 200.6, 2.3, 'A' ) ),
    ( 92, 236 ) : ( ( 9.18, 0.33, 'A' ), _0, ( 5.16, 0.10, 'A' ) ),
    ( 93, 237 ) : ( ( 10.55, 0.10, 'V' ), ( 0.5, 0.5, 'V' ),
                    ( 175.9, 2.9, 'A' ) ),
    ( 94, 238 ) : ( ( 14.1, None, 'S' ), _0, ( 558, 7, 'A' ) ),
    ( 94, 239 ) : ( ( 7.7, 0.1, 'V' ), ( 0.2, 0.6, 'V' ),
                    ( 1017.4, 2.9, 'A' ) ),
    ( 94, 240 ) : ( ( 3.5, 0.1, 'V' ), _0, ( 289.6, 1.4, 'V' ) ),
    ( 94, 241 ) : ( None, None, ( 1373.2, 7.7, 'A' ) ),
    ( 94, 242 ) : ( ( 8.1, 0.1, 'V' ), _0, ( 18.5, 0.5, 'A' ) ),
    ( 95, 241 ) : ( None, None, ( 590, 12, 'A' ) ),
    ( 95, 243 ) : ( ( 8.3, 0.2, 'V' ), ( 0.3, 2.6, 'V' ),
                    ( 75.3, 1.8, 'V' ) ),
    ( 96, 244 ) : ( ( 9.5, 0.3, 'V' ), _0, ( 16.2, 1.2, 'V' ) ),
    ( 96, 246 ) : ( ( 9.3, 0.2, 'V' ), _0, ( 1.36, 0.17, 'V' ) ),
    ( 96, 248 ) : ( ( 7.7, 0.2, 'V' ), _0, ( 3.00, 0.26, 'V' ) ),
}

outfile = ( pathlib.Path( __file__ ).resolve().parent.parent
            / 'output' / 'missing_nuclides.txt' )

def name( key ):
    return f'{endfres.symbol( key[0] )}{key[1]}'

def endf( key ):
    """b (fm), incoherent and absorption cross sections (barn), or None."""
    try:
        b, s, a = endfres.evaluate( key, np.array( [ endfres.E_THERMAL ] ) )
    except ValueError:
        return None
    # Incoherent as total minus coherent, exactly zero for zero spin.
    inc = max( 0.0, s[0] - 4*np.pi*abs( b[0] )**2 )
    return 10*b[0].real, 0.0 if inc < 1e-6 else inc, a[0]

def resonances_below( key, emax ):
    e = endfres.resonances( key )[0]
    return int( ( ( e > 0 ) & ( e < emax ) ).sum() )

def show( v ):
    if v is None:
        return f'{"-":>18}'
    err = '' if v[1] in ( None, 0 ) else f'+-{v[1]:g}'
    return f'{f"{v[0]:g}{err} {v[2]}":>18}'

def element_sums( out ):
    print( '\nNatural elements: value in NCrystal, and mixed from the isotopes'
           ' with published values\nwhere available and ENDF otherwise. b in'
           ' fm, absorption in barn.\n', file = out )
    for z in ( 36, 44, 54, 77, 80 ):
        el = nc.atomDB( z )
        b = a = known = 0.0
        for n, w in endfres.abundances( z ).items():
            # NCrystal 5 has these nuclides as well, with the same values
            have = ( ( z, n ) not in PUBLISHED
                     and nc.atomDB( z, n, throwOnErrors = False ) )
            pub = PUBLISHED.get( ( z, n ), ( None, )*3 )
            e = endf( ( z, n ) )
            if have:
                vb, va = have.coherentScatLenFM(), have.captureXS()
            else:
                vb = pub[0][0] if pub[0] else e[0] if e else None
                va = pub[2][0] if pub[2] else e[2] if e else 0.0
            a += w * va
            if vb is not None:
                b, known = b + w*vb, known + w
        print( f'{endfres.symbol( z )}: b {el.coherentScatLenFM():.3f}'
               f' {b/known:.3f}   absorption {el.captureXS():.4g} {a:.4g}'
               + ( f'   ({(1-known)*100:.0f}% without b left out)'
                   if known < 0.999 else '' ), file = out )

def reliability( out ):
    d = []
    for a in nc.iterateAtomDB():
        if a.Z() <= 30 or ( a.isNaturalElement()
                            or ( a.Z(), a.A() ) in PUBLISHED ):
            continue
        e = endf( ( a.Z(), a.A() ) )
        if e:
            d.append( abs( e[0] - a.coherentScatLenFM() ) )
    q = np.quantile( d, [ 0.5, 0.68, 0.9 ] )
    print( f'\nDifference in b between ENDF and NCrystal, for the {len( d )}'
           ' isotopes above Zn in both:\n'
           f'half within {q[0]:.1f} fm, 68% within {q[1]:.1f} fm, 90% within'
           f' {q[2]:.1f} fm.', file = out )

def main():
    with outfile.open( 'w' ) as out:
        print( 'b (fm), incoherent and absorption cross sections (barn) at'
               ' 2200 m/s, published (with\nsource) and from the s-wave'
               ' resonances of ENDF, and their number below 100 eV.\n\n'
               f'{"":6}{"b":>18}{"incoherent":>18}{"absorption":>18}'
               f' |{"b":>7}{"inc":>7}{"abs":>8} |  res.', file = out )
        for key, v in PUBLISHED.items():
            e = endf( key )
            es = ( f'{"-":>7}{"-":>7}{"-":>8}' if e is None
                   else f'{e[0]:7.2f}{e[1]:7.2f}{e[2]:8.4g}' )
            print( f'{name( key ):6}' + ''.join( show( x ) for x in v )
                   + f' |{es} | {resonances_below( key, 100 ) if e else 0:5}',
                   file = out )
        print( '\nSources:', file = out )
        for k, s in SOURCES.items():
            print( f'  {k}: {s}', file = out )
        element_sums( out )
        reliability( out )
    print( outfile.read_text() )

if __name__ == '__main__':
    main()
