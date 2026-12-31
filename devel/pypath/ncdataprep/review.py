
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


"""The usual steps of reviewing a material, for its produce and plot
scripts: data files from a structure, uij and VDOS curves, and the standard
comparisons of the README (Bragg cross sections of CIF files, distances, VDOS
curves, msd against measured displacements, total cross sections, entropy
against NIST-JANAF) with printed summaries."""

import json

import NCrystal as NC
import numpy as np
from scipy import constants
from scipy.optimize import brentq

from . import compare, matutils, phonons, plots

def phonopy_results( key = 'phonondb' ):
    # An entry of output/phonons.json (written by scripts/phonons.py).
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )[key]

def _lattice( cell ):
    # Lattice vectors (columns, Aa) of a cell (dict as for set_cellsg).
    a, b, c = cell['a'], cell['b'], cell['c']
    al, be, ga = np.radians( [ cell['alpha'], cell['beta'], cell['gamma'] ] )
    cx = c * np.cos( be )
    cy = c * ( np.cos( al ) - np.cos( be ) * np.cos( ga ) ) / np.sin( ga )
    return np.array( [ [ a, 0, 0 ], [ b * np.cos( ga ), b * np.sin( ga ), 0 ],
                       [ cx, cy, np.sqrt( c * c - cx * cx - cy * cy ) ] ] ).T

def _site_average( u, pos, cell, hall, digits ):
    import spglib
    N = np.diag( np.linalg.norm( np.linalg.inv( _lattice( cell ) ),
                                 axis = 1 ) )
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    Uf = N @ U @ N
    sym = spglib.get_symmetry_from_database( hall )
    acc, n = np.zeros( ( 3, 3 ) ), 0
    for R, t in zip( sym['rotations'], sym['translations'], strict = True ):
        d = R @ np.asarray( pos ) + t - np.asarray( pos )
        if np.allclose( d - np.round( d ), 0, atol = 1e-6 ):
            acc += R @ Uf @ R.T
            n += 1
    Ni = np.linalg.inv( N )
    S = Ni @ ( acc / n ) @ Ni
    m = np.abs( S ).max()
    return [ float( f'{x:.{digits}g}' ) if abs( x ) > 1e-9 * m else 0.0
             for x in ( S[0,0], S[1,1], S[2,2], S[0,1], S[0,2], S[1,2] ) ]

def symmetrised_uij( u, pos, cell, hall ):
    # uij (CIF convention) of a site at pos averaged over its site symmetry
    # (operations of spglib's hall_number), rounded to 4 digits, and averaged
    # again so that the relations of the site symmetry (e.g. U12=U22/2) hold
    # after the rounding, with its zeros exact. For source values given with
    # fewer digits (e.g. U12 of 0.00996 against U11 of 0.01993), write the
    # source digits instead, keeping the relations by hand.
    return _site_average( _site_average( u, pos, cell, hall, 4 ), pos, cell,
                          hall, 8 )

def composer( text, cell, spacegroup, sites ):
    # NCMATComposer with comments text (without the automatic title), cell
    # (dict as for set_cellsg), space group and sites (label, x, y, z[, uij]).
    c = NC.NCMATComposer()
    c.add_comments( [ '<<disableautotitle>>', '',
                      *text.strip( '\n' ).split( '\n' ) ] )
    c.set_cellsg( **cell, spacegroup = spacegroup )
    c.set_atomsites( sites )
    return c

def with_curves( comp, curves ):
    # comp with VDOS curves (element -> (egrid, density)).
    for el, v in curves.items():
        comp.set_dyninfo_vdos( el, *v )
    return comp

def old_curves( f ):
    # VDOS curves (element -> (egrid, density)) of a data file, as listed.
    info = NC.createInfo( str( f ) )
    return { di.atomData.displayLabel() : ( tuple( di.vdosOrigEgrid() ),
                                            list( di.vdosOrigDensity() ) )
             for di in info.dyninfos }

def ncmat_curves( f, elements, emin = 0.002 ):
    # VDOS curves of a file of phonons.write_curves for a data file.
    keys = f.read_text().splitlines()[2].split()[3:]
    return { el : phonons.ncmat_vdos( f, keys.index( el ) + 1, emin = emin )
             for el in elements }

def read_curves( f ):
    # Energies and curves (key -> density) of a file of
    # phonons.write_curves.
    keys = f.read_text().splitlines()[2].split()[3:]
    d = np.loadtxt( f )
    return d[:,0], dict( zip( keys, d[:,1:].T, strict = True ) )

def msd( comp, temp = 293 ):
    # msd (Aa^2, 4 decimals as text) per element of a composer.
    info = comp.load( f'temp={temp}K;comp=bragg' ).info
    return { ai.atomData.displayLabel() : f'{ai.msd:.4f}'
             for ai in info.atominfos }

def entropy( curves, fractions, t ):
    # Harmonic entropy per mol of atoms of VDOS curves (element -> (egrid,
    # density)).
    return sum( fractions[el] * compare.entropy( *compare.full_curve( *c ), t )
                for el, c in curves.items() )

def janaf_entropy( table, natoms, t ):
    # Entropy per mol of atoms of a NIST-JANAF table in input/ at the
    # temperature of the table nearest to t.
    T, _, S = compare.janaf( table, tmax = 1e9 )
    return S[ np.argmin( np.abs( T - t ) ) ] / natoms

def _janaf_dfg( table ):
    # Temperatures and Gibbs energies of formation (kJ/mol) of a NIST-JANAF
    # table in input/ (rows with both).
    rows = []
    for line in ( matutils.subdir( 'input' ) / f'janaf_{table}.txt'
                 ).read_text().splitlines()[2:]:
        p = line.split( '\t' )
        try:
            rows.append( ( float( p[0] ), float( p[6] ) ) )
        except ( IndexError, ValueError ):
            continue
    return np.array( rows ).T

def decomposition_temperature( reactant, products ):
    # Temperature (K) where the Gibbs energy of the reaction reactant ->
    # products (NIST-JANAF tables, one mol each, gases at 1 bar) is zero,
    # interpolated linearly between the rows of the tables.
    T, g = _janaf_dfg( reactant )
    dg = -g
    for t in products:
        Tp, gp = _janaf_dfg( t )
        dg = dg + np.interp( T, Tp, gp )
    i = np.nonzero( ( dg[:-1] > 0 ) & ( dg[1:] <= 0 ) )[0][0]
    return float( T[i] + dg[i] * ( T[i+1] - T[i] ) / ( dg[i] - dg[i+1] ) )

def ueq( cell, u ):
    # Ueq (Aa^2) of uij (CIF convention: 11 22 33 12 13 23) in a cell (a, b,
    # c, alpha, beta, gamma).
    A = _lattice( dict( zip( ( 'a', 'b', 'c', 'alpha', 'beta', 'gamma' ),
                             cell, strict = True ) ) )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    return float( np.trace( A @ N @ U @ N @ A.T ) / 3 )

def load( f, cfg = '', temp = 293.15 ):
    return NC.load( f'{f};temp={temp}K{cfg}' )

def structures( new, old, old_label, cifs, temp = 293.15 ):
    # (label, loaded material, line style) of the new and old data file and
    # of CIF files (label, CIF text or path, remap or None), all with the
    # dynamics of the new file, for Bragg cross sections at temp. A fourth
    # entry True loads the CIF in permissive mode (non-tabulated setting).
    n = load( new, ';comp=bragg', temp )
    out = [ ( 'new file', n, '-' ),
            ( old_label, load( old, ';comp=bragg', temp ), '-' ) ]
    for lbl, cif, remap, *perm in cifs:
        out.append( ( lbl, plots.bragg_from_cif(
            cif, n.info, remap = remap, cfg = f'temp={temp}K',
            permissive = bool( perm and perm[0] ) ),
                      '--' if lbl.startswith( 'mp-' ) else ':' ) )
    return out

def print_distances( structs, bonds ):
    # Cell, volume, density and distances (bonds: (el1, el2, n nearest)).
    for lbl, m, _ in structs:
        i = m.info
        si = i.structure_info
        txt = ', '.join(
            f'{a}-{b} {d.min():.3f}-{d.max():.3f} (mean {d.mean():.4f})'
            for a, b, n in bonds
            for d in [ compare.neighbours( i, a, b, n ) ] )
        print( f'{lbl}: a={si["a"]:.5g} c={si["c"]:.5g} V='
               f'{si["volume"]:.3f}Aa^3, density {i.density:.4f}, {txt} Aa' )

def plot_structures( structs, ref_index, title, temp = 293.15,
                     wl = None ):
    # Bragg cross sections of the structures and their differences to the
    # one at ref_index, with printed mean differences.
    plt = plots.plt()
    wl = np.linspace( 0.5, 6.0, 551 ) if wl is None else wl
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[ref_index][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i != ref_index:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to '
                   f'{structs[ref_index][0]} '
                   f'{np.abs( xs - ref ).mean() / ref.mean():.2%} '
                   f'({wl[0]:g}-{wl[-1]:g}Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( f'{title} at {temp:g} K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference [barn/atom]' )
    axs[1].set_title( f'Difference to {structs[ref_index][0]}', loc = 'left',
                      fontsize = 8 )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def plot_vdos( curves, fractions, emax, name = 'vdos.svg' ):
    # VDOS curves per element and in total. curves: (label, {element: (E,
    # density)}) with E in eV from 0, labels from compare.old, proposed and
    # candidate.
    plt = plots.plt()
    els = list( fractions )
    n = len( els ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.0 * n ), sharex = True,
                             layout = 'constrained' )
    E0 = np.linspace( 0.0, emax, 2001 )
    for ( lbl, c ), st in zip( curves, compare.styles(
            [ lb for lb, _ in curves ] ), strict = True ):
        tot = 0.0
        for ax, e in zip( axs, els, strict = False ):
            if e not in c:
                continue
            x, g = c[e]
            ax.plot( 1e3 * np.asarray( x ), np.asarray( g ) / 1e3,
                     label = lbl, **st )
            tot = tot + fractions[e] * np.interp( E0, x, g, right = 0.0 )
        if all( e in c for e in els ):
            axs[-1].plot( 1e3 * E0, tot / 1e3, **st )
    for ax, t in zip( axs, [ *els, 'Total' ], strict = True ):
        ax.set_title( t, loc = 'left' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 1e3 * emax )
    plots.save( fig, name )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( files, elements, measured, calculated = (), tmin = 5,
              tmax = 1000, name = 'msd.svg' ):
    # msd of data files (label from compare.old, proposed or candidate, path)
    # against temperature, with measured (label from compare.measured, T,
    # {element: Ueq}, in black) and calculated (label, T, {element: msd})
    # values. One legend, below the panels.
    plt = plots.plt()
    T = np.linspace( tmin, tmax, 60 )
    fig, axs = plt.subplots( 1, len( elements ),
                             figsize = ( 6.4, 3.8 ), layout = 'constrained',
                             squeeze = False )
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in files ]
    for k, ( ax, e ) in enumerate( zip( axs[0], elements, strict = True ) ):
        last = k == len( elements ) - 1
        for ( lbl, _ ), m, st in zip( files, msd, compare.styles(
                [ lb_ for lb_, _ in files ] ), strict = True ):
            ax.plot( T, [ v[e] for v in m ],
                     label = lbl if last else None, **st )
        for ( lbl, t, u ), mk in zip( calculated, 'sPX', strict = False ):
            if e in u:
                ax.plot( [ t ], [ u[e] ], mk, ms = 4, color = 'C0',
                         label = lbl if last else None )
        for ( lbl, t, u ), mk in zip( measured, 'odv^<>', strict = False ):
            if e in u:
                ax.plot( [ t ], [ u[e] ], mk, ms = 5, mfc = 'none',
                         color = 'k', label = lbl if last else None )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, tmax )
        ax.set_ylim( 0, None )
    axs[0][0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, name )

def static_dynamic( files, meas, t1, t2 ):
    # Static and dynamic parts of displacements measured at t1 and t2 (K),
    # meas: (model, {element: Ueq at t1}, {element: Ueq at t2}). Printed for
    # data files (label, path): the energy scale s of the VDOS and the
    # temperature-independent part u0 for which u0 + msd(T/s)/s (the msd
    # with all phonon energies times s) gives both.
    for lbl, f in files:
        print( f'{lbl}:' )
        for model, u1, u2 in meas:
            for e in u1:
                def m( s, t, e = e, f = f ):
                    return msd_at( f, t / s )[e] / s
                du = u2[e] - u1[e]
                s = brentq( lambda s, du = du, m = m: m( s, t2 )
                            - m( s, t1 ) - du, 0.3, 6, xtol = 1e-4 )
                m1, m2 = m( 1, t1 ), m( 1, t2 )
                print( f'  {e} ({model}): msd {t1}K {m1:.4f}, {t2}K'
                       f' {m2:.4f}, difference {m2 - m1:.4f} (measured'
                       f' {du:.4f}): energies x{s:.2f}, static'
                       f' {u2[e] - m( s, t2 ):.4f}, dynamic at {t2}K'
                       f' {m( s, t2 ):.4f} Aa^2' )

def classical_msd_slope( f, e ):
    # d(msd)/dT (Aa^2/K) of element e of data file f in the classical limit,
    # k hbar^2/m times the mean of 1/E^2 over the VDOS: it depends on the
    # force constants only, not on the mass.
    E, g = compare.full_vdos( f, e )
    k = E > 0
    m = NC.atomDB( e ).averageMassAMU() * constants.u
    return ( constants.k * constants.hbar**2 / m / constants.e**2
             * np.trapezoid( g[k] / E[k]**2, E[k] ) * 1e20 )

def msd_slopes( files, T, u, tmin = 0 ):
    # Slopes d(msd)/dT (Aa^2/K) of straight lines through measured Uiso u
    # ({element: Uiso at the temperatures T}) and through the msd of data
    # files (label, path) at the same temperatures (from tmin K), and for H
    # the classical slope of the files: {element: slope} of the
    # measurement, {label: {element or 'H classical': slope}} of the files.
    k = tmin <= T
    def slope( y ):
        return np.polyfit( T[k], np.asarray( y )[k], 1 )[0]
    meas = { e : slope( v ) for e, v in u.items() }
    calc = {}
    for lbl, f in files:
        m = [ msd_at( f, t ) for t in T ]
        calc[lbl] = { e : slope( [ v[e] for v in m ] ) for e in m[0] }
        calc[lbl]['H classical'] = classical_msd_slope( f, 'H' )
    return meas, calc

def plot_msd_rise( files, T, u, ref, label, sample, tmin ):
    # The rise with temperature of the Uiso u measured on a deuterated
    # hydroxide (as in msd_slopes, with the metal first, D the Uiso of one
    # of the three D sites and 'D one site' that of D as one site) against
    # that of the msd of data files (label, path) with H, printed (slopes
    # from the first temperature and from tmin, ref as the source) and
    # plotted (label as the source, sample the formula of the sample). At
    # these temperatures the rise is nearly classical, and the classical
    # msd do not depend on the mass, so the rise of D tests the H curves: it
    # lies between the slope of the curves for H and their classical slope
    # (heavier D is nearer to the classical limit).
    metal = next( iter( u ) )
    print( f'{ref}, Uiso {T[0]:g} to {T[-1]:g}K (Aa^2):', ', '.join(
        f'{e} {v[0]:.4f} to {v[-1]:.4f}' for e, v in u.items() ) )
    for t0 in ( 0, tmin ):
        meas, calc = msd_slopes( files, T, u, t0 )
        print( f'Slopes from {max( t0, T[0] ):g}K (1e-5 Aa^2/K), measured:',
               ', '.join( f'{e} {1e5 * v:.2f}' for e, v in meas.items() ) )
        for lbl, c in calc.items():
            print( f'  {lbl}: {metal} {1e5 * c[metal]:.2f}, O'
                   f' {1e5 * c["O"]:.2f}, H {1e5 * c["H"]:.2f} (classical'
                   f' {1e5 * c["H classical"]:.2f}), measured/curves'
                   f' {metal} {meas[metal] / c[metal]:.2f}, O'
                   f' {meas["O"] / c["O"]:.2f}, D {meas["D"] / c["H"]:.2f} to'
                   f' {meas["D one site"] / c["H classical"]:.2f}' )
    plt = plots.plt()
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.6 ),
                             layout = 'constrained' )
    Tc = np.linspace( T[0], T[-1], 12 )
    lbls = [ lbl for lbl, _ in files ]
    for ( lbl, f ), st in zip( files, compare.styles( lbls ), strict = True ):
        m = [ msd_at( f, t ) for t in Tc ]
        for ax, e in zip( axs, ( metal, 'O', 'H' ), strict = True ):
            ax.plot( Tc, [ v[e] - m[0][e] for v in m ],
                     label = lbl if e == 'H' else None, **st )
    for ax, e in zip( axs[:2], ( metal, 'O' ), strict = True ):
        ax.plot( T, u[e] - u[e][0], 'o', ms = 4, mfc = 'none', color = 'k',
                 label = f'{label} ({sample}, Uiso)' if e == metal else None )
        ax.set_title( e, loc = 'left' )
    axs[2].plot( T, u['D'] - u['D'][0], 'd', ms = 4, mfc = 'none', color = 'k',
                 label = f'{label}, D (one of three sites)' )
    axs[2].plot( T, u['D one site'] - u['D one site'][0], 's', ms = 4,
                 mfc = 'none', color = 'k',
                 label = f'{label}, D (as one site)' )
    axs[2].set_title( 'H (measured: D)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
    axs[0].set_ylabel( f'msd - msd({T[0]:g}K) [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd_rise.svg' )

def plot_xs( files, temps, wl = None, name = 'xs.svg' ):
    # Total cross sections of data files (label, path, line style) at
    # temperatures temps (K), of the polycrystal and without Bragg scattering.
    plt = plots.plt()
    wl = np.linspace( 0.3, 8.0, 386 ) if wl is None else wl
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( temps ):
        for lbl, f, ls in files:
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}K{cfg}' )
                ax.plot( wl, compare.total_xs( m, wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t:g}K' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, name )

def plot_thermo( files, table, natoms, tmax, temps, tmin = 100 ):
    # Heat capacity and entropy of data files (label, path) against a
    # NIST-JANAF table (natoms per formula unit), up to tmax, with the
    # deviations at temps printed.
    T, cp, S = compare.janaf( table, tmin = tmin, tmax = tmax )
    dev = compare.plot_thermo( files, T, cp / natoms, S / natoms,
                               'NIST-JANAF', tmax )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True ) if t in temps ) )
    return dev

def summary( files, elements, temp = 293.15 ):
    # Density, msd, mean energies and entropy at 298.15K of data files.
    for lbl, f in files:
        info = NC.createInfo( f'{f};temp={temp}K' )
        m = ', '.join( f'{ai.atomData.displayLabel()} {ai.msd:.5f}'
                       for ai in info.atominfos )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {temp:g}K'
               f' [Aa^2]: {m}' )
        for e in elements:
            E, g = compare.full_vdos( f, e )
            print( f'  {e}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   ' meV' )
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'  S at 298.15K {s:.3f} J/(K mol atoms)' )

def phonopy_summary( keys ):
    # Mesh, imaginary modes, msd, mean energies and uij of entries of
    # output/phonons.json.
    for key in keys:
        d = phonopy_results( key )
        print( f'{key}: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
               f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz)' )
        for e, v in d['elements'].items():
            print( f'{key} (phonopy), {e}: msd at {d["temperature"]:g}K '
                   f'{v["msd"]:.5f} Aa^2, mean energy '
                   f'{1e3 * v["mean_energy"]:.2f} meV' )
        for lbl, s in d['sites'].items():
            print( f'{key}, {lbl}: uij '
                   f'{[ round( x, 5 ) for x in s["uij"] ]}, anisotropy '
                   f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
                   ', msd per axis ' + ' '.join(
                       f'{v["U"]:.5f} {v["name"]}' for v in s['axes'] ) )

def export_phonondb_vdos( fn, mpid, uuid, elements, curves = 'phonondb',
                          label = 'phonondb (PBEsol)' ):
    # The phonondb VDOS curves of output/vdos_<curves>.txt for
    # ncrystal-datalib.
    E, ph = read_curves( matutils.subdir( 'output' ) / f'vdos_{curves}.txt' )
    compare.export_vdos( fn, [ {
        'label' : label, 'element' : e,
        'origin' : ( f'phonondb of A. Togo (PBEsol, CC BY 4.0), entry '
                     f'mp-{mpid}, https://mdr.nims.go.jp/datasets/{uuid}, '
                     'partial DOS with phonopy in ncrystal-dataprep '
                     f'(materials/{fn.removesuffix( ".ncmat" )})' ),
        'energy_eV' : E, 'density' : ph[e] } for e in elements ] )

def cif_uij_relabelled( f ):
    # Text of a CIF file whose uij are in the order 11 12 13 22 23 33 but
    # labelled 11 22 33 12 13 23 (as COD 9015662 and 9015929, see
    # UPSTREAM_ERRORS.md), relabelled.
    t = f.read_text()
    old = '\n'.join( f'_atom_site_aniso_U_{ij}'
                     for ij in ( 11, 22, 33, 12, 13, 23 ) )
    assert old in t
    return t.replace( old, '\n'.join( f'_atom_site_aniso_U_{ij}' for ij
                                      in ( 11, 12, 13, 22, 23, 33 ) ) )

def _isotropic_uij( f ):
    # uij (CIF convention) of an isotropic displacement of 1 Aa^2 in the cell
    # of a data file.
    A = compare.lattice( NC.createInfo( f ) )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    Ni = np.linalg.inv( N )
    U = Ni @ np.linalg.inv( A ) @ np.linalg.inv( A ).T @ Ni
    return [ U[0,0], U[1,1], U[2,2], U[0,1], U[0,2], U[1,2] ]

def check_uij( f, site_list, hall, flip, flip_label, dcutoff = 0.5 ):
    # compare.check_uij of a data file with its sites (element, x, y, z[,
    # uij], isotropic without), also with the uij changed by flip(element,
    # uij) (to show that the check is sensitive to them).
    s = [ ( el, p[:3], p[3] if len( p ) > 3 else _isotropic_uij( f ) )
          for el, *p in site_list ]
    fl = [ ( el, p, flip( el, u ) ) for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ), ( flip_label, fl ) ):
        dev, n = compare.check_uij( f, ss, hall, dcutoff = dcutoff )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               f' d>{dcutoff:g}Aa)' )
