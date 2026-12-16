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
# with and without uij, VDOS curves (old file, phonondb, Materials Project
# unscaled and scaled), entropy and heat capacity against NIST-JANAF, msd
# against the measured displacements, and total cross sections of the old
# and new file. Also a check of the uij orientation with independent
# structure factors, the elastic constants of the calculations against the
# measured ones, and the validation data for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import a, fn, fractions, uij_cu

from ncdataprep import compare, matutils, phonons, plots

janaf_table = 'Cu-019'
uuid = '68971256-6919-4e62-96cd-8c806ce3f528'
elements = ( 'Cu', 'O' )
# Kirfel and Eichhorn 1990 (COD 9007497), room temperature: Ueq (Aa^2).
kirfel_ueq = { 'Cu' : 0.0190, 'O' : 0.0188 }
# Hallberg and Hanson 1970, elastic constants (GPa) as quoted in Table I of
# Gupta et al. 2014.
hallberg = { 'C11' : 121, 'C12' : 105, 'C44' : 10.9 }

def files():
    out = matutils.subdir( 'output' )
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'Materials Project, not scaled',
               out / fn.replace( '.ncmat', '_unscaled.ncmat' ) ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( key ):
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonopy_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def variant( uij ):
    # The new file with other uij of Cu (None: isotropic).
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = '224:1' )
    c.set_atomsites( [ ( 'Cu', .25, .25, .25, *( [ uij ] if uij else [] ) ),
                       ( 'O', 0, 0, 0 ) ] )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    structs = [ ( 'new file', new, '-' ),
                ( 'new file without uij', variant( None ), '-.' ),
                ( 'new file with the uij of Kirfel and Eichhorn', variant(
                    [ .019, .019, .019, -.00084, -.00084, -.00084 ] ), ':' ),
                ( 'old file (same structure, other VDOS)',
                  load( inp / fn, ';comp=bragg' ), '--' ),
                ( 'COD 9005769 (Hafner and Nagel 1983)',
                  cif( 'cod_9005769.cif' ), ':' ),
                ( 'COD 1000063 (Neuburger 1930)', cif( 'cod_1000063.cif' ),
                  ':' ),
                ( 'mp-361 (DFT)', cif( 'mp-361.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 6.5, 2401 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = new.scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to the '
                   f'new file {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   f' (0.5-6.5Aa), a={m.info.structure_info["a"]:.4f}' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'Cu2O at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # sites and uij (operations of Pn-3m origin choice 1, spglib hall
    # number 521), also with the off-diagonal uij of Cu negated.
    f = matutils.subdir( 'results' ) / fn
    u = uij_cu()
    for lbl, uu in ( ( 'as listed', u ),
                     ( 'off-diagonal uij of Cu negated',
                       u[:3] + [ -x for x in u[3:] ] ) ):
        s = [ ( 'Cu', ( .25, .25, .25 ), uu ),
              ( 'O', ( 0, 0, 0 ), [ 1, 1, 1, 0, 0, 0 ] ) ]
        dev, n = compare.check_uij( f, s, 521, dcutoff = 0.5 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.5Aa)' )

def plot_vdos( plt ):
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), ls in zip( files(), ( 'k-', 'C0-', 'C1--' ),
                               strict = True ):
        tot = 0.0
        Eg = np.linspace( 0, 0.1, 2001 )
        for ax, e in zip( axs, elements, strict = False ):
            E, g = compare.full_vdos( f, e )
            ax.plot( 1e3 * E, g / 1e3, ls, lw = 1 if ls != 'k-' else 0.8,
                     label = lbl )
            tot = tot + fractions[e] * np.interp( Eg, E, g, right = 0.0 )
        axs[-1].plot( 1e3 * Eg, tot / 1e3, ls, lw = 1, label = lbl )
    E, g = read_curves( 'phonondb' )
    for ax, e in zip( axs, elements, strict = False ):
        ax.plot( 1e3 * E, g[e] / 1e3, 'C2:', lw = 1,
                 label = 'phonondb (PBEsol, current version)' )
        ax.set_title( e, loc = 'left' )
    axs[-1].plot( 1e3 * E, sum( fractions[e] * g[e] for e in elements )
                  / 1e3, 'C2:', lw = 1, label = 'phonondb' )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 105 )
    plots.save( fig, 'vdos.svg' )

def entropy_file( f, T ):
    cur = { e : compare.full_vdos( f, e ) for e in elements }
    return np.array( [ 3 * sum( fractions[e] * compare.entropy( *cur[e], t )
                                for e in elements ) for t in T ] )

def plot_thermo( plt ):
    # Entropy per mol of Cu2O of the files and of phonondb against
    # NIST-JANAF, and the energy scale each would need at each temperature.
    T, _, S = compare.janaf( janaf_table, tmin = 100, tmax = 1500 )
    E, g = read_curves( 'phonondb' )
    ss = { lbl : entropy_file( f, T ) for lbl, f in files() }
    ss['phonondb (current version)'] = np.array( [
        3 * sum( fractions[e] * compare.entropy( E, g[e], t )
                 for e in elements ) for t in T ] )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for lbl, s in ss.items():
        axs[0].plot( T, s, lw = 1, label = lbl )
        d = ( s - S ) / ( 9 * compare.R )
        axs[1].plot( T, 100 * d, 'o-', ms = 3, lw = 1, label = lbl )
        print( f'{lbl}: S-S(JANAF) [J/(K mol)] and implied change of the '
               'phonon energies at ' + ', '.join(
                   f'{t:g}K {x - y:+.2f} ({100 * z:+.1f}%)'
                   for t, x, y, z in zip( T, s, S, d, strict = True )
                   if t in ( 100, 200, 298.15, 500, 1000 ) ) )
    axs[0].plot( T, S, 'ko', ms = 3, label = 'NIST-JANAF (Cu-019)' )
    axs[0].set_ylabel( 'Entropy [J/(K mol Cu2O)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 1500 )
    plots.save( fig, 'entropy.svg' )

def plot_cv():
    _, dev = compare.plot_cv( files(), janaf_table, 1500, natoms = 3 )
    for lbl, x in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 298.15, 300, 400, 500K:',
               ' '.join( f'{v:+.3f}' for v in x[:6] ) )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 1500, 60 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ( lbl, f ), ls in zip( files(), ( '--', '-', ':' ), strict = True ):
        m = [ msd_at( f, t ) for t in T ]
        for ax, e in zip( axs, elements, strict = True ):
            ax.plot( T, [ v[e] for v in m ], ls, lw = 1, label = lbl )
        m = msd_at( f, 293.15 )
        print( f'{lbl}: msd at 293.15K ' + ', '.join(
            f'{e} {m[e]:.4f} ({m[e] / kirfel_ueq[e]:.2f} x Kirfel)'
            for e in elements ) )
    ph = phonopy_results()
    for ax, e in zip( axs, elements, strict = True ):
        for key, mk in ( ( 'phonondb', 'ks' ), ( 'mp', 'k^' ) ):
            ax.plot( [ 293 ], [ ph[key]['elements'][e]['msd'] ], mk, ms = 4,
                     label = f'{key} (phonopy)' )
        ax.plot( [ 293 ], [ kirfel_ueq[e] ], 'ro', ms = 4,
                 label = 'Ueq, Kirfel and Eichhorn 1990' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1500 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1540 )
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

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    compare.export_janaf( janaf_table, natoms = 3, formula = 'Cu2O' )
    curves = []
    for key, lbl, origin in (
            ( 'mp', 'Materials Project (PBE, not scaled)',
              'Materials Project (CC BY 4.0), force constants of mp-361 '
              '(VASP, pheasy)' ),
            ( 'phonondb', 'phonondb (PBEsol)',
              'phonondb of A. Togo (PBEsol, CC BY 4.0), entry mp-361, '
              f'https://mdr.nims.go.jp/datasets/{uuid}' ) ):
        E, g = read_curves( key )
        curves += [ { 'label' : lbl, 'element' : e,
                      'origin' : ( f'{origin}, partial DOS with phonopy in '
                                   'ncrystal-dataprep (materials/'
                                   f'{fn.removesuffix( ".ncmat" )})' ),
                      'energy_eV' : E, 'density' : g[e] } for e in elements ]
    compare.export_vdos( fn, curves )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        print( f'{lbl}: density {info.density:.4f} g/cm3' )
        for e in elements:
            E, g = compare.full_vdos( f, e )
            print( f'  {e}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   ' meV' )
    for key, d in phonopy_results().items():
        print( f'{key}: a={d["a"]:.4f}Aa, mesh {d["mesh"]}, '
               f'{d["n_imaginary"]} imaginary frequencies' )
        for e, v in d['elements'].items():
            print( f'  {e}: msd at 293K {v["msd"]:.5f} Aa^2, mean energy '
                   f'{1e3 * v["mean_energy"]:.2f} meV' )
        for lbl, s in d['sites'].items():
            an = matutils.anisotropy( [ v['U'] for v in s['axes'] ] )
            print( f'  {lbl}: uij {[ round( x, 5 ) for x in s["uij"] ]}, '
                   f'anisotropy {an:.3f}' )
    u = [ .019 - .00084 * 2, .019 + .00084 ]
    print( f'Kirfel and Eichhorn, Cu: msd along [111] {u[0]:.4f}, '
           f'perpendicular {u[1]:.4f}, anisotropy '
           f'{matutils.anisotropy( [ u[0], u[1], u[1] ] ):.3f}' )

def taper_check():
    # Scale factor and msd at 293K with other energies of the taper of
    # phonons.warp in produce (the default 20 to 40 meV).
    e = ( produce.e1, produce.e2 )
    for produce.e1, produce.e2 in ( ( .015, .030 ), e, ( .025, .050 ) ):
        s = produce.scale()
        m = produce.msd( produce.with_curves( produce.composer( '' ), s ) )
        print( f'taper {1e3 * produce.e1:g}-{1e3 * produce.e2:g} meV: scale '
               f'{s:.3f}, msd at 293K Cu {m["Cu"]:.4f}, O {m["O"]:.4f}' )
    produce.e1, produce.e2 = e

def elastic( ph ):
    # Elastic constants (GPa) of a cubic calculation from the acoustic slopes
    # at q=0.002/Aa along [100] and [110] (the three modes of smallest
    # |frequency|, classified by the direction of the mass-weighted mean
    # displacement). C' is (C11-C12)/2, C44 from both directions.
    cell, m = ph.primitive.cell, ph.primitive.masses
    rho = m.sum() * 1.66053907e-27 / ( abs( np.linalg.det( cell ) ) * 1e-30 )
    h = np.sqrt( .5 )
    dirs = ( ( ( 1, 0, 0 ), ( ( 'C44', ( 0, 1, 0 ) ), ( 'C44', ( 0, 0, 1 ) ),
                              ( 'C11', ( 1, 0, 0 ) ) ) ),
             ( ( h, h, 0 ), ( ( "C'", ( h, -h, 0 ) ),
                              ( 'C44 [110]', ( 0, 0, 1 ) ),
                              ( 'CL [110]', ( h, h, 0 ) ) ) ) )
    out = {}
    for d, pols in dirs:
        ph.run_qpoints( [ cell @ ( 0.002 * np.asarray( d ) ) ],
                        with_eigenvectors = True )
        f, ev = ph.qpoints.frequencies[0], ph.qpoints.eigenvectors[0]
        for b in np.argsort( np.abs( f ) )[:3]:
            u = ( np.sqrt( m )[:, None] * ev[:, b].reshape( -1, 3 ) ).sum( 0 )
            k = max( pols, key = lambda p: abs( np.dot( u, p[1] ) ) )[0]
            out[k] = rho * ( f[b] * 1e12 / ( 0.002 * 1e10 ) )**2 / 1e9
    out['C12'] = out['C11'] - 2 * out["C'"]
    return out

def elastic_check():
    inp = matutils.subdir( 'input' )
    print( 'Hallberg and Hanson 1970 (Gupta et al. 2014, Table I): '
           + ', '.join( f'{k} {v} GPa' for k, v in hallberg.items() ) )
    for lbl, ph in ( ( 'phonondb', phonons.load(
            inp / 'phonondb_mp-361_phonopy_params.yaml.xz' ) ),
                     ( 'Materials Project', phonons.load_mp(
            inp / 'mp-361_force_constants.json.xz' ) ) ):
        c = elastic( ph )
        print( f'{lbl}: ' + ', '.join( f'{k} {v:.1f} GPa'
                                       for k, v in sorted( c.items() ) ) )

def main():
    plt = plots.plt()
    plot_structures( plt )
    check_uij()
    plot_vdos( plt )
    plot_thermo( plt )
    plot_cv()
    plot_msd( plt )
    plot_xs( plt )
    export()
    summary()
    taper_check()
    elastic_check()

if __name__ == '__main__':
    main()
