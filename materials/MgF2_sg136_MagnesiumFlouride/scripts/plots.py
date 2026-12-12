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
# principal axis of the displacements), msd and heat capacity against
# measurements, and total cross sections of the old and new file. Also a
# check of the uij orientation with independent structure factors, and the
# validation data for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'MgF2_sg136_MagnesiumFlouride.ncmat'
janaf_table = 'F-072'
fractions = { 'Mg' : 1 / 3, 'F' : 2 / 3 }
exfor_sets = ( '21660023', '21660011' )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn ) )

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
    for ax, el in zip( axs, ( 'F', 'Mg' ), strict = True ):
        Ef, gf = compare.full_vdos( f, el )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1, label = 'file (phonondb 2018 '
                 'and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[el] / 1e3, lw = 1, label = 'phonondb (PBEsol, '
                 'current version)' )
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
    # msd of F against the Rietveld refinements of M. Simoni et al., J. Chem.
    # Phys. 163 (2025) 164503, Table VI (u2, F in MgF2, neutron powder
    # diffraction), and the displacements of the COD entries at room
    # temperature (Ueq).
    simoni = ( ( 10, 56 ), ( 50, 52 ), ( 100, 56 ), ( 150, 64 ), ( 200, 72 ),
               ( 250, 81 ), ( 280, 89 ), ( 320, 96 ), ( 370, 108 ) )
    T = np.linspace( 10, 600, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in files()[1:] }
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.2 ),
                             layout = 'constrained', sharey = True )
    for ax, el in zip( axs, ( 'F', 'Mg' ), strict = True ):
        for lbl, m in msd.items():
            ax.plot( T, [ x[el] for x in m ], lw = 1, label = lbl )
        if el == 'F':
            ax.errorbar( [ s[0] for s in simoni ],
                         [ 1e-4 * s[1] for s in simoni ], 2e-4, fmt = 'o',
                         ms = 3, color = 'C2', label = 'Simoni et al. 2025' )
        for lbl, ueq, m in ( ( 'COD 9007534', { 'Mg' : 0.00813,
                                                 'F' : 0.01225 }, 'C3s' ),
                             ( 'COD 9007434', { 'Mg' : 0.00887,
                                                 'F' : 0.01267 }, 'C4^' ) ):
            ax.plot( [ 293 ], [ ueq[el] ], m, ms = 4, label = lbl )
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def cv_formula( f, T ):
    # Harmonic Cv per mol of atoms of a data file (VDOS per element).
    curves = { el : compare.full_vdos( f, el ) for el in fractions }
    return np.array( [ sum( w * compare.cv( *curves[el], t )
                            for el, w in fractions.items() ) for t in T ] )

def plot_cv( plt ):
    # As compare.plot_cv, for a compound (JANAF per mol of MgF2, here per mol
    # of atoms).
    T = np.linspace( 5, 1536, 400 )
    Tj, cpj = compare.janaf( janaf_table )
    cpj = cpj / 3
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for lbl, f in files()[1:]:
        c = cv_formula( f, T )
        axs[0].plot( T, c, lw = 1, label = f'Cv, {lbl}' )
        axs[1].plot( Tj, np.interp( Tj, T, c ) / cpj - 1, 'o-', ms = 3,
                     lw = 1, label = lbl )
    axs[0].plot( Tj, cpj, 'ko', ms = 3, label = 'Cp, NIST-JANAF' )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol atoms)]' )
    axs[0].legend( frameon = False, fontsize = 8 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp(JANAF) - 1' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].legend( frameon = False, fontsize = 8 )
    plots.save( fig, 'heatcapacity.svg' )
    for lbl, f in files()[1:]:
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 298.15K:',
               ' '.join( f'{x:+.3f}' for x in
                         ( cv_formula( f, Tj[:3] ) / cpj[:3] - 1 ) ) )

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
    prov = json.loads( ( matutils.subdir( 'input' ) / 'provenance.json'
                         ).read_text() )[ f'janaf_{janaf_table}.txt' ]
    T, cp = compare.janaf( janaf_table )
    compare._proposal_data( 'heat_capacity', janaf_table, {
        'id' : janaf_table, **prov,
        'note' : ( 'Cp of crystalline MgF2 per mol of atoms (the values of '
                   'the table, per mol of MgF2, divided by 3)' ),
        'temperature_K' : T.tolist(),
        'cp_J_per_mol_K' : [ round( x / 3, 4 ) for x in cp ] } )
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
    plot_cv( plt )
    plot_xs( plt )
    plot_xs_exfor( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
