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
# check of the uij orientation, Bragg cross sections with per-site and
# measured displacements (static displacements), VDOS of the candidates,
# msd against the measured displacements, heat capacity, total cross
# sections. Also the validation files for ncrystal-datalib
# (results/datalib/).

import json

import NCrystal as NC
import numpy as np
import produce
import validate
from measured import (
    ELEMENTS,
    SCHWEISS_T,
    element_ueq,
    mult,
    odd,
    raman,
    robie,
    schweiss,
    schweiss_esd,
    uij_sets,
)
from produce import fn

from ncdataprep import compare, matutils, plots, review

name = 'YBa2Cu3O7'
fractions = { 'Y' : 1 / 13, 'Ba' : 2 / 13, 'Cu' : 3 / 13, 'O' : 7 / 13 }
hall = 227
labels = { 'mace-omat-0_4x4x2' : 'MACE-OMAT-0', 'mace-omat-0' : 'MACE-OMAT-0',
           'mace-mpa-0' : 'MACE-MPA-0',
           'sevennet-omat' : 'SevenNet-MF-ompa (OMat24 head)',
           'mattersim-5m' : 'MatterSim v1 5M' }
WL = np.linspace( 0.6, 6.0, 541 )
GAMMA = validate.GAMMA

def out( f ):
    # Data files: the proposed one in results/, the others in output/.
    return matutils.subdir( 'results' if f == fn else 'output' ) / f

def cand( m ):
    return out( fn.replace( '.ncmat', f'_{m}.ncmat' ) )

def files():
    # (label, path) of the proposed file and of the candidates.
    return [ ( compare.proposed( labels[produce.proposed] ), out( fn ) ),
             *( ( compare.candidate( labels[m] ), cand( m ) )
                for m in produce.others ) ]

def structures():
    inp = matutils.subdir( 'input' )
    prop = NC.load( f'{out( fn )};temp=293.15K;comp=bragg' )
    res = [ ( 'COD 1000030 (Williams 1988), data file (O7)', prop, '-' ),
            ( 'COD 1000030, chain O occupancy 0.91 (O6.91)', NC.load(
                f'{out( produce.fn_o691 )};temp=293.15K;comp=bragg' ), '-' ) ]
    for lbl, f in ( ( 'COD 1008649 (Sullivan 1993, X-ray, O6.88)',
                      'cod_1008649.cif' ),
                    ( 'COD 1008353 (Beech 1987, neutron, O7)',
                      'cod_1008353.cif' ),
                    ( 'mp-20674 (relaxed, GGA)', 'mp-20674.cif' ) ):
        res.append( ( lbl, plots.bragg_from_cif( inp / f, prop.info ),
                      '--' if f.startswith( 'mp-' ) else ':' ) )
    for lbl, m, _ in res:
        si = m.info.structure_info
        print( f'{lbl}: a={si["a"]:.5f} b={si["b"]:.5f} c={si["c"]:.5f} '
               f'V={si["volume"]:.2f}Aa^3, density {m.info.density:.4f}' )
    return res

def check_uij():
    s = [ ( el, p[:3], p[-1] ) for el, *p in produce.site_list() ]
    dev, n = compare.check_uij( out( fn ), s, hall, dcutoff = 0.5 )
    print( f'uij check: max deviation of F^2 {dev:.1e} ({n} hkl, d>0.5Aa)' )
    nouij = review.composer( '', produce.cell, produce.spacegroup,
                             [ x[:4] for x in produce.site_list() ] )
    nouij.transfer_dyninfo_objects( NC.createInfo( str( out( fn ) ) ),
                                    strict = True )
    a = NC.load( f'{out( fn )};temp=293.15K;comp=bragg' ).scatter.xsect(
        wl = WL )
    b = NC.directLoad( nouij.create_ncmat(), 'temp=293.15K;comp=bragg'
                       ).scatter.xsect( wl = WL )
    d = np.abs( b - a ).mean() / a.mean()
    print( f'Bragg cross section without uij: mean |difference| {d:.2%}'
           ' (0.6-6Aa)' )
    return d

# Bragg cross sections of a powder with displacements of each site given
# (diagonal U, Aa^2), from the reflections of the data file: what NCrystal
# can not take, as it scales the uij of each site to the msd of its element.

def _atoms():
    # All atoms of the cell: (site, fractional position).
    out_ = []
    for s, ( x, y, z ) in produce.sites.items():
        ps = { ( x, y, z ), ( x, y, ( -z ) % 1 ) }
        out_ += [ ( s, p ) for p in sorted( ps ) ]
    assert len( out_ ) == 13
    return out_

def bragg_sites( info, U ):
    # Powder Bragg cross section per atom at WL (as NCrystal: sigma =
    # lambda^2 / (2 V n) sum over d > lambda/2 of multiplicity |F|^2 d).
    hk = info.hklObjects()
    b = { el : NC.atomDB( el ).coherentScatLenFM() / 10 for el in ELEMENTS }
    abc = np.array( [ produce.cell[k] for k in 'abc' ] )
    out_ = np.zeros_like( WL )
    for h in hk:
        hkl = np.array( [ h.h[0], h.k[0], h.l[0] ], dtype = float )
        q = hkl / abc  # orthorhombic: reciprocal lengths (1/Aa)
        F = sum( b[s.rstrip( '1234' )] * np.exp(
            2j * np.pi * hkl @ np.array( p ) - 2 * np.pi**2
            * np.dot( q**2, U[s] ) ) for s, p in _atoms() )
        f2 = abs( F )**2
        m = 2 * h.dspacing > WL
        out_[m] += h.multiplicity * f2 * h.dspacing
    return WL**2 / ( 2 * info.structure_info['volume'] * 13 ) * out_

def file_U( f, t ):
    # The diagonal U of each site as NCrystal makes them for data file f at
    # temperature t (shape of the uij scaled to the msd of the element).
    info = NC.createInfo( f'{f};temp={t}K' )
    msd = { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }
    u = { s : np.array( v[:3] ) for s, v in produce.uij().items() }
    return { s : v * msd[s.rstrip( '1234' )] / v.mean() for s, v in u.items() }

def phonon_U( t ):
    r = json.loads( ( out( f'mlip_{produce.proposed}' ) / 'phonons.json' )
                    .read_text() )
    return { s : np.array( v['uii_T'][f'{t:g}'] )
             for s, v in r['sites'].items() }

def static_bragg():
    # Bragg cross sections at 296 and 45K: the data file, the per-site
    # phonon displacements, the measured ones of Schweiss et al. 1994.
    res = {}
    for t in ( 296, 45 ):
        info = NC.createInfo( f'{out( fn )};temp={t}K;dcutoff=0.3' )
        nc = NC.load( f'{out( fn )};temp={t}K;comp=bragg;dcutoff=0.3'
                      ).scatter.xsect( wl = WL )
        own = bragg_sites( info, file_U( out( fn ), t ) )
        ph = bragg_sites( info, phonon_U( t ) )
        ms = bragg_sites( info, { s : np.array( v )
                                  for s, v in schweiss()[t].items() } )
        ms_dyn = bragg_sites( info, { s : np.maximum( np.array( v ),
                                                      phonon_U( t )[s] )
                                      for s, v in schweiss()[t].items() } )
        def d( x, y = own ):
            return float( ( x - y ).mean() / y.mean() )
        res[t] = { 'check' : float( np.abs( own - nc ).max() / nc.max() ),
                   'per_site' : d( ph ), 'measured' : d( ms ),
                   'measured_vs_per_site' : d( ms, ph ),
                   'max_measured_vs_per_site' : float(
                       ( ms / ph - 1 )[WL < 1.5].min() ),
                   'max_vs_per_site' : float( ( own / ph - 1 ).max() ),
                   'curves' : ( own, ph, ms, ms_dyn ) }
        print( f'{t}K: own sum against NCrystal max |difference| '
               f'{res[t]["check"]:.1e}; mean difference from the data file: '
               f'per-site phonon U {res[t]["per_site"]:+.2%}, measured U of'
               f' Schweiss et al. {res[t]["measured"]:+.2%}; measured against'
               f' per-site {res[t]["measured_vs_per_site"]:+.2%} (largest '
               f'{res[t]["max_measured_vs_per_site"]:+.1%} below 1.5Aa)' )
    plt = plots.plt()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for i, t in enumerate( res ):
        own, ph, ms, _ = res[t]['curves']
        for c, ls, lbl in ( ( own, '-', f'data file (uij scaled to the msd of'
                              f' the element), {t}K' ),
                            ( ph, '--',
                              f'per-site phonon displacements, {t}K' ),
                            ( ms, ':', 'measured displacements (Schweiss et al.'
                              f' 1994), {t}K' ) ):
            axs[0].plot( WL, c, ls, color = f'C{i}', lw = 1, label = lbl )
            if c is not own:
                axs[1].plot( WL, 100 * ( c / own - 1 ), ls, color = f'C{i}',
                             lw = 1 )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[0].set_title( f'{name}: Bragg cross sections with displacements per'
                      ' site', fontsize = 9 )
    axs[1].set_ylabel( 'Difference to the data file [%]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( WL[0], WL[-1] )
    axs[1].set_ylim( -25, 10 )
    plots.save( fig, 'bragg_static.svg' )
    return res

def uij_shapes():
    # Anisotropy (eigenvalue range over mean) of each site in the phonons
    # (293K) and the refinements at room temperature, and the Bragg cross
    # section of the data file with the shapes of the refinements instead.
    sets = [ ( 'phonons 293K', { s : v[:3]
                                 for s, v in produce.uij().items() } ),
             *( ( lbl, s ) for lbl, _, _, s in uij_sets() ) ]
    def an( u ):
        return ( max( u ) - min( u ) ) / ( sum( u ) / 3 )
    print( 'Anisotropy (range/mean): ' + '; '.join(
        f'{s} ' + ' '.join( f'{an( u[s] ):.2f}' for _, u in sets )
        for s in produce.sites )
           + ' (' + ', '.join( lbl for lbl, _ in sets ) + ')' )
    a = NC.load( f'{out( fn )};temp=293.15K;comp=bragg' ).scatter.xsect(
        wl = WL )
    res = {}
    for lbl, u in sets[1:]:
        c = review.composer( '', produce.cell, produce.spacegroup, [
            ( s.rstrip( '1234' ), *p, [ *u[s], 0.0, 0.0, 0.0 ] )
            for s, p in produce.sites.items() ] )
        c.transfer_dyninfo_objects( NC.createInfo( str( out( fn ) ) ),
                                    strict = True )
        b = NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg'
                           ).scatter.xsect( wl = WL )
        res[lbl] = float( np.abs( b - a ).mean() / a.mean() )
        print( f'Bragg cross section with the uij shapes of {lbl}: mean'
               f' |difference| {res[lbl]:.2%}' )
    return res

def site_table():
    # msd per site and direction of the proposed phonons against Schweiss
    # et al. 1994 (a,b mean where tied).
    r = json.loads( ( out( f'mlip_{produce.proposed}' ) / 'phonons.json' )
                    .read_text() )
    for t in SCHWEISS_T:
        print( f'Sites {t}K, phonons / Schweiss (esd), 1e-4 Aa^2: '
               + '; '.join(
            f'{s} {k} {1e4 * v[0]:.0f}/{1e4 * v[1]:.0f}({1e4 * v[2]:.0f})'
            for s, d in validate.site_compare( r, t ).items()
            for k, v in d.items() ) )

def oxygen():
    # The chain O occupancy 0.91 against the full site: Bragg and total
    # cross sections per formula unit.
    a = NC.load( f'{out( fn )};temp=293.15K' )
    b = NC.load( f'{out( produce.fn_o691 )};temp=293.15K' )
    na, nb = 13, 12.91
    ba = NC.load( f'{out( fn )};temp=293.15K;comp=bragg' ).scatter.xsect(
        wl = WL ) * na
    bb = NC.load( f'{out( produce.fn_o691 )};temp=293.15K;comp=bragg'
                  ).scatter.xsect( wl = WL ) * nb
    res = { 'bragg_mean' : float( np.abs( bb - ba ).mean() / ba.mean() ) }
    for wl in ( 1.0, 1.8, 4.0 ):
        res[f'total_{wl:g}'] = float( compare.total_xs( b, [ wl ] )[0] * nb
                                      / ( compare.total_xs( a, [ wl ] )[0]
                                          * na ) - 1 )
    res['bragg_free'] = float( np.mean( bb - ba ) / np.mean(
        [ compare.total_xs( a, [ x ] )[0] * na for x in WL ] ) )
    print( 'Chain O occupancy 0.91 against 1, per formula unit: Bragg mean'
           f' |difference| {res["bragg_mean"]:.2%}, total at 1, 1.8, 4Aa '
           + ', '.join( f'{res[f"total_{w:g}"]:+.2%}' for w in ( 1, 1.8, 4 ) )
           + f', Bragg difference / total {res["bragg_free"]:+.2%}' )
    return res

def per_site():
    # One VDOS per site against one per element: msd per site at 296K and
    # Bragg and total cross sections.
    info = NC.createInfo( f'{out( produce.fn_sites )};temp=296K' )
    m = { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }
    a = NC.load( f'{out( fn )};temp=293.15K;comp=bragg' ).scatter.xsect(
        wl = WL )
    b = NC.load( f'{out( produce.fn_sites )};temp=293.15K;comp=bragg'
                 ).scatter.xsect( wl = WL )
    ta = compare.total_xs( NC.load( f'{out( fn )};temp=293.15K' ), WL )
    tb = compare.total_xs( NC.load( f'{out( produce.fn_sites )};temp=293.15K'
                                    ), WL )
    res = { 'msd' : m, 'bragg' : float( ( b - a ).mean() / a.mean() ),
            'total' : float( np.abs( tb - ta ).max() / ta.mean() ) }
    print( f'Per-site VDOS: msd 296K {m}, Bragg mean difference '
           f'{res["bragg"]:+.2%}, total max |difference| {res["total"]:.2%}' )
    return res

def curves():
    return [ ( lbl, { e : compare.full_vdos( f, e ) for e in ELEMENTS } )
             for lbl, f in files() ]

def measured_msd():
    out_ = [ ( compare.measured( f'Schweiss et al. 1994, neutron, {t}K' ), t,
               element_ueq( schweiss()[t] ) ) for t in SCHWEISS_T ]
    for lbl, t, probe, s in uij_sets()[1:]:
        if t:
            out_.append( ( compare.measured( f'{lbl}, {probe}' ), t,
                           element_ueq( s ) ) )
    return out_

def cv_fu( f, T, oxygen = 6.9 ):
    # Cv per formula unit YBa2Cu3O<oxygen> of a data file.
    vd = { e : compare.full_vdos( f, e ) for e in ELEMENTS }
    n = { 'Y' : 1, 'Ba' : 2, 'Cu' : 3, 'O' : oxygen }
    return np.array( [ sum( k * compare.cv( *vd[e], t )
                            for e, k in n.items() ) for t in T ] )

def cp_dev( f, lo, hi, g = 0.0 ):
    ts, cp = robie()
    m = ( ts >= lo ) & ( ts <= hi )
    return float( ( cv_fu( f, ts[m] ) / ( cp[m] - g * ts[m] ) - 1 ).mean() )

def plot_cp():
    T, cp = robie()
    plt = plots.plt()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    t = np.linspace( 5, 335, 331 )
    axs[0].plot( T, cp, 'ko', ms = 3, mfc = 'none', label = compare.measured(
        'Robie and Hemingway 1994, Cp of YBa2Cu3O6.9' ) )
    axs[0].fill_between( T, cp - GAMMA[0] * T, cp - GAMMA[1] * T,
                         color = '0.85', label = 'Cp - gamma T, gamma 0.027'
                         ' to 0.030 J/(K^2 mol) (Junod et al. 1987)' )
    for ( lbl, f ), st in zip( files(), compare.styles(
            [ lb for lb, _ in files() ] ), strict = True ):
        axs[0].plot( t, cv_fu( f, t ), label = lbl + ' (O6.9)', **st )
        axs[1].plot( T, 100 * ( cv_fu( f, T ) / cp - 1 ), **st )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].fill_between( T, 100 * ( cp / ( cp - GAMMA[0] * T ) - 1 ),
                         100 * ( cp / ( cp - GAMMA[1] * T ) - 1 ),
                         color = '0.85' )
    axs[0].set_ylabel( 'Heat capacity [J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].set_ylim( -10, 20 )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 335 )
    axs[1].set_title( 'Grey: where Cv would equal Cp - gamma T', loc = 'left',
                      fontsize = 8 )
    plots.save( fig, 'heatcapacity.svg' )

def exfor_check():
    # EXFOR 13731002 (per Cu atom, 1/3 of the formula unit) against the
    # data file at 293.15K below the first resonances.
    E, v, *_ = compare.exfor( '13731002' )
    m = NC.load( f'{out( fn )};temp=293.15K' )
    sel = ( E >= 6 ) & ( E <= 40 )
    nc = ( m.scatter.xsect( ekin = E[sel] ) + m.absorption.xsect(
        ekin = E[sel] ) ) * 13 / 3
    r = float( np.median( v[sel] ) / nc.mean() - 1 )
    res = { 'median' : float( np.median( v[sel] ) ), 'ncrystal' :
            float( nc.mean() ), 'excess' : r, 'n' : int( sel.sum() ),
            'emin' : float( E.min() ), 'emax' : float( E.max() ),
            'excess_fu' : float( 3 * ( np.median( v[sel] ) - nc.mean() ) ) }
    print( f'EXFOR 13731002, 6-40 eV ({res["n"]} points): median '
           f'{res["median"]:.2f} b per Cu, data file {res["ncrystal"]:.2f} b,'
           f' {r:+.1%} ({res["excess_fu"]:.1f} b per formula unit); H free'
           f' scattering {NC.atomDB( "H" ).freeScatteringXS():.2f} b' )
    plt = plots.plt()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    ax.plot( E, v, '.', ms = 1, color = 'k', label = compare.measured(
        'EXFOR 13731002 (Mook et al. 1990), per Cu' ) )
    e = np.geomspace( 1e-3, 2e5, 400 )
    ax.plot( e, ( m.scatter.xsect( ekin = e ) + m.absorption.xsect(
        ekin = e ) ) * 13 / 3, '-', color = 'C0', label = compare.proposed(
            'data file, 293.15K, times 13/3' ) )
    ax.set_xscale( 'log' )
    ax.set_yscale( 'log' )
    ax.set_ylim( 5, 500 )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Total cross section [barn per Cu]' )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs_exfor.svg' )
    return res

def summary():
    out_ = {}
    for lbl, f in files():
        msd = { t : review.msd_at( f, t ) for t in ( 296, 90, 45, 293.15 ) }
        meas = { t : element_ueq( schweiss()[t] ) for t in SCHWEISS_T }
        S = 13 * compare.entropy_file( f, [ 298.15 ] )[0]
        cv = cv_fu( f, [ 50, 100, 300 ], 7 )
        out_[lbl] = { 'msd' : msd, 'S' : S, 'cv' : cv, 'vs' : {
            t : { e : msd[t][e] / meas[t][e] - 1 for e in ELEMENTS }
            for t in SCHWEISS_T },
                      'cp' : { k : cp_dev( f, *k ) for k in (
                          ( 100, 300 ), ( 20, 50 ), ( 200, 330 ) ) },
                      'cpg' : [ cp_dev( f, 100, 300, g ) for g in GAMMA ] }
        print( f'{lbl}: msd 293.15K ' + ' '.join(
            f'{msd[293.15][e]:.5f}' for e in ELEMENTS ) + ', 45K ' + ' '.join(
                f'{msd[45][e]:.5f}' for e in ELEMENTS )
               + f', S(298.15K) {S:.1f} J/(K mol), Cv(50,100,300K) O7 '
               + ' '.join( f'{x:.4g}' for x in cv ) )
        for t in SCHWEISS_T:
            print( f'   against Schweiss et al. {t}K: ' + ', '.join(
                f'{e} {out_[lbl]["vs"][t][e]:+.1%}' for e in ELEMENTS ) )
        print( '   Cv(O6.9)/Cp - 1: ' + ', '.join(
            f'{k[0]}-{k[1]}K {v:+.1%}' for k, v in out_[lbl]['cp'].items() )
               + '; 100-300K with gamma ' + ' to '.join(
                   f'{x:+.1%}' for x in out_[lbl]['cpg'] ) )
    return out_

# ncrystal-datalib.

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

SCHWEISS = ref( [ 'P.Schweiss', 'W.Reichardt', 'M.Braden', 'G.Collin',
                  'G.Heger', 'H.Claus', 'A.Erb' ], 'Static and dynamic'
                ' displacements in RBa2Cu3O7-delta (R=Y, Ho; delta=0.05, 0.5):'
                ' A neutron-diffraction study on single crystals',
                'Physical Review B 49 (1994) 1387-1396', 1994,
                '10.1103/PhysRevB.49.1387' )
WILLIAMS = ref( [ 'A.Williams', 'G.H.Kwei', 'R.B.Von Dreele', 'A.C.Larson',
                  'I.D.Raistrick', 'D.L.Bish' ], 'Joint x-ray and neutron'
                ' refinement of the structure of superconducting'
                ' YBa2Cu3O7-x: Precision structure, anisotropic thermal'
                ' parameters, strain, and cation disorder', 'Physical Review'
                ' B 37 (1988) 7960-7962', 1988, '10.1103/PhysRevB.37.7960' )
BOHNEN = ref( [ 'K.-P.Bohnen', 'R.Heid', 'M.Krauss' ], 'Phonon dispersion'
              ' and electron-phonon interaction for YBa2Cu3O7 from'
              ' first-principles calculations', 'Europhysics Letters 64'
              ' (2003) 104-110', 2003, '10.1209/epl/i2003-00143-x' )
ROBIE = ref( [ 'R.A.Robie', 'B.S.Hemingway' ], 'Heat capacities of'
             ' synthetic grossular (Ca3Al2Si2O12), macro-crystals of magnesite'
             ' ((Mg0.991Fe0.005Mn0.001)CO3), high-temperature superconductors'
             ' YBa2Cu3O6+x and BiCaSrCu2O6+x, and type 321 stainless steel',
             'U.S. Geological Survey Open-File Report 94-223', 1994,
             '10.3133/ofr94223' )
OWN = { 'authors' : [ 'NCrystal developers' ], 'title' : 'Phonons of'
        ' YBa2Cu3O7 from the machine-learned potential MACE-OMAT-0, for'
        f' {fn}', 'publication' : 'ncrystal-dataprep (materials/'
        f'{fn.removesuffix( ".ncmat" )})', 'year' : 2026,
        'url' : 'https://github.com/tkittel/ncrystal-dataprep/blob/HEAD/'
        f'materials/{fn.removesuffix( ".ncmat" )}/README.md#own-calculation' }

TWIN = ( 'The crystal is twinned (domains with a and b exchanged), so U11 and'
         ' U22 are refined as one value for Y, Ba, Cu1, Cu2 and the apical O4'
         ' (given as both U11 and U22), and the plane O2 and O3 as one site'
         ' with displacements along and across the Cu-O bond (given as U11'
         ' and U22 of O2 at (1/2,0,z), whose bond is along a).' )

def schweiss_origin( what ):
    return ( f'{what} from neutron diffraction on a twinned single crystal'
             ' of YBa2Cu3O6.98 (crystal 1) at 296, 90 and 45 K, Table II of'
             f' the publication. {TWIN} Includes static displacements, which'
             ' the publication finds in the a,b plane for the chain O1, the'
             ' apical O4, Ba and Cu1.' )

def export_msd():
    u = { t : element_ueq( schweiss()[t] ) for t in SCHWEISS_T }
    w = element_ueq( uij_sets()[1][3] )
    for el in ELEMENTS:
        ss = [ k for k in mult if k.rstrip( '1234' ) == el ]
        avg = ( f' Mean of the Ueq of {", ".join( ss )}, weighted by'
                ' multiplicity.' if len( ss ) > 1 else '' )
        T = sorted( SCHWEISS_T )
        compare.export_literature(
            f'schweiss1994_ybco_{el.lower()}', SCHWEISS, schweiss_origin(
                f'Mean squared displacement (Ueq) of {el} in YBa2Cu3O7' )
            + avg, 'msd', [ { 'temperatures_K' : [ float( t ) for t in T ],
                              'msd_AA2' : [ round( u[t][el], 5 )
                                            for t in T ] } ] )
        compare.export_literature(
            f'williams1988_ybco_{el.lower()}', WILLIAMS, f'Mean squared'
            f' displacement (Ueq) of {el} in YBa2Cu3O6.91 from a joint'
            ' refinement of neutron and X-ray powder diffraction at 297 K, as'
            ' in COD 1000030.' + avg + ' Its U33 are two to three times those'
            ' of the single crystals of Schweiss et al. 1994.', 'msd',
            [ { 'temperatures_K' : [ 297.0 ],
                'msd_AA2' : [ round( w[el], 5 ) ] } ] )

UIJ_SITES = ( 'Ba', 'Cu1', 'Cu2', 'O1', 'O2', 'O4' )
SITE_NAMES = { 'Ba' : 'Ba', 'Cu1' : 'the chain Cu1', 'Cu2' : 'the plane Cu2',
               'O1' : 'the chain O1', 'O2' : 'the plane O2',
               'O4' : 'the apical O4' }

def export_uij():
    m, e = schweiss(), schweiss_esd()
    T = sorted( SCHWEISS_T )
    for s in UIJ_SITES:
        compare.export_literature(
            f'schweiss1994_ybco_uij_{s.lower()}', SCHWEISS, schweiss_origin(
                f'Anisotropic displacements of {SITE_NAMES[s]} at'
                f' ({", ".join( f"{x:g}" for x in produce.sites[s] )}) in'
                ' YBa2Cu3O7' ), 'uij',
            [ { 'site' : s.rstrip( '1234' ),
                'position' : [ float( x ) for x in produce.sites[s] ],
                'component' : c, 'temperatures_K' : [ float( t ) for t in T ],
                'uij_AA2' : [ m[t][s][i] for t in T ],
                'uij_err_AA2' : [ e[t][s][i] for t in T ] }
              for i, c in enumerate( ( 'U11', 'U22', 'U33' ) ) ] )

def thin( v ):
    return [ *v[:-1:2], v[-1] ]

ODD_ORIGIN = ( ' Table III of the publication names the modes polarised'
               ' along b B3u and those along a B2u, the reverse of the usual'
               ' setting of D2h (B3u like x, B2u like y, B1u like z), in'
               ' which the labels are given: with the labels as printed'
               ' the calculated modes of the potentials differ from the DFT'
               ' modes of the publication by about 40% on average, swapped by'
               ' 5 to 9%.' )

def export_modes():
    # Zone-centre modes as tabulated by Bohnen et al. 2003: measured
    # (Raman, neutron, infrared) and their DFT.
    conv = { **validate.RAMAN_IRREP, **validate.ODD_IRREP }
    series = [ { 'direction' : 'Gamma', 'method' : 'Raman',
                 'branch' : f'{conv[r["irrep"]]} {r["label"]}',
                 'xi' : [ 0.0 ], 'energy_meV' : [ round( r['raman'][0], 3 ) ],
                 'energy_err_meV' : [ round( r['raman'][1], 3 ) ] }
               for r in raman() ]
    for r in odd():
        for k, mth in ( ( 'neutron', 'neutron' ), ( 'ir', 'IR' ) ):
            if r[k]:
                series.append( { 'direction' : 'Gamma', 'method' : mth,
                                 'branch' : f'{conv[r["irrep"]]} {r["label"]}',
                                 'xi' : [ 0.0 ],
                                 'energy_meV' : [ r[k][0] ] } )
    compare.export_literature(
        'bohnen2003_ybco_measured', BOHNEN, 'Zone-centre phonon energies of'
        ' YBa2Cu3O7 measured by Raman spectroscopy (even modes, Table II of'
        ' the publication), and by inelastic neutron scattering and infrared'
        ' spectroscopy (odd modes, Table III), as tabulated with references'
        ' to the measurements, labelled by the representation and the'
        ' dominant character of the eigenvector as published. Where Table II'
        ' gives a range of Raman values, the energy is its midpoint and the'
        ' uncertainty its half width.' + ODD_ORIGIN, 'dispersion', series )
    compare.export_literature(
        'bohnen2003_ybco_dft', BOHNEN, 'Zone-centre phonon energies of'
        ' YBa2Cu3O7 calculated with density functional theory (LDA, mixed'
        ' basis pseudopotentials) at the relaxed cell (165.6 Aa^3, 4% below'
        ' the measured one), Tables II and III of the publication, labelled'
        ' as published.' + ODD_ORIGIN, 'dispersion',
        [ { 'direction' : 'Gamma', 'branch' : f'{conv[r["irrep"]]}'
            f' {r["label"]}', 'xi' : [ 0.0 ], 'energy_meV' : [ r['dft'] ] }
          for r in [ *raman(), *odd() ] ], calculated = True )
    ids = {}
    cj = json.loads( ( matutils.subdir( 'output' ) / 'candidates.json' )
                     .read_text() )['models']
    for m in produce.others:
        ident = f'ncrystal_dataprep_{m.replace( "-", "" )}_ybco'
        ids[m] = ident
        rows = { ( x['irrep'], x['label'] ) : x['calc']
                 for x in cj[m]['mode_rows'] }
        compare.export_literature(
            ident, OWN | { 'title' : 'Phonons of YBa2Cu3O7 from the'
                           f' machine-learned potential {labels[m]}, for'
                           f' the candidate data file {cand( m ).name}' },
            'Zone-centre phonon energies of YBa2Cu3O7 calculated with phonopy'
            f' from the machine-learned potential {labels[m]} (positions'
            ' relaxed in the cell of COD 1000030, 4x4x1 supercell), the'
            ' calculation behind the VDOS of that candidate data file, for'
            ' the modes tabulated by Bohnen et al. 2003.', 'dispersion',
            [ { 'direction' : 'Gamma', 'branch' : f'{ir} {lb}',
                'xi' : [ 0.0 ], 'energy_meV' : [ round( v, 2 ) ] }
              for ( ir, lb ), v in rows.items() ],
            calculated = True, terms = 'Apache-2.0',
            stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )
    return ids

def export_dispersion():
    r = json.loads( ( out( f'mlip_{produce.proposed}' ) / 'phonons.json' )
                    .read_text() )
    b = r['bands']
    compare.export_literature(
        'ncrystal_dataprep_maceomat_ybco', OWN, 'Phonon branches of YBa2Cu3O7'
        ' calculated with phonopy from the machine-learned potential'
        ' MACE-OMAT-0 (positions relaxed in the cell of COD 1000030, 4x4x2'
        ' supercell), the calculation behind the VDOS of the data file,'
        ' along (xi,0,0) (Gamma-X), (0,xi,0) (Gamma-Y) and (0,0,xi)'
        ' (Gamma-Z), xi in steps of 0.04 to 0.48 and 0.5, one series per'
        ' branch, followed through crossings by the overlap of the'
        ' eigenvectors at neighbouring wave vectors. No longitudinal optical'
        ' splitting (no Born charges, the material is a metal). How it was'
        ' done: the section Own calculation of the reference.', 'dispersion',
        [ { 'direction' : dn, 'xi' : thin( d['xi'] ),
            'frequency_THz' : [ round( x, 2 ) for x in thin( f ) ] }
          for dn, d in b.items() for f in d['branches'] ],
        calculated = True, terms = 'Apache-2.0',
        stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )
    return max( d['max_second_difference'] for d in b.values() )

def export_cp():
    T, cp = robie()
    compare.export_literature(
        'robie1994_ybco', ROBIE, 'Heat capacity Cp of a sintered ceramic of'
        ' nominal composition YBa2Cu3O6.9 from 8 to 331 K, per mol of'
        ' YBa2Cu3O6.9 (664.594 g), adiabatic calorimetry, Table 7 of the'
        ' report (the points across the transitions, given as enthalpy'
        ' increments, left out). Tc 88.0 K, from which the authors judge the'
        ' composition closer to YBa2Cu3O6.8. Stated uncertainty 0.2% above'
        ' 25 K and about 10% at 10 K.', 'heat_capacity',
        [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp } ] )

def pc( x, d = 0 ):
    return f'{100 * x:+.{d}f}%'

def texts( sm, st ):
    p = sm[files()[0][0]]
    r = json.loads( ( out( f'mlip_{produce.proposed}' ) / 'phonons.json' )
                    .read_text() )
    site_msd = { s : sum( v['uii_T']['296'] ) / 3
                 for s, v in r['sites'].items() }
    lo = min( v for s, v in site_msd.items() if s.startswith( 'O' ) )
    hi = max( v for s, v in site_msd.items() if s.startswith( 'O' ) )
    o_msd = p['msd'][296]['O']
    dft = validate.stats( validate.bohnen_dft(), ( 'raman', 'neutron', 'ir' ) )
    b3u = next( x for x in validate.zone_centre( r['gamma_modes'] )[0]
                if x['irrep'] == 'B3u' and x['label'] == 'O(1)'
                and x['kind'] == 'neutron' )
    cands = { m : sm[compare.candidate( labels[m] )] for m in produce.others }
    msd_comment = {}
    for e in ELEMENTS:
        msd_comment[e] = (
            'Neutron diffraction on a twinned single crystal of YBa2Cu3O6.98'
            ' (Schweiss et al. 1994), and the powder refinement of Williams'
            ' et al. 1988 (on request, its U33 are two to three times those'
            f' of the single crystals). {fn} is'
            f' {pc( p["vs"][296][e], 1 )}, {pc( p["vs"][90][e], 1 )} and'
            f' {pc( p["vs"][45][e], 1 )} from Schweiss et al. at 296, 90 and'
            ' 45 K. The measured values hold static displacements, which the'
            ' harmonic phonons do not have.' )
    msd_comment['Cu'] += ( ' The chain Cu1 has in-plane displacements above'
                           ' the calculated ones by about the same amount at'
                           ' all temperatures, the plane Cu2 not.' )
    msd_comment['Ba'] += ( ' Ba and Cu1 have in-plane displacements above'
                           ' the calculated ones by about the same amount at'
                           ' all temperatures (zigzag of the chains, Schweiss'
                           ' et al.).' )
    msd_comment['O'] += (
        f' The four O sites share one curve: the phonons give {lo:.4f} to'
        f' {hi:.4f} Aa^2 at 296 K for the plane, apical and chain sites.'
        ' The chain O1 (split position, Schweiss et al.) and apical O4 have'
        ' in-plane displacements far above the calculated ones at all'
        ' temperatures.' )
    r = json.loads( ( out( f'mlip_{produce.proposed}' ) / 'phonons.json' )
                    .read_text() )
    se = { str( t ) : { s : { k : v[1] - v[0] for k, v in d.items() }
                        for s, d in validate.site_compare( r, t ).items() }
           for t in SCHWEISS_T }
    sc = validate.site_compare( r, 296 )
    def ex( s, k ):
        return ', '.join( f'{1e4 * se[str( t )][s][k]:.0f}'
                          for t in SCHWEISS_T )
    uij_comment = {
        'Ba' : 'U11 and U22 refined as one value (twinning). The measured'
        f' in-plane values exceed the phonons (per site) by {ex( "Ba", "ab" )}'
        ' x 1e-4 Aa^2 at 296, 90 and 45 K, nearly constant: static'
        ' displacements. Along c the phonons agree.',
        'Cu1' : 'U11 and U22 refined as one value (twinning). The measured'
        ' in-plane values exceed the phonons (per site) by'
        f' {ex( "Cu1", "ab" )} x 1e-4 Aa^2 at 296, 90 and 45 K: static'
        ' displacements (zigzag of the chains).',
        'Cu2' : 'U11 and U22 refined as one value (twinning). The plane Cu2'
        ' is the site best described by the phonons in the a,b plane. Along c'
        ' the phonons (per site) are'
        f' {pc( sc["Cu2"]["c"][0] / sc["Cu2"]["c"][1] - 1 )} from the'
        ' measured value at 296 K.',
        'O1' : 'The chain O1 at (0,1/2,0), with an occupancy of 0.986 in this'
        ' crystal. Its curves are scaled to the msd of all O, while its own'
        f' phonon msd is {site_msd["O1"]:.4f} Aa^2 at 296 K against'
        f' {o_msd:.4f} for O: so they'
        ' are far below the measured values. The measured U11 exceeds the'
        f' phonons of the site by {ex( "O1", "a" )} x 1e-4 Aa^2 at 296, 90'
        ' and 45 K: Schweiss et al. read it as a split site, shifted by'
        ' 0.074(10) Aa along a.',
        'O2' : 'The plane O2 and O3 were refined as one site (twinning), with'
        ' displacements along (given as U11) and across (U22) the Cu-O bond.'
        ' The plane O are close to the phonons at 296 K, with some static'
        ' part at 90 and 45 K.',
        'O4' : 'The apical O4 at (0,0,z). U11 and U22 refined as one value'
        ' (twinning). The measured in-plane values exceed the phonons (per'
        f' site) by {ex( "O4", "ab" )} x 1e-4 Aa^2 at 296, 90 and 45 K, static'
        ' (possibly anharmonic) according to Schweiss et al. Along c the'
        ' phonons agree.' }
    for s in uij_comment:
        uij_comment[s] += (
            ' The curves have the shape of the phonon displacements of the'
            ' site at 293 K, scaled to the msd of the element.' )
    vdos_reason = ( 'No measured partial or total phonon spectrum in a'
                    ' table was found: inelastic neutron data of YBa2Cu3O7'
                    ' are published as figures of the neutron-weighted'
                    ' spectrum.' )
    vdos_comment = ( 'Harmonic phonons of the machine-learned potential'
                     ' MACE-OMAT-0 at the measured cell (4x4x2 supercell).'
                     ' The candidates of other potentials differ most in the'
                     ' lowest modes (Ba, Cu1 and the chain O).' )
    disp_comment = (
        'Zone-centre modes as tabulated by Bohnen et al. 2003: Raman (even'
        ' modes), and neutron and infrared (odd modes), against the branches'
        ' of the calculation behind the phonon spectra of'
        f' {fn} (MACE-OMAT-0, no longitudinal optical splitting). Gamma-X,'
        ' Gamma-Y and Gamma-Z are along a, b and c. The labels are the'
        ' representation (D2h: B3u and B2g along a, B2u and B3g along b,'
        ' B1u and Ag along c) and the dominant character. Assigned by the'
        ' character of the eigenvectors (not in order of energy), the 46'
        f' calculated modes are {pc( st["mean"], 1 )} from the measured'
        f' ones on average ({100 * st["abs"]:.1f}% mean absolute difference),'
        f' the DFT of Bohnen et al. {pc( dft["mean"], 1 )} and'
        f' {100 * dft["abs"]:.1f}%. The largest misfit is the B3u chain O1'
        f' mode, {b3u["measured"]:.1f} meV measured and {b3u["calc"]:.1f}'
        ' calculated (the Cu1 mode below it mixes with it). The modes of the'
        ' candidate potentials and the DFT are shown on request.' )
    datafiles = ''.join( f"""
[[datafile]]
file = "{cand( m ).name}"
label = "{labels[m]}"
reason = "{reason( m, cands[m] )}"
extra = true
""" for m in produce.others )
    cp_comment = (
        'Measured on a sintered ceramic of nominal composition YBa2Cu3O6.9'
        ' (Robie and Hemingway 1994, per formula unit, divided by its 12.9'
        ' atoms). The curves are per atom of YBa2Cu3O7. From 100 to 300 K'
        f' the proposed curve is {pc( p["cp"][( 100, 300 )], 1 )} from the'
        ' measured values on average, and'
        f' {" to ".join( pc( x, 1 ) for x in p["cpg"] )} with the'
        ' electronic heat capacity of the metal subtracted (gamma 9 to 10'
        ' mJ/(K^2 mol Cu), estimated by Junod et al. 1987 from the jump at'
        ' Tc and the BCS ratio). No thermal'
        ' expansion term is estimated, as no measurement of it was found:'
        ' Cv must be below Cp - gamma T by that term. Below Tc = 88 K the'
        ' electronic part is that of a superconductor, smaller than gamma T.'
        ' The jump at Tc and the anomalies near 58 and 68 K that the authors'
        ' found are not phonons. From 20 to 50 K the proposed curve is'
        f' {pc( p["cp"][( 20, 50 )], 1 )} from the measured values, the'
        ' candidates ' + ', '.join(
            f'{pc( cands[m]["cp"][( 20, 50 )], 1 )} ({labels[m]})'
            for m in produce.others ) + '.' )
    gamma_reason = 'https://doi.org/10.7567/JJAPS.26S3.1119'
    return ( msd_comment, uij_comment, vdos_reason, vdos_comment, disp_comment,
             datafiles, cp_comment, gamma_reason )

def reason( m, s ):
    v = json.loads( ( matutils.subdir( 'output' ) / 'candidates.json' )
                    .read_text() )['models'][m]['modes']['all']
    return ( f'Phonons of the potential {labels[m]}: zone-centre modes'
             f' {pc( v["mean"], 1 )} on average ({100 * v["abs"]:.1f}% mean'
             ' absolute difference), heat capacity from 20 to 50 K'
             f' {pc( s["cp"][( 20, 50 )], 1 )} and from 100 to 300 K'
             f' {pc( s["cp"][( 100, 300 )], 1 )} from the measured one, msd'
             ' at 296 K of Y, Ba, Cu, O ' + ', '.join(
                 pc( s['vs'][296][e] ) for e in ELEMENTS )
             + ' from Schweiss et al. 1994.' )

def msd_data( ident, e, extra ):
    x = '\nextra = true' if extra else ''
    return f'''
[[plot.data]]
literature = "{ident}_{e.lower()}"
element = "{e}"{x}
'''

CAND_BRANCH = ( 'Each tabulated mode matched to the calculated mode of its'
                ' representation with the largest share of the named sites'
                ' in its eigenvector, along the axis of the representation'
                ' (the assignment with the largest summed share).' )
DFT_BRANCH = ( 'The labels of Tables II and III of the publication, which'
               ' give the calculated and measured modes side by side.' )

def datalib( d2, sm, st ):
    ( msd_comment, uij_comment, vdos_reason, vdos_comment, disp_comment,
      datafiles, cp_comment, gamma_reason ) = texts( sm, st )
    msd_plots = '\n'.join( f"""
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = "{msd_comment[e]}"
xmin = 5
xmax = 400
{msd_data( 'schweiss1994_ybco', e, False )}\
{msd_data( 'williams1988_ybco', e, True )}"""
                           for e in ELEMENTS )
    uij_plots = '\n'.join( f"""
[[plot]]
kind = "uij"
title = "anisotropic displacements of {SITE_NAMES[s]}"
cfg = [""]
comment = "{uij_comment[s]}"
xmin = 5
xmax = 400

[[plot.data]]
literature = "schweiss1994_ybco_uij_{s.lower()}"
""" for s in UIJ_SITES )
    line_reason = ( 'Branches at steps of 0.04 in xi, followed through'
                    ' crossings by the overlap of the eigenvectors: the'
                    ' largest second difference along a branch is'
                    f' {d2:.2f} THz, and the curves were checked by eye.' )
    ids = export_modes()
    export_cp()
    modes = ''.join( f"""
[[plot.data]]
literature = "{ids[m]}"
note = "{labels[m]}"
extra = true
branch_reason = "{CAND_BRANCH}"
""" for m in produce.others )
    text = f"""# Validation of {fn}: measured
# displacements, zone-centre phonon energies and heat capacity.
{datafiles}{msd_plots}{uij_plots}
[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "{vdos_reason}"
comment = "{vdos_comment}"

[[plot]]
kind = "dispersion"
title = "zone-centre modes"
directions = ["Gamma-X", "Gamma-Y", "Gamma-Z"]
comment = "{disp_comment}"

[[plot.data]]
literature = "bohnen2003_ybco_measured"

[[plot.data]]
literature = "ncrystal_dataprep_maceomat_ybco"
line = true
line_reason = "{line_reason}"
vdos_of_cfg = ""

[[plot.data]]
literature = "bohnen2003_ybco_dft"
extra = true
branch_reason = "{DFT_BRANCH}"
{modes}
[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "{cp_comment}"
xmin = 5
xmax = 340

[[plot.data]]
literature = "robie1994_ybco"
divide_by = 12.9
gamma = [{GAMMA[0]}, {GAMMA[1]}]
gamma_reference = "{gamma_reason}"

"""
    compare.export_validation( fn, text )
    for m in produce.others:
        compare.export_datafile( cand( m ).name )

def main():
    review.plot_structures( structures(), 0, name, wl = WL )
    dnouij = check_uij()
    shapes = uij_shapes()
    site_table()
    st_ = static_bragg()
    ox = oxygen()
    ps = per_site()
    review.plot_vdos( curves(), fractions, 0.09 )
    review.plot_msd( files(), list( ELEMENTS ), measured_msd(), tmax = 400 )
    review.plot_xs( [ ( fn, out( fn ), '-' ) ], ( 293.15, 45 ) )
    xs = exfor_check()
    plot_cp()
    sm = summary()
    r = json.loads( ( out( f'mlip_{produce.proposed}' ) / 'phonons.json' )
                    .read_text() )
    st = validate.stats( validate.zone_centre( r['gamma_modes'] )[0],
                         ( 'raman', 'neutron', 'ir' ) )
    ( matutils.subdir( 'output' ) / 'plots.json' ).write_text( json.dumps( {
        'static' : { t : { k : v for k, v in d.items() if k != 'curves' }
                     for t, d in st_.items() },
        'oxygen' : ox, 'per_site' : ps, 'exfor' : xs,
        'bragg_without_uij' : dnouij, 'uij_shapes' : shapes },
                    indent = 1 ) + '\n' )
    export_msd()
    export_uij()
    datalib( export_dispersion(), sm, st )

if __name__ == '__main__':
    main()
