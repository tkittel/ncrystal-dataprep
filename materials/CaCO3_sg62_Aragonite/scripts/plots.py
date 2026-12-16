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

# Plots for the README: Bragg cross sections of the structures compared (also
# without uij), Ca-O and C-O distances, VDOS curves (of the file, of
# phonondb and of the Materials Project), heat capacity and entropy against
# Robie and Hemingway (1995) and, below 300K, Staveley and Linford (1969),
# msd against the measured displacements, and
# total cross sections of the old, new and proposed file. Also a check of
# the uij orientation with independent structure factors, and the
# validation data for ncrystal-datalib.

import NCrystal as NC
import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils, plots

name = 'Aragonite'
mpid = 4626
uuid = '9c201aca-fba6-4c53-9a09-7cca8c931937'
elements = ( 'Ca', 'C', 'O' )
hall = 296
# COD 2100187 (Caspi et al. 2005) is not loaded: its uij of O2 are not
# positive definite (see UPSTREAM_ERRORS.md).
cifs = ( ( 'COD 9013799 (Antao 2009)', 'cod_9013799.cif' ),
         ( 'COD 9000229 (Dal Negro 1971)', 'cod_9000229.cif' ),
         ( 'COD 5000085 (de Villiers 1971)', 'cod_5000085.cif' ),
         ( 'COD 4001361 (Pokroy 2007)', 'cod_4001361.cif' ),
         ( 'COD 4001363 (Pokroy 2007, other sample)', 'cod_4001363.cif' ),
         ( 'mp-4626 (relaxed)', 'mp-4626.cif' ) )
ref_index = 3
bonds = ( ( 'Ca', 'O', 9 ), ( 'C', 'O', 3 ) )
# Ueq (Aa^2) of the CIF files (O: mean over the sites):
measured = ( ( 'Antao 2009', 293, { 'Ca' : 0.008, 'C' : 0.008,
                                    'O' : 0.0123 } ),
             ( 'Dal Negro 1971', 293, { 'Ca' : 0.0085, 'C' : 0.0102,
                                        'O' : 0.0153 } ),
             ( 'de Villiers 1971', 293, { 'Ca' : 0.0083, 'C' : 0.0070,
                                          'O' : 0.0113 } ),
             ( 'Pokroy 2007', 293, { 'Ca' : 0.00903, 'C' : 0.0066,
                                     'O' : 0.0110 } ) )

# Labels of the VDOS curves (see compare.old).
OLD = compare.old( 'phonondb 2018 + OCLIMAX' )
NEW = compare.proposed( 'Materials Project (mp-4626, PBE)' )
ALT1 = compare.candidate( 'phonondb (PBEsol, current), 108 imaginary modes' )

def files():
    out = matutils.subdir( 'output' )
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'delivered file (old VDOS)', matutils.subdir( 'results' ) / fn ),
             ( 'proposed (Materials Project)', out / fn ),
             ( 'phonondb', out / fn.replace( '.ncmat', '_phonondb.ncmat' ) ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    out = matutils.subdir( 'output' )
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( NEW, out / fn ),
             ( ALT1,
               out / fn.replace( '.ncmat', '_phonondb.ncmat' ) ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( key ):
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def without_uij():
    # The new file without uij (isotropic displacements).
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = produce.composer( '', with_uij = False )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    # (label, loaded material, line style) of the new and old file and of
    # the CIF files, all with the dynamics of the new file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    out = [ ( 'new file', new, '-' ),
            ( 'new file without uij', without_uij(), '-.' ),
            ( 'old file (Antao 2009, Pnma)', load( inp / fn, ';comp=bragg' ),
              '-' ) ]
    for lbl, f in cifs:
        out.append( ( lbl, plots.bragg_from_cif( inp / f, new.info ),
                      '--' if f.startswith( 'mp-' ) else ':' ) )
    return out

def print_distances( structs ):
    for lbl, m, _ in structs:
        i = m.info
        si = i.structure_info
        txt = ', '.join(
            f'{a}-{b} {d.min():.3f}-{d.max():.3f} (mean {d.mean():.4f})'
            for a, b, n in bonds for d in [ compare.neighbours( i, a, b,
                                                                 n ) ] )
        print( f'{lbl}: a={si["a"]:.6g} b={si["b"]:.6g} c={si["c"]:.6g} V='
               f'{si["volume"]:.3f}Aa^3, density {i.density:.4f}, {txt} Aa' )

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 6.0, 551 )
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
                   f'{np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-6Aa)' )
    a, b = ( m.scatter.xsect( wl = wl ) for _, m, _ in structs[:2] )
    print( 'Bragg cross section without uij: mean |difference| to the new '
           f'file {np.abs( b - a ).mean() / a.mean():.2%} (0.5-6Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( f'{name} at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference [barn/atom]' )
    axs[1].set_title( f'Difference to {structs[ref_index][0]}', loc = 'left',
                      fontsize = 8 )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # listed sites and uij (operations of spglib), also with the
    # off-diagonal uij of all O negated (to show that the check is sensitive
    # to them).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, p, u ) for el, *p, u in produce.site_list() ]
    flip = [ ( el, p, u[:3] + [ -x for x in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, hall, dcutoff = 0.5 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.5Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves( 'phonondb' )
    Em, mp = read_curves( 'mp' )
    old = matutils.subdir( 'input' ) / fn
    fr = { 'Ca' : 0.2, 'C' : 0.2, 'O' : 0.6 }
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.0 * n ), sharex = True,
                             layout = 'constrained' )
    tot = {}
    for ax, e in zip( axs, elements, strict = False ):
        curves = (
                ( OLD,
                  compare.full_vdos( old, e ) ),
                ( ALT1, ( E, ph[e] ) ),
                ( NEW,
                  ( Em, mp[e] ) ) )
        for ( lbl, ( x, g ) ), st in zip( curves, compare.styles(
                [ lb for lb, _ in curves ] ), strict = True ):
            ax.plot( 1e3 * x, g / 1e3, label = lbl, **st )
            tot[lbl] = tot.get( lbl, 0.0 ) + fr[e] * np.interp(
                E, x, g, right = 0.0 )
        ax.set_title( e, loc = 'left' )
    for ( lbl, g ), st in zip( tot.items(), compare.styles( tot ),
                               strict = True ):
        axs[-1].plot( 1e3 * E, g / 1e3, label = lbl, **st )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 200 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 5, 1000, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in dyn() }
    ph = produce.phonopy_results()['elements']
    fig, axs = plt.subplots( 1, len( elements ), figsize = ( 7.0, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), st in zip( msd.items(), compare.styles( msd ),
                                   strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl, **st )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'x', color = 'k', ms = 5,
                 label = 'phonopy msd from Materials Project force constants' )
        for ( lbl, t, u ), mk in zip( measured, 'odv^', strict = False ):
            ax.plot( [ t ], [ u[e] ], mk, ms = 5, mfc = 'none',
                     color = 'k',
                     label = compare.measured( lbl ) )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Total cross sections of the old, new and proposed file, at 293.15 and
    # 77 K.
    wl = np.linspace( 0.3, 8.0, 386 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:3], ( '--', '-', ':' ),
                                   strict = True ):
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
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'  S at 298.15K {s:.3f} J/(K mol atoms)' )
    for key in ( 'phonondb', 'mp' ):
        d = produce.phonopy_results( key )
        m = f', msd and uij on {d["uij_mesh"]}' if 'uij_mesh' in d else ''
        print( f'{key}: mesh {d["mesh"]}{m}, {d["n_imaginary"]} imaginary '
               f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz), '
               f'cell {d["cell"]}' )
        for e, v in d['elements'].items():
            print( f'{key} (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
                   f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )
        for lbl, s in d['sites'].items():
            print( f'{key}, {lbl}: uij {[ round( x, 5 ) for x in s["uij"] ]}'
                   ', anisotropy '
                   f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
                   ', msd per axis ' + ' '.join(
                       f'{v["U"]:.5f} {v["name"]}' for v in s['axes'] ) )

def export_vdos():
    E, ph = read_curves( 'mp' )
    compare.export_vdos( fn, [ {
        'label' : 'Materials Project (PBE, pheasy)', 'element' : e,
        'origin' : ( 'Materials Project (CC BY 4.0), force constants of '
                     f'mp-{mpid}, https://www.materialsproject.org/materials/'
                     f'mp-{mpid}, partial DOS with phonopy in '
                     'ncrystal-dataprep (materials/'
                     f'{fn.removesuffix( ".ncmat" )})' ),
        'energy_eV' : E, 'density' : ph[e] } for e in elements ] )

def plot_thermo():
    T = np.asarray( produce.rh_T )
    dev = compare.plot_thermo( dyn(), T, np.asarray( produce.rh_cp ) / 5,
                               np.asarray( produce.rh_S ) / 5,
                               'Robie and Hemingway 1995', 1000 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 298.15, 500, 700, 1000 ) ) )

def plot_thermo_low():
    T = np.asarray( produce.sl_T, dtype = float )
    c = produce.cal / 5
    dev = compare.plot_thermo( dyn(), T, c * np.asarray( produce.sl_cp ),
                               c * np.asarray( produce.sl_S ),
                               'Staveley and Linford 1969', 300,
                               name = 'thermo_low.svg' )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 30, 50, 70, 100, 150, 200, 290 ) ) )

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    compare.export_cp(
        'robie1995_aragonite', produce.rh_T,
        [ round( c / 5, 4 ) for c in produce.rh_cp ],
        origin = ( 'R. A. Robie and B. S. Hemingway, U.S. Geological Survey '
                   'Bulletin 2131 (1995), p. 267' ),
        url = 'https://pubs.usgs.gov/bul/2131/report.pdf',
        doi = '10.3133/b2131', terms = 'publication-values',
        note = ( 'Cp of aragonite (CaCO3, orthorhombic, metastable) per mol '
                 'of atoms (the values per mol of CaCO3 divided by 5)' ) )
    compare.export_cp(
        'staveley1969_aragonite', produce.sl_T,
        [ round( c * produce.cal / 5, 4 ) for c in produce.sl_cp ],
        origin = ( 'L. A. K. Staveley and R. G. Linford, J. Chem. Thermodyn. '
                   '1 (1969) 1, Table 2 (smoothed values, adiabatic '
                   'calorimetry, natural aragonite with 0.13 mol% SrCO3)' ),
        url = 'https://doi.org/10.1016/0021-9614(69)90031-7',
        doi = '10.1016/0021-9614(69)90031-7', terms = 'publication-values',
        note = ( 'Cp of aragonite (CaCO3, orthorhombic, metastable) per mol '
                 'of atoms (the values in cal/(K mol CaCO3) times 4.184/5)' ) )
    export_vdos()

def main():
    plt = plots.plt()
    structs = structures()
    print_distances( structs )
    plot_structures( plt, structs )
    check_uij()
    plot_vdos( plt )
    plot_thermo()
    plot_thermo_low()
    plot_msd( plt )
    plot_xs( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
