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
# without uij, and with the positions of Hann et al. 1985 and of phonondb, or
# the cell of Pathak et al. 2020), distances between the sets of positions,
# Hf-O distances, VDOS
# curves (of the file, of phonondb and of the Materials Project), msd
# against measured displacements, total
# cross sections of the old and new file, and measured total cross sections
# of Hf against the 1/v absorption. Also the entropy against Robie and
# Hemingway, a check of the uij orientation with independent structure
# factors, and the files for ncrystal-datalib: validation plots, the entropy
# of Robie and Hemingway, the displacements of Pathak et al. 2020 and the
# phonondb variant.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fn_phonondb

from ncdataprep import compare, matutils, plots, review

name = 'HfO2'
mpid = 352
el = 'Hf'
elements = ( 'Hf', 'O' )
fractions = { 'Hf' : 1 / 3, 'O' : 2 / 3 }
hall = 81
old_label = 'Whittle et al. 2006'
cifs = ( ( 'COD 9013470 (Ruh and Corfield 1970)', 'cod_9013470.cif' ),
         ( 'COD 1528988 (Whittle et al. 2006)', 'cod_1528988.cif' ),
         ( 'COD 4001331 (Henderson et al. 2007)', 'cod_4001331.cif' ),
         ( 'mp-352 (relaxed)', 'mp-352.cif' ) )
ref_index = 1
bonds = ( ( 'Hf', 'O', 7 ), )
# Uiso (Aa^2) at 295K of Pathak et al. 2020 (Table 2, O: mean of O1 and
# O2), and the one overall Uiso of Ruh and Corfield 1970 (COD 9013470).
# Uiso and uncertainties of Pathak et al. per site (combined and neutron
# refinements), for ncrystal-datalib.
pathak_uiso = { 'combined' : { 'Hf' : ( 0.0066, 0.0002 ),
                               'O1' : ( 0.0099, 0.0004 ),
                               'O2' : ( 0.0074, 0.0003 ) },
                'neutron' : { 'Hf' : ( 0.0063, 0.0021 ),
                              'O1' : ( 0.0090, 0.0005 ),
                              'O2' : ( 0.0073, 0.0004 ) } }
measured = (
    ( compare.measured( 'Pathak 2020, neutron and X-ray (Uiso)' ), 295,
      { 'Hf' : 0.0066, 'O' : ( 0.0099 + 0.0074 ) / 2 } ),
    ( compare.measured( 'Pathak 2020, neutron (Uiso)' ), 295,
      { 'Hf' : 0.0063, 'O' : ( 0.0090 + 0.0073 ) / 2 } ),
    ( compare.measured( 'Ruh 1970, X-ray single crystal (overall Uiso)' ),
      293, { 'Hf' : 0.0057, 'O' : 0.0057 } ) )
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic), kept' )
ALT1 = compare.candidate( 'phonondb mp-352 (PBEsol, NIMS MDR)' )
# Standard entropy at 298.15K of Robie and Hemingway 1995, per mol of atoms.
S298 = 59.3 / 3
exfor_sets = ( ( '11635007', 'Joki et al. 1961' ),
               ( '12083004', 'Moore 1961' ) )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn_phonondb ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonondb():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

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
            ( f'old file, {old_label}', load( inp / fn, ';comp=bragg' ),
              '-' ) ]
    out.append( ( 'cell of COD 9013470, positions of Hann 1985 (X-ray)',
                  variant( produce.hann ), '--' ) )
    out.append( ( 'cell of COD 9013470, positions of phonondb (PBEsol)',
                  variant( dft_positions() ), '--' ) )
    out.append( ( 'cell and positions of Pathak 2020',
                  variant( produce.sites, produce.cell_pathak ), '--' ) )
    for lbl, f in cifs:
        out.append( ( lbl, plots.bragg_from_cif( inp / f, new.info ),
                      '--' if f.startswith( 'mp-' ) else ':' ) )
    return out

def dft_positions():
    return { lbl : [ round( x, 4 ) for x in s['position_phonopy'] ]
             for lbl, s in phonondb()['sites'].items() }

def variant( positions, cell = produce.cell ):
    # The new file with other positions (label: x,y,z), optionally another
    # cell, and without uij.
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = '14:b1' )
    c.set_atomsites( [ ( lbl.rstrip( '12' ), *p )
                       for lbl, p in positions.items() ] )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def print_shifts():
    # Distances (Aa, in the cell of the file) of other sets of positions to
    # those of the file (Pathak et al. 2020, combined refinement), and the
    # shifts along a, b and c.
    ruh = { 'Hf' : ( 0.2759, 0.0412, 0.2078 ), 'O1' : ( 0.073, 0.346, 0.332 ),
            'O2' : ( 0.446, 0.748, 0.488 ) }
    neutron = { 'Hf' : ( 0.27470, 0.04020, 0.20780 ),
                'O1' : ( 0.0668, 0.3267, 0.3420 ),
                'O2' : ( 0.4519, 0.7551, 0.4844 ) }
    A = compare.lattice( NC.createInfo( str( matutils.subdir( 'results' )
                                             / fn ) ) )
    abc = np.linalg.norm( A, axis = 0 )
    for lbl, pos in ( ( 'Pathak 2020, neutron only', neutron ),
                      ( 'Hann 1985', produce.hann ),
                      ( 'phonondb (PBEsol)', dft_positions() ),
                      ( 'Ruh 1970', ruh ) ):
        txt = []
        for k, p in produce.sites.items():
            d = np.subtract( pos[k], p )
            txt.append( f'{k} {np.linalg.norm( A @ d ):.3f} (along a,b,c '
                        + ' '.join( f'{v:+.3f}' for v in d * abc ) + ')' )
        print( f'Positions of {lbl}, distance to those of the file [Aa]: '
               + ', '.join( txt ) )

def print_distances( structs ):
    for lbl, m, _ in structs:
        i = m.info
        si = i.structure_info
        txt = ', '.join(
            f'{a}-{b} {d.min():.3f}-{d.max():.3f} (mean {d.mean():.4f})'
            for a, b, n in bonds for d in [ compare.neighbours( i, a, b,
                                                                 n ) ] )
        print( f'{lbl}: a={si["a"]:.5g} b={si["b"]:.5g} c={si["c"]:.5g} '
               f'beta={si["beta"]:.5g} V={si["volume"]:.2f}Aa^3, density '
               f'{i.density:.4f}, {txt} Aa' )

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 7.0, 651 )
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
                   f'{np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)' )
    a, b = ( m.scatter.xsect( wl = wl ) for _, m, _ in structs[:2] )
    print( 'Bragg cross section without uij: mean |difference| to the new '
           f'file {np.abs( b - a ).mean() / a.mean():.2%} (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( f'{name} at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference [barn/atom]' )
    axs[1].set_title( f'Difference to {structs[ref_index][0]}', loc = 'left',
                      fontsize = 8 )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # listed sites and uij (operations of spglib), also with the
    # off-diagonal uij of all O negated (to show that the check is
    # sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, p, u ) for el, *p, u in produce.site_list() ]
    flip = [ ( el, p, u[:3] + [ -x for x in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, hall, dcutoff = 0.8 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.8Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.0 * n ), sharex = True,
                             layout = 'constrained' )
    tot_file, tot_ph = 0.0, 0.0
    for ax, e in zip( axs, elements, strict = False ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1,
                 label = 'file (phonondb 2018 and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[e] / 1e3, lw = 1,
                 label = 'phonondb mp-352 (PBEsol, NIMS MDR)' )
        tot_file = tot_file + fractions[e] * np.interp( E, Ef, gf,
                                                        right = 0.0 )
        tot_ph = tot_ph + fractions[e] * ph[e]
        ax.set_title( e, loc = 'left' )
    Em, gm, _ = compare.mp_phonon_dos( mpid )
    axs[-1].plot( 1e3 * E, tot_file / 1e3, lw = 1, label = 'file' )
    axs[-1].plot( 1e3 * E, tot_ph / 1e3, lw = 1, label = 'phonondb' )
    axs[-1].plot( 1e3 * Em, gm / 1e3, lw = 1, label = (
        f'Materials Project (mp-{mpid}, own relaxed cell)' ) )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 1.05e3 * E[ tot_ph > 1e-3 * tot_ph.max() ].max() )
    plots.save( fig, 'vdos.svg' )

def plot_msd():
    # msd of the VDOS curves of the file and of phonondb against the
    # measured Uiso.
    ph = phonondb()['elements']
    review.plot_msd( ( ( OLD, matutils.subdir( 'results' ) / fn ),
                       ( ALT1, matutils.subdir( 'output' ) / fn_phonondb ) ),
                     elements, measured, ( (
                         compare.candidate( 'phonondb (phonopy)' ), 293,
                         { e : v['msd'] for e, v in ph.items() } ), ) )
    for lbl, t, u in measured:
        print( f'{lbl} at {t}K: ' + ', '.join(
            f'{e} {v:.5f} Aa^2 ({v / review.msd_at( f, t )[e]:.2f}x '
            'the msd of the file)' for e, v in u.items()
            for f in [ matutils.subdir( 'results' ) / fn ] ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 771 )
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
    Em, gm, _ = compare.mp_phonon_dos( mpid )
    print( f'mp-{mpid} (total): mean energy '
           f'{1e3 * np.trapezoid( Em * gm, Em ):.2f} meV, S at 298.15K '
           f'{compare.entropy( Em, gm, 298.15 ):.3f} J/(K mol atoms)' )
    d = phonondb()
    print( f'phonondb: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz)' )
    for e, v in d['elements'].items():
        print( f'phonondb (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
               f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )
    for lbl, s in d['sites'].items():
        print( f'phonondb, {lbl}: uij anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join( f'{v["U"]:.5f}'
                                             for v in s['axes'] )
               + ', from per-axis VDOS ' + ' '.join(
                   f'{v["U_from_vdos"]:.5f}' for v in s['axes'] ) )

def plot_absorption( plt ):
    # Measured total cross sections of Hf metal (EXFOR) against the 1/v
    # absorption of NCrystal plus the free scattering cross section of Hf.
    ad = NC.atomDB( el )
    E = np.geomspace( 1e-3, 3.0, 300 )
    sa = ad.captureXS() * np.sqrt( 0.0253 / E )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    ax.plot( E, sa + ad.freeScatteringXS(), 'k-', lw = 1, label = (
        'NCrystal: 1/v absorption + free scattering' ) )
    ax.plot( E, sa, 'k:', lw = 1, label = 'NCrystal: 1/v absorption' )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        e, xs, _ = compare.exfor( s )
        sel = e <= E[-1]
        ax.plot( e[sel], xs[sel], 'o', ms = 2, color = f'C{i}',
                 label = f'{lbl}, Hf metal (EXFOR {s})' )
        o = np.argsort( e )
        for e0 in ( 0.0253, 0.1, 0.5 ):
            if e[o][0] <= e0 <= e[o][-1]:
                m = np.interp( np.log( e0 ), np.log( e[o] ), xs[o] )
                nc = ad.captureXS() * np.sqrt( 0.0253 / e0 ) \
                    + ad.freeScatteringXS()
                print( f'EXFOR {s} at {e0}eV: {m:.1f} barn, NCrystal 1/v '
                       f'absorption + free scattering {nc:.1f} barn' )
    ax.set_xscale( 'log' )
    ax.set_yscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( f'Total cross section [barn/{el}]' )
    ax.set_xlim( E[0], E[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'absorption.svg' )

def print_entropy():
    for lbl, f in files():
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: S at 298.15K {s:.3f} J/(K mol atoms), Robie and '
               f'Hemingway {S298:.3f}, phonon energies from entropy '
               f'{100 * ( s - S298 ) / ( 3 * compare.R ):+.1f}%' )

# Files for ncrystal-datalib (the validation page of the data file).

rh_ref = { 'authors' : [ 'R.A.Robie', 'B.S.Hemingway' ], 'title' :
           'Thermodynamic properties of minerals and related substances at'
           ' 298.15 K and 1 bar (10^5 pascals) pressure and at higher'
           ' temperatures', 'publication' : 'U.S. Geological Survey'
           ' Bulletin 2131 (1995)', 'year' : 1995, 'doi' : '10.3133/b2131' }
pathak_ref = { 'authors' : [ 'S.Pathak', 'P.Das', 'T.Das', 'G.Mandal',
                             'B.Joseph', 'M.Sahu', 'S.D.Kaushik',
                             'V.Siruguri' ],
               'title' : 'Crystal structure of monoclinic hafnia (HfO2)'
               ' revisited with synchrotron X-ray, neutron diffraction and'
               ' first-principles calculations', 'publication' :
               'Acta Crystallographica C76 (2020) 1034', 'year' : 2020,
               'doi' : '10.1107/S2053229620013960' }
pathak_how = {
    'combined' : 'the combined Rietveld refinement of synchrotron X-ray'
    ' (0.5007 Aa) and neutron (1.48 Aa) powder diffraction data at 295 K',
    'neutron' : 'the Rietveld refinement of the neutron (1.48 Aa) powder'
    ' diffraction data alone at 295 K' }

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x:+.1f}%'

def rel( x, y ):
    return f'{100 * ( x / y - 1 ):+.0f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def implied( s, s0 ):
    # How the phonon energies implied by the entropy s0 compare with those
    # of a harmonic entropy s (both per mol of atoms).
    d = ( s - s0 ) / ( 3 * compare.R )
    return f'{pct( d )} {"above" if d > 0 else "below"}'

def pathak_msd( key, e ):
    # Uiso of Pathak et al. of element e (O: mean of the two sites, both of
    # multiplicity 4) and its uncertainty.
    d = pathak_uiso[key]
    if e == el:
        return d[el]
    ( u1, e1 ), ( u2, e2 ) = d['O1'], d['O2']
    return ( u1 + u2 ) / 2, float( np.hypot( e1, e2 ) / 2 )

def validation():
    cand = files()[1:]
    s = [ compare.entropy_file( f, [ 298.15 ] )[0] for _, f in cand ]
    s_comment = (
        f'Standard entropy of Robie and Hemingway 1995, {3 * S298:g} J/(K mol)'
        ' at 298.15 K, an evaluation of calorimetric data. The harmonic'
        f' entropy of {fn} is {3 * s[0]:.2f} J/(K mol)'
        f' ({spct( s[0] / S298 - 1 )}), that of phonondb {3 * s[1]:.2f}'
        f' ({spct( s[1] / S298 - 1 )}): the entropy implies phonon energies'
        f' {implied( s[0], S298 )} those of {fn} and {implied( s[1], S298 )}'
        ' those of phonondb. No measured heat capacity of HfO2 is among the'
        ' data used.' )
    msd = [ review.msd_at( f, 295 ) for _, f in cand ]
    msd_comments = {}
    for e in elements:
        ( u, du ), ( un, dun ) = ( pathak_msd( k, e )
                                   for k in ( 'combined', 'neutron' ) )
        what = ( f'Uiso of {e}' if e == el else 'Mean Uiso of the two O'
                 ' sites (both of multiplicity 4)' )
        msd_comments[e] = (
            f'{what} of Pathak et al. 2020, from the combined Rietveld'
            ' refinement of synchrotron X-ray and neutron powder data at 295'
            f' K: {u:.4g} Aa^2 (uncertainty {du:.2g}), and from the neutron'
            f' data alone (shown on request) {un:.4g} ({dun:.2g}). {fn} gives'
            f' {msd[0][e]:.5f} Aa^2 at 295 K ({rel( msd[0][e], u )} from the'
            f' combined value), phonondb {msd[1][e]:.5f}'
            f' ({rel( msd[1][e], u )}).' )
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        f' phonondb (mp-{mpid}, with Born charges) from which the curves of'
        f' {fn} were made. Its harmonic entropy at 298.15 K is'
        f' {spct( s[1] / S298 - 1 )} from Robie and Hemingway 1995 ({fn}:'
        f' {spct( s[0] / S298 - 1 )}), and its mean squared displacements at'
        f' 295 K are {msd[1][el]:.5f} ({el}) and {msd[1]["O"]:.5f} Aa^2 (O),'
        f' against {msd[0][el]:.5f} and {msd[0]["O"]:.5f} Aa^2 of {fn}.' )
    no_vdos = ( f'No measured phonon spectrum of {name} is among the data'
                ' used.' )
    lo = name.lower()
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comments[e] )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "pathak2020_{lo}_{e.lower()}"
element = "{e}"

[[plot.data]]
literature = "pathak2020_{lo}_{e.lower()}_neutron"
element = "{e}"
note = "neutron data alone"
extra = true

''' for e in elements )
    return f'''\
# Validation of {fn} against the entropy of Robie and
# Hemingway and the displacements from powder diffraction.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason )}
extra = true

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 400

[[plot.data]]
literature = "robie1995_{lo}_entropy"
divide_by = 3
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( no_vdos )}
'''

def export_pathak():
    for key, suffix in ( ( 'combined', '' ), ( 'neutron', '_neutron' ) ):
        for e in elements:
            u, du = pathak_msd( key, e )
            what = ( f'Uiso of {e}' if e == el else 'Mean of the Uiso of the'
                     ' two O sites (both of multiplicity 4, uncertainties'
                     ' combined in quadrature)' )
            compare.export_literature(
                f'pathak2020_{name.lower()}_{e.lower()}{suffix}', pathak_ref,
                f'{what} in monoclinic {name}, from {pathak_how[key]}, Table'
                ' 2 of the publication.', 'msd',
                [ { 'temperatures_K' : [ 295.0 ],
                    'msd_AA2' : [ round( u, 6 ) ],
                    'msd_err_AA2' : [ round( du, 6 ) ] } ] )

def datalib():
    # Files for ncrystal-datalib: validation plots, the entropy of Robie and
    # Hemingway, the displacements of Pathak et al. 2020, and the data file
    # with the phonon spectra of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    compare.export_literature(
        f'robie1995_{name.lower()}_entropy', rh_ref, 'Standard entropy of'
        f' monoclinic {name} at 298.15 K per mol of {name}, from the'
        ' publication. An evaluation of calorimetric data, so shown as'
        ' calculated.', 'entropy',
        [ { 'temperatures_K' : [ 298.15 ],
            's_J_per_K_mol' : [ round( 3 * S298, 2 ) ] } ],
        calculated = True )
    export_pathak()

def main():
    plt = plots.plt()
    structs = structures()
    print_shifts()
    print_distances( structs )
    plot_structures( plt, structs )
    check_uij()
    plot_vdos( plt )
    print_entropy()
    plot_msd()
    plot_xs( plt )
    plot_absorption( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
