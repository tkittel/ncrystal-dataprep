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

# Plots for the README: Bragg cross sections of the structures compared and
# with and without uij, VDOS curves (Materials Project for wollastonite-1A,
# phonondb for wollastonite-2M, Debye model of NCrystal 4.4.6), heat capacity
# and entropy against measured values, msd against measured displacements,
# and total cross sections of the file of NCrystal 4.4.6 and the proposed
# file. Also a check of the uij orientation with independent structure
# factors, and the files for ncrystal-datalib (written for the proposed
# file): validation plots, the measured heat capacity and entropy, and the
# measured displacements.

import json

import NCrystal as NC
import numpy as np
from produce import (
    cell,
    element,
    elements,
    fn,
    ohashi,
    phonopy_results,
    read_table,
    sites,
    softening,
    thermo_cp,
    thermo_S,
    thermo_T,
)

from ncdataprep import compare, matutils, plots

fractions = { 'Ca' : 1 / 5, 'Si' : 1 / 5, 'O' : 3 / 5 }
# K.-F. Hesse, Z. Kristallogr. 168 (1984) 93 (COD 9011452), wollastonite-2M:
# cell and anisotropic displacements (Aa^2, U11 U22 U33 U12 U13 U23).
hesse_cell = ( 15.409, 7.322, 7.063, 90, 95.30, 90 )
hesse_uij = {
    'Ca' : ( ( .0068, .0069, .0071, -.0001, .0010, -.0002 ),
             ( .0078, .0075, .0076, -.0010, .0013, -.0012 ),
             ( .0086, .0054, .0073, .0009, .0012, .0007 ) ),
    'Si' : ( ( .0058, .0055, .0058, .0002, .0003, -.0006 ),
             ( .0057, .0065, .0058, .0000, -.0001, .0005 ),
             ( .0061, .0066, .0046, .0003, .0001, .0001 ) ),
    'O' : ( ( .0091, .0101, .0045, .0021, .0009, -.0019 ),
            ( .0074, .0114, .0075, .0031, -.0012, -.0031 ),
            ( .0082, .0149, .0065, .0020, -.0006, .0009 ),
            ( .0083, .0078, .0065, -.0010, -.0009, .0002 ),
            ( .0059, .0077, .0176, -.0013, .0004, .0019 ),
            ( .0063, .0044, .0176, -.0010, .0001, .0016 ),
            ( .0107, .0095, .0076, .0029, .0015, -.0018 ),
            ( .0124, .0097, .0074, -.0036, .0003, .0021 ),
            ( .0158, .0063, .0143, .0002, .0031, -.0006 ) ) }

# Molar mass of CaSiO3 (g/mol), as printed in Table 13 of Krupka et al.
# 1985, for the specific heats of their Table 7.
molar_mass = 116.164
# Temperature ranges (K) of the comparison with the measured points.
RANGES = ( ( 5, 15 ), ( 15, 30 ), ( 30, 60 ), ( 60, 100 ), ( 100, 200 ),
           ( 200, 300 ), ( 300, 390 ) )

def krupka_measured():
    # Temperatures (K) and Cp (J/(K mol CaSiO3)) of the measured points of
    # Krupka et al. 1985, Table 7 (not corrected for impurities), sorted.
    rows = sorted( ( float( r['T_K'] ), float( r['cp_J_per_g_K'] ) )
                   for r in read_table( 'krupka1985_table7.csv' ) )
    return ( np.array( [ t for t, _ in rows ] ),
             molar_mass * np.array( [ c for _, c in rows ] ) )

def cp_ranges( f ):
    # Mean, lowest and highest Cv/Cp - 1 of a data file against the measured
    # points in each of RANGES, and the number of points.
    T, cp = krupka_measured()
    r = 5 * compare.cv_file( f, T ) / cp - 1
    return [ ( r[m].mean(), r[m].min(), r[m].max(), int( m.sum() ) )
             for m in compare.in_ranges( T, RANGES ) ]

def theta0_measured():
    # Debye temperatures of Cp/T^3 of the measured points from 9.6 to 15.1 K
    # (below, the points scatter by more than their 5% uncertainty at 5 K).
    T, cp = krupka_measured()
    m = ( T > 9.5 ) & ( T < 15.1 )
    return compare.debye_from_t3( cp[m] / T[m]**3, 5 )

def theta0_file( f ):
    # Debye temperature at 0 K of a data file, from its Cv at 1 K.
    return float( compare.debye_from_t3( compare.cv_file( f, [ 1.0 ] )[0]
                                         * 5, 5 ) )

def ohashi_u():
    # Isotropic U = B/(8 pi^2) (Aa^2) per element of the sites of the two
    # wollastonites of Ohashi and Finger 1978, Table 5: { sample : { element
    # : [ U ] } }, samples Mn-WO and Fe-WO.
    out = {}
    for r in read_table( 'ohashi1978_table5.csv' ):
        el = ( 'Ca' if r['site'].startswith( 'M' ) else
               'Si' if r['site'].startswith( 'Si' ) else 'O' )
        for k, smp in ( ( 'mn_B', 'Mn-WO' ), ( 'fe_B', 'Fe-WO' ) ):
            out.setdefault( smp, {} ).setdefault( el, [] ).append(
                float( r[k] ) / ( 8 * np.pi**2 ) )
    return out

def ohashi1984():
    # Principal msd (rms^2, Aa^2, ascending) of the sites of wollastonite-1A
    # (WO1T) of Ohashi 1984, Table 6, by the site labels of the data file.
    # The printed Beq are not used: those of OA3 and OB3 are swapped in
    # print (their rms amplitudes give them back, in the order of the
    # phonopy Ueq and of the B of Ohashi and Finger 1978).
    out = {}
    for r in read_table( 'ohashi1984_table6.csv' ):
        if r['polytype'] == 'WO1T':
            s = 'Ca' + r['site'] if r['site'].startswith( 'M' ) else r['site']
            out[s] = np.sort( [ float( r[f'rms{i} (A)'] )**2
                                for i in ( 1, 2, 3 ) ] )
    return out

def file_axes( f ):
    # Principal msd (Aa^2, ascending) at 293.15K of the sites of a data file
    # with the uij of scripts/phonons.py: their shapes scaled to the msd of
    # the element, as NCrystal does.
    m = msd_at( f, 293.15 )
    A = lattice( *( cell[k] for k in ( 'a', 'b', 'c', 'alpha', 'beta',
                                        'gamma' ) ) )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 0 ) )
    out = {}
    for s, d in phonopy_results()['sites'].items():
        u = d['uij']
        U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                        [ u[4], u[5], u[2] ] ] )
        ev = np.sort( np.linalg.eigvalsh( A.T @ N @ U @ N @ A ) )
        out[s] = ev * m[element( s )] / ev.mean()
    return out

def print_ohashi1984():
    # The file against Ohashi 1984: Ueq per element, and per site the
    # principal msd and anisotropy.
    meas, calc = ohashi1984(), file_axes( files()[1][1] )
    for s, mv in meas.items():
        print( f'{s}: Ohashi 1984 ' + ' '.join( f'{x:.5f}' for x in mv )
               + f' (anisotropy {matutils.anisotropy( mv ):.2f}), file '
               + ' '.join( f'{x:.5f}' for x in calc[s] )
               + f' ({matutils.anisotropy( calc[s] ):.2f}), file/measured '
               + ' '.join( f'{x:.2f}' for x in calc[s] / mv ) )
    for e in elements():
        ss = [ s for s in meas if element( s ) == e ]
        u = np.mean( [ meas[s].mean() for s in ss ] )
        r = np.concatenate( [ calc[s] / meas[s] - 1 for s in ss ] )
        print( f'{e}: mean Ueq of Ohashi 1984 {u:.5f} Aa^2, file at 293.15K'
               f' {calc[ss[0]].mean() / u - 1:+.1%}, anisotropy measured'
               f' {min( matutils.anisotropy( meas[s] ) for s in ss ):.2f} to'
               f' {max( matutils.anisotropy( meas[s] ) for s in ss ):.2f},'
               f' file {min( matutils.anisotropy( calc[s] ) for s in ss ):.2f}'
               f' to {max( matutils.anisotropy( calc[s] ) for s in ss ):.2f},'
               ' rms of file/measured-1 per axis'
               f' {np.sqrt( ( r**2 ).mean() ):.1%}' )

def ohashi1984_ueq():
    # Mean Ueq (Aa^2) per element of the sites of Ohashi 1984 (from the
    # principal rms displacements).
    meas = ohashi1984()
    return { e : float( np.mean( [ v.mean() for s, v in meas.items()
                                   if element( s ) == e ] ) )
             for e in elements() }

def files():
    # The file of NCrystal 4.4.6, the proposed file (output/) and the
    # structure of the proposed file with the Debye model of NCrystal 4.4.6
    # (results/).
    return ( ( compare.old( 'Debye 539K' ), matutils.subdir( 'input' ) / fn ),
             ( compare.proposed( 'Materials Project mp-4429' ),
               matutils.subdir( 'output' ) / fn ),
             ( compare.candidate( 'Debye 539K, structure of Ohashi 1984' ),
               matutils.subdir( 'results' ) / fn ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( name ):
    f = matutils.subdir( 'output' ) / name
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def lattice( a, b, c, al, be, ga ):
    # Rows: cell vectors (Aa).
    al, be, ga = np.radians( ( al, be, ga ) )
    cx = c * np.cos( be )
    cy = c * ( np.cos( al ) - np.cos( be ) * np.cos( ga ) ) / np.sin( ga )
    return np.array( [ [ a, 0, 0 ], [ b * np.cos( ga ), b * np.sin( ga ), 0 ],
                       [ cx, cy, np.sqrt( c**2 - cx**2 - cy**2 ) ] ] )

def ueq( A, u ):
    # Ueq (Aa^2) of uij (CIF convention) in a cell A (rows).
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 0 ) )
    return float( np.trace( A.T @ N @ U @ N @ A ) / 3 )

def hesse_ueq():
    A = lattice( *hesse_cell )
    return { el : [ ueq( A, u ) for u in us ] for el, us in hesse_uij.items() }

def variant( uij = True ):
    # The proposed file without uij.
    new = NC.createInfo( str( matutils.subdir( 'output' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = 2 )
    c.set_atomsites( [ ( el, *p, *( [ u ] if uij else [] ) )
                       for el, p, u in sites() ] )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'output' ) / fn, ';comp=bragg' )
    c = NC.NCMATComposer( str( inp / fn ) )
    c.transfer_dyninfo_objects( new.info, strict = True )
    old_new_dyn = NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    return [ ( 'proposed file', new, '-' ),
             ( 'proposed file without uij', variant( uij = False ), '-.' ),
             ( 'structure of NCrystal 4.4.6 (Ito et al. 1969), dynamics of'
               ' the proposed file', old_new_dyn, '--' ),
             ( 'COD 9005777 (Ohashi 1984)', cif( 'cod_9005777.cif' ), ':' ),
             ( 'COD 9012890 (Ito et al. 1969)', cif( 'cod_9012890.cif' ),
               ':' ),
             ( 'mp-4429 (DFT)', cif( 'mp-4429.cif' ), '--' ) ]

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 9.0, 3401 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[0][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
        inf = m.info
        print( f'{lbl}: V={inf.structure_info["volume"]:.2f}Aa^3, density '
               f'{inf.density:.4f} g/cm3, Bragg cross section: mean '
               f'|difference| to the proposed file '
               f'{np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-9Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'CaSiO3 at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to proposed file\n[barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def print_distances( structs ):
    for lbl, m, _ in structs[:1] + structs[2:]:
        i = m.info
        so = compare.neighbours( i, 'Si', 'O', 4 )
        cao = compare.neighbours( i, 'Ca', 'O', 6 )
        print( f'{lbl}: Si-O {so.min():.3f}-{so.max():.3f} (mean '
               f'{so.mean():.3f}), Ca-O 6 nearest {cao.min():.3f}-'
               f'{cao.max():.3f} (mean {cao.mean():.3f}) Aa' )

def check_uij():
    # Structure factors of the proposed file against an independent sum over
    # the listed sites and uij (operations of P-1, spglib hall number 2),
    # also with the off-diagonal uij of O negated.
    f = matutils.subdir( 'output' ) / fn
    s = sites()
    flip = [ ( el, p, u[:3] + [ -x for x in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 2, dcutoff = 0.8 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.8Aa)' )

def plot_vdos( plt ):
    n = len( elements() ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.0 * n ), sharex = True,
                             layout = 'constrained' )
    for name, lbl, ls in (
            ( 'vdos_mp.txt', 'proposed (Materials Project mp-4429, 1A)', '-' ),
            ( 'vdos_phonondb_2M.txt', 'phonondb mp-5733 (PBEsol, 2M)',
              ':' ) ):
        E, g = read_curves( name )
        for ax, e in zip( axs, elements(), strict = False ):
            ax.plot( 1e3 * E, g[e] / 1e3, ls, lw = 1, label = lbl )
        axs[-1].plot( 1e3 * E, sum( fractions[e] * g[e] for e in elements() )
                      / 1e3, ls, lw = 1, label = lbl )
    E, g = compare.full_vdos( files()[0][1], 'O' )
    for ax in axs:
        ax.plot( 1e3 * E, g / 1e3, 'k', lw = 0.8,
                 label = 'NCrystal 4.4.6 (Debye 539K)' )
    for ax, e in zip( axs, ( *elements(), 'Total' ), strict = True ):
        ax.set_title( e, loc = 'left' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 140 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo( plt ):
    # Cv of the files against the measured Cp, and the change of the phonon
    # energies implied by the measured entropy.
    T = np.asarray( thermo_T, dtype = float )
    cp = np.asarray( thermo_cp ) / 5
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.0 ), sharex = True,
                             layout = 'constrained' )
    for lbl, f in files()[:2]:
        cv = compare.cv_file( f, T )
        d = softening( f )
        axs[0].plot( T, cv, label = f'Cv, {lbl}', **compare.style( lbl ) )
        axs[1].plot( T, cv / cp - 1, 'o-', ms = 3, label = lbl,
                     **compare.style( lbl ) )
        axs[2].plot( T, 100 * d, 'o-', ms = 3, label = lbl,
                     **compare.style( lbl ) )
        for t, a, b, c in zip( T, cv, cp, d, strict = True ):
            if t in ( 50, 100, 200, 298.15, 500, 1000, 1400 ):
                print( f'{lbl}, {t:g}K: Cv/Cp-1 {a / b - 1:+.3f}, phonon '
                       f'energies from entropy {100 * c:+.1f}%' )
    axs[0].plot( T, cp, 'ko', ms = 3, label = 'Cp, Krupka et al. 1985 and '
                 'Robie and Hemingway 1995' )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp - 1' )
    axs[1].set_ylim( -0.4, 0.6 )
    axs[1].legend( frameon = False, fontsize = 7 )
    axs[2].axhline( 0, color = 'k', lw = 0.5 )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 1400 )
    plots.save( fig, 'thermo.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 1400, 60 )
    hu = hesse_ueq()
    ph = phonopy_results()
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for lbl, f in files()[:2]:
        m = [ msd_at( f, t ) for t in T ]
        for ax, e in zip( axs, elements(), strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl,
                     **compare.style( lbl ) )
    for ax, e in zip( axs, elements(), strict = True ):
        ax.plot( [ 293 ] * len( hu[e] ), hu[e], 'r^', ms = 3,
                 label = 'Ueq of the sites, wollastonite-2M\n(Hesse 1984)' )
        for ( smp, us ), mk in zip( ohashi_u().items(), ( 'bv', 'gv' ),
                                    strict = True ):
            ax.plot( [ 297 ], [ np.mean( us[e] ) ], mk, ms = 4, mfc = 'none',
                     label = f'mean U of the sites, {smp}\n(Ohashi and'
                     ' Finger 1978)' )
        ax.plot( [ 301 ], [ ohashi1984_ueq()[e] ], 'mD', ms = 3,
                 mfc = 'none', label = 'mean Ueq of the sites (Ohashi 1984)' )
        ax.plot( [ 293 ], [ ph['elements'][e]['msd'] ], 'ks', ms = 4,
                 label = 'mp-4429 (phonopy)' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1400 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    for lbl, f in files()[:2]:
        m = msd_at( f, 293.15 )
        print( f'{lbl}: msd at 293.15K ' + ', '.join(
            f'{e} {m[e]:.4f} ({m[e] / np.mean( hu[e] ) - 1:+.1%} to Hesse)'
            for e in elements() ) )
    for smp, us in ohashi_u().items():
        print( f'Ohashi and Finger 1978, {smp}, mean U: ' + ', '.join(
            f'{e} {np.mean( us[e] ):.5f} ({min( us[e] ):.5f}-'
            f'{max( us[e] ):.5f})' for e in elements() ) )
        for lbl, f in files()[:2]:
            m = msd_at( f, 293.15 )
            print( f'  {lbl}: ' + ', '.join(
                f'{e} {m[e] / np.mean( us[e] ) - 1:+.1%}'
                for e in elements() ) )
    print_ohashi1984()
    print( 'Hesse 1984, mean Ueq: ' + ', '.join(
        f'{e} {np.mean( hu[e] ):.4f} ({min( hu[e] ):.4f}-'
        f'{max( hu[e] ):.4f})' for e in elements() ) )

def plot_xs( plt ):
    # Total cross sections of the file of NCrystal 4.4.6 and the proposed
    # file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 10.0, 1940 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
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

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def sgn( x ):
    # A relative difference as a signed percentage with one decimal.
    return f'{100 * x:+.1f}%'

def rel( x, y ):
    # x against y, as a signed percentage.
    v = round( 100 * ( x / y - 1 ) )
    return f'{v:+d}%' if v else '0%'

def krupka():
    # Rows of thermo_T, thermo_cp and thermo_S of Krupka et al. 1985 (up to
    # 380 K) and of Robie and Hemingway 1995 (from 400 K, up to 1398 K, where
    # wollastonite turns into pseudowollastonite).
    rows = list( zip( thermo_T, thermo_cp, thermo_S, strict = True ) )
    return ( [ r for r in rows if r[0] <= 380 ],
             [ r for r in rows if 380 < r[0] < 1398 ] )

def validation():
    f = files()[1][1]
    T = np.asarray( thermo_T, dtype = float )
    c = compare.cv_file( f, T ) / ( np.asarray( thermo_cp ) / 5 ) - 1
    s = softening( f )
    at = { t : thermo_T.index( t ) for t in ( 50, 100, 200, 250, 298.15, 380,
                                             1000, 1300 ) }
    near = ( T >= 250 ) & ( T <= 380 )
    mid = ( T >= 50 ) & ( T <= 1000 )
    hu = { e : np.mean( v ) for e, v in hesse_ueq().items() }
    m = msd_at( f, 293 )
    cr = cp_ranges( f )
    th0 = theta0_measured()
    ou = { smp : { e : np.mean( v ) for e, v in us.items() }
           for smp, us in ohashi_u().items() }
    o4 = ohashi1984_ueq()
    cp_comment = (
        'Krupka et al. 1985 (adiabatic calorimetry on wollastonite from'
        ' Willsboro, New York, smoothed values). The harmonic Cv of'
        f' {fn} is {pct( c[at[50]] )}, {pct( c[at[100]] )} and'
        f' {pct( c[at[200]] )} above Cp at 50, 100 and 200 K, and within'
        f' {pct( abs( c[near] ).max() )} of it from 250 to 380 K, the end of'
        ' the measurements. At higher temperatures Cp exceeds the harmonic'
        ' Cv by thermal expansion and anharmonicity (by'
        f' {pct( c[at[1000]] )} at 1000 K against Robie and Hemingway 1995),'
        ' so the entropy tests the phonons there. Against the measured'
        ' points of Krupka et al. (Table 7, not corrected for the'
        ' impurities, which the smoothed values are, by up to 0.25%), the'
        f' mean Cv/Cp-1 of {fn} is ' + ', '.join(
            f'{sgn( r[0] )} from {lo} to {hi} K' for ( lo, hi ), r in
            zip( RANGES, cr, strict = True ) ) + '. Cp/T^3 of the'
        ' measured points from 9.6 to 15.1 K gives Debye temperatures of'
        f' {th0.min():.0f} to {th0.max():.0f} K, while the curves of {fn}'
        f' have {theta0_file( f ):.0f} K at 0 K. A harmonic Cv can not'
        ' exceed Cp, so the curves are too soft at low energies, not only in'
        ' the acoustic branches (Cv at 100 K comes mostly from modes below'
        ' about 35 meV).' )
    s_comment = (
        'Krupka et al. 1985 up to 380 K, and Robie and Hemingway 1995 (an'
        ' evaluation of calorimetric data) from 400 to 1300 K. The entropy'
        ' implies phonon energies within'
        f' {pct( abs( s[mid] ).max() )} of those of {fn} from 50 to 1000 K'
        f' ({pct( s[at[298.15]] )} above them at 298.15 K), and'
        f' {pct( s[at[1300]] )} below at 1300 K, as the phonons soften with'
        ' thermal expansion.' )
    hesse = ( 'Hesse 1984 (COD 9011452, X-ray refinement at room'
              ' temperature, taken as 293 K, uncertainties not in the CIF'
              ' file) measured wollastonite-2M, a polytype with the same'
              ' layers as wollastonite-1A, stacked differently. Ueq of' )
    msd_comment = { e : (
        f'{hesse} {e} averaged over its sites ({len( hesse_uij[e] )}, all'
        f' of the same multiplicity): {hu[e]:.4f} Aa^2. {fn} gives'
        f' {m[e]:.4f} Aa^2 at 293 K ({rel( m[e], hu[e] )}). Ohashi and'
        ' Finger 1978 refined isotropic B of two natural crystals of'
        ' wollastonite-1A (X-ray, temperature not stated, taken as room'
        ' temperature): mean U of the sites of'
        f' {e} {ou["Mn-WO"][e]:.4f} Aa^2 (Mn-WO, {fn}'
        f' {rel( m[e], ou["Mn-WO"][e] )}) and {ou["Fe-WO"][e]:.4f} Aa^2'
        f' (Fe-WO, {rel( m[e], ou["Fe-WO"][e] )}). The two crystals differ'
        ' by 20 to 25% for all elements, more than their composition'
        ' explains. Ohashi 1984 refined anisotropic displacements of'
        ' wollastonite-1A from Willsboro, New York (the locality of the'
        ' sample of Krupka et al. 1985, X-ray, room temperature): mean Ueq'
        f' of {e} {o4[e]:.4f} Aa^2 ({fn} {rel( m[e], o4[e] )}).' )
        for e in elements() }
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comment[e] )}
xmin = 5
xmax = 1400

[[plot.data]]
literature = "hesse1984_casio3_{e.lower()}"
element = "{e}"

[[plot.data]]
literature = "ohashi1978_casio3_mnwo_{e.lower()}"
element = "{e}"
note = "wollastonite-1A, Mn-WO"

[[plot.data]]
literature = "ohashi1978_casio3_fewo_{e.lower()}"
element = "{e}"
note = "wollastonite-1A, Fe-WO"
extra = true

[[plot.data]]
literature = "ohashi1984_casio3_{e.lower()}"
element = "{e}"
note = "wollastonite-1A, Willsboro"

''' for e in elements() )
    return f'''\
# Validation of {fn} against the heat capacity and
# entropy of Krupka et al. 1985 and Robie and Hemingway 1995, and the
# displacements of wollastonite-2M from X-ray diffraction on a single
# crystal.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 400

[[plot.data]]
literature = "krupka1985_casio3"
divide_by = 5
gamma = [0, 0]

[[plot.data]]
literature = "krupka1985_casio3_measured"
divide_by = 5
gamma = [0, 0]
note = "measured points"
extra = true

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1400

[[plot.data]]
literature = "krupka1985_casio3_entropy"
divide_by = 5
gamma = [0, 0]

[[plot.data]]
literature = "robie1995_casio3_entropy"
divide_by = 5
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of wollastonite was found."
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the heat capacity and
    # entropy of Krupka et al. 1985 and Robie and Hemingway 1995, and the
    # displacements of Hesse 1984.
    compare.export_validation( fn, validation() )
    low, high = krupka()
    kref = { 'authors' : [ 'K.M.Krupka', 'R.A.Robie', 'B.S.Hemingway',
                           'D.M.Kerrick', 'J.Ito' ], 'title' :
             'Low-temperature heat capacities and derived thermodynamic'
             ' properties of anthophyllite, diopside, enstatite, bronzite,'
             ' and wollastonite', 'publication' : 'American Mineralogist 70'
             ' (1985) 249-260', 'year' : 1985,
             'url' : 'http://www.minsocam.org/ammin/AM70/AM70_249.pdf' }
    korigin = ( ' of wollastonite (CaSiO3, from Willsboro, New York) per mol'
                f' of CaSiO3, from {low[0][0]:g} to {low[-1][0]:g} K, the'
                ' smoothed values of Table 13 of the publication (adiabatic'
                ' calorimetry, the rows below 20 K left out).' )
    compare.export_literature(
        'krupka1985_casio3', kref, 'Heat capacity Cp' + korigin,
        'heat_capacity', [ { 'temperatures_K' : [ r[0] for r in low ],
                             'cp_J_per_K_mol' : [ r[1] for r in low ] } ] )
    compare.export_literature(
        'krupka1985_casio3_entropy', kref, 'Entropy' + korigin, 'entropy',
        [ { 'temperatures_K' : [ r[0] for r in low ],
            's_J_per_K_mol' : [ r[2] for r in low ] } ] )
    Tm, cpm = krupka_measured()
    compare.export_literature(
        'krupka1985_casio3_measured', kref, 'Heat capacity Cp of'
        ' wollastonite (CaSiO3, from Willsboro, New York) per mol of CaSiO3,'
        f' the {len( Tm )} measured points of Table 7 of the publication'
        f' (adiabatic calorimetry, {Tm[0]:g} to {Tm[-1]:g} K), printed as'
        f' specific heats in J/(g K) and multiplied here by {molar_mass}'
        ' g/mol (Table 13). Not corrected for the impurities of the natural'
        ' sample (the smoothed values of Table 13 are, by up to 0.25%).'
        ' Uncertainty 5% at 5 K, 1% at 15 K and 0.15% from 25 to 380 K'
        ' (p. 251).', 'heat_capacity',
        [ { 'temperatures_K' : [ float( t ) for t in Tm ],
            'cp_J_per_K_mol' : [ round( float( c ), 5 ) for c in cpm ] } ] )
    oref = { 'authors' : [ 'Y.Ohashi', 'L.W.Finger' ], 'title' : 'The role'
             ' of octahedral cations in pyroxenoid crystal chemistry. I.'
             ' Bustamite, wollastonite, and the pectolite-schizolite-serandite'
             ' series', 'publication' : 'American Mineralogist 63 (1978)'
             ' 274-288', 'year' : 1978,
             'url' : 'http://www.minsocam.org/ammin/AM63/AM63_274.pdf' }
    for smp, us in ohashi_u().items():
        what = ( 'Broken Hill, octahedral Ca0.961Mn0.034Fe0.005'
                 if smp == 'Mn-WO' else
                 'Scawt Hill, octahedral Ca0.949Mn0.005Fe0.036Mg0.010' )
        for e, u in us.items():
            compare.export_literature(
                f'ohashi1978_casio3_{smp[:2].lower()}wo_{e.lower()}', oref,
                f'Mean squared displacement U = B/(8 pi^2) of {e} in natural'
                f' triclinic wollastonite (sample {smp}, {what}), averaged'
                f' over its {len( u )} sites, from the isotropic B of the'
                ' X-ray refinement on a single crystal in Table 5 of the'
                ' publication (Mo Kalpha, temperature not stated, taken as'
                ' 293 K). Errors of B printed once for all samples: 0.01 to'
                ' 0.03 Aa^2 for Ca, 0.01 to 0.02 for Si and 0.04 to 0.07 for'
                ' O.', 'msd',
                [ { 'temperatures_K' : [ 293.0 ],
                    'msd_AA2' : [ round( float( np.mean( u ) ), 5 ) ] } ] )
    o4ref = { 'authors' : [ 'Y.Ohashi' ], 'title' : 'Polysynthetically-'
              'twinned structures of enstatite and wollastonite',
              'publication' : 'Physics and Chemistry of Minerals 10 (1984)'
              ' 217-229', 'year' : 1984, 'doi' : '10.1007/BF00309314' }
    for e, u in ohashi1984_ueq().items():
        n = sum( element( s ) == e for s in ohashi1984() )
        compare.export_literature(
            f'ohashi1984_casio3_{e.lower()}', o4ref, 'Mean squared'
            f' displacement (Ueq) of {e} in natural wollastonite-1A from'
            f' Willsboro, New York, averaged over its {n} sites (all of the'
            ' same multiplicity), from the three principal rms displacements'
            ' of each site in Table 6 of the publication (X-ray refinement on'
            ' a single crystal, Mo Kalpha, room temperature, taken as 293 K).'
            ' The Beq printed there are not used: those of OA3 and OB3 are'
            ' swapped in print (their rms displacements give 0.70 and 0.59'
            ' Aa^2, printed 0.59 and 0.70).', 'msd',
            [ { 'temperatures_K' : [ 293.0 ],
                'msd_AA2' : [ round( u, 5 ) ] } ] )
    rref = { 'authors' : [ 'R.A.Robie', 'B.S.Hemingway' ], 'title' :
             'Thermodynamic properties of minerals and related substances at'
             ' 298.15 K and 1 bar (10^5 pascals) pressure and at higher'
             ' temperatures', 'publication' : 'U.S. Geological Survey'
             ' Bulletin 2131 (1995)', 'year' : 1995, 'doi' : '10.3133/b2131' }
    compare.export_literature(
        'robie1995_casio3_entropy', rref, 'Entropy of wollastonite (CaSiO3)'
        f' per mol of CaSiO3, from {high[0][0]:g} to {high[-1][0]:g} K, from'
        ' the table of wollastonite on p. 342 of the publication (below 1398'
        ' K, where it turns into pseudowollastonite). An evaluation of'
        ' calorimetric data, so shown as calculated.', 'entropy',
        [ { 'temperatures_K' : [ r[0] for r in high ],
            's_J_per_K_mol' : [ r[2] for r in high ] } ], calculated = True )
    href = { 'authors' : [ 'K.-F.Hesse' ], 'title' : 'Refinement of the'
             ' crystal structure of wollastonite-2M (parawollastonite)',
             'publication' : 'Zeitschrift fur Kristallographie 168 (1984)'
             ' 93-98', 'year' : 1984,
             'url' : 'https://www.crystallography.net/cod/9011452.html' }
    for e, u in hesse_ueq().items():
        compare.export_literature(
            f'hesse1984_casio3_{e.lower()}', href, 'Mean squared displacement'
            f' (Ueq) of {e} in wollastonite-2M (a polytype of CaSiO3 with the'
            ' same layers as wollastonite-1A, stacked differently), averaged'
            f' over its {len( u )} sites (all of the same multiplicity), from'
            ' the anisotropic displacements of the X-ray refinement at room'
            ' temperature (taken as 293 K), as given in COD entry 9011452'
            ' (without uncertainties).', 'msd',
            [ { 'temperatures_K' : [ 293.0 ],
                'msd_AA2' : [ round( float( np.mean( u ) ), 5 ) ] } ] )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        print( f'{lbl}: density {info.density:.4f} g/cm3' )
    d = phonopy_results()
    for lbl, f in files()[:2]:
        print( f'{lbl}: Cv/Cp-1 against the points of Table 7: ' + ', '.join(
            f'{lo}-{hi}K {sgn( a )} ({sgn( b )} to {sgn( c )}, {n})'
            for ( lo, hi ), ( a, b, c, n ) in zip( RANGES, cp_ranges( f ),
                                                   strict = True ) )
            + f', theta0 {theta0_file( f ):.0f} K' )
    print( 'Debye temperatures of Cp/T^3, 9.6 to 15.1 K: ' + ', '.join(
        f'{x:.0f}' for x in theta0_measured() ) )
    T, cp = krupka_measured()
    print( f'S(298.15K) of the points of Table 7: '
           f'{compare.entropy_of_cp( T, cp )( 298.15 ):.2f} J/(K mol)' )
    print( f'mp-4429: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz)' )
    p = d['phonondb_mp-5733']
    print( f'phonondb mp-5733: mesh {p["mesh"]}, {p["n_imaginary"]} '
           f'imaginary frequencies (lowest {p["min_frequency_THz"]:.3f} THz)'
           + ''.join( f', {e} msd {v["msd"]:.4f}'
                      for e, v in p['elements'].items() ) )
    for e, v in d['elements'].items():
        print( f'mp-4429 (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
               f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )
    for lbl in ohashi:
        s = d['sites'][lbl]
        print( f'mp-4429, {lbl}: uij anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join( f'{v["U"]:.5f}'
                                             for v in s['axes'] ) )

def main():
    plt = plots.plt()
    structs = structures()
    plot_structures( plt, structs )
    print_distances( structs )
    check_uij()
    plot_vdos( plt )
    plot_thermo( plt )
    plot_msd( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
