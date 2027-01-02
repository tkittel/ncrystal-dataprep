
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

"""Compare ENDF with published values: energy dependent scattering lengths of
the rare earths, absorption cross sections at 2200 m/s, all scattering of strong
absorbers there, and the scattering length of W186, where resonances cancel the
rest.

Needs the output of export_amplitudes.py."""

import pathlib

import endfres
import numpy as np

# Fits by R. B. Von Dreele, "Resonant neutron scattering lengths", J. Appl.
# Cryst. 57 (2024), Table 2, to the tables of J. E. Lynn and P. A. Seeger, At.
# Data Nucl. Data Tables 44 (1990) 191. Per isotope: b0 (1e-12 cm), Re, Im,
# E0 (meV), width (meV), A1, E1, A2, E2.
FITS = {
    ( 62, 149 ) : ( 0.470, 216.4, 6830, 97.74, 65.15, 0, 0, 0, 0 ),
    ( 63, 151 ) : ( 0.731, 17.88, 807, 321.0, 87.35, 7.14, 459.64, 1.22,
                    -30.5 ),
    ( 64, 155 ) : ( 0.6820, 88.74, 4672.3, 28.069, 105.135, 0, 0, 0, 0 ),
    ( 64, 157 ) : ( 0.6428, 379.9, 20178, 31.0194, 105.74, 0, 0, 0, 0 ),
    ( 68, 167 ) : ( 0.5635, 52.42, 2281.9, 460.16, 87.93, 0.6481, 584.23, 0,
                    0 ),
    ( 70, 168 ) : ( 0.7046, 635.179, 21152.9, 596.9696, 66.1647, 0, 0, 0, 0 ),
    ( 71, 176 ) : ( 0.8042, 25.55, 765, 141.36, 60.560, 0, 0, 0, 0 ),
}
MUG = 'Mughabghab, INDC(NDS)-440 (2003)'
MAS = 'Mastromarco et al., Eur. Phys. J. A 55 (2019) 9'
# Capture cross sections at 2200 m/s (barn), where NCrystal is off by more than
# 3% and 2 standard deviations while ENDF is not, and other strong absorbers.
ABSORPTION = {
    ( 22, 49 ) : ( 1.79, 0.12, MUG ), ( 31, 69 ) : ( 1.68, 0.07, MUG ),
    ( 31, 71 ) : ( 4.73, 0.15, MUG ), ( 35, 81 ) : ( 2.36, 0.05, MUG ),
    ( 48, 113 ) : ( 20600, 400, MUG ), ( 50, 117 ) : ( 1.32, 0.18, MUG ),
    ( 56, 130 ) : ( 8.7, 0.9, MUG ), ( 62, 149 ) : ( 40140, 600, MUG ),
    ( 64, 155 ) : ( 62200, 2200, MAS ), ( 64, 157 ) : ( 239800, 9300, MAS ),
    ( 66, 164 ) : ( 2650, 70, MUG ), ( 68, 170 ) : ( 8.85, 0.30, MUG ),
    ( 69, 169 ) : ( 105, 2, MUG ), ( 70, 171 ) : ( 58.3, 4, MUG ),
    ( 70, 174 ) : ( 63.2, 1.5, MUG ), ( 76, 192 ) : ( 3.12, 0.16, MUG ),
}
# Cd113 resonance (eV) of S. Kopecky et al., Nucl. Instrum. Meth. B 267 (2009)
# 2345: energy, capture and neutron widths. And the total cross section of Cd
# (barn, 2200 m/s) of I. Volev et al., Nucl. Instrum. Meth. B 300 (2013) 11.
CD113 = ( 0.1787, 0.1135, 0.640e-3 )
CDTOTAL = ( 2450, 40 )

# All scattering of natural elements at 2200 m/s (barn), Sears 1992.
SCATTERING = { 5 : 5.24, 48 : 6.50, 62 : 39, 63 : 9.2, 64 : 180 }

def cd113_capture():
    """Capture at 2200 m/s of the Cd113 resonance alone."""
    e0, gg, gn = CD113
    awr = endfres.channels( ( 48, 113 ) )[1]
    e = endfres.E_THERMAL
    gn = gn * np.sqrt( e / e0 )
    k2 = endfres.wavenumber( e, awr )**2
    return np.pi/k2 * 0.75 * gn*gg / ( ( e - e0 )**2 + ( gn + gg )**2/4 )

def b_fit( key, ekin ):
    """Scattering length (fm) at the given energies (eV)."""
    b0, re, im, e0, width, a1, e1, a2, e2 = FITS[key]
    e = 1000*ekin
    res = b0 + 0j*e
    for a, er in ( ( 1, e0 ), ( a1, e1 ), ( a2, e2 ) ):
        res = res + a * ( re*( e - er ) - 1j*im ) / ( ( e - er )**2
                                                      + width**2/4 )
    return 10*res

def w186( out ):
    """Resonances and the rest at 2200 m/s. W186 has no spin."""
    key, published = ( 74, 186 ), ( -0.72, 0.065 ) # Sears 1992
    lines = ( endfres.workdir / 'amplitudes' / '74_186.txt'
              ).read_text().splitlines()
    n = int( lines[0].split()[2] )
    e0, half, spin, _, _, re, im = np.loadtxt( lines[2:n+2] ).T
    r = np.where( spin == 0, re + 1j*im, 0.0 )
    res = ( r / ( e0 - 1j*half - endfres.E_THERMAL ) ).sum()
    b = endfres.evaluate( key, np.array( [ endfres.E_THERMAL ] ) )[0][0]
    print( '\nW186 at 2200 m/s, from ENDF: scattering length (fm) and its cross'
           ' section (barn)\n', file = out )
    for name, x in ( ( 'resonances', res ), ( 'all else', b - res ),
                     ( 'sum', b ) ):
        print( f'{name:12}{10*x.real:7.2f}{4*np.pi*abs( x )**2:8.2f}',
               file = out )
    print( f'{"published":12}{published[0]:7.2f}{published[1]:9.3f}',
           file = out )

def main():
    import NCrystal as nc
    outfile = ( pathlib.Path( __file__ ).resolve().parent.parent
                / 'output' / 'compare_published.txt' )
    ekin = np.array( [ 0.005, 0.0253, 0.05, 0.1, 0.2, 0.3, 0.45, 0.6, 1.0 ] )
    with outfile.open( 'w' ) as out:
        print( 'Coherent scattering length (fm): ENDF, and the fits of'
               ' Von Dreele 2024 to Lynn and Seeger 1990.\n', file = out )
        for key in FITS:
            b, f = 10*endfres.evaluate( key, ekin )[0], b_fit( key, ekin )
            print( f'{endfres.symbol( key[0] )}{key[1]}', file = out )
            for e, x, y in zip( ekin, b, f, strict = True ):
                print( f'  {e:7g} eV  {x.real:8.2f} {x.imag:+8.2f}i   '
                       f'{y.real:8.2f} {y.imag:+8.2f}i   difference '
                       f'{abs( x - y )/abs( y )*100:5.1f}%', file = out )
        print( '\nAbsorption at 2200 m/s (barn): NCrystal, ENDF and'
               ' published.\n', file = out )
        for key, ( v, err, ref ) in ABSORPTION.items():
            e = endfres.njoy_xs( key, endfres.MT_ABSORPTION,
                                 np.array( [ endfres.E_THERMAL ] ),
                                 broadened = False )[0]
            print( f'{endfres.symbol( key[0] )}{key[1]}: '
                   f'{nc.atomDB( *key ).captureXS():g}, {e:.6g}, '
                   f'{v} +- {err} ({ref})', file = out )
        ab = endfres.abundances( 48 )[113]
        print( '\nCd113 from the resonance of Kopecky et al. 2009:'
               f' {cd113_capture():.6g}. From the total cross section of'
               ' natural Cd\nof Volev et al. 2013 (minus 7 barn of'
               f' scattering): {( CDTOTAL[0] - 7 )/ab:.5g} +- '
               f'{CDTOTAL[1]/ab:.2g}', file = out )
        print( '\nAll scattering at 2200 m/s (barn): NCrystal without and with'
               ' the imaginary part of\nthe scattering length, and published\n',
               file = out )
        for z, v in SCATTERING.items():
            d = nc.atomDB( z )
            x = 4*np.pi * d.coherentScatLen()**2 + d.incoherentXS()
            print( f'{endfres.symbol( z ):3}{x:8.2f}{d.scatteringXS():8.2f}'
                   f'{v:8g}',
                   file = out )
        w186( out )
    print( outfile.read_text() )

if __name__ == '__main__':
    main()
