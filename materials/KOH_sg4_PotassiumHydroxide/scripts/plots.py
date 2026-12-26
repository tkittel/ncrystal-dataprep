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


# Plots for the README: Bragg cross sections of the structures compared
# (with H disordered as measured, ordered, the DFT positions, and without
# uij), K-O, O-O and O-H distances, a check of the uij with independent
# structure factors, VDOS curves (of the file, of phonondb for the ordered
# and the antiferroelectric structure, and of the Materials Project), msd
# and uij against measurements, heat capacity and entropy against
# measurements, and total cross sections of the old and new file. Also the
# files for ncrystal-datalib: validation plots, data from publications and
# the data files of the candidates.

import json

import NCrystal as NC
import numpy as np
import phonons
import produce
from produce import fn

from ncdataprep import compare, matutils, plots

elements = ( 'K', 'O', 'H' )
R = 8.31451 # J/(K mol), as in 1988

# M. A. White, A. Perrott, D. Britten and M. J. M. van Oort, J. Chem.
# Phys. 89 (1988) 4346, Table I: Cp of KOH in units of R per mol of KOH
# (adiabatic calorimetry, 17 to 342K, sample with 2.8 mass% carbonate).
white = (
    ( 16.65, 0.214 ), ( 20.39, 0.256 ), ( 22.9, 0.325 ), ( 25.02, 0.402 ),
    ( 26.74, 0.430 ), ( 28.56, 0.446 ), ( 30.43, 0.562 ), ( 32.9, 0.704 ),
    ( 35.56, 0.856 ), ( 39.14, 1.083 ), ( 43.55, 1.356 ), ( 48.31, 1.688 ),
    ( 53.23, 2.010 ), ( 58.38, 2.329 ), ( 63.58, 2.556 ), ( 68.14, 2.839 ),
    ( 72.27, 3.046 ), ( 76.56, 3.283 ), ( 81.09, 3.509 ), ( 85.84, 3.702 ),
    ( 90.72, 3.888 ), ( 95.67, 4.074 ), ( 100.68, 4.250 ), ( 105.72, 4.396 ),
    ( 110.78, 4.552 ), ( 115.57, 4.692 ), ( 120.07, 4.784 ),
    ( 124.58, 4.902 ), ( 127.64, 5.020 ), ( 129.1, 5.046 ), ( 133.64, 5.142 ),
    ( 139.07, 5.237 ), ( 139.11, 5.272 ), ( 141.87, 5.356 ),
    ( 145.53, 5.413 ), ( 149.03, 5.505 ), ( 151.97, 5.529 ),
    ( 152.58, 5.521 ), ( 158.42, 5.668 ), ( 164.9, 5.805 ), ( 166.18, 5.835 ),
    ( 171.38, 5.951 ), ( 177.89, 6.151 ), ( 179.87, 6.155 ),
    ( 184.43, 6.280 ), ( 185.11, 6.354 ), ( 190.98, 6.455 ),
    ( 192.37, 6.523 ), ( 193.61, 6.529 ), ( 197.53, 6.659 ),
    ( 201.64, 6.774 ), ( 203.98, 6.893 ), ( 204.09, 6.906 ),
    ( 206.36, 7.007 ), ( 208.77, 7.129 ), ( 210.64, 7.260 ),
    ( 211.21, 7.271 ), ( 212.36, 7.366 ), ( 213.63, 7.440 ),
    ( 213.67, 7.463 ), ( 216.16, 7.637 ), ( 217.09, 7.658 ), ( 217.8, 7.798 ),
    ( 218.5, 7.867 ), ( 218.57, 7.874 ), ( 218.67, 7.809 ), ( 219.22, 7.929 ),
    ( 220.02, 7.971 ), ( 221.15, 8.150 ), ( 221.61, 8.291 ),
    ( 222.83, 8.286 ), ( 223.43, 8.531 ), ( 223.66, 8.600 ),
    ( 225.24, 8.781 ), ( 225.3, 8.865 ), ( 226.05, 9.174 ), ( 226.07, 9.261 ),
    ( 226.83, 9.359 ), ( 227.21, 9.204 ), ( 227.61, 9.042 ),
    ( 228.02, 8.917 ), ( 228.06, 8.903 ), ( 228.68, 8.574 ),
    ( 229.25, 8.310 ), ( 229.42, 8.240 ), ( 229.47, 8.162 ),
    ( 229.67, 8.021 ), ( 230.09, 7.990 ), ( 230.51, 7.925 ),
    ( 230.93, 7.921 ), ( 231.11, 7.942 ), ( 231.68, 7.909 ),
    ( 233.97, 7.885 ), ( 236.27, 7.886 ), ( 238.57, 7.900 ),
    ( 244.41, 7.919 ), ( 246.68, 7.984 ), ( 249.2, 7.968 ), ( 254.24, 7.995 ),
    ( 254.42, 8.002 ), ( 258.41, 7.997 ), ( 259.02, 8.024 ),
    ( 261.83, 8.022 ), ( 268.7, 8.114 ), ( 269.49, 8.091 ), ( 271.91, 8.105 ),
    ( 272.5, 8.089 ), ( 277.22, 8.196 ), ( 283.14, 8.203 ), ( 285, 8.190 ),
    ( 285.04, 8.175 ), ( 286.7, 8.186 ), ( 292.91, 8.238 ), ( 297.65, 8.291 ),
    ( 298.27, 8.300 ), ( 300.84, 8.310 ), ( 300.99, 8.301 ),
    ( 308.78, 8.406 ), ( 311.68, 8.407 ), ( 312.29, 8.452 ),
    ( 315.41, 8.409 ), ( 316.75, 8.432 ), ( 324.4, 8.605 ), ( 325.25, 8.596 ),
    ( 327.04, 8.621 ), ( 332.17, 8.653 ), ( 338.96, 8.739 ),
    ( 339.97, 8.730 ), ( 341.71, 8.775 ),
)

# L. V. Gurvich et al., J. Phys. Chem. Ref. Data 26 (1997) 1031, Table 10:
# entropy of KOH (J/(K mol)) adopted from the data of White et al.
gurvich_s = ( ( 100, 24.071 ), ( 200, 54.935 ), ( 298.15, 81.250 ) )

jacobs_u = produce.jacobs_u

# B. Mach et al. 1987, Table 3: B (Aa^2) of K, O and D in KOD at 300K
# (neutron powder diffraction, isotropic).
mach_b = { 'K' : ( 2.1, 0.5 ), 'O' : ( 2.4, 0.6 ), 'D' : ( 2.6, 0.7 ) }

def out( name ):
    return matutils.subdir( 'output' ) / name

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'candidate, H ordered (P2_1)', out( produce.fn_ordered ) ),
             ( 'candidate, phonondb with phonopy',
               out( produce.fn_phonondb ) ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( name = 'vdos_phonondb.txt' ):
    f = out( name )
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonondb():
    return json.loads( out( 'phonons.json' ).read_text() )

def variant( atomsites, sg ):
    # The new file with other sites (and space group), for Bragg scattering.
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg( **produce.cell, spacegroup = sg )
    c.set_atomsites( atomsites )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    # (label, loaded material, line style), all with the dynamics of the new
    # file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    plain = [ s[:5] if len( s ) == 6 else s[:4]
              for s in produce.sites() ]
    return [ ( 'new file (P2_1/m, H disordered)', new, '-' ),
             ( 'new file without uij', variant( plain, '11:b' ), '-.' ),
             ( 'new file with the uij of phonondb for K and O', variant(
                 produce.sites( dft_uij = True ), '11:b' ), '-.' ),
             ( 'H ordered (P2_1, candidate)', load(
                 out( produce.fn_ordered ), ';comp=bragg' ), '--' ),
             ( 'DFT positions of mp-626716 in the cell of the new file',
               variant( [ ( el, *p ) for el, p in phonons.sites.items() ],
                        '4:b' ), ':' ),
             ( 'old file, mp-626716 (DFT cell and positions)',
               load( inp / fn, ';comp=bragg' ), '-' ),
             ( 'mp-642817 (DFT, low temperature phase)',
               plots.bragg_from_cif( inp / 'mp-642817.cif', new.info ),
               ':' ) ]

def print_distances( structs ):
    for lbl, m, _ in structs:
        i = m.info
        ko = compare.neighbours( i, 'K', 'O', 6 )[0]
        oo = compare.neighbours( i, 'O', 'O', 2 )[0]
        oh = compare.neighbours( i, 'O', 'H', 2 )[0]
        si = i.structure_info
        print( f'{lbl}: V={si["volume"]:.2f}Aa^3, density {i.density:.4f}, '
               'K-O ' + ' '.join( f'{x:.3f}' for x in ko ) + ', O-O '
               f'{oo[0]:.3f}, O-H {oh[0]:.3f} and {oh[1]:.3f} Aa' )

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 12.0, 4601 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[0][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to the'
                   f' new file {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-12Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'KOH at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )
    for lbl, m, _ in structs[:6:5]:
        hkl = sorted( m.info.hklObjects(), key = lambda h: -h.d )[:3]
        print( f'{lbl}: first Bragg edges at ' + ', '.join(
            f'({h.h[0]}{h.k[0]}{h.l[0]}) {2 * h.d:.3f}' for h in hkl ) + ' Aa' )

def check_uij_occupied( f, sites, hall_number, dcutoff = 0.5 ):
    # As compare.check_uij, with site occupancies (element, position,
    # occupancy, uij).
    import spglib
    info = NC.createInfo( f'{f};temp=293.15K;dcutoff={dcutoff}' )
    A = compare.lattice( info )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    ad = { ai.atomData.displayLabel() : ai for ai in info.atominfos }
    sym = spglib.get_symmetry_from_database( hall_number )
    hkl = np.array( [ v for h in info.hklObjects()
                      for v in zip( h.h, h.k, h.l, strict = True ) ] )
    f2 = np.array( [ h.f2 for h in info.hklObjects() for _ in h.h ] )
    F = np.zeros( len( hkl ), dtype = complex )
    for el, pos, occ, u in sites:
        U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                        [ u[4], u[5], u[2] ] ] )
        Uf = N @ U @ N
        Uf *= ad[el].msd / ( np.trace( A @ Uf @ A.T ) / 3 )
        b = occ * ad[el].atomData.coherentScatLenFM() / 10
        seen = []
        for Rm, t in zip( sym['rotations'], sym['translations'],
                          strict = True ):
            q = Rm @ np.asarray( pos ) + t
            if any( np.allclose( d - np.round( d ), 0, atol = 1e-6 )
                    for d in ( q - s for s in seen ) ):
                continue
            seen.append( q )
            F += b * np.exp( 2j * np.pi * hkl @ q - 2 * np.pi**2
                             * np.einsum( 'ni,ij,nj->n', hkl, Rm @ Uf @ Rm.T,
                                          hkl ) )
    return float( np.abs( np.abs( F )**2 / f2 - 1 ).max() ), len( hkl )

def check_uij():
    # Structure factors of the new file (P2_1/m, spglib hall number 60) and
    # of the ordered candidate (P2_1, hall number 6) against an independent
    # sum over the listed sites and uij, also with the U13 of all sites
    # negated (to show that the check is sensitive to them).
    for f, ordered, hall in ( ( matutils.subdir( 'results' ) / fn, False, 60 ),
                              ( out( produce.fn_ordered ), True, 6 ) ):
        s = [ ( e, ( x, y, z ), *( r if len( r ) == 2 else ( 1.0, *r ) ) )
              for e, x, y, z, *r in produce.sites( ordered ) ]
        flip = [ ( e, p, o, [ *u[:4], -u[4], u[5] ] ) for e, p, o, u in s ]
        for lbl, ss in ( ( 'as listed', s ), ( 'U13 negated', flip ) ):
            dev, n = check_uij_occupied( f, ss, hall )
            print( f'uij check, {f.name}, {lbl}: max deviation of F^2 '
                   f'{dev:.1e} ({n} hkl, d>0.5Aa)' )

def scaled_uij( f, el, t, dft_uij = False ):
    # The uij of a site of a data file (or with dft_uij those of phonondb)
    # as NCrystal uses them at temperature t: scaled to Ueq = msd of the
    # element.
    info = NC.createInfo( f'{f};temp={t}K' )
    A = compare.lattice( info )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    ai = next( a for a in info.atominfos if a.atomData.displayLabel() == el )
    u = next( s[-1] for s in produce.sites( dft_uij = dft_uij )
              if s[0] == el )
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    k = ai.msd / ( np.trace( A @ N @ U @ N @ A.T ) / 3 )
    return dict( zip( ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' ),
                      ( k * np.asarray( u ) ).tolist(), strict = True ) )

def ueq( el ):
    # Ueq of the measured U of Jacobs et al. (monoclinic, b unique).
    u = { k : v[0] for k, v in jacobs_u[el].items() }
    t = np.radians( produce.cell['beta'] )
    return ( u['U22'] + ( u['U11'] + u['U33'] + 2 * u['U13'] * np.cos( t ) )
             / np.sin( t )**2 ) / 3

def print_uij():
    for el in ( 'K', 'O' ):
        for lbl, f, dft in ( *( ( *x, False ) for x in files()[1::2] ),
                             ( 'new file with the uij of phonondb',
                               files()[1][1], True ) ):
            v = scaled_uij( f, el, 294, dft )
            print( f'{el}, {lbl} at 294K: ' + ' '.join(
                f'{k} {v[k]:.4f}' for k in jacobs_u[el] ) + ' Aa^2' )
        print( f'{el}, Jacobs et al. 1985 at 294K: ' + ' '.join(
            f'{k} {x:.4f}({e:.4f})' for k, ( x, e ) in jacobs_u[el].items() )
            + f', Ueq {ueq( el ):.4f} Aa^2' )

def plot_vdos( plt ):
    E, ph = read_curves()
    Ea, afe = read_curves( 'vdos_phonondb_mp-642817.txt' )
    f = matutils.subdir( 'results' ) / fn
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ),
                             layout = 'constrained' )
    tot = [ 0.0, 0.0, 0.0 ]
    for ax, e in zip( axs, elements, strict = False ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1, label = 'file: phonondb '
                 'mp-626716 (PBEsol), OCLIMAX (Ramic)' )
        ax.plot( 1e3 * E, ph[e] / 1e3, lw = 1, label = 'phonondb mp-626716 '
                 '(PBEsol), phonopy' )
        ax.plot( 1e3 * Ea, afe[e] / 1e3, ':', lw = 1, label = 'phonondb, '
                 'mp-642817 (low temperature phase)' )
        tot[0] = tot[0] + np.interp( Ea, Ef, gf, right = 0.0 ) / 3
        tot[1] = tot[1] + np.interp( Ea, E, ph[e], right = 0.0 ) / 3
        tot[2] = tot[2] + afe[e] / 3
        ax.set_title( e, loc = 'left' )
        ax.set_xlim( 0, 500 if e == 'H' else 150 )
    Em, gm, _ = compare.mp_phonon_dos( 642817 )
    for g, lbl, ls in zip( tot, ( 'file', 'phonondb mp-626716, phonopy',
                                  'phonondb mp-642817, phonopy' ),
                           ( '-', '-', ':' ),
                           strict = True ):
        axs[-1].plot( 1e3 * Ea, g / 1e3, ls, lw = 1, label = lbl )
    axs[-1].plot( 1e3 * Em, gm / 1e3, lw = 1, label = (
        'Materials Project (mp-642817, pheasy, own relaxed cell)' ) )
    axs[-1].set_title( 'Total, (K + O + H)/3', loc = 'left' )
    axs[-1].set_xlim( 0, 150 )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 6 )
        ax.set_ylim( 0, None )
        ax.set_xlabel( 'Energy [meV]' )
    plots.save( fig, 'vdos.svg' )

def thermo( f, T ):
    # Harmonic Cv and S of a data file per mol of KOH.
    curves = [ compare.full_vdos( f, e ) for e in elements ]
    return ( np.array( [ sum( compare.cv( E, g, t ) for E, g in curves )
                         for t in T ] ),
             np.array( [ sum( compare.entropy( E, g, t ) for E, g in curves )
                         for t in T ] ) )

def plot_thermo( plt ):
    T = np.linspace( 10, 350, 300 )
    tw, cpw = np.array( white ).T
    cpw = cpw * R
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 6.6 ), sharex = True,
                             layout = 'constrained' )
    for lbl, f in files()[1::2]:
        cv, s = thermo( f, T )
        axs[0].plot( T, cv, lw = 1, label = f'Cv, {lbl}' )
        axs[1].plot( tw, thermo( f, tw )[0] / cpw - 1, 'o-', ms = 2,
                     lw = 1, label = lbl )
        axs[2].plot( T, s, lw = 1, label = f'S, {lbl}' )
        dev = ', '.join(
            f'{t:.0f}K {thermo( f, [ t ] )[0][0] / ( c * R ) - 1:+.3f}'
            for t, c in white[3::12] )
        print( f'{lbl}: Cv/Cp(White et al.)-1 at {dev}' )
        print( f'{lbl}: S at ' + ', '.join(
            f'{t}K {thermo( f, [ t ] )[1][0]:.2f} (measured {s0})'
            for t, s0 in gurvich_s ) + ' J/(K mol)' )
    axs[0].plot( tw, cpw, 'ko', ms = 2, label = 'Cp, White et al. 1988' )
    axs[2].plot( *np.array( gurvich_s ).T, 'ko', ms = 4,
                 label = 'S, Gurvich et al. 1997' )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol)]' )
    axs[1].set_ylabel( 'Cv / Cp(White et al.) - 1' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[2].set_ylabel( 'Entropy [J/(K mol)]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 350 )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'KOH, per mol of formula units' )
    plots.save( fig, 'thermo.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 520, 52 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in files()[1::2] }
    ph = phonondb()['elements']
    b = 8 * np.pi**2
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), ls in zip( msd.items(), ( '-', ':' ), strict = True ):
            ax.plot( T, [ v[e] for v in m ], ls, lw = 1, label = lbl )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'ks', ms = 4, mfc = 'none',
                 label = 'phonondb (phonopy)' )
        bm, be = mach_b['D' if e == 'H' else e]
        ax.errorbar( [ 300 ], [ bm / b ], [ be / b ], fmt = 'o', ms = 4,
                     color = 'k', capsize = 2, label = compare.measured(
                         'Mach et al. 1987 (KOD, neutrons)' ) )
        if e in jacobs_u:
            ax.plot( [ 294 ], [ ueq( e ) ], 'k^', ms = 5, label =
                     compare.measured( 'Ueq, Jacobs et al. 1985 (X-rays)' ) )
        ax.set_title( e if e != 'H' else 'H (D in KOD)', loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 520 )
        m293 = { lbl : msd_at( f, 294 )[e] for lbl, f in files()[1::2] }
        print( f'{e}: msd at 294K ' + ', '.join(
            f'{lbl} {v:.4f}' for lbl, v in m293.items() ) + f', phonopy '
            f'{ph[e]["msd"]:.4f}, Mach et al. {bm / b:.4f}({be / b:.4f})'
            + ( f', Jacobs et al. Ueq {ueq( e ):.4f}' if e in jacobs_u
                else '' ) + ' Aa^2' )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 5 )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 450 K.
    wl = np.linspace( 0.3, 12.0, 2400 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '450K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )
    for lbl, f in files()[:2]:
        m = NC.load( f'{f};temp=293.15K' )
        x = compare.total_xs( m, np.array( [ 1.0, 4.0 ] ) )
        print( f'{lbl}: total cross section at 1 and 4 Aa, 293.15K: '
               f'{x[0]:.3f} {x[1]:.3f} barn/atom' )

validation = """
[[datafile]]
file = "KOH_sg4_PotassiumHydroxide_ordered.ncmat"
label = "H ordered (P2_1)"
reason = "H ordered on one side of the mirror plane through K and O (space \
group P2_1), as Ibers et al. 1960 proposed from infrared spectra, with the \
same cell and positions. Mach et al. 1987 refined both models against neutron \
diffraction of KOD at 300 K: R = 5.6% with H disordered (P2_1/m), 7.9% \
ordered, with an implausibly large displacement of D. The Bragg cross \
sections differ by 3.1% on average from 0.5 to 12 Aa. The heat capacity, \
entropy and displacement plots do not change."
extra = true

[[datafile]]
file = "KOH_sg4_PotassiumHydroxide_phonondb.ncmat"
label = "phonondb mp-626716 (PBEsol), phonopy"
reason = "VDOS curves made with phonopy from the phonondb calculation \
(PBEsol, mp-626716) whose curves made with OCLIMAX are those of \
KOH_sg4_PotassiumHydroxide.ncmat. Their heat capacity is closer to the \
measured one from 25 to 64 K (at most 15% above it, against 45%), but 4 to \
12% below it from 68 to 150 K (KOH_sg4_PotassiumHydroxide.ncmat: within \
8%), and their mean squared displacements at 294 K are 25% (K) and 32% (O) \
below the measured ones (KOH_sg4_PotassiumHydroxide.ncmat: 6 and 8%)."
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The heat capacity of White et al. 1988 (sample with 2.8 mass% \
carbonate). A harmonic Cv can not exceed the measured Cp, but that of \
KOH_sg4_PotassiumHydroxide.ncmat does from 20 to 77 K, by up to 45% near \
29 K and 11% at 48 K: its lowest phonon energies are too low. It is within \
8% of Cp from 53 to 140 K, and 26% below above the transition at 226.7 K \
(antiferroelectric below), as the reorientation of OH and Cp - Cv are not in \
a harmonic model. The phonopy curves of phonondb (on request) are above Cp \
only from 27 to 44 K (by up to 15%), and 4 to 12% below it from 68 to 150 K."
xmin = 10
xmax = 345

[[plot.data]]
literature = "white1988_koh"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy evaluated by Gurvich et al. 1997 from the heat \
capacity of White et al. 1988. KOH_sg4_PotassiumHydroxide.ncmat is 4.9% above \
at 100 K (a harmonic entropy above the measured one needs a Cv above Cp below \
that temperature), 3.1% below at 200 K and 10.7% below at 298 K, the phonopy \
curves of phonondb (on request) 6.4, 9.7 and 15.6% below."
xmin = 10
xmax = 300

[[plot.data]]
literature = "gurvich1997_koh_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "mean squared displacements"
cfg = [""]
comment = "Isotropic displacements from neutron diffraction of KOD at 300 K \
(Mach et al. 1987), with D for H. KOH_sg4_PotassiumHydroxide.ncmat is within \
the uncertainties of all three (K 0.023 against 0.027(6), O 0.028 against \
0.030(8), H 0.035 against 0.033(9) Aa^2), and 6% (K) and 8% (O) below the \
equivalent isotropic displacements of the X-ray study of KOH at 294 K (Jacobs \
et al. 1985, 0.0245 and 0.0308 Aa^2). The phonopy curves of phonondb (on \
request) are 25 to 32% below those."
xmin = 10
xmax = 520

[[plot.data]]
literature = "mach1987_kod_k"
element = "K"

[[plot.data]]
literature = "mach1987_kod_o"
element = "O"

[[plot.data]]
literature = "mach1987_kod_d"
element = "H"
note = "D in KOD"

[[plot]]
kind = "uij"
title = "anisotropic displacements of K"
cfg = [""]
comment = "Anisotropic displacements of K at 294 K from single crystal X-ray \
diffraction (Jacobs et al. 1985). KOH_sg4_PotassiumHydroxide.ncmat has their \
shape, scaled to the msd of its VDOS, 6% below. The shape of the DFT phonons \
of phonondb (harmonic, H ordered) would make U33 24% too small (0.025 against \
0.033 Aa^2) and change the Bragg cross sections by 0.4% on average."
xmin = 10
xmax = 520

[[plot.data]]
literature = "jacobs1985_koh_uij_k"

[[plot]]
kind = "uij"
title = "anisotropic displacements of O"
cfg = [""]
comment = "Anisotropic displacements of O at 294 K from single crystal X-ray \
diffraction (Jacobs et al. 1985). KOH_sg4_PotassiumHydroxide.ncmat has their \
shape, scaled to the msd of its VDOS, 8% below. The shape of the DFT phonons \
of phonondb (harmonic, H ordered) would give O its largest displacement along \
a, not c: U11 0.034 against 0.024 Aa^2 measured, U33 0.028 against 0.041 \
Aa^2 measured."
xmin = 10
xmax = 520

[[plot.data]]
literature = "jacobs1985_koh_uij_o"

[[plot]]
kind = "uij"
title = "off-diagonal displacements"
cfg = [""]
comment = "U13 of K and O at 294 K from single crystal X-ray diffraction \
(Jacobs et al. 1985), whose shapes KOH_sg4_PotassiumHydroxide.ncmat has \
(scaled to the msd of its VDOS, 6 and 8% below). The DFT phonons of phonondb \
would give O 70% more than measured."
xmin = 10
xmax = 520

[[plot.data]]
literature = "jacobs1985_koh_uij13"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of KOH was found."
"""

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

def datalib():
    # Files for ncrystal-datalib: validation plots, data from publications
    # and the data files of the candidates.
    compare.export_validation( fn, validation.lstrip( '\n' ) )
    compare.export_datafile( produce.fn_ordered )
    compare.export_datafile( produce.fn_phonondb )
    tw, cpw = np.array( white ).T
    compare.export_literature(
        'white1988_koh', ref(
            [ 'M.A.White', 'A.Perrott', 'D.Britten', 'M.J.M.van Oort' ],
            'Thermodynamic characterization of the low-temperature phase'
            ' transformations in KOH and KOD', 'The Journal of Chemical'
            ' Physics 89 (1988) 4346', 1988, '10.1063/1.454819' ),
        'Heat capacity Cp of KOH per mol of KOH from 17 to 342 K, adiabatic'
        ' calorimetry (precision and accuracy within 1%) on a sample with'
        ' 2.8 mass% carbonate and 0.05 mass% water, Table I of the'
        ' publication, converted from units of R with R = 8.31451'
        ' J/(K mol). The peak at 226.7 K is the transition to the'
        ' antiferroelectric low temperature phase.', 'heat_capacity',
        [ { 'temperatures_K' : tw.tolist(),
            'cp_J_per_K_mol' : [ round( c * R, 3 ) for c in cpw ] } ] )
    compare.export_literature(
        'gurvich1997_koh_entropy', ref(
            [ 'L.V.Gurvich', 'G.A.Bergman', 'L.N.Gorokhov', 'V.S.Iorish',
              'V.Ya.Leonidov', 'V.S.Yungman' ], 'Thermodynamic properties of'
            ' alkali metal hydroxides. Part II. Potassium, rubidium, and'
            ' cesium hydroxides', 'Journal of Physical and Chemical Reference'
            ' Data 26 (1997) 1031', 1997, '10.1063/1.555996' ),
        'Entropy of crystalline KOH per mol of KOH at 100, 200 and 298.15 K'
        ' (Table 10 of the publication), evaluated from the heat capacity'
        ' of White et al. 1988 with the transition at 226.7 K. An'
        ' evaluation, so shown as calculated.', 'entropy',
        [ { 'temperatures_K' : [ t for t, _ in gurvich_s ],
            's_J_per_K_mol' : [ v for _, v in gurvich_s ] } ],
        calculated = True )
    mref = ref( [ 'B.Mach', 'H.Jacobs', 'W.Schaefer' ], 'Bindungsverhaeltnisse'
                ' in kristallinen Phasen von Kaliumdeuterohydroxid, KOD',
                'Zeitschrift fuer anorganische und allgemeine Chemie 553'
                ' (1987) 187', 1987, '10.1002/zaac.19875531022' )
    for el, name in ( ( 'K', 'K' ), ( 'O', 'O' ), ( 'D', 'D' ) ):
        bm, be = mach_b[el]
        compare.export_literature(
            f'mach1987_kod_{el.lower()}', mref, f'Isotropic Debye-Waller'
            f' factor B of {name} in KOD at 300 K, from neutron powder'
            ' diffraction (P2_1/m, D half occupied on two positions, R ='
            ' 5.6%), Table 3 of the publication.' + (
                ' D in KOD for H in KOH: the displacements of D in its'
                ' librations and stretching are smaller than those of H.'
                if el == 'D' else '' ), 'debye_waller_b',
            [ { 'temperatures_K' : [ 300 ], 'b_AA2' : [ bm ],
                'b_err_AA2' : [ be ] } ] )
    jref = ref( [ 'H.Jacobs', 'J.Kockelkorn', 'Th.Tacke' ], 'Hydroxide des'
                ' Natriums, Kaliums und Rubidiums: Einkristallzuechtung und'
                ' roentgenographische Strukturbestimmung an der bei'
                ' Raumtemperatur stabilen Modifikation', 'Zeitschrift fuer'
                ' anorganische und allgemeine Chemie 531 (1985) 119', 1985,
                '10.1002/zaac.19855311217' )
    origin = ( ' of KOH at 294 K, from single crystal X-ray diffraction'
               ' (MoKa, P2_1/m, R = 0.047), Table 3 of the publication'
               ' (U12 = U23 = 0 by the site symmetry).' )
    for ident, what, comps in (
            ( 'jacobs1985_koh_uij_k', 'Anisotropic displacements of K',
              [ ( 'K', c ) for c in ( 'U11', 'U22', 'U33' ) ] ),
            ( 'jacobs1985_koh_uij_o', 'Anisotropic displacements of O',
              [ ( 'O', c ) for c in ( 'U11', 'U22', 'U33' ) ] ),
            ( 'jacobs1985_koh_uij13', 'Anisotropic displacements U13 of K'
              ' and O', [ ( 'K', 'U13' ), ( 'O', 'U13' ) ] ) ):
        compare.export_literature( ident, jref, what + origin, 'uij', [
            { 'site' : el, 'component' : c, 'temperatures_K' : [ 294 ],
              'uij_AA2' : [ jacobs_u[el][c][0] ],
              'uij_err_AA2' : [ jacobs_u[el][c][1] ] } for el, c in comps ] )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = ', '.join( f'{ai.atomData.displayLabel()} {ai.msd:.5f}'
                         for ai in info.atominfos )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K'
               f' [Aa^2]: {msd}' )
        for e in elements:
            E, g = compare.full_vdos( f, e )
            print( f'  {e}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   ' meV' )
    d = phonondb()
    for lbl, v in ( ( 'mp-626716', d ), ( 'mp-642817', d['mp-642817'] ) ):
        for e, x in v['elements'].items():
            print( f'phonondb {lbl} (phonopy), {e}: msd at 293K '
                   f'{x["msd"]:.5f} Aa^2, mean energy '
                   f'{1e3 * x["mean_energy"]:.2f} meV' )
    for lbl, s in d['sites'].items():
        print( f'phonondb, {lbl}: uij anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join( f'{v["U"]:.5f}'
                                             for v in s['axes'] ) )

def main():
    plt = plots.plt()
    structs = structures()
    print_distances( structs )
    plot_structures( plt, structs )
    check_uij()
    print_uij()
    plot_vdos( plt )
    plot_thermo( plt )
    plot_msd( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
