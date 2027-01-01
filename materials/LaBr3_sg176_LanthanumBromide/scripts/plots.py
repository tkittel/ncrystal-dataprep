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


# Plots for the README: Bragg cross sections of the structures compared,
# VDOS curves (of NCrystal 4.4.6, made with OCLIMAX, of phonondb with and
# without Born charges and of the Materials Project, made with phonopy),
# msd against temperature, heat capacity against the DSC measurements of
# Rycerz et al. 2004, the phonon branches against the Raman frequencies of
# Asawa 1968, total cross sections of the data file and the proposed one,
# and the NCrystal element data of La and Br against measured total cross
# sections. Also a check of the uij orientation with independent structure
# factors, and the files for ncrystal-datalib, written for the proposed
# file output/LaBr3_sg176_LanthanumBromide.ncmat.

import json

import NCrystal as NC
import numpy as np
from produce import (
    CM_PER_THZ,
    cell,
    elements,
    fn,
    fn_mp,
    kraemer,
    raman,
    rows,
    site_list,
    sites,
    ueq,
)

from ncdataprep import compare, matutils, plots, review

NAT = 4 # atoms per formula unit
MEV_PER_THZ = 4.135667696
OLD = compare.old( 'phonondb mp-23263 of 2018, OCLIMAX (Ramic)' )
PDB = compare.proposed( 'phonondb mp-23263 (PBEsol, with LO-TO), phonopy' )
NONAC = compare.candidate( 'phonondb mp-23263 without LO-TO, phonopy' )
MP = compare.candidate( 'Materials Project mp-23263 (pheasy), phonopy' )

def ph( key = 'phonondb' ):
    return review.phonopy_results( key )

def files():
    return ( ( 'data file (NCrystal 4.4.6)',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed file', matutils.subdir( 'output' ) / fn ) )

def no_nac_file():
    # The proposed file with the curves of phonondb without the non-analytic
    # term (a candidate for the plots of the README, not a data file).
    f = matutils.subdir( 'output' ) / fn
    comp = NC.NCMATComposer( str( f ) )
    curves = review.ncmat_curves( matutils.subdir( 'output' )
                                  / 'vdos_phonondb_without_nac.txt', elements )
    for el, c in curves.items():
        comp.set_dyninfo_vdos( el, *c )
    return comp

def vdos_sources():
    # (label, data file or composer) of the VDOS candidates.
    out = matutils.subdir( 'output' )
    return ( ( OLD, files()[0][1] ), ( PDB, out / fn ),
             ( NONAC, no_nac_file() ), ( MP, out / fn_mp ) )

def as_file( src ):
    # Path of a data file for src (composers written to the scratch file
    # output/tmp_<name>.ncmat).
    if isinstance( src, NC.NCMATComposer ):
        f = matutils.subdir( 'output' ) / 'tmp_no_nac.ncmat'
        f.write_text( src.create_ncmat() )
        return f
    return src

def vdos_files():
    return [ ( lbl, as_file( s ) ) for lbl, s in vdos_sources() ]

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def rycerz():
    # Cp of Rycerz et al. 2004 (J/(K mol LaBr3)) at temperatures T, from
    # their fit to the DSC data, and its range.
    v = { r['quantity'] : float( r['value'] )
          for r in rows( 'rycerz2004_text.csv' ) }
    def cp( T ):
        T = np.asarray( T, dtype = float )
        return v['cp_a'] + v['cp_b'] * 1e-3 * T + v['cp_c'] * 1e5 / T**2
    return cp, v['cp_tmin'], v['cp_tmax']

def doty():
    return { r['quantity'] : float( r['value'] )
             for r in rows( 'doty2007_text.csv' ) }

def konings():
    return { r['quantity'] : float( r['value'] )
             for r in rows( 'konings2003_text.csv' ) }

def principal( u ):
    # Eigenvalues (Aa^2, ascending) and eigenvectors (columns, cartesian, x
    # along a, z along c) of uij of the hexagonal cell.
    c = { k : cell[k] for k in ( 'a', 'c' ) }
    A = np.array( [ [ c['a'], -c['a'] / 2, 0 ],
                    [ 0, c['a'] * np.sqrt( 3 ) / 2, 0 ], [ 0, 0, c['c'] ] ] )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    return np.linalg.eigh( A @ N @ U @ N @ A.T )

def shape( u ):
    # (anisotropy, smallest eigenvalue/mean, |z| of the axis of the smallest
    # eigenvalue): the second below 1 with |z| = 1 means flattened along c.
    w, v = principal( u )
    return ( matutils.anisotropy( w ), float( w[0] / w.mean() ),
             float( abs( v[2, 0] ) ) )

def with_uij( f, uij ):
    # A data file with other uij ({element: uij}).
    comp = NC.NCMATComposer( str( f ) )
    comp.set_atomsites( [ ( el, *p, uij[el] ) for el, p in sites.items() ] )
    return comp.load( 'temp=293.15K;comp=bragg' )

def molar_volume():
    # m^3 per mol of LaBr3 (2 formula units per cell).
    v = np.sqrt( 3 ) / 2 * cell['a']**2 * cell['c'] * 1e-30
    return v * 6.02214076e23 / 2

def bulk_modulus():
    # Reuss bulk modulus (GPa) of the elastic tensor of mp-23263 (PBE).
    d = json.loads( ( matutils.subdir( 'input' ) / 'mp-23263_elasticity.json' )
                    .read_text() )
    return d['bulk_modulus_GPa']['reuss']

def cp_minus_cv( t = 298.15 ):
    # Cp - Cv = T V beta^2 K (J/(K mol LaBr3)) with the volume expansion of
    # the linear expansions measured by Doty et al. (2 alpha_a + alpha_c)
    # and the bulk modulus of mp-23263.
    d = doty()
    beta = 2 * d['alpha_a'] + d['alpha_c']
    return t * molar_volume() * beta**2 * bulk_modulus() * 1e9

def bragg_diff( m1, m2, wl ):
    # Mean and largest relative difference of the Bragg cross sections of
    # two loaded materials (m2 against m1) where m1 is above 1% of its mean.
    x1, x2 = m1.scatter.xsect( wl = wl ), m2.scatter.xsect( wl = wl )
    sel = x1 > 0.01 * x1.mean()
    r = np.abs( x2[sel] / x1[sel] - 1 )
    return float( r.mean() ), float( r.max() )

def without_uij( f ):
    comp = NC.NCMATComposer( str( f ) )
    comp.set_atomsites( [ ( el, *p ) for el, p in sites.items() ] )
    return comp.load( 'temp=293.15K;comp=bragg' )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    f0, f1 = files()[0][1], files()[1][1]
    m1 = NC.load( f'{f1};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m1.info ) # noqa: E731
    curves = [ ( 'proposed file (uij of phonondb)', m1, '-' ),
               ( 'proposed file without uij', without_uij( f1 ), '--' ),
               ( 'NCrystal 4.4.6 (own dynamics, no uij)',
                 NC.load( f'{f0};temp=293.15K;comp=bragg' ), '-' ),
               ( 'COD 1540318 (Kraemer et al. 1989)', cif( 'cod_1540318.cif' ),
                 ':' ),
               ( 'mp-23263 (DFT, PBE)', cif( 'mp-23263.cif' ), '-.' ) ]
    wl = np.linspace( 0.5, 9.0, 3401 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    for lbl, x, ls in curves:
        ax.plot( wl, x.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
        si = x.info.structure_info
        print( f'{lbl}: a {si["a"]:.4f}, c {si["c"]:.4f} Aa, volume'
               f' {si["volume"]:.3f} Aa^3, density {x.info.density:.4f}' )
    for lbl, x, _ in curves[1:]:
        md, mx = bragg_diff( curves[0][1], x, wl )
        print( f'Bragg cross section of {lbl} against the proposed file:'
               f' mean {100 * md:.2f}%, largest {100 * mx:.1f}%' )
    i = m1.info
    d = compare.neighbours( i, 'La', 'Br', 9 )
    print( f'La-Br distances (proposed file): {d.min():.4f} to'
           f' {d.max():.4f} Aa, mean {d.mean():.4f}' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_title( 'LaBr3 at 293.15 K (dynamics of the proposed file),'
                  ' structures compared', fontsize = 9 )
    ax.legend( frameon = False, fontsize = 7 )
    ax.set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    vf = vdos_files()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        for ( lbl, f ), st in zip( vf, compare.styles( [ lb for lb, _
                                                         in vf ] ),
                                   strict = True ):
            E, g = compare.full_vdos( f, el )
            ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 25 )
    plots.save( fig, 'vdos.svg' )

def plot_msd( plt ):
    T = np.linspace( 5, 600, 60 )
    vf = vdos_files()
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in vf ]
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.6 ),
                             layout = 'constrained', sharey = True )
    sty = compare.styles( [ lb for lb, _ in vf ] )
    for k, ( ax, el ) in enumerate( zip( axs, elements, strict = True ) ):
        for ( lbl, _ ), m, st in zip( vf, msd, sty, strict = True ):
            ax.plot( T, [ x[el] for x in m ], label = lbl if k == 0
                     else None, **st )
        for cr, mfc in ( ( 1, 'k' ), ( 2, 'none' ) ):
            u, e = ueq( *kraemer()[( cr, el )] )
            ax.errorbar( [ 293 ], [ u ], e, fmt = 'o', ms = 4, color = 'k',
                         mfc = mfc, label = compare.measured(
                             f'Ueq, Kraemer et al. 1989, crystal {cr} (X-ray,'
                             ' 293 K assumed)' ) if k == 0 else None )
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_heat_capacity( plt ):
    # Harmonic Cv of the candidates (per mol LaBr3) with the Cp of Rycerz et
    # al. 2004, and the ratio of the candidates to the proposed file.
    cp, tmin, tmax = rycerz()
    T = np.linspace( 2, 1050, 400 )
    Tr = np.linspace( tmin, tmax, 60 )
    vf = vdos_files()
    sty = compare.styles( [ lb for lb, _ in vf ] )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = NAT * compare.cv_file( vf[1][1], T )
    for ( lbl, f ), st in zip( vf, sty, strict = True ):
        c = NAT * compare.cv_file( f, T )
        axs[0].plot( T, c, label = f'Cv, {lbl}', **st )
        axs[1].plot( T, c / ref - 1, **st )
    axs[0].plot( Tr, cp( Tr ), 'k.', ms = 3, label = compare.measured(
        'Cp, Rycerz et al. 2004 (DSC, fit)' ) )
    axs[0].axhline( 3 * NAT * compare.R, color = 'k', lw = 0.5, ls = ':' )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol LaBr3)]' )
    axs[0].legend( frameon = False, fontsize = 6, loc = 'lower right' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cv(proposed) - 1' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( 2, 1050 )
    plots.save( fig, 'heatcapacity.svg' )

def branches( key ):
    return ph( key )['bands']

def asawa_meV():
    return [ ( r['representation'], float( r['energy(cm^-1)'] ) / CM_PER_THZ
               * MEV_PER_THZ ) for r in rows( 'asawa1968_table1.csv' ) ]

REPS = ( 'Ag', 'Bg', 'E1g', 'E2g', 'Au', 'Bu', 'E1u', 'E2u' )

def richman():
    # (level, energy in cm-1, representations) of the vibrational levels of
    # LaBr3 at 4.2 K of Richman et al. 1963 (Table VIII, from the 3P0 group)
    # with a tentative assignment to zone centre modes (not the overtones
    # and combinations, nor the level without assignment).
    out = []
    for r in rows( 'richman1963_tableVIII.csv' ):
        reps = [ x for x in r['Assignment'].split() if x in REPS ]
        if r['LaBr3 (cm^-1)'] and reps:
            out.append( ( r['nu_i'], float( r['LaBr3 (cm^-1)'] ), reps ) )
    return out

def richman_vs( key ):
    # (level, measured, representations, nearest calculated mode of the
    # assigned representations, its representation) for a candidate.
    modes = [ ( lbl, f * CM_PER_THZ )
              for lbl, f in ph( key )['gamma']['modes'] ]
    out = []
    for lvl, e, reps in richman():
        lbl, c = min( ( m for m in modes if m[0] in reps ),
                      key = lambda m, e = e: abs( m[1] - e ) )
        out.append( ( lvl, e, reps, c, lbl ) )
    return out

def print_richman():
    for key in ( 'phonondb', 'mp' ):
        print( f'Richman et al. 1963 against {key}: ' + ', '.join(
            f'{lvl} {e:g} ({" or ".join( reps )}) {lbl} {c:.1f}'
            f' {pct( e / c - 1 )}' for lvl, e, reps, c, lbl in
            richman_vs( key ) ) )

def plot_dispersion( plt ):
    # Branches of phonondb (with Born charges) and of the Materials Project,
    # with the Raman frequencies of Asawa 1968 at Gamma.
    fig, axs = plt.subplots( 1, 3, figsize = ( 9.6, 4.2 ), sharey = True,
                             layout = 'constrained',
                             gridspec_kw = { 'width_ratios' : [ 1, 0.58, 0.8 ]
                                             } )
    sts = dict( zip( ( PDB, MP ), compare.styles( [ PDB, MP ] ),
                     strict = True ) )
    ram = asawa_meV()
    for ax, dn in zip( axs, ( 'Gamma-M', 'Gamma-K', 'Gamma-A' ),
                       strict = True ):
        for key, lbl in ( ( 'phonondb', PDB ), ( 'mp', MP ) ):
            b = branches( key )[dn]
            st = sts[lbl]
            for i, f in enumerate( b['branches'] ):
                ax.plot( b['xi'], MEV_PER_THZ * np.array( f ), lw = 0.8,
                         color = st['color'], ls = st.get( 'ls', '-' ),
                         label = lbl if i == 0 else None )
        ax.plot( [ 0 ] * len( ram ), [ e for _, e in ram ], 'ks',
                 mfc = 'none', ms = 5, label = compare.measured(
                     'Raman, Asawa 1968' ) )
        ric = [ e / CM_PER_THZ * MEV_PER_THZ for _, e, _ in richman() ]
        ax.plot( [ 0.004 ] * len( ric ), ric, 'C3x', ms = 4,
                 label = compare.measured( 'vibronic, Richman et al. 1963'
                                           ' (tentative)' ) )
        ax.set_title( dn, fontsize = 9 )
        ax.set_xlim( 0, b['xi'][-1] )
        ax.set_xlabel( 'xi [r.l.u.]' )
    axs[0].legend( frameon = False, fontsize = 6, loc = 'lower right' )
    axs[0].set_ylabel( 'Energy [meV]' )
    axs[0].set_ylim( 0, 25 )
    plots.save( fig, 'dispersion.svg' )
    print_richman()

def plot_xs( plt ):
    # Total cross sections of the data file and the proposed one, at 293.15
    # and 20 K, and the ratio of their parts other than Bragg diffraction.
    wl = np.linspace( 0.3, 12.0, 2341 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '20K' ) ):
        rest = []
        for ( lbl, f ), ls in zip( files(), ( '-', '--' ), strict = True ):
            m = NC.load( f'{f};temp={t}' )
            tot = compare.total_xs( m, wl )
            rest.append( tot - NC.load( f'{f};temp={t};comp=coh_elas' )
                         .scatter.xsect( wl = wl ) )
            axs[0].plot( wl, tot, ls, color = f'C{i}', lw = 1,
                         label = f'{lbl}, {t}' )
        r = rest[1] / rest[0] - 1
        axs[1].plot( wl, r, color = f'C{i}', lw = 1, label = t )
        print( f'{t}: proposed/data file - 1 of the cross section without'
               f' Bragg diffraction: largest {np.abs( r ).max():.4f}, at 1 Aa'
               f' {r[np.searchsorted( wl, 1.0 )]:+.4f}, at 4 Aa'
               f' {r[np.searchsorted( wl, 4.0 )]:+.4f}, at 10 Aa'
               f' {r[np.searchsorted( wl, 10.0 )]:+.4f}' )
        el = [ NC.load( f'{f};temp={t};comp=coh_elas' ).scatter.xsect(
            wl = [ 1.0, 2.0, 4.0 ] ) for _, f in files() ]
        print( f'{t}: proposed/data file - 1 of the coherent elastic cross'
               ' section at 1, 2 and 4 Aa: ' + ', '.join(
                   f'{y / x - 1:+.4f}' for x, y in zip( *el, strict = True ) ) )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'proposed / data file - 1,\nwithout Bragg diffraction' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

ELEMENT_SETS = {
    'La' : ( ( '23613003', 'Endo et al. 2023, La metal' ),
             ( '12065004', 'Shwe et al. 1967' ),
             ( '11361008', 'Havens and Rainwater 1952' ),
             ( '21922008', 'Knopf and Waschkowski 1982, La-139' ) ),
    'Br' : ( ( '21376002', 'Egelstaff and Taylor 1950, liquid Br2' ),
             ( '21842019', 'Koester et al. 1981' ) ) }

def plot_elements( plt ):
    # Cross sections of free La and Br atoms (NCrystal element data, as a
    # free gas at 293K) against EXFOR.
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    E = np.geomspace( 0.03, 20, 300 )
    for ax, ( el, ss ) in zip( axs, ELEMENT_SETS.items(), strict = True ):
        m = NC.load( f'freegas::{el}/1gcm3/{el}_is_{el}' )
        ax.plot( E, m.scatter.xsect( ekin = E ) + m.absorption.xsect(
            ekin = E ), 'C3', lw = 1.2,
                 label = f'NCrystal element data, free {el} atoms' )
        for ( s, lbl ), mk in zip( ss, 'osd^', strict = False ):
            x, y, _ = compare.exfor( s )
            y = np.asarray( y, float )
            sel = ( x >= 0.03 ) & ( x <= 20 )
            ax.plot( x[sel], y[sel], mk, ms = 3, mfc = 'none', color = 'k',
                     label = compare.measured( f'EXFOR {s}, {lbl}' ) )
            xs = m.scatter.xsect( ekin = x ) + m.absorption.xsect( ekin = x )
            r = xs / y
            for lo, hi in ( ( 0.03, 0.3 ), ( 0.3, 3 ), ( 3, 20 ) ):
                k = ( x >= lo ) & ( x < hi )
                if k.any():
                    print( f'{el}, EXFOR {s}: NCrystal/measured {lo:g} to'
                           f' {hi:g} eV: mean {r[k].mean():.3f}, from'
                           f' {r[k].min():.3f} to {r[k].max():.3f}'
                           f' ({k.sum()} points)' )
        ad = NC.atomDB( el )
        print( f'{el}: NCrystal coherent length {ad.coherentScatLenFM():.4f}'
               f' fm, incoherent {ad.incoherentXS():.4f} b, absorption'
               f' {ad.captureXS():.4f} b, mass {ad.averageMassAMU():.4f}' )
        ax.set_xscale( 'log' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.legend( frameon = False, fontsize = 7 )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    plots.save( fig, 'elements.svg' )

def summary():
    # Numbers for the README and the website texts.
    cp, _, _ = rycerz()
    dc = cp_minus_cv()
    print( f'Cp - Cv at 298.15K: {dc:.2f} J/(K mol), molar volume'
           f' {1e6 * molar_volume():.3f} cm3/mol, K_Reuss'
           f' {bulk_modulus():.2f} GPa; 3NR {3 * NAT * compare.R:.2f}' )
    for t in ( 298.15, 400, 600, 800, 1000 ):
        print( f'Rycerz Cp({t:g}K) {cp( t ):.2f} J/(K mol)' )
    for lbl, f in vdos_files():
        msd = msd_at( f, 293 )
        cv = NAT * compare.cv_file( f, [ 10, 20, 50, 100, 298.15, 1000 ] )
        s = NAT * compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: msd at 293K ' + ', '.join(
            f'{k} {v:.5f}' for k, v in msd.items() ) + '; Cv at 10, 20, 50,'
            ' 100, 298.15, 1000K ' + ', '.join( f'{x:.3f}' for x in cv )
            + f'; Cv/Cp(Rycerz)-1 at 298.15K {cv[4] / cp( 298.15 ) - 1:+.4f},'
            f' at 1000K {cv[5] / cp( 1000 ) - 1:+.4f}; S(298.15K) {s:.2f}'
            f' (Konings and Kovacs estimate {konings()["S298_estimated"]})' )
        for el in elements:
            E, gg = compare.full_vdos( f, el )
            print( f'  {el}: mean energy {1e3 * np.trapezoid( E * gg, E ):.3f}'
                   f' meV, top {1e3 * E[-1]:.2f} meV' )
    for k in ( 'phonondb', 'phonondb_without_nac', 'mp' ):
        v = ph( k )
        c_ = v['msd_meshes']
        print( f'phonopy {k}: msd extrapolated ' + ', '.join(
            f'{el} {c_[el + "_extrapolated"]:.5f}' for el in elements )
               + f', imaginary modes {v["n_imaginary"]}, Debye mean velocity'
               f' {v["sound"]["debye_mean"]:.3f} km/s, limiting Debye'
               f' temperature {v["sound"]["debye0"]:.0f} K, cell'
               f' {v["cell"]}' )
        print( '  sound along a ' + ', '.join( f'{x:.2f}' for x in
                                               v['sound']['a'] )
               + ', along c ' + ', '.join( f'{x:.2f}' for x in
                                           v['sound']['c'] ) + ' km/s' )
        print( '  uij at 293K: ' + '; '.join(
            f'{st} ' + ' '.join( f'{u:.5f}' for u in x['uij'] )
            + f' anisotropy {x["anisotropy"]:.3f}'
            for st, x in v['sites'].items() ) )
        th = v['thermal']
        print( '  mode sums: Cv ' + ', '.join(
            f'{t:g}K {c:.3f}' for t, c in zip( th['temperatures'], th['cv'],
                                               strict = True )
            if t in ( 10, 20, 50, 100, 298.15 ) ) + ', S(298.15K) '
            f'{th["entropy"][th["temperatures"].index( 298.15 )]:.2f}' )
        mean = np.mean( [ c / m - 1 for _, c, m in raman( k ) ] )
        print( '  Raman (calculated/Asawa - 1): ' + ', '.join(
            f'{lbl} {c:.1f}/{m:g} {100 * ( c / m - 1 ):+.1f}%'
            for lbl, c, m in raman( k ) ) + f', mean {100 * mean:+.1f}%' )
        g = v['gamma']
        if g['lo']['a']:
            print( '  LO along a ' + ', '.join(
                f'{CM_PER_THZ * f:.1f}' for f in g['lo']['a'] )
                   + ', along c ' + ', '.join( f'{CM_PER_THZ * f:.1f}'
                                               for f in g['lo']['c'] )
                   + ' cm-1' )
    kr = kraemer()
    fp = matutils.subdir( 'output' ) / fn
    msd = msd_at( fp, 293 )
    for ( cr, el ), ( u, e ) in kr.items():
        q_, qe = ueq( u, e )
        a, s, z = shape( u )
        print( f'Kraemer crystal {cr} {el}: Ueq {q_:.5f}({1e5 * qe:.0f}),'
               f' proposed msd/Ueq - 1 {msd[el] / q_ - 1:+.3f}, anisotropy'
               f' {a:.3f}, smallest/mean {s:.3f} (|z| {z:.3f}), U33/U11'
               f' {u[2] / u[0]:.3f}' )
    for k in ( 'phonondb', 'mp' ):
        for el, x in ph( k )['sites'].items():
            a, s, z = shape( x['uij'] )
            print( f'{k} {el}: anisotropy {a:.3f}, smallest/mean {s:.3f}'
                   f' (|z| {z:.3f}), U33/U11 {x["uij"][2] / x["uij"][0]:.3f}' )
    for cr in ( 1, 2 ):
        md, mx = bragg_diff( NC.load( f'{fp};temp=293.15K;comp=bragg' ),
                             with_uij( fp, { el : kr[( cr, el )][0]
                                             for el in elements } ),
                             np.linspace( 0.5, 9.0, 3401 ) )
        print( f'Bragg cross section with the uij shapes of crystal {cr}'
               f' against the proposed file: mean {100 * md:.3f}%, largest'
               f' {100 * mx:.2f}%' )
    info = NC.createInfo( f'{fp};temp=293K' )
    print( 'uij of the proposed file at 293 K as NCrystal scales them: '
           + '; '.join( f'{el} ' + ' '.join(
               f'{x * msd[el] / ueq( u ):.5f}' for x in u[:4] )
               for el, *_, u in site_list() ) + f' (density {info.density})' )
    print( '2018 files of phonondb against the NIMS entry:',
           ph( 'phonondb_2018' ) )
    err, n = compare.check_uij( matutils.subdir( 'output' ) / fn,
                                [ ( el, p, u ) for el, *p, u in
                                  ( ( s[0], *s[1:4], s[4] )
                                    for s in site_list() ) ], 470 )
    print( f'uij check: largest deviation of F^2 from the independent sum'
           f' {err:.2e} ({n} reflections)' )
    f1 = matutils.subdir( 'output' ) / fn
    wl = np.linspace( 0.5, 9.0, 3401 )
    md, mx = bragg_diff( without_uij( f1 ), NC.load(
        f'{f1};temp=293.15K;comp=bragg' ), wl )
    print( f'Bragg cross section, proposed with and without uij: mean'
           f' {100 * md:.3f}%, largest {100 * mx:.2f}%' )

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def pct( x, nd = 1 ):
    return f'{round( 100 * x, nd ) + 0.0:+.{nd}f}%'

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

RYCERZ_REF = ref( [ 'L.Rycerz', 'E.Ingier-Stocka', 'B.Ziolek', 'S.Gadzuric',
                    'M.Gaune-Escard' ], 'Heat Capacity and'
                  ' Thermodynamic Properties of LaBr3 at 300 - 1100 K',
                  'Zeitschrift fuer Naturforschung A 59 (2004) 825-828', 2004,
                  '10.1515/zna-2004-1117' )
KRAEMER_REF = ref( [ 'K.Kraemer', 'T.Schleid', 'M.Schulze', 'W.Urland',
                     'G.Meyer' ], 'Three Bromides of Lanthanum: LaBr2,'
                   ' La2Br5, and LaBr3', 'Zeitschrift fuer anorganische und'
                   ' allgemeine Chemie 575 (1989) 61-70', 1989,
                   '10.1002/zaac.19895750109' )
ASAWA_REF = ref( [ 'C.K.Asawa' ], 'Raman Spectrum of LaBr3', 'Physical'
                 ' Review 173 (1968) 869-872', 1968,
                 '10.1103/PhysRev.173.869' )
RICHMAN_REF = ref( [ 'I.Richman', 'R.A.Satten', 'E.Y.Wong' ], 'Lattice'
                   ' Vibrations of LaCl3 and LaBr3 from Vibronic Spectra',
                   'Journal of Chemical Physics 39 (1963) 1833-1846', 1963,
                   '10.1063/1.1734539' )
PHONONDB_REF = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                    ' phonopy and phono3py', 'Journal of the Physical Society'
                    ' of Japan 92 (2023) 012001', 2023,
                    '10.7566/JPSJ.92.012001' )
MP_REF = ref( [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                'K.A.Persson' ], 'Commentary: The Materials Project: A'
              ' materials genome approach to accelerating materials'
              ' innovation', 'APL Materials 1 (2013) 011002', 2013,
              '10.1063/1.4812323' )
PHONONDB_URL = ( 'https://mdr.nims.go.jp/datasets/76336d03-aa15-453a-b76f-'
                 '7baa0e0fb6f8' )

def raman_text( key ):
    r = raman( key )
    d = [ c / m - 1 for _, c, m in r ]
    return ( f'{pct( np.mean( d ) )} on average ({pct( min( d ) )} to'
             f' {pct( max( d ) )})' )

def validation():
    # Texts of the validation page, written for the proposed data file
    # (output/) as the data file of the material, with the curves of the
    # Materials Project as an alternative.
    out = matutils.subdir( 'output' )
    fp, fm = out / fn, out / fn_mp
    cp, tmin, tmax = rycerz()
    cvp = NAT * compare.cv_file( fp, [ 20, 298.15, 1000 ] )
    cvm = NAT * compare.cv_file( fm, [ 20, 298.15, 1000 ] )
    msd = msd_at( fp, 293 )
    msdm = msd_at( fm, 293 )
    dc = cp_minus_cv()
    bragg1 = bragg_diff( NC.load( f'{fp};temp=293.15K;comp=bragg' ),
                         with_uij( fp, { el : kraemer()[( 1, el )][0]
                                         for el in elements } ),
                         np.linspace( 0.5, 9.0, 3401 ) )
    reason_mp = (
        'Same structure and kind of calculation, but with the VDOS from the'
        ' force constants and Born charges of the phonons of mp-23263 in the'
        ' Materials Project (pheasy), and the same shapes'
        ' of the displacements. Its six Raman active modes are'
        f' {raman_text( "mp" )} from those measured by Asawa 1968 ({fn}:'
        f' {raman_text( "phonondb" )}). Its harmonic Cv is {cvm[0]:.2f} J/(K'
        f' mol LaBr3) at 20 K ({fn}: {cvp[0]:.2f}), with no measurement at'
        ' such temperatures to tell them apart, and its mean squared'
        f' displacements at 293 K are {msdm["La"]:.5f} (La) and'
        f' {msdm["Br"]:.5f} Aa^2 (Br) ({fn}: {msd["La"]:.5f} and'
        f' {msd["Br"]:.5f} Aa^2).' )
    cp_comment = (
        'Heat capacity of LaBr3 measured by differential scanning'
        ' calorimetry from 300 to 1100 K by Rycerz et al. 2004, shown by'
        f' their fit from {tmin:g} to {tmax:g} K. No heat capacity of LaBr3'
        ' measured below room temperature was found, so the plot can not'
        ' tell the phonon spectra apart: those of the two calculations'
        ' differ by less than 0.1% above 250 K. At 298.15 K the harmonic Cv'
        f' of {fn} is {cvp[1]:.2f} J/(K mol LaBr3),'
        f' {pct( cvp[1] / cp( 298.15 ) - 1 )} from the measured Cp of'
        f' {cp( 298.15 ):.2f}. Cp - Cv from'
        ' the measured thermal expansion (Doty et al. 2007, 28.1e-6/K along'
        ' a and 7.5e-6/K along c) and the bulk modulus of mp-23263 (PBE,'
        f' {bulk_modulus():.1f} GPa) is only about {dc:.1f} J/(K mol), the'
        ' quasi-harmonic part alone. The measured Cp, above the classical'
        ' limit of 99.8 J/(K mol) already at 298 K, exceeds Cv plus that by'
        f' {100 * ( 1 - ( cvp[1] + dc ) / cp( 298.15 ) ):.1f}% of Cp, from'
        ' anharmonicity beyond the quasi-harmonic part or from an error of'
        ' the calorimetry, which the data do not tell apart. Cp - Cv'
        ' exceeds the differences between the phonon spectra at every'
        ' measured temperature: the plot reaches 1050 K only to show the'
        ' measurement. At 1000 K Cv'
        f' is {pct( cvp[2] / cp( 1000 ) - 1 )} from Cp, through thermal'
        ' expansion and anharmonicity near the melting point (1060 K).' )
    r = raman( 'phonondb' )
    rm = raman( 'mp' )
    v, vm = ph()['gamma']['lo'], ph( 'mp' )['gamma']['lo']
    disp_comment = (
        'No measured phonon dispersion and no sound velocities of LaBr3'
        ' were found. At the zone centre: the six Raman active modes of'
        ' Asawa 1968 (2 Ag, 1 E1g and 3 E2g, measured at 77 K, Table I of'
        ' the publication). The'
        f' branches of {fn}, phonondb mp-23263 (PBEsol, with Born charges),'
        f' are {raman_text( "phonondb" )} from them: '
        + ', '.join( f'{lbl} {c:.1f} against {m:g} cm-1' for lbl, c, m in r )
        + '. The longitudinal optical modes reach'
        f' {CM_PER_THZ * max( v["c"] ):.0f} cm-1 along c and'
        f' {CM_PER_THZ * max( v["a"] ):.0f} cm-1 along a. The force constants'
        ' and Born charges of the Materials Project (mp-23263, pheasy)'
        f' give {raman_text( "mp" )}: '
        + ', '.join( f'{lbl} {c:.1f}' for lbl, c, _ in rm )
        + ' cm-1, and longitudinal optical modes up to'
        f' {CM_PER_THZ * max( vm["c"] ):.0f} cm-1 along c and'
        f' {CM_PER_THZ * max( vm["a"] ):.0f} cm-1 along a. On request: the'
        ' levels of LaBr3 that Richman et al. 1963 found in vibronic spectra'
        ' of Pr3+ at 4.2 K (Table VIII) and assigned, tentatively, to zone'
        f' centre modes. Against the nearest mode of {fn} of the assigned'
        ' representation: ' + ', '.join(
            f'{" or ".join( reps )} {e:g} cm-1 {pct( e / c - 1 )}'
            for _, e, reps, c, _ in richman_vs( 'phonondb' ) )
        + '. The u levels, E1g and the level at 131.1 cm-1 are within 11%,'
        ' in both directions, the Bg levels 22 and 42% below and the E2g'
        ' levels 8% below and 24% above. The E2g level at 68.2 cm-1 is also'
        ' 18% below the Raman line of Asawa 1968 at 83 cm-1, so the'
        ' assignments do not test the curves.' )
    sec = lambda k: max( ph( k )['bands'][d]['max_second_difference'] # noqa: E731
                         for d in ( 'Gamma-M', 'Gamma-K', 'Gamma-A' ) )
    def line_reason( k ):
        return ( 'Branches at steps of 0.01 in xi, followed through crossings'
                 ' by eigenvector overlap: the largest second difference'
                 f' along a branch is {sec( k ):.2f} THz, and the curves were'
                 ' checked by eye.' )
    kr = kraemer()
    rmean = float( np.mean( [ c / m - 1 for _, c, m in raman( 'phonondb' ) ] ) )
    q1 = { el : ueq( *kr[( 1, el )] ) for el in elements }
    q2 = { el : ueq( *kr[( 2, el )] ) for el in elements }
    def msd_comment( el ):
        return (
            f'Equivalent isotropic displacement of {el} from the two single'
            ' crystal X-ray refinements of Kraemer et al. 1989 (Table 1),'
            ' temperature not stated (taken as 293 K). Crystal 1, whose cell'
            ' and positions this file uses (numerical absorption correction'
            ' from the crystal faces, transmission 0.036 to 0.095, R ='
            f' 0.036), gives Ueq = {q1[el][0]:.5f}({1e5 * q1[el][1]:.0f})'
            ' Aa^2, crystal 2 (psi-scan absorption correction, R = 0.040,'
            ' shown on request)'
            f' {q2[el][0]:.4f}({1e4 * q2[el][1]:.0f}) Aa^2, a factor of'
            f' {q2[el][0] / q1[el][0]:.1f} apart, for which the publication'
            ' gives no cause. LaBr3 absorbs X-rays strongly (mu = 317.6/cm),'
            ' and the absorption correction is correlated with the refined'
            f' displacements. {fn} gives {msd[el]:.5f} Aa^2 at 293 K,'
            f' {pct( msd[el] / q1[el][0] - 1, 0 )} from crystal 1 and'
            f' {pct( msd[el] / q2[el][0] - 1, 0 )} from crystal 2. A harmonic'
            ' msd as low as that of crystal 1 would need phonon energies about'
            f' {100 * ( np.sqrt( msd[el] / q1[el][0] ) - 1 ):.0f}% higher,'
            ' while the measured Raman frequencies are only'
            f' {100 * ( 1 / ( 1 + rmean ) - 1 ):.1f}% above those of the'
            ' calculation.' )
    def u33( u ):
        return u[2] / ueq( u )
    pu = { el : ph()['sites'][el]['uij'] for el in elements }
    mu = { el : ph( 'mp' )['sites'][el]['uij'] for el in elements }
    uij_comment = {
        'La' : (
            'Anisotropic displacements U11 (= U22) and U33 of La from the'
            ' single crystal X-ray refinements of Kraemer et al. 1989'
            ' (Table 1, temperature not stated, taken as 293 K), crystal 1'
            ' (the structure of this file) and crystal 2 (shown on request).'
            ' U12 = U11/2 and U13 = U23 = 0 by symmetry. Both crystals give'
            ' U33 > U11 (U33/U11 ='
            f' {kr[( 1, "La" )][0][2] / kr[( 1, "La" )][0][0]:.2f} and'
            f' {kr[( 2, "La" )][0][2] / kr[( 2, "La" )][0][0]:.2f}), while the'
            f' phonon calculation of {fn} gives U33 < U11 (U33/U11 ='
            f' {pu["La"][2] / pu["La"][0]:.2f}, the Materials Project'
            f' {mu["La"][2] / mu["La"][0]:.2f}),'
            ' which agrees with the thermal expansion measured by Doty et al.'
            ' 2007, 3.7 times larger along a than along c. The file uses the'
            ' calculated shape, scaled to the msd of its VDOS. With the shapes'
            ' of crystal 1 on both sites instead, the Bragg cross sections'
            f' would change by {100 * bragg1[0]:.2f}% on average.' ),
        'Br' : (
            'Anisotropic displacements U11, U22, U33 and U12 of Br from the'
            ' single crystal X-ray refinements of Kraemer et al. 1989'
            ' (Table 1, temperature not stated, taken as 293 K), crystal 1'
            ' (the structure and Br position of this file) and crystal 2'
            ' (shown on request). U13 = U23 = 0 by symmetry. The'
            ' displacement along c is above the mean in both crystals (U33/Ueq'
            f' = {u33( kr[( 1, "Br" )][0] ):.2f} and'
            f' {u33( kr[( 2, "Br" )][0] ):.2f}), below it in the phonon'
            f' calculation of {fn} ({u33( pu["Br"] ):.2f}), where the'
            ' smallest displacement is in the basal plane. The file uses the'
            ' calculated shape, scaled to the msd of its VDOS.' ) }
    br_reason = ( 'The four independent components of Br (U11, U22, U33,'
                  ' U12), each with its measured value from crystal 1.' )
    vdos_reason = (
        'No measured phonon density of states of LaBr3 (inelastic neutron'
        ' or X-ray scattering) was found. The Raman frequencies are in the'
        ' plot of the phonon dispersion.' )
    return f'''\
# Validation of {fn} against the heat
# capacity measured by Rycerz et al. 2004, the displacements of Kraemer et
# al. 1989 and the Raman frequencies of Asawa 1968.

[[datafile]]
file = "{fn_mp}"
label = "Materials Project phonons (pheasy)"
reason = {q( reason_mp )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 1050

[[plot.data]]
literature = "rycerz2004_labr3_cp"
divide_by = {NAT}
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of La"
cfg = [""]
comment = {q( msd_comment( 'La' ) )}
xmin = 5
xmax = 600

[[plot.data]]
literature = "kraemer1989_labr3_la_1"
element = "La"

[[plot.data]]
literature = "kraemer1989_labr3_la_2"
element = "La"
extra = true

[[plot]]
kind = "msd"
title = "displacements of Br"
cfg = [""]
comment = {q( msd_comment( 'Br' ) )}
xmin = 5
xmax = 600

[[plot.data]]
literature = "kraemer1989_labr3_br_1"
element = "Br"

[[plot.data]]
literature = "kraemer1989_labr3_br_2"
element = "Br"
extra = true

[[plot]]
kind = "uij"
title = "anisotropic displacements of La"
cfg = [""]
comment = {q( uij_comment['La'] )}
xmin = 1
xmax = 600

[[plot.data]]
literature = "kraemer1989_labr3_uij_la_1"

[[plot.data]]
literature = "kraemer1989_labr3_uij_la_2"
extra = true

[[plot]]
kind = "uij"
title = "anisotropic displacements of Br"
cfg = [""]
comment = {q( uij_comment['Br'] )}
xmin = 1
xmax = 600
max_shown = 8
max_shown_reason = {q( br_reason )}

[[plot.data]]
literature = "kraemer1989_labr3_uij_br_1"

[[plot.data]]
literature = "kraemer1989_labr3_uij_br_2"
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( vdos_reason )}

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-M", "Gamma-K", "Gamma-A"]
comment = {q( disp_comment )}

[[plot.data]]
literature = "asawa1968_labr3_raman"

[[plot.data]]
literature = "richman1963_labr3_vibronic"
extra = true

[[plot.data]]
literature = "togo_phonondb_mp23263_labr3"
line = true
line_reason = {q( line_reason( 'phonondb' ) )}
vdos_of_cfg = ""

[[plot.data]]
literature = "materialsproject_mp23263_labr3"
line = true
line_reason = {q( line_reason( 'mp' ) )}
vdos_of_datafile = "{fn_mp}"
extra = true
'''

def export_bands( key, ident, reference, origin, stated_at ):
    series = [ { 'direction' : dn, 'xi' : b['xi'],
                 'frequency_THz' : [ x + 0.0 for x in f ] }
               for dn, b in branches( key ).items() for f in b['branches'] ]
    compare.export_literature(
        ident, reference, origin + ', along (xi,0,0) (Gamma-M), (xi,xi,0)'
        ' (Gamma-K) and (0,0,xi) (Gamma-A), xi in reciprocal lattice units'
        ' of the hexagonal cell in steps of 0.01, one series per branch,'
        ' followed through crossings by the overlap of the eigenvectors at'
        ' neighbouring wave vectors.', 'dispersion', series,
        terms = 'CC-BY-4.0', stated_at = stated_at, calculated = True )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final, with
    # the Materials Project as an extra data file.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_mp )
    cp, tmin, tmax = rycerz()
    T = np.append( np.arange( 300, tmax, 25 ), tmax )
    T[0] = tmin
    compare.export_literature(
        'rycerz2004_labr3_cp', RYCERZ_REF, 'Heat capacity Cp of solid LaBr3'
        ' per mol of LaBr3, measured by differential scanning calorimetry'
        ' (Setaram DSC 121, step method, 200 to 500 mg in sealed quartz'
        ' cells) from 300 to 1100 K, given as the fit Cp = 96.66 + 19.94e-3 T'
        f' - 0.180e5 / T^2 J/(K mol) for {tmin:g} to {tmax:g} K (text of the'
        ' publication, made with the data whose temperature dependence is'
        ' smooth), evaluated here every 25 K. The measured points are'
        ' shown only as a figure.', 'heat_capacity',
        [ { 'temperatures_K' : [ round( float( t ), 2 ) for t in T ],
            'cp_J_per_K_mol' : [ round( float( x ), 3 ) for x in cp( T ) ] } ] )
    kr = kraemer()
    sample = {
        1 : ( ' Crystal 1 of the publication (numerical absorption correction'
              ' from the crystal faces, transmission 0.036 to 0.095, 543'
              ' independent reflections, R = 0.036), the cell and positions'
              ' of COD 1540318.' ),
        2 : ( ' Crystal 2 of the publication (psi-scan absorption correction'
              ' from 10 reflections, transmission 0.117 to 0.142, 239'
              ' independent reflections, R = 0.040). Its displacements are'
              ' 2.5 to 4.6 times those of crystal 1 of the same publication,'
              ' with no cause given.' ) }
    common = ( ' refined from single crystal X-ray data (Mo-K alpha, mu ='
               ' 317.57/cm), Table 1 of the publication. The temperature is'
               ' not stated (taken as 293 K).' )
    for ( cr, el ), ( u, e ) in kr.items():
        v, ve = ueq( u, e )
        form = ( '(2 U11 + U33)/3' if el == 'La' else
                 '(4/3 (U11 + U22 - U12) + U33)/3' )
        compare.export_literature(
            f'kraemer1989_labr3_{el.lower()}_{cr}', KRAEMER_REF,
            f'Mean squared displacement of {el} in LaBr3, Ueq = {form} of'
            f' its anisotropic displacements ('
            + ', '.join( f'{k} = {1e4 * x:g}' for k, x in zip(
                ( 'U11', 'U22', 'U33', 'U12' ), u, strict = False ) )
            + ' pm^2),' + common + sample[cr]
            + ' The esd combines those of the components.', 'msd',
            [ { 'temperatures_K' : [ 293.0 ], 'msd_AA2' : [ round( v, 5 ) ],
                'msd_err_AA2' : [ round( ve, 5 ) ] } ] )
        comps = ( ( 'U11', 0 ), ( 'U33', 2 ) ) if el == 'La' else (
            ( 'U11', 0 ), ( 'U22', 1 ), ( 'U33', 2 ), ( 'U12', 3 ) )
        sym = ( 'U22 = U11, U12 = U11/2, U13 = U23 = 0 by symmetry'
                if el == 'La' else 'U13 = U23 = 0 by symmetry' )
        compare.export_literature(
            f'kraemer1989_labr3_uij_{el.lower()}_{cr}', KRAEMER_REF,
            f'Anisotropic displacements of {el} in LaBr3 ({sym}), in the'
            ' setting of COD 1540318 (La at 1/3,2/3,1/4, Br at x,y,1/4),'
            + common + sample[cr], 'uij',
            [ { 'site' : el, 'component' : k, 'temperatures_K' : [ 293.0 ],
                'uij_AA2' : [ round( u[i], 6 ) ],
                'uij_err_AA2' : [ round( e[i], 6 ) ] } for k, i in comps ] )
    compare.export_literature(
        'asawa1968_labr3_raman', ASAWA_REF, 'Frequencies of the six Raman'
        ' active optical phonons of LaBr3 at the zone centre at 77 K, with'
        ' their C6h assignments, Table I of the publication (83 cm-1 E2g,'
        ' 116 cm-1 Ag, 122 cm-1 E1g, 137.6 cm-1 Ag, 139.2 cm-1 E2g, 146'
        ' cm-1 E2g), one series per mode. The lines at 137.6 and 139.2 cm-1'
        ' are accurate to about 0.5 cm-1, and not resolved above 180 K.',
        'dispersion',
        [ { 'temperature_K' : 77.0, 'direction' : 'Gamma', 'branch' : m,
            'method' : 'Raman', 'xi' : [ 0.0 ],
            'energy_meV' : [ round( e, 3 ) ] } for m, e in asawa_meV() ] )
    compare.export_literature(
        'richman1963_labr3_vibronic', RICHMAN_REF, 'Vibrational levels of'
        ' LaBr3 from the vibronic spectra of Pr3+ (10%) in LaBr3 at 4.2 K'
        ' (3P0 group, Table VIII of the publication), with the tentative'
        ' assignments to zone centre modes of the authors, one series per'
        ' level. Left out: the overtone, the combination and the level'
        ' without assignment. The publication says that part of the levels'
        ' may be combinations, and the assignments are not confirmed by the'
        ' Raman spectrum of Asawa 1968 (E2g at 68.2 here, 83 cm-1 there).'
        ' Erratum J. Chem. Phys. 40 (1964) 1451 (on the text).', 'dispersion',
        [ { 'temperature_K' : 4.2, 'direction' : 'Gamma',
            'branch' : f'{" or ".join( reps )} (nu{lvl})',
            'method' : 'vibronic',
            'xi' : [ 0.0 ],
            'energy_meV' : [ round( e / CM_PER_THZ * MEV_PER_THZ, 3 ) ] }
          for lvl, e, reps in richman() ] )
    export_bands(
        'phonondb', 'togo_phonondb_mp23263_labr3', PHONONDB_REF,
        'Phonon branches of LaBr3 calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-23263, {PHONONDB_URL}, the same'
        f' calculation as the phonon spectra of {fn}', PHONONDB_URL )
    export_bands(
        'mp', 'materialsproject_mp23263_labr3', MP_REF,
        'Phonon branches of LaBr3 calculated with phonopy from the force'
        ' constants of the Materials Project (pheasy, with the non-analytic'
        ' term from its Born charges), entry mp-23263,'
        ' https://www.materialsproject.org/materials/mp-23263, the same'
        f' calculation as the phonon spectra of {fn_mp}',
        'https://next-gen.materialsproject.org/about/terms' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_heat_capacity( plt )
    plot_dispersion( plt )
    plot_xs( plt )
    plot_elements( plt )
    datalib()
    summary()
    ( matutils.subdir( 'output' ) / 'tmp_no_nac.ncmat' ).unlink()

if __name__ == '__main__':
    main()
