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
# with and without uij, VDOS curves (phonondb and the Materials Project for
# both models of the structure), entropy and heat capacity against
# NIST-JANAF, msd, and scattering cross sections of the old and new file.
# Also a check of the uij orientation with independent structure factors,
# and the validation data for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np
from produce import a, c, fn, sites

from ncdataprep import compare, matutils, plots

uuid = '39169759-a255-4e4e-b235-b609a52a6148'
elements = ( 'B', 'C' )
fractions = { 'B' : 4 / 5, 'C' : 1 / 5 }
janaf_table = 'C-008'
models = ( ( 'phonondb', 'phonondb mp-696746 (PBEsol, B12 C-C-C)' ),
           ( 'mp-696746', 'Materials Project mp-696746 (PBE, B12 C-C-C)' ),
           ( 'mp-1238815', 'Materials Project mp-1238815 (PBE, B11C C-B-C)' ) )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, Debye models of the old file',
               matutils.subdir( 'output' ) / fn ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( key ):
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonondb():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def variant( uij = True ):
    # The new file without uij.
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    comp = NC.NCMATComposer()
    comp.set_cellsg( a = a, b = a, c = c, alpha = 90, beta = 90, gamma = 120,
                     spacegroup = '166:h' )
    comp.set_atomsites( [ ( el, *p, *( [ u ] if uij else [] ) )
                          for el, p, u in sites() ] )
    comp.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( comp.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    return [ ( 'new file', new, '-' ),
             ( 'new file without uij', variant( uij = False ), '-.' ),
             ( 'old file, mp-696746 (PBE cell)', cif( 'mp-696746.cif' ),
               '--' ),
             ( 'COD 4124697 (Clark and Hoard 1943, B12 C-C-C)',
               cif( 'cod_4124697.cif' ), ':' ),
             ( 'mp-1238815 (B11C C-B-C, ordered)', cif( 'mp-1238815.cif' ),
               '--' ),
             ( 'COD 2235962 (Sologub et al. 2012, B12.88C1.99)',
               cif( 'cod_2235962.cif' ), ':' ) ]

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 10.0, 3801 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[0][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to the '
                   f'new file {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-10Aa)' )
        inf = m.info
        print( f'  {lbl}: V={inf.structure_info["volume"]:.2f}Aa^3, density '
               f'{inf.density:.4f} g/cm3' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'B4C at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # listed sites and uij (operations of R-3m, hexagonal axes, spglib hall
    # number 458), also with the off-diagonal uij of B negated.
    f = matutils.subdir( 'results' ) / fn
    s = sites()
    flip = [ ( el, p, u[:3] + [ -x for x in u[3:] ] if el == 'B' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of B negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 458, dcutoff = 0.6 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.6Aa)' )

def plot_vdos( plt ):
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    for ( key, lbl ), ls in zip( models, ( '-', '--', ':' ), strict = True ):
        E, g = read_curves( key )
        for ax, e in zip( axs, elements, strict = False ):
            ax.plot( 1e3 * E, g[e] / 1e3, ls, lw = 1, label = lbl )
        axs[-1].plot( 1e3 * E, sum( fractions[e] * g[e] for e in elements )
                      / 1e3, ls, lw = 1, label = lbl )
    old = files()[0][1]
    info = NC.createInfo( str( old ) )
    th = { d.atomData.displayLabel() : d.debyeTemperature()
           for d in info.dyninfos }
    for ax, e in zip( axs, elements, strict = False ):
        E, g = compare.full_vdos( old, e )
        ax.plot( 1e3 * E, g / 1e3, 'k', lw = 0.8,
                 label = f'old file (Debye {th[e]:g}K)' )
        ax.set_title( e, loc = 'left' )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 160 )
    plots.save( fig, 'vdos.svg' )

def entropy_of( E, curves, T ):
    return np.array( [ sum( fractions[e] * compare.entropy( E, curves[e], t )
                            for e in elements ) for t in T ] )

def plot_thermo( plt ):
    # Entropy per mol of atoms of the old file and of the models against
    # NIST-JANAF.
    T, _, S = compare.janaf( janaf_table, tmin = 50, tmax = 1500 )
    S = S / 5
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    old = files()[0][1]
    cur = { 'old file (NCrystal 4.4.6)' : (
        None, { e : compare.full_vdos( old, e ) for e in elements } ) }
    for key, lbl in models:
        E, g = read_curves( key )
        cur[lbl] = ( E, g )
    for lbl, ( E, g ) in cur.items():
        s = ( np.array( [ sum( fractions[e] * compare.entropy(
            *g[e], t ) for e in elements ) for t in T ] ) if E is None
              else entropy_of( E, g, T ) )
        axs[0].plot( T, s, lw = 1, label = lbl )
        axs[1].plot( T, s / S - 1, 'o-', ms = 3, lw = 1 )
        print( f'{lbl}: S/S(JANAF)-1 at ' + ', '.join(
            f'{t:g}K {x / y - 1:+.3f}' for t, x, y in zip( T, s, S,
                                                          strict = True )
            if t in ( 100, 200, 298.15, 500, 1000 ) ) )
    axs[0].plot( T, S, 'ko', ms = 3, label = 'NIST-JANAF (C-008)' )
    axs[0].set_ylabel( 'Entropy [J/(K mol atoms)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'S / S(JANAF) - 1' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_ylim( -0.2, 1.5 )
    axs[1].set_xlim( 0, 1500 )
    plots.save( fig, 'entropy.svg' )

def plot_cv():
    _, dev = compare.plot_cv( files()[:2], janaf_table, 1500, natoms = 5 )
    for lbl, x in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 298.15, 300, 400, 500K:',
               ' '.join( f'{v:+.3f}' for v in x[:6] ) )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    # msd of the old and new file, and Ueq of Sologub et al. 2012 (293K,
    # B12.88C1.99: icosahedral B, chain-end C).
    T = np.linspace( 10, 1500, 60 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
        m = [ msd_at( f, t ) for t in T ]
        for ax, e in zip( axs, elements, strict = True ):
            ax.plot( T, [ v[e] for v in m ], ls, lw = 1, label = lbl )
    ph = phonondb()['elements']
    for ax, e, ueq in zip( axs, elements, ( ( 0.0053, 0.0054 ), ( 0.0071, ) ),
                           strict = True ):
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'ks', ms = 4,
                 label = 'phonondb (phonopy)' )
        ax.plot( [ 293 ] * len( ueq ), ueq, 'r^', ms = 4,
                 label = 'Ueq, Sologub et al. 2012 (B-rich)' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1500 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Scattering cross sections (absorption is far larger and unchanged) of
    # the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 10.0, 1940 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, m.scatter.xsect( wl = wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Scattering cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )
    for lbl, f in files()[:2]:
        m = NC.load( f'{f};temp=293.15K' )
        print( f'{lbl} at 1.8Aa: scattering {m.scatter.xsect( wl = 1.8 ):.3f}'
               f', absorption {m.absorption.xsect( wl = 1.8 ):.1f} barn/atom' )

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    compare.export_janaf( janaf_table, natoms = 5, formula = 'B4C' )
    E, ph = read_curves( 'phonondb' )
    compare.export_vdos( fn, [ {
        'label' : 'phonondb (PBEsol)', 'element' : e,
        'origin' : ( 'phonondb of A. Togo (PBEsol, CC BY 4.0), entry '
                     f'mp-696746, https://mdr.nims.go.jp/datasets/{uuid}, '
                     'partial DOS with phonopy in ncrystal-dataprep '
                     f'(materials/{fn.removesuffix( ".ncmat" )})' ),
        'energy_eV' : E, 'density' : ph[e] } for e in elements ] )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        msd = ', '.join( f'{ai.atomData.displayLabel()} {ai.msd:.5f}'
                         for ai in info.atominfos )
        print( f'{lbl}: density {info.density:.4f} g/cm3, msd at 293.15K'
               f' [Aa^2]: {msd}' )
    d = phonondb()
    print( f'phonondb: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.4f} THz)' )
    for k in ( None, 'mp-696746', 'mp-1238815' ):
        for e, v in ( d if k is None else d[k] )['elements'].items():
            print( f'{k or "phonondb"}, {e}: msd at 293K {v["msd"]:.5f} '
                   f'Aa^2, mean energy {1e3 * v["mean_energy"]:.2f} meV' )
    for lbl, s in d['sites'].items():
        print( f'phonondb, {lbl}: uij anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join( f'{v["name"]} {v["U"]:.5f}'
                                             for v in s['axes'] ) )

def main():
    plt = plots.plt()
    plot_structures( plt, structures() )
    check_uij()
    plot_vdos( plt )
    plot_thermo( plt )
    plot_cv()
    plot_msd( plt )
    plot_xs( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
