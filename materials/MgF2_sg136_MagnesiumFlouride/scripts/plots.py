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
# of the uij choices, VDOS curves (of the file, and from phonondb, also per
# principal axis of the displacements), msd, heat capacity and single
# crystal total cross sections against measurements, and total cross
# sections of the old and new file. Also a check of the uij orientation with
# independent structure factors, and the validation data for
# ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'MgF2_sg136_MagnesiumFlouride.ncmat'
janaf_table = 'F-072'
fractions = { 'Mg' : 1 / 3, 'F' : 2 / 3 }
exfor_sets = ( '21660023', '21660011' )
a, c = 4.6213, 3.0519

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn ) )

def vdos_files():
    # The VDOS candidates (the new file has the curves of the old one).
    return ( ( compare.old( 'phonondb 2018 and OCLIMAX (Ramic), also in the '
                            'new file' ), files()[1][1] ),
             ( compare.candidate( 'phonondb (PBEsol, current version)' ),
               files()[2][1] ) )

# Displacements (Aa^2) of J. P. Vidal, G. Vidal-Valat, M. Galtier and K.
# Kurki-Suonio, Acta Cryst. A 37 (1981) 826, Table 2: X-ray (300K) and
# neutron (G. Vidal-Valat et al., Acta Cryst. B 35 (1979) 1584, temperature
# not given there) values, as U11=U22, U33, U12 of Mg (0,0,0) and F (x,x,0).
vidal = { 'X-ray' : { 'Mg' : ( 0.0054, 0.0039, -0.0005 ),
                      'F' : ( 0.0084, 0.0069, -0.0033 ) },
          'neutron' : { 'Mg' : ( 0.0053, 0.0036, -0.0004 ),
                        'F' : ( 0.0087, 0.0062, -0.0034 ) } }

# Isotropic X-ray displacements of W. H. Baur, Acta Cryst. B 32 (1976) 2200,
# Table 4 (beta11, beta33 x1e4, beta12=0), with a=4.6213, c=3.0519Aa.
baur1976 = { 'Mg' : ( 71, 158 ), 'F' : ( 96, 215 ) }

def ueq( u11, u33 ):
    return ( 2 * u11 + u33 ) / 3

def baur1976_ueq( el ):
    b11, b33 = baur1976[el]
    return ueq( 1e-4 * b11 * a**2 / ( 2 * np.pi**2 ),
                1e-4 * b33 * c**2 / ( 2 * np.pi**2 ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def sites():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )['sites']

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    old = load( inp / fn, ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [
        ( 'new file', new, '-' ),
        ( 'old file, COD 9007534 (c=3.0159)', old, '-' ),
        ( 'COD 9007434 (Baur 1956)', cif( 'cod_9007434.cif' ), ':' ),
        ( 'COD 9009075 (Wyckoff 1963)', cif( 'cod_9009075.cif' ), '--' ),
        ( 'COD 1526229 (Haines et al. 2001)', cif( 'cod_1526229.cif' ),
          '--' ),
        ( 'mp-1249 (DFT)', cif( 'mp-1249.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'MgF2 at 293.15 K, structures compared' )
    ax.set_xlim( 0.5, 7.0 )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def with_uij( uij ):
    # The new file with other uij (None: isotropic).
    c = NC.NCMATComposer( matutils.subdir( 'results' ) / fn )
    c.set_atomsites( [ ( lbl, *pos, *( [ u ] if u else [] ) )
                       for lbl, pos, u in ( ( 'Mg', ( 0, 0, 0 ), uij['Mg'] ),
                                            ( 'F', ( 0.3028, 0.3028, 0 ),
                                              uij['F'] ) ) ] )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_uij( plt ):
    # Bragg cross sections with the uij of phonondb (file), of COD 9007534
    # (X-ray) and without uij.
    cifu = { 'Mg' : [ 0.00844, 0.00844, 0.00751, -0.00065, 0, 0 ],
             'F' : [ 0.01287, 0.01287, 0.01101, -0.00281, 0, 0 ] }
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'new file (uij of phonondb)' )
    for i, ( lbl, u ) in enumerate( (
            ( 'uij of COD 9007534 (X-ray)', cifu ),
            ( 'no uij', { 'Mg' : None, 'F' : None } ) ) ):
        xs = with_uij( u ).scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, lw = 1, color = f'C{i+1}', label = lbl )
        axs[1].plot( wl, xs - ref, lw = 1, color = f'C{i+1}', label = lbl )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'MgF2 at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )

def check_uij():
    # Structure factors of the new file against an independent calculation
    # from the listed sites and uij (scaled to the msd as NCrystal does),
    # for the listed F position and for another one of its orbit (d>0.6Aa).
    info = NC.createInfo( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                          ';dcutoff=0.6' )
    si = info.structure_info
    abc = np.array( [ si['a'], si['b'], si['c'] ] )
    ad = { a.atomData.displayLabel() : a for a in info.atominfos }
    ph = sites()
    ops = [ ( np.array( R ), np.array( t ) ) for R, t in _ops() ]

    def f2( hkl, fpos, flip ):
        q = np.asarray( hkl ) / abc
        F = 0.0
        for lbl, pos in ( ( 'Mg', ( 0, 0, 0 ) ), ( 'F', fpos ) ):
            u = [ float( f'{x:.4g}' ) for x in ph[lbl]['uij'] ]
            if flip and lbl == 'F':
                u[3] = -u[3]
            U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                            [ u[4], u[5], u[2] ] ] )
            U *= ad[lbl].msd / ( np.trace( U ) / 3 )
            b = ad[lbl].atomData.coherentScatLenFM() / 10
            seen = []
            for R, t in ops:
                p = ( R @ np.asarray( pos ) + t ) % 1.0
                if any( np.allclose( p, s ) for s in seen ):
                    continue
                seen.append( p )
                F += b * np.exp( 2j * np.pi * np.dot( hkl, p )
                                 - 2 * np.pi**2 * q @ R @ U @ R.T @ q )
        return abs( F )**2

    for lbl, fpos, flip in ( ( 'F as listed (.3028,.3028,0)',
                               ( 0.3028, 0.3028, 0 ), False ),
                             ( 'F at (.1972,.8028,1/2), same uij',
                               ( 0.1972, 0.8028, 0.5 ), False ),
                             ( 'F at (.1972,.8028,1/2), U12 negated',
                               ( 0.1972, 0.8028, 0.5 ), True ) ):
        dev = max( abs( f2( hkl, fpos, flip ) / h.f2 - 1 )
                   for h in info.hklObjects()
                   for hkl in zip( h.h, h.k, h.l, strict = True ) )
        h = next( info.hklObjects() )
        hkl = ( int( h.h[0] ), int( h.k[0] ), int( h.l[0] ) )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e}, F^2'
               f'{hkl} = {f2( hkl, fpos, flip ):.4f} (file {h.f2:.4f}) barn' )

def _ops():
    # Symmetry operations of P4_2/mnm (as in input/mp-1249.cif).
    out = []
    for s in ( 'x,y,z', '-x,-y,-z', '-y+h,x+h,z+h', 'y+h,-x+h,-z+h',
               '-x,-y,z', 'x,y,-z', 'y+h,-x+h,z+h', '-y+h,x+h,-z+h',
               'x+h,-y+h,-z+h', '-x+h,y+h,z+h', '-y,-x,-z', 'y,x,z',
               '-x+h,y+h,-z+h', 'x+h,-y+h,z+h', 'y,x,-z', '-y,-x,z' ):
        R, t = [], []
        for e in s.split( ',' ):
            R.append( [ -1 if f'-{v}' in e else ( 1 if v in e else 0 )
                        for v in 'xyz' ] )
            t.append( 0.5 if 'h' in e else 0.0 )
        out.append( ( R, t ) )
    return out

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    ( lo, _ ), ( lc, _ ) = vdos_files()
    so, sc = compare.styles( [ lo, lc ] )
    for ax, el in zip( axs, ( 'F', 'Mg' ), strict = True ):
        Ef, gf = compare.full_vdos( f, el )
        ax.plot( 1e3 * Ef, gf / 1e3, label = lo, **so )
        ax.plot( 1e3 * E, ph[el] / 1e3, label = lc, **sc )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.legend( frameon = False, fontsize = 8 )
        ax.set_ylim( 0, None )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 80 )
    plots.save( fig, 'vdos.svg' )

def plot_vdos_axes( plt ):
    E, ph = read_curves()
    st = sites()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, ( lbl, title ) in zip( axs, ( ( 'F', 'F at (.3028,.3028,0)' ),
                                          ( 'Mg', 'Mg at (0,0,0)' ) ),
                                   strict = True ):
        for a in sorted( st[lbl]['axes'], key = lambda a: -a['U'] ):
            g = ph[a['name']]
            em = 1e3 * np.trapezoid( E * g, E )
            ax.plot( 1e3 * E, g / 1e3, lw = 1, label = (
                f"{a['name']}: U={a['U']:.4f} Aa^2 at 293K, mean E "
                f'{em:.1f} meV' ) )
        ax.plot( 1e3 * E, ph[lbl] / 1e3, 'k:', lw = 1, label = 'average' )
        ax.set_ylabel( 'VDOS per axis [1/meV]' )
        ax.set_title( title, loc = 'left' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 80 )
    plots.save( fig, 'vdos_axes.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def plot_msd( plt ):
    # msd against the Rietveld refinements of M. Simoni et al., J. Chem.
    # Phys. 163 (2025) 164503, Table VI (u2 from neutron diffraction on a
    # sintered MgF2-AlF3 composite, phase not stated), the single crystal
    # Ueq of Vidal et al. 1981 (X-ray at 300K and neutron, plotted at 300K)
    # and Baur 1976 (X-ray, room temperature, plotted at 293K), and the Ueq
    # of the COD entries.
    simoni = ( ( 10, 56 ), ( 50, 52 ), ( 100, 56 ), ( 150, 64 ), ( 200, 72 ),
               ( 250, 81 ), ( 280, 89 ), ( 320, 96 ), ( 370, 108 ) )
    T = np.linspace( 10, 600, 60 )
    vf = vdos_files()
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in vf ]
    points = (
        ( 'Vidal et al. 1981, neutron (Vidal-Valat et al. 1979)', 300,
          lambda el: ueq( *vidal['neutron'][el][:2] ), 'o' ),
        ( 'Vidal et al. 1981, X-ray', 300,
          lambda el: ueq( *vidal['X-ray'][el][:2] ), 'd' ),
        ( 'Baur 1976, X-ray', 293, baur1976_ueq, 'v' ),
        ( 'COD 9007534 (Baur and Khan 1971), X-ray', 293,
          lambda el: { 'Mg' : 0.00813, 'F' : 0.01225 }[el], 's' ),
        ( 'COD 9007434 (Baur 1956), X-ray', 293,
          lambda el: { 'Mg' : 0.00887, 'F' : 0.01267 }[el], '^' ) )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 4.0 ),
                             layout = 'constrained', sharey = True )
    for k, ( ax, el ) in enumerate( zip( axs, ( 'F', 'Mg' ), strict = True ) ):
        last = k == 1
        for ( lbl, _ ), m, st in zip( vf, msd, compare.styles(
                [ lb for lb, _ in vf ] ), strict = True ):
            ax.plot( T, [ x[el] for x in m ], label = lbl if last else None,
                     **st )
        if el == 'F':
            ax.errorbar( [ s[0] for s in simoni ],
                         [ 1e-4 * s[1] for s in simoni ], 2e-4, fmt = 'o',
                         ms = 3, color = 'k', label = compare.measured(
                             'Simoni et al. 2025, neutron powder' ) )
        for lbl, t, f, mk in points:
            ax.plot( [ t ], [ f( el ) ], mk, ms = 5, mfc = 'none',
                     color = 'k', label = ( compare.measured( lbl ) if last
                                            else None ) )
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    for lbl, t, f, _ in points[:3]:
        print( f'{lbl}: Ueq Mg {f( "Mg" ):.5f}, F {f( "F" ):.5f} Aa^2, '
               'msd of the file at that T: ' + ', '.join(
                   f'{el} {v:.5f}' for el, v in msd_at( vf[0][1], t )
                   .items() ) )
    for lbl, u in vidal.items():
        for el, ( u11, u33, u12 ) in u.items():
            e = ( u11 - u12, u11 + u12, u33 )
            print( f'{lbl} uij {el}: eigenvalues [1-10] {e[0]:.4f}, [110] '
                   f'{e[1]:.4f}, [001] {e[2]:.4f}, anisotropy '
                   f'{matutils.anisotropy( e ):.2f}' )

# Single crystal MgF2 of J. G. Barker, D. F. R. Mildner, J. A. Rodriguez and
# P. Thiyagarajan, J. Appl. Cryst. 41 (2008) 1003: Table 3 (fit of eq. 7,
# Sigma = A lambda + Sigma_fa (1 - exp(-(B/lambda^2 + D/lambda^4))), lambda in
# nm, A in 1/(m nm), Sigma_fa in 1/m, B in 1e-3 nm^2, D in 1e-5 nm^4), and
# N = 3.071 MgF2 per (barn m) (Table 2). A is the mean Sigma/lambda of the
# data with lambda >= 0.8nm. Wavelength ranges of the data from the text.
barker = { 293 : { 'A' : ( 6.32, 0.13 ), 'fa' : 32.8, 'B' : 3.68, 'D' : 0.72,
                   'wl' : ( 0.15, 2.0 ) },
           77 : { 'A' : ( 1.49, 0.07 ), 'fa' : 32.8, 'B' : 0.35, 'D' : 2.85,
                  'wl' : ( 0.1, 1.5 ) } }
barker_N = 3.071

def barker_fit( T, wl ):
    # Fit of Barker et al. in barn/atom (wl in nm).
    p = barker[T]
    s = p['A'][0] * wl + p['fa'] * ( 1 - np.exp(
        -( 1e-3 * p['B'] / wl**2 + 1e-5 * p['D'] / wl**4 ) ) )
    return s / barker_N / 3

def plot_barker( plt ):
    # Total cross sections without Bragg scattering (single crystal) of the
    # VDOS candidates against the fits of Barker et al. 2008 (black), and
    # Sigma/lambda at long wavelengths against their A (with its error).
    fig, axs = plt.subplots( 2, 2, figsize = ( 6.4, 5.6 ),
                             layout = 'constrained' )
    vf = vdos_files()
    sts = compare.styles( [ lb for lb, _ in vf ] )
    for row, T in zip( axs, ( 293, 77 ), strict = True ):
        p = barker[T]
        wl = np.linspace( 0.1, 2.0, 400 )
        wlm = np.linspace( p['wl'][0], p['wl'][1], 300 )
        for ( lbl, f ), st in zip( vf, sts, strict = True ):
            m = NC.load( f'{f};temp={T}K;bragg=0' )
            xs = compare.total_xs( m, 10 * wl )
            row[0].plot( wl, xs, label = lbl if T == 77 else None, **st )
            sel = wl >= 0.6
            row[1].plot( wl[sel], xs[sel] / wl[sel], **st )
            lw = wl[ wl >= 0.8 ][ wl[ wl >= 0.8 ] <= p['wl'][1] ]
            sl = np.mean( compare.total_xs( m, 10 * lw ) / lw ) * 3
            am, ae = ( x / barker_N for x in p['A'] )
            print( f'{T}K, {lbl}: mean sigma/lambda for {lw[0]:.1f}-'
                   f'{lw[-1]:.1f}nm {sl:.3f} barn/nm per MgF2 (Barker et al.'
                   f' {am:.3f}+-{ae:.3f})' )
        row[0].plot( wlm, barker_fit( T, wlm ), 'k', lw = 1,
                     label = None if T != 77 else compare.measured(
                         'Barker et al. 2008, single crystal: fit of Table 3'
                         ' (left), A for lambda>=0.8nm (right)' ) )
        A, dA = ( x / barker_N / 3 for x in p['A'] )
        row[1].plot( [ 0.8, p['wl'][1] ], [ A, A ], 'k', lw = 1 )
        row[1].fill_between( [ 0.8, p['wl'][1] ], A - dA, A + dA,
                             color = '0.8', lw = 0 )
        row[0].set_title( f'{T}K', loc = 'left' )
        row[0].set_ylabel( 'Total cross section [barn/atom]' )
        row[0].set_xlim( 0.1, 2.0 )
        row[0].set_ylim( 0, None )
        row[1].set_ylabel( 'Cross section / wavelength\n'
                           '[barn/(atom nm)]' )
        row[1].set_xlim( 0.6, 2.0 )
        row[1].set_ylim( 0, None )
    for ax in axs[1]:
        ax.set_xlabel( 'Neutron wavelength [nm]' )
    fig.legend( loc = 'outside lower center', frameon = False, fontsize = 6 )
    plots.save( fig, 'xs_barker.svg' )

def plot_cv():
    _, dev = compare.plot_cv( files()[1:], janaf_table, 1536, natoms = 3 )
    for lbl, d in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 298.15K:',
               ' '.join( f'{x:+.3f}' for x in d[:3] ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '-', '--' ), strict = True ):
            m = NC.load( f'{f};temp={t}' )
            axs[0].plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
            m = NC.load( f'{f};temp={t};bragg=0' )
            axs[1].plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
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

def plot_xs_exfor( plt ):
    # Against the MgF2 powder measurements of Koester et al. 1979 (EXFOR,
    # per formula unit).
    E = np.geomspace( 1e-4, 10, 800 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
        m = NC.load( f'{f};temp=293.15K' )
        ax.plot( E, m.scatter.xsect( ekin = E ) + m.absorption.xsect(
            ekin = E ), ls, lw = 1, label = f'{lbl}, 293.15K' )
    for s in exfor_sets:
        e, xs, cols = compare.exfor( s )
        ax.errorbar( e, xs / 3, np.asarray( cols['DATA-ERR'] ) / 3,
                     fmt = 'o', ms = 4, color = 'k' )
    ax.plot( [], [], 'ko', ms = 4, label = 'Koester et al. 1979 (EXFOR '
             '21660023, 21660011), divided by 3' )
    ax.set_xscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Total cross section [barn/atom]' )
    ax.set_xlim( E[0], E[-1] )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs_exfor.svg' )

validation = f"""\
# Validation of {fn} against measured total cross sections.

[[plot]]
kind = "total_xs"
cfg = ["", "temp=77K"]

[[plot.data]]
exfor = "21660023"
divide_by = 3
note = "powder"

[[plot.data]]
exfor = "21660011"
divide_by = 3
note = "powder"
"""

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    compare.export_janaf( janaf_table, natoms = 3, formula = 'MgF2' )
    E, ph = read_curves()
    d = matutils.subdir( 'results' ) / 'datalib' / 'validation'
    d.mkdir( parents = True, exist_ok = True )
    ( d / fn.replace( '.ncmat', '.toml' ) ).write_text( validation )
    compare.export_vdos( fn, [ {
        'label' : 'phonondb (PBEsol)', 'element' : el,
        'origin' : ( 'phonondb of A. Togo (PBEsol, CC BY 4.0), entry '
                     'mp-1249, https://mdr.nims.go.jp/datasets/1c3552f6-'
                     'be5d-42a4-a73d-ee485ca5ddc5, partial DOS with phonopy '
                     'in ncrystal-dataprep (materials/MgF2_sg136_'
                     'MagnesiumFlouride)' ),
        'energy_eV' : E, 'density' : ph[el] } for el in ( 'Mg', 'F' ) ] )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                         for a in info.atominfos )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K'
               f' [Aa^2]: {msd}' )
    for el in fractions:
        for lbl, f in files()[1:]:
            E, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( E * g, E ):.2f} meV' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_uij( plt )
    check_uij()
    plot_vdos( plt )
    plot_vdos_axes( plt )
    plot_msd( plt )
    plot_barker( plt )
    plot_cv()
    plot_xs( plt )
    plot_xs_exfor( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
