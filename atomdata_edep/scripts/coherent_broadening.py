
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

"""Which Doppler broadening applies to b in coherent elastic scattering?

For a resonance of an atom vibrating harmonically in a crystal, the average
amplitude for scattering with a momentum transfer q by an angle theta is exactly
(with the autocorrelation g(t) of the displacements, hbar = 1)

    exp(-q^2*g(0)/2) * integral over t>0 of
        exp(i*(E-Er+i*G/2)*t + k^2*cos(theta)*(g(t)-g(0)))

(see e.g. B. W. Word and G. T. Trammell, Phys. Rev. B 24 (1981) 2430). The first
factor is the usual Debye-Waller factor of each atom. The second is the usual
broadened resonance of that atom, except for the factor cos(theta). The formula
with the Faddeeva function and effective temperature uses only the first two
powers of t of g(t), and ignoring cos(theta) means using the forward direction.
This is a Gaussian distribution of the energy, as for a wave which does not
count collisions (see collect.py for the average in cross sections).

To first order in 1-cos(theta), the angle adds to the shape P(E) of a resonance

    (1-cos(theta))*R*(P'-kT*P''),   (1-cos(theta))*R = q^2/(4*M)

with the recoil energy R=E/A and effective temperature T, i.e. a function of E
times q^2. With the average of q^2 at each energy, b remains a common factor.

Shown is the effect of these approximations on powders of natural elements with
a Debye model, with an integral over q instead of a sum over planes. The total
of elastic and inelastic scattering is not affected, only its division."""

import multiprocessing

import endfres
import export_curves
import numpy as np
from scipy.special import wofz

KB = 8.617333e-5 # eV/K
HB2 = 2.0721e-3  # hbar^2/(2*neutron mass), eV*Aa^2
# Rough Debye temperatures (K)
ELEMENTS = { 'Rh' : ( 45, 480 ), 'Ag' : ( 47, 225 ), 'Cd' : ( 48, 200 ),
             'In' : ( 49, 110 ), 'Sm' : ( 62, 150 ), 'Eu' : ( 63, 120 ),
             'Gd' : ( 64, 180 ), 'Dy' : ( 66, 200 ), 'Er' : ( 68, 180 ),
             'Lu' : ( 71, 180 ), 'Hf' : ( 72, 250 ), 'Ta' : ( 73, 240 ),
             'W' : ( 74, 400 ), 'Re' : ( 75, 430 ), 'Ir' : ( 77, 420 ),
             'Au' : ( 79, 165 ), 'Th' : ( 90, 160 ), 'U' : ( 92, 207 ) }
NANGLE = 10
FAR = 25 # widths, no difference is calculated further from a resonance

class Isotope:
    def __init__( self, z, a, debye, temp ):
        path = export_curves.outdir / f'{z}_{a}.txt'
        with path.open() as f:
            awr, n, _ = f.readline().split()
            data = np.array( [ [ float( x ) for x in line.split() ]
                               for line in f ][:int( n )] ).reshape( -1, 8 )
            f.seek( 0 )
            self.back = np.loadtxt( f, skiprows = 1 + int( n ) )
        self.awr = float( awr )
        self.poles = data
        x, w = np.polynomial.legendre.leggauss( 60 )
        w = w / 2
        om = KB * debye * ( x + 1 ) / 2 # phonon energies
        rho = 3 * ( om / ( KB*debye ) )**2 * w * KB*debye # sum is 1
        rho /= np.sum( rho )
        occ = 1 / np.expm1( np.minimum( om / ( KB*temp ), 500 ) )
        self.om, self.a, self.b = om, rho/om*( occ + 1 ), rho/om*occ
        self.msd = HB2 / self.awr * np.sum( self.a + self.b )
        self.teff = np.sum( rho * om * ( 2*occ + 1 ) ) / ( 2*KB )

    def width( self, e ):
        return np.sqrt( 4 * KB * self.teff * e / self.awr )

    def usual( self, e, p ):
        d = self.width( e )
        return 1j*np.sqrt( np.pi ) * wofz( ( e - p[0] + 1j*p[1] ) / d ) / d

    def correction( self, e, p ):
        """First order change of the shape per 1-cos(theta)."""
        d = self.width( e )
        z = ( e - p[0] + 1j*p[1] ) / d
        w = wofz( z )
        w1 = 2j/np.sqrt( np.pi ) - 2*z*w
        w2 = -2*w - 2*z*w1
        return ( 1j*np.sqrt( np.pi ) * e / self.awr / d**2
                 * ( w1 - KB*self.teff * w2 / d ) )

    def exact( self, e, p, cosines ):
        """Shape for energies e, and cosines (one row per energy)."""
        scale = np.hypot( p[1], self.width( p[0] ) )
        # Until exp(-hw*t) or the Gaussian is small enough. The latter does not
        # end at zero if the atom can stay in the same phonon state.
        t, dt = np.linspace( 0, 16 / p[1], int(
            16 / p[1] * 1.2 * ( FAR*scale + 0.2 ) ) + 400, retstep = True )
        g = ( np.exp( -1j * np.outer( t, self.om ) ) @ self.a
              + np.exp( 1j * np.outer( t, self.om ) ) @ self.b
              - np.sum( self.a + self.b ) )
        w = np.full( len( t ), dt )
        w[1:-1:2] *= 4/3
        w[2:-1:2] *= 2/3
        w[[0,-1]] /= 3
        res = np.empty( cosines.shape, complex )
        for i, x in enumerate( e ):
            r = x / self.awr
            f = np.exp( 1j*( x - p[0] + r + 1j*p[1] )*t
                        + r * np.outer( cosines[i], g ) )
            res[i] = 1j * f @ w
        return res

def element( z, debye, temp, elo, ehi ):
    isotopes = [ ( w, Isotope( z, a, debye, temp ) )
                 for a, w in endfres.abundances( z ).items() if w ]
    near = [ ( w, i, p ) for w, i in isotopes for p in i.poles
             if 0 < p[0] < 1.2*ehi and w*np.hypot( p[6], p[7] )
             / np.hypot( p[1], i.width( p[0] ) ) > 3e-3 ]
    e = [ np.geomspace( elo, ehi, 30 ) ] + [
        p[0] + np.hypot( p[1], i.width( p[0] ) ) * np.linspace( -5, 5, 41 )
        for w, i, p in near ]
    e = np.unique( np.concatenate( e ) )
    e = e[ ( e >= elo ) & ( e <= ehi ) ]
    # Curves with the usual formula
    re, im, sca = np.zeros( ( 3, len( e ) ) )
    msd = 0.0
    for w, i in isotopes:
        c = np.array( [ np.interp( e, i.back[:,0], i.back[:,k] )
                        for k in ( 1, 2, 3 ) ] )
        for p in i.poles:
            s = i.usual( e, p )
            c += [ p[k]*s.real + p[k+1]*s.imag for k in ( 2, 4, 6 ) ]
        re += w * c[2]
        im += w * endfres.OPTICAL * ( c[0] + ( i.awr/( i.awr+1 ) )**2 * c[1]
                              * np.sqrt( e ) )
        sca += w * c[1]
        msd += w * i.msd
    b = re + 1j*im
    # Angles, with the Debye-Waller factor in the weights
    y, wy = np.polynomial.legendre.leggauss( NANGLE )
    y, wy = ( y + 1 ) / 2, wy / 2
    c = ( 4 * e / HB2 * msd )[:,None]
    x = -np.log1p( y * np.expm1( -c ) ) / c # (1-cos(theta))/2
    elastic = -np.expm1( -c[:,0] ) / c[:,0]
    diff = np.zeros( x.shape, complex )
    forward = np.zeros( len( e ), complex )
    corr = np.zeros( len( e ), complex )
    for w, i, p in near:
        sel = np.abs( e - p[0] ) < FAR * np.hypot( p[1], i.width( p[0] ) )
        r = w * ( p[6] - 1j*p[7] )
        cosines = np.column_stack( [ 1 - 2*x[sel], np.ones( sel.sum() ) ] )
        s = i.exact( e[sel], p, cosines ) - i.usual( e[sel], p )[:,None]
        diff[sel] += r * s[:,:-1]
        forward[sel] += r * s[:,-1]
        corr[sel] += r * i.correction( e[sel], p ) * 2 * ( x[sel] @ wy )
    usual = 4*np.pi * elastic * np.abs( b )**2
    exact = 4*np.pi * elastic * ( np.abs( b[:,None] + diff )**2 @ wy )
    fwd = 4*np.pi * elastic * np.abs( b + forward )**2
    average = 4*np.pi * elastic * np.abs( b + corr )**2
    i = np.argmax( np.abs( exact - usual ) / sca )
    return ( np.max( np.abs( exact - usual ) / usual ),
             np.max( np.abs( exact - fwd ) / usual ),
             np.max( np.abs( exact - usual ) / sca ), e[i],
             np.max( np.abs( exact - average ) / sca ) )

def job( args ):
    name, temp = args
    return [ element( *ELEMENTS[name], temp, *r )
             for r in ( ( 1e-3, 5.0 ), ( 5.0, 25.0 ) ) ]

def main():
    print( 'Largest error of coherent elastic scattering from (a) using the'
           ' effective temperature\nand ignoring the angle, (b) only ignoring'
           ' the angle, (c) as (a) but relative to all\nscattering of the'
           ' element, with the energy (eV) where (c) is largest, and (d) as (c)'
           '\nbut corrected with the average of q^2.\n' )
    print( f'{"":9}{"0.001 - 5 eV":^43}{"5 - 25 eV":^43}' )
    print( f'{"":9}' + 2*f'{"(a)":>7}{"(b)":>8}{"(c)":>8}{"eV":>7}{"(d)":>8}'
                         '     ' )
    temps = ( 293.15, 20.0, 1.0 )
    with multiprocessing.Pool() as pool:
        res = iter( pool.map( job, [ ( n, t ) for t in temps
                                     for n in ELEMENTS ], chunksize = 1 ) )
    for temp in temps:
        print( f'{temp:g} K' )
        for name in ELEMENTS:
            print( f'   {name:5}' + '    '.join(
                '{:7.2%} {:7.2%} {:7.2%} {:6.3g} {:7.2%}'.format( *x )
                for x in next( res ) ) )

if __name__ == '__main__':
    main()
