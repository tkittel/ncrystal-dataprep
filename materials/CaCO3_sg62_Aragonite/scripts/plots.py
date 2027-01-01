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
# the uij orientation with independent structure factors, and the files
# for ncrystal-datalib: validation plots (for the proposed data file), the
# measured heat capacity, entropy and displacements, and the phonondb
# variant.

import json

import NCrystal as NC
import numpy as np
import produce
import uij_compare
from produce import fn, fn_phonondb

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
# X-ray refinements with anisotropic displacements, at room temperature
# (21C in the publication of de Villiers, not stated for the others, taken
# as 293K): CIF file and temperature (K). Those of Pokroy et al. 2007 (COD
# 4001361 and 4001363) are left out: a study of biogenic aragonite, whose
# COD entries do not say which sample they are.
refinements = { 'Antao 2009' : ( 'cod_9013799.cif', 293.0 ),
                'Dal Negro 1971' : ( 'cod_9000229.cif', 293.0 ),
                'de Villiers 1971' : ( 'cod_5000085.cif', 294.15 ) }
# Multiplicities of the sites (as in the CIF files):
multiplicity = { 'Ca' : 4, 'C' : 4, 'O1' : 4, 'O2' : 8 }

def cif_ueq( name ):
    # {element: Ueq (Aa^2)} of a CIF file in input/, from the anisotropic
    # displacements (trace/3, orthorhombic cell, the tensors checked to be
    # positive definite), averaged over the sites of an element by
    # multiplicity.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    i = lines.index( '_atom_site_aniso_label' )
    cols = []
    while lines[i].startswith( '_' ):
        cols.append( lines[i].removeprefix( '_atom_site_aniso_' ) )
        i += 1
    u = {}
    while i < len( lines ) and lines[i].strip() and lines[i] != 'loop_':
        r = dict( zip( cols, lines[i].split(), strict = True ) )
        v = [ float( r[f'U_{c}'] ) for c in ( '11', '22', '33', '12', '13',
                                              '23' ) ]
        t = np.array( [ [ v[0], v[3], v[4] ], [ v[3], v[1], v[5] ],
                        [ v[4], v[5], v[2] ] ] )
        assert np.linalg.eigvalsh( t ).min() > 0
        u[r['label']] = sum( v[:3] ) / 3
        i += 1
    out = {}
    for e in elements:
        lbls = [ lbl for lbl in u if lbl.rstrip( '12' ) == e ]
        out[e] = ( sum( multiplicity[lbl] * u[lbl] for lbl in lbls )
                   / sum( multiplicity[lbl] for lbl in lbls ) )
    return out

def jarosch_ueq():
    # {element: Ueq (Aa^2)} of the neutron refinement of Jarosch and Heger
    # 1986 (Table 1, room temperature, taken as 293 K), O averaged over its
    # sites by multiplicity.
    u = { k : np.trace( U ) / 3
          for k, ( _, U ) in uij_compare.jarosch_sites()[1].items() }
    return { 'Ca' : u['Ca'], 'C' : u['C'],
             'O' : ( 4 * u['O1'] + 8 * u['O2'] ) / 12 }

measured = ( *( ( lbl, t, cif_ueq( name ) )
                for lbl, ( name, t ) in refinements.items() ),
             ( uij_compare.NEUTRON, 293.0, jarosch_ueq() ) )

# Labels of the VDOS curves (see compare.old).
OLD = compare.old( 'phonondb 2018 + OCLIMAX' )
NEW = compare.proposed( 'Materials Project (mp-4626, pheasy)' )
ALT1 = compare.candidate( 'phonondb (PBEsol, NIMS entry), 108 imaginary modes' )

def files():
    out = matutils.subdir( 'output' )
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'delivered file (old VDOS)', matutils.subdir( 'results' ) / fn ),
             ( 'proposed (Materials Project)', out / fn ),
             ( 'phonondb', out / fn_phonondb ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    out = matutils.subdir( 'output' )
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( NEW, out / fn ),
             ( ALT1, out / fn_phonondb ) )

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

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.0f}%' if abs( x ) >= 0.1 else \
        f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def rel( x, y ):
    # x against y, as a signed percentage.
    v = round( 100 * ( x / y - 1 ) )
    return f'{v:+d}%' if v else '0%'

def thermo_numbers():
    # Temperatures, and Cv/Cp-1, S/S(measured)-1 and the relative change of
    # the phonon energies implied by the entropy (softening_file, positive
    # where the measured entropy is lower) of the data file and of the
    # phonondb variant, against Staveley and Linford 1969 (30 to 290 K) and
    # Robie and Hemingway 1995 (298.15 to 1000 K), per mol of atoms.
    T = np.array( produce.sl_T + produce.rh_T, dtype = float )
    cp = np.array( [ produce.cal * c for c in produce.sl_cp ]
                   + produce.rh_cp ) / 5
    S = np.array( [ produce.cal * x for x in produce.sl_S ]
                  + produce.rh_S ) / 5
    out = []
    for f in ( files()[2][1], files()[3][1] ):
        s = compare.entropy_file( f, T )
        out.append( ( compare.cv_file( f, T ) / cp - 1, s / S - 1,
                      compare.softening_file( f, T, S ) ) )
    return list( T ), out

def o1_over_o2():
    # Ueq of O1 over that of O2, minus 1: the Materials Project (phonopy, the
    # mesh of the uij) and the refinements of Bevan et al. and Jarosch and
    # Heger.
    meas = uij_compare.measured()
    u = { 'Materials Project' :
          uij_compare.calculated()[0]['Materials Project'],
          'Bevan 2002' : meas['Bevan 2002'],
          uij_compare.NEUTRON : meas[uij_compare.NEUTRON] }
    return { k : float( np.trace( v['O1'] ) / np.trace( v['O2'] ) - 1 )
             for k, v in u.items() }

def uij_comment():
    # The shapes of the uij against the refinements (scripts/uij_compare.py),
    # for the comments of the msd plots, which can not show them.
    calc = uij_compare.calculated()[0]
    meas = uij_compare.measured( neutron = False )
    d, pairs = uij_compare.numbers( meas, calc )
    mp, pd = d['Materials Project'], d['phonondb']
    neu = uij_compare.measured()[uij_compare.NEUTRON]
    dn = { k : uij_compare.overall( c, neu ) for k, c in calc.items() }
    dx = [ uij_compare.overall( neu, m ) for m in meas.values() ]
    an = { k : uij_compare.anisotropy( neu[k] ) for k in ( 'Ca', 'O1', 'O2' ) }
    acp = uij_compare.anisotropy( calc['Materials Project']['Ca'] )
    assert len( meas ) == 7
    i = list( meas ).index( 'Caspi 2005' )
    def rng( x ):
        y = [ v for j, v in enumerate( x ) if j != i ]
        return f'{min( y ):.2f} to {max( y ):.2f}'
    return (
        ' The shapes of the anisotropic displacements (uij divided by Ueq) of'
        f' {fn}, from the force constants of the Materials Project, differ'
        ' from those of seven X-ray refinements at room temperature by'
        f' {rng( mp )} ({mp[i]:.2f} for Caspi et al. 2005, whose uij of O2 are'
        f' not positive definite), those of phonondb by {rng( pd )}'
        f' ({pd[i]:.2f}), and the refinements among themselves by'
        f' {min( pairs ):.2f} to {max( pairs ):.2f} (Frobenius norm of the'
        ' difference of uij/Ueq over the square root of 3, rms over the sites'
        ' by multiplicity). The neutron refinement of Jarosch and Heger 1986'
        f' is {dn["Materials Project"]:.2f} from {fn} and'
        f' {dn["phonondb"]:.2f} from phonondb, and {min( dx ):.2f} to'
        f' {max( dx ):.2f} from the X-ray refinements. It has Ca nearly'
        f' isotropic (anisotropy {an["Ca"]:.2f}, {fn} {acp:.2f}) and O1 and O2'
        f' as anisotropic as the best X-ray refinement ({an["O1"]:.2f},'
        f' {an["O2"]:.2f}). They are compared in the README of the material,'
        ' as no plot here shows them.' )

def validation():
    T, ( ( c, sr, s ), ( cpd, srpd, spd ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 30, 50, 70, 100, 200, 290, 298.15,
                                       1000 ) }
    f, fpd = files()[2][1], files()[3][1]
    m, mpd = msd_at( f, 293 ), msd_at( fpd, 293 )
    ue = { lbl : u for lbl, _, u in measured }
    def vs( mm, e ):
        return ', '.join( rel( mm[e], u[e] ) for u in ue.values() )
    def at3( x ):
        return ', '.join( f'{100 * x[at[t]]:+.0f}%' for t in ( 30, 50, 70 ) )
    p = produce.phonopy_results( 'phonondb' )
    reason = (
        'VDOS from the PBEsol phonon calculation of mp-4626 in phonondb, with'
        f' {p["n_imaginary"]} imaginary modes (left out, the lowest at'
        f' {p["min_frequency_THz"]:.2f} THz). Its harmonic heat capacity is'
        f' {at3( cpd )} from the Cp of Staveley and Linford 1969 at 30, 50'
        f' and 70 K ({fn}: {at3( c )}), and the entropy of Robie and Hemingway'
        f' 1995 at 298.15 K implies phonon energies {pct( spd[at[298.15]] )}'
        f' above its own ({fn}: {pct( s[at[298.15]] )}). Its mean squared'
        ' displacements at 293 K are ' + ', '.join(
            f'{mpd[e]:.4f} ({e})' for e in elements ) + ' Aa^2, against '
        + ', '.join( f'{m[e]:.4f}' for e in elements ) + f' of {fn}.' )
    cp_comment = (
        'Staveley and Linford 1969 (adiabatic calorimetry on natural'
        ' aragonite, smoothed values from 30 to 290 K) and Robie and'
        ' Hemingway 1995 (an evaluation of calorimetric data, from 298.15 K).'
        f' The harmonic Cv of {fn} is {at3( c )} from Cp at 30, 50 and 70 K,'
        f' and {100 * c[at[100]]:+.1f}% and {100 * c[at[200]]:+.1f}% at 100'
        f' and 200 K, that of phonondb {at3( cpd )} and'
        f' {100 * cpd[at[100]]:+.1f}%, {100 * cpd[at[200]]:+.1f}%: both have'
        ' too many modes below about 5 meV. At 298.15 K Cp exceeds the'
        f' harmonic Cv by {pct( c[at[298.15]] )} ({fn}) and'
        f' {pct( cpd[at[298.15]] )} (phonondb), by thermal expansion and'
        ' anharmonicity, more than the two differ, so the plot ends at 300 K.' )
    s_comment = (
        'Staveley and Linford 1969 up to 290 K and Robie and Hemingway 1995'
        ' from 298.15 to 1000 K (aragonite is metastable, and turns into'
        f' calcite above about 700 K). The entropy of {fn} is'
        f' {pct( sr[at[30]] )} above the measured one at 30 K and'
        f' {pct( sr[at[100]] )} at 100 K, that of phonondb'
        f' {pct( srpd[at[30]] )} and {pct( srpd[at[100]] )}, as they have too'
        ' many modes below about 5 meV. The entropy implies phonon energies'
        f' {100 * s[at[298.15]]:+.1f}% from those of {fn} at 298.15 K and'
        f' {100 * s[at[1000]]:+.1f}% at 1000 K (phonondb'
        f' {100 * spd[at[298.15]]:+.1f}% and {100 * spd[at[1000]]:+.1f}%).' )
    avg = { 'Ca' : '', 'C' : '', 'O' : ', averaged over its sites by'
            ' multiplicity (4c and 8d)' }
    o12 = o1_over_o2()
    same = { 'Ca' : '', 'C' : '', 'O' : (
        ' NCrystal gives O1 and O2 the same Ueq (one VDOS per element),'
        ' while the phonons of the Materials Project give O1'
        f' {o12["Materials Project"]:.0%} above O2, and the refinements of'
        f' Bevan et al. 2002 and Jarosch and Heger 1986'
        f' {o12["Bevan 2002"]:.0%} and {o12[uij_compare.NEUTRON]:.0%}.' ) }
    msd_comment = { e : (
        f'Ueq of {e}{avg[e]}, from the anisotropic displacements of three'
        ' X-ray refinements at room temperature (without uncertainties in the'
        ' CIF files): Antao and Hassan 2009 (COD 9013799, taken as 293 K),'
        ' Dal Negro and Ungaretti 1971 (COD 9000229, taken as 293 K) and de'
        ' Villiers 1971 (COD 5000085, 294 K), and of the single crystal'
        ' neutron refinement of Jarosch and Heger 1986 (Table 1, room'
        ' temperature, taken as 293 K, final cycles without extinction'
        ' correction): ' + ', '.join(
            f'{u[e]:.4f}' for u in ue.values() ) + f' Aa^2. {fn} gives'
        f' {m[e]:.4f} Aa^2 at 293 K ({vs( m, e )}), phonondb {mpd[e]:.4f}'
        f' Aa^2 ({vs( mpd, e )}). Pokroy et al. 2007 (COD 4001361 and'
        ' 4001363) are left out: a study of biogenic aragonite, whose COD'
        ' entries do not say which sample they are.' + same[e]
        + uij_comment() )
        for e in elements }
    ids = { 'Antao 2009' : 'antao2009_aragonite',
            'Dal Negro 1971' : 'dalnegro1971_aragonite',
            'de Villiers 1971' : 'devilliers1971_aragonite',
            uij_compare.NEUTRON : 'jarosch1986_aragonite' }
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comment[e] )}
xmin = 5
xmax = 1000

''' + ''.join( f'[[plot.data]]\nliterature = "{i}_{e.lower()}"\n'
                f'element = "{e}"\n\n' for i in ids.values() )
        for e in elements )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# of Staveley and Linford 1969 and Robie and Hemingway 1995, and the
# displacements of three X-ray refinements and a neutron refinement.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 300

[[plot.data]]
literature = "staveley1969_aragonite"
divide_by = 5
gamma = [0, 0]

[[plot.data]]
literature = "robie1995_aragonite"
divide_by = 5
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "staveley1969_aragonite_entropy"
divide_by = 5
gamma = [0, 0]

[[plot.data]]
literature = "robie1995_aragonite_entropy"
divide_by = 5
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of aragonite was found."
'''

def datalib():
    # Files for ncrystal-datalib: validation plots (for the proposed data
    # file, output/CaCO3_sg62_Aragonite.ncmat), the heat capacity and
    # entropy of Staveley and Linford 1969 and Robie and Hemingway 1995, the
    # displacements of three refinements, and the data file with the phonon
    # spectra of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    sref = { 'authors' : [ 'L.A.K.Staveley', 'R.G.Linford' ], 'title' :
             'The heat capacity and entropy of calcite and aragonite, and'
             ' their interpretation', 'publication' : 'Journal of Chemical'
             ' Thermodynamics 1 (1969) 1-11', 'year' : 1969,
             'doi' : '10.1016/0021-9614(69)90031-7' }
    sorigin = ( ' of natural aragonite (0.13 mol% SrCO3) per mol of CaCO3,'
                f' from {produce.sl_T[0]} to {produce.sl_T[-1]} K, the'
                ' smoothed values of Table 2 of the publication (adiabatic'
                ' calorimetry from 22 K, so the values at 10 and 20 K are'
                ' left out), converted from cal to J with 4.184 J/cal.' )
    compare.export_literature(
        'staveley1969_aragonite', sref, 'Heat capacity Cp' + sorigin,
        'heat_capacity', [ { 'temperatures_K' : produce.sl_T,
                             'cp_J_per_K_mol' : [
                                 round( produce.cal * x, 3 )
                                 for x in produce.sl_cp ] } ] )
    compare.export_literature(
        'staveley1969_aragonite_entropy', sref, 'Entropy' + sorigin,
        'entropy', [ { 'temperatures_K' : produce.sl_T,
                       's_J_per_K_mol' : [ round( produce.cal * x, 3 )
                                           for x in produce.sl_S ] } ] )
    rref = { 'authors' : [ 'R.A.Robie', 'B.S.Hemingway' ], 'title' :
             'Thermodynamic properties of minerals and related substances at'
             ' 298.15 K and 1 bar (10^5 pascals) pressure and at higher'
             ' temperatures', 'publication' : 'U.S. Geological Survey'
             ' Bulletin 2131 (1995)', 'year' : 1995, 'doi' : '10.3133/b2131' }
    rorigin = ( ' of aragonite (CaCO3, metastable) per mol of CaCO3, from'
                f' {produce.rh_T[0]} to {produce.rh_T[-1]} K, from the table of'
                ' aragonite on p. 267 of the publication. An evaluation of'
                ' calorimetric data, so shown as calculated.' )
    compare.export_literature(
        'robie1995_aragonite', rref, 'Heat capacity Cp' + rorigin,
        'heat_capacity', [ { 'temperatures_K' : produce.rh_T,
                             'cp_J_per_K_mol' : produce.rh_cp } ],
        calculated = True )
    compare.export_literature(
        'robie1995_aragonite_entropy', rref, 'Entropy' + rorigin, 'entropy',
        [ { 'temperatures_K' : produce.rh_T,
            's_J_per_K_mol' : produce.rh_S } ], calculated = True )
    refs = {
        'Antao 2009' : ( 'antao2009_aragonite', {
            'authors' : [ 'S.M.Antao', 'I.Hassan' ], 'title' : 'The'
            ' orthorhombic structure of CaCO3, SrCO3, PbCO3 and BaCO3: Linear'
            ' structural trends', 'publication' : 'The Canadian Mineralogist'
            ' 47 (2009) 1245-1255', 'year' : 2009,
            'doi' : '10.3749/canmin.47.5.1245' }, '9013799',
            ' (not stated in the CIF file, taken as 293 K)' ),
        'Dal Negro 1971' : ( 'dalnegro1971_aragonite', {
            'authors' : [ 'A.Dal Negro', 'L.Ungaretti' ], 'title' :
            'Refinement of the crystal structure of aragonite',
            'publication' : 'American Mineralogist 56 (1971) 768-772',
            'year' : 1971,
            'url' : 'http://www.minsocam.org/ammin/AM56/AM56_768.pdf' },
            '9000229', ' (not stated in the CIF file, taken as 293 K)' ),
        'de Villiers 1971' : ( 'devilliers1971_aragonite', {
            'authors' : [ 'J.P.R.de Villiers' ], 'title' : 'Crystal'
            ' structures of aragonite, strontianite, and witherite',
            'publication' : 'American Mineralogist 56 (1971) 758-767',
            'year' : 1971,
            'url' : 'http://www.minsocam.org/ammin/AM56/AM56_758.pdf' },
            '5000085', ' (21 C, as stated in the publication)' ) }
    what = { 'Ca' : 'Ca', 'C' : 'C', 'O' : 'O, averaged over its sites 4c'
             ' and 8d by multiplicity' }
    for lbl, ( ident, r, cod, when ) in refs.items():
        name, t = refinements[lbl]
        u = cif_ueq( name )
        for e in elements:
            compare.export_literature(
                f'{ident}_{e.lower()}', r, 'Mean squared displacement (Ueq,'
                ' the trace over 3 of the anisotropic displacements) of'
                f' {what[e]}, in aragonite, from an X-ray refinement at room'
                f' temperature{when}, as given in COD entry {cod} (without'
                ' uncertainties).',
                'msd', [ { 'temperatures_K' : [ t ],
                           'msd_AA2' : [ round( u[e], 5 ) ] } ] )
    jref = { 'authors' : [ 'D.Jarosch', 'G.Heger' ], 'title' : 'Neutron'
             ' diffraction refinement of the crystal structure of aragonite',
             'publication' : 'TMPM Tschermaks Mineralogische und'
             ' Petrographische Mitteilungen 35 (1986) 127-131', 'year' : 1986,
             'doi' : '10.1007/BF01140844' }
    u = jarosch_ueq()
    for e in elements:
        compare.export_literature(
            f'jarosch1986_aragonite_{e.lower()}', jref, 'Mean squared'
            ' displacement (Ueq, the trace over 3 of the anisotropic'
            f' displacements) of {what[e]}, in aragonite, from a single'
            ' crystal neutron refinement at room temperature (taken as'
            ' 293 K), converted from the anisotropic betas of Table 1 of the'
            ' publication with its cell (a = 4.9611, b = 7.9672, c = 5.7407'
            ' Aa).', 'msd', [ { 'temperatures_K' : [ 293.0 ],
                               'msd_AA2' : [ round( u[e], 5 ) ] } ] )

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
    datalib()
    summary()

if __name__ == '__main__':
    main()
