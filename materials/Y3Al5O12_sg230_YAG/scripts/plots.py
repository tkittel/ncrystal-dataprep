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
# with and without uij, VDOS curves (of the file of NCrystal 4.4.6 and of
# phonondb, proposed), msd against the measured displacements, heat
# capacity against Nikitov et al. 2024 (read off their figures) and Sagi
# and Hayun 2016, and total cross sections of the file of NCrystal 4.4.6,
# that of results/ and the proposed one. Also a check of the uij
# orientation with independent structure factors, and the files for
# ncrystal-datalib, for the proposed file as the data file: validation
# plots, the displacements of Dobrzycki et al. 2004 and the heat
# capacities.

import json

import NCrystal as NC
import numpy as np
import produce
from phonons import a
from produce import fn, site_list

from ncdataprep import compare, matutils, plots

elements = ( 'Y', 'Al', 'O' )
fractions = { 'Y' : 3 / 20, 'Al' : 5 / 20, 'O' : 12 / 20 }
# Ueq (Aa^2) at 293K of Dobrzycki et al. 2004 (COD 4312142, 4312143), per
# element (Al: 2 on 16a, 3 on 24d):
measured = { 'COD 4312142' : { 'Y' : 0.00365, 'Al' : ( 2 * 0.0030 + 3 * 0.0011 )
                               / 5, 'O' : 0.0036 },
             'COD 4312143' : { 'Y' : 0.00514, 'Al' : ( 2 * 0.0042 + 3 * 0.0023 )
                               / 5, 'O' : 0.0048 } }

# Labels of the VDOS curves (see compare.old).
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic)' )
PROP = compare.proposed( 'phonondb mp-3050 (PBEsol)' )

def files():
    # The file of NCrystal 4.4.6, that of results/ (uij added, its VDOS
    # curves) and the proposed one (VDOS of phonondb).
    return ( ( 'NCrystal 4.4.6', matutils.subdir( 'input' ) / fn ),
             ( 'results/ (uij added, VDOS of NCrystal 4.4.6)',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed (VDOS of phonondb)',
               matutils.subdir( 'output' ) / fn ) )

def vdos_files():
    # The VDOS candidates, with the structure and uij of results/.
    f = files()
    return ( ( OLD, f[1][1] ), ( PROP, f[2][1] ) )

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
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = 230 )
    c.set_atomsites( site_list( with_uij = False ) )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    structs = [ ( 'results/ (uij added)', new, '-' ),
                ( 'NCrystal 4.4.6', load( inp / fn, ';comp=bragg' ), '--' ),
                ( 'COD 2003066 (Nakatsuka et al. 1999)',
                  cif( 'cod_2003066.cif' ), ':' ),
                ( 'COD 4312142 (Dobrzycki et al. 2004, a=11.990)',
                  cif( 'cod_4312142.cif' ), '--' ),
                ( 'COD 4312143 (Dobrzycki et al. 2004, a=12.0003)',
                  cif( 'cod_4312143.cif' ), '--' ),
                ( 'COD 1529037 (Yoder and Keith 1950)',
                  cif( 'cod_1529037.cif' ), '-.' ),
                ( 'mp-3050 (DFT)', cif( 'mp-3050.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[2][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i != 2:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to COD '
                   f'2003066 {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'Y3Al5O12 at 293.15 K, structures compared '
                      '(dynamics of the file of results/)' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to COD 2003066 [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )

def plot_uij( plt ):
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    xs = without_uij().scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'results/ (uij of phonondb)' )
    axs[0].plot( wl, xs, lw = 1, label = 'no uij (isotropic)' )
    axs[1].plot( wl, xs - ref, lw = 1, color = 'C1' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'Y3Al5O12 at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'Difference to results/ [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )
    print( 'Bragg cross section without uij: mean |difference| to the file'
           f' of results/ {np.abs( xs - ref ).mean() / ref.mean():.2%}'
           ' (0.5-7Aa)' )

def check_uij():
    # Structure factors of the file of results/ against an independent sum
    # over the listed sites and uij (operations of Ia-3d of spglib, hall
    # number 530), also with the off-diagonal uij of O negated (to show that
    # the check is sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, ( x, y, z ), u ) for el, x, y, z, u in site_list() ]
    flip = [ ( el, p, u[:3] + [ -v for v in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 530, dcutoff = 0.8 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.8Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    n = len( elements )
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    so, sp = compare.styles( [ OLD, PROP ] )
    for ax, e in zip( axs, elements, strict = True ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, label = OLD, **so )
        ax.plot( 1e3 * E, ph[e] / 1e3, label = f'{PROP}, retrieved'
                 ' 2026-12-13', **sp )
        ax.set_title( e, loc = 'left' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 115 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 1500, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in vdos_files() }
    ph = phonondb()['elements']
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), st in zip( msd.items(), compare.styles( msd ),
                                   strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl, **st )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'ks', ms = 4,
                 label = 'phonondb (phonopy)' )
        for ( lbl, d ), mk in zip( measured.items(), ( 'C2o', 'C3^' ),
                                   strict = True ):
            ax.plot( [ 293 ], [ d[e] ], mk, ms = 4, label = f'{lbl} (Ueq)' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1500 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Total cross sections of the file of NCrystal 4.4.6, that of results/
    # and the proposed one, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '--', '-', ':' ),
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

# Heat capacity of a single crystal of pure Y3Al5O12 measured by Nikitov et
# al. 2024 (relaxation calorimetry, PPMS), read off their figures (input/,
# see the headers of the files): C (J/(K mol Y3Al5O12)) of Fig. 3 (3 to 11
# K) and C/T^3 of Fig. 4 (12 to 67 K). They give no uncertainty. That of the
# digitisation is about 0.0002 J/(K mol) in Fig. 3 and 1% in Fig. 4.
NIKITOV = 'Nikitov et al. 2024'
SAGI = 'Sagi and Hayun 2016'
# Temperatures (K) of the comparisons in the README (points of the figures):
nikitov_at = ( 4.28, 6.45, 8.75, 10.74, 14.63, 19.84, 29.84, 40.52, 54.99,
               67.41 )
nikitov_ranges = ( ( 3, 6 ), ( 6, 12 ), ( 12, 20 ), ( 20, 30 ), ( 30, 45 ),
                   ( 45, 70 ) )

def read_points( name ):
    # The columns of a CSV file of input/ (after the comments and the line
    # of column names).
    lines = [ x for x in ( matutils.subdir( 'input' ) / name )
              .read_text().splitlines() if x and not x.startswith( '#' ) ]
    return np.array( [ [ float( v ) for v in x.split( ',' ) ]
                       for x in lines[1:] ] ).T

def nikitov():
    # T (K), C (J/(K mol Y3Al5O12)) and the uncertainty of the digitisation
    # of Nikitov et al. 2024: Fig. 3, then Fig. 4.
    t3, c3 = read_points( 'nikitov2024_fig3.csv' )
    t4, r4 = read_points( 'nikitov2024_fig4.csv' )
    c4 = 1e-4 * r4 * t4**3
    return ( np.concatenate( ( t3, t4 ) ), np.concatenate( ( c3, c4 ) ),
             np.concatenate( ( np.full_like( c3, 0.0002 ), 0.01 * c4 ) ) )

def sagi( n = 2, tmax = 1700 ):
    # Data set n of the ThermoML file of Sagi and Hayun 2016 (1: sample
    # noted "high temperature treatment", 2: "treated with oxygen"): T (K),
    # Cp and its expanded uncertainty (J/(K mol Y3Al5O12)), up to tmax.
    d = json.loads( ( matutils.subdir( 'input' )
                      / 'sagi2016_thermoml.json' ).read_text() )
    p = d['PureOrMixtureData'][n-1]
    assert p['nPureOrMixtureDataNumber'] == n
    out = np.array( [ ( v['VariableValue'][0]['nVarValue'],
                        v['PropertyValue'][0]['nPropValue'],
                        v['PropertyValue'][0]['CombinedUncertainty']
                        ['nCombExpandUncertValue'] )
                      for v in p['NumValues'] ] ).T
    return out[:, out[0] <= tmax]

def cv_mol( f, T ):
    # Harmonic Cv per mol of Y3Al5O12 (20 atoms) of a data file.
    return 20 * compare.cv_file( f, np.asarray( T, dtype = float ) )

def debye_t3( c_over_t3 ):
    # Debye temperature (K) of C/T^3 (J/(K^4 mol Y3Al5O12)) for T -> 0.
    return ( 12 * np.pi**4 / 5 * compare.R * 20 / c_over_t3 )**( 1 / 3 )

def plot_heat_capacity( plt ):
    # Cv/T^3 of the VDOS curves against C/T^3 of Nikitov et al. 2024, and
    # Cv/Cp-1 at their points (band: the uncertainty of the digitisation)
    # and at those of Sagi and Hayun 2016 up to 300 K (with their
    # uncertainty), per mol of Y3Al5O12.
    T, C, u = nikitov()
    Ts, Cs, us = sagi( tmax = 300 )
    Tc = np.linspace( 2, 75, 300 )
    labels = [ lbl for lbl, _ in vdos_files() ]
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ),
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( vdos_files(), compare.styles( labels ),
                               strict = True ):
        axs[0].plot( Tc, 1e4 * cv_mol( f, Tc ) / Tc**3, label = f'Cv, {lbl}',
                     **st )
        axs[1].plot( T, 100 * ( cv_mol( f, T ) / C - 1 ), marker = 'o',
                     ms = 2.5, label = lbl, **st )
        axs[1].errorbar( Ts, 100 * ( cv_mol( f, Ts ) / Cs - 1 ),
                         100 * us / Cs, fmt = 's', ms = 4, mfc = 'none',
                         color = st['color'] )
    meas = compare.measured( f'{NIKITOV} (read off Figs. 3 and 4)' )
    axs[0].errorbar( T, 1e4 * C / T**3, 1e4 * u / T**3, fmt = 'o', ms = 3,
                     label = f'C, {meas}', **compare.style( meas ) )
    axs[1].fill_between( T, -100 * u / C, 100 * u / C, color = '0.85',
                         label = f'digitisation uncertainty of {NIKITOV}' )
    axs[1].plot( [], [], 's', ms = 4, mfc = 'none', color = 'k', label = (
        f'against {SAGI} (DSC, uncertainty 95%)' ) )
    axs[0].set_xlim( 0, 75 )
    axs[0].set_ylim( 0, 2.6 )
    axs[0].set_ylabel( 'C / T^3 [1e-4 J/(K^4 mol Y3Al5O12)]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xticks( [ 3, 5, 10, 20, 50, 100, 300 ],
                       [ '3', '5', '10', '20', '50', '100', '300' ] )
    axs[1].set_xlim( 2.5, 400 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / C - 1 [%]' )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'heatcapacity.svg' )

def heat_capacity_numbers():
    # Cv/C-1 of the VDOS curves against Nikitov et al. 2024 at the points
    # of nikitov_at and on average over nikitov_ranges, against Sagi and
    # Hayun 2016 at 298 K, and the Debye temperatures for T -> 0, printed.
    t, c, u = nikitov()
    ts, cs, us = sagi( tmax = 300 )
    at = [ int( np.argmin( abs( t - x ) ) ) for x in nikitov_at ]
    lo = ( t > 6 ) & ( t < 12 )
    print( f'{NIKITOV}: Debye temperature from the mean C/T^3 of 6 to 12 K'
           f' {debye_t3( np.mean( c[lo] / t[lo]**3 ) ):.0f} K' )
    for lbl, f in vdos_files():
        r = cv_mol( f, t ) / c - 1
        print( f'{lbl}, Cv/C-1 against {NIKITOV}: ' + ', '.join(
            f'{t[i]:g} K {100 * r[i]:+.1f}% (digitisation'
            f' {100 * u[i] / c[i]:.1f}%)' for i in at ) )
        print( '  mean over the points: ' + ', '.join(
            f'{a:g}-{b:g} K {100 * r[( t >= a ) & ( t < b )].mean():+.1f}%'
            for a, b in nikitov_ranges ) )
        print( f'  Debye temperature for T -> 0'
               f' {debye_t3( cv_mol( f, [ 2.0 ] )[0] / 8 ):.0f} K; against'
               f' {SAGI}: ' + ', '.join(
                   f'{x:g} K Cv {cv:.1f}, Cp {cp:g}({e:g}),'
                   f' {100 * ( cv / cp - 1 ):+.1f}%' for x, cv, cp, e in zip(
                       ts, cv_mol( f, ts ), cs, us, strict = True ) ) )

# The two refinements of pure YAG of Dobrzycki et al. 2004 (X-ray, single
# crystals at 293K), by CIF file, with the IDs of their data sets.
refinements = { 'cod_4312142.cif' : 'dobrzycki2004_yag_cod4312142',
                'cod_4312143.cif' : 'dobrzycki2004_yag_cod4312143' }
# The sites of the CIF files (labels) and of the data file (index in
# produce.site_list), and the components of their uij which symmetry leaves
# independent.
cif_sites = { 'Y1' : ( 0, ( 'U11', 'U22', 'U23' ) ),
              'Al1' : ( 1, ( 'U11', 'U12' ) ),
              'Al2' : ( 2, ( 'U11', 'U22' ) ),
              'O1' : ( 3, ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' ) ) }
components = ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def num( text ):
    # Value and uncertainty (None if not given) of a CIF number, e.g.
    # 0.0031(2).
    v, _, e = text.partition( '(' )
    if not e:
        return float( v ), None
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), float( f'{e.rstrip( ")" )}e-{d}' )

def cif_loop( name, first ):
    # The rows of the loop of a CIF file in input/ which starts with the
    # field first, as dicts of texts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    i = lines.index( first )
    prefix = first.rsplit( '_', 1 )[0] + '_'
    cols = []
    while lines[i].startswith( '_' ):
        cols.append( lines[i].removeprefix( prefix ) )
        i += 1
    rows = []
    while i < len( lines ) and lines[i].strip() and lines[i] != 'loop_':
        rows.append( dict( zip( cols, lines[i].split(), strict = True ) ) )
        i += 1
    return rows

def refinement( name ):
    # {label: (position, Ueq text, {component: text})} of a CIF file.
    pos = { r['label'] : ( [ num( r[f'fract_{c}'] )[0] for c in 'xyz' ],
                           r['U_iso_or_equiv'] )
            for r in cif_loop( name, '_atom_site_label' ) }
    return { r['label'] : ( *pos[r['label']],
                            { c : r[f'U_{c[1:]}'] for c in components } )
             for r in cif_loop( name, '_atom_site_aniso_label' ) }

def tensor( u ):
    return np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                       [ u[4], u[5], u[2] ] ] )

def image( p0, p ):
    # The position of the orbit of p0 (data file, Ia-3d, hall number 530)
    # nearest to p, in [0,1), and the rotation which takes p0 there.
    import spglib
    sym = spglib.get_symmetry_from_database( 530 )
    best = min( ( ( ( R @ p0 + t ) % 1, R ) for R, t in zip(
        sym['rotations'], sym['translations'], strict = True ) ),
        key = lambda x: np.linalg.norm( ( x[0] - p + 0.5 ) % 1 - 0.5 ) )
    return [ round( float( x ), 4 ) % 1 for x in best[0] ], best[1]

def data_sites():
    # For each site of the CIF files: (element, position in the data file
    # nearest that of the CIF files, uij shape of the data file there).
    sl = produce.site_list()
    p = refinement( 'cod_4312143.cif' )
    out = {}
    for lbl, ( i, _ ) in cif_sites.items():
        el, *p0, u = sl[i]
        pos, R = image( np.asarray( p0 ), np.asarray( p[lbl][0] ) )
        U = R @ tensor( u ) @ R.T
        out[lbl] = ( el, pos, [ U[0, 0], U[1, 1], U[2, 2], U[0, 1],
                                U[0, 2], U[1, 2] ] )
    return out

def file_uij( f, el, u, t = 293.0 ):
    # The uij (by component) NCrystal makes from the shape u at temperature
    # t: scaled to the msd of the element (Ueq = msd, cubic cell).
    m = msd_at( f, t )[el]
    return dict( zip( components, np.asarray( u ) * m / ( sum( u[:3] ) / 3 ),
                      strict = True ) )

def zero_point():
    # The lowest msd of Al (at 1K) of the data files.
    return min( msd_at( f, 1 )['Al'] for _, f in files()[1:] )

def al_ueq( r ):
    # Ueq of Al averaged over its sites by multiplicity (16a 2, 24d 3), with
    # its uncertainty, or None if the value of a site is below the
    # zero-point motion.
    ( u1, e1 ), ( u2, e2 ) = ( num( r[lbl][1] ) for lbl in ( 'Al1', 'Al2' ) )
    if min( u1, u2 ) < zero_point():
        return None
    return ( 2 * u1 + 3 * u2 ) / 5, np.hypot( 2 * e1, 3 * e2 ) / 5

def ueqs():
    # {element: {CIF file: (Ueq, uncertainty)}}, without unphysical ones.
    out = { el : {} for el in elements }
    for name in refinements:
        r = refinement( name )
        out['Y'][name] = num( r['Y1'][1] )
        out['O'][name] = num( r['O1'][1] )
        if al_ueq( r ):
            out['Al'][name] = al_ueq( r )
    return out

def cod( name ):
    return 'COD ' + name.removeprefix( 'cod_' ).removesuffix( '.cif' )

def rel( x, y ):
    # x against y, as a signed percentage.
    v = round( 100 * ( x / y - 1 ) )
    return f'{v:+d}%' if v else '0%'

def validation():
    # The validation plots of ncrystal-datalib, for the proposed file (VDOS
    # of phonondb) as the data file.
    fo, f = ( f for _, f in files()[1:] )
    m, mo = msd_at( f, 293 ), msd_at( fo, 293 )
    ue = ueqs()
    r1, r2 = ( refinement( n ) for n in refinements )
    al1 = r1['Al2'][1]
    spread = [ num( r2[lbl][1] )[0] / num( r1[lbl][1] )[0] - 1
               for lbl in ( 'Y1', 'Al1', 'O1' ) ]
    def meas( el ):
        # (the values as printed in the CIF files, Al as averaged)
        lbl = { 'Y' : 'Y1', 'O' : 'O1' }.get( el )
        return ' and '.join(
            f'{cod( n )} ' + ( refinement( n )[lbl][1] if lbl else
                                f'{u:.5f}({round( 1e5 * e )})' )
            for n, ( u, e ) in ue[el].items() )
    def vs( mm, el ):
        return ' and '.join( rel( mm[el], u ) for u, _ in ue[el].values() )
    intro = ( 'Ueq from the anisotropic displacements of two X-ray'
              ' refinements of single crystals of pure YAG at 293 K'
              ' (Dobrzycki et al. 2004), whose Ueq differ by'
              f' {100 * min( spread ):.0f} to {100 * max( spread ):.0f}%'
              ' (Y, Al on 16a and O)' )
    msd_comment = {
        'Y' : f'{intro}: {meas( "Y" )} Aa^2 for Y.',
        'Al' : ( f'{intro}. The Ueq of Al are averaged over its sites by'
                 f' multiplicity (16a 2, 24d 3): {meas( "Al" )} Aa^2. COD'
                 f' 4312142 is left out, as its Ueq of Al on 24d, {al1}'
                 ' Aa^2, is below the zero-point motion of Al in the phonon'
                 f' spectra ({zero_point():.4f} Aa^2).' ),
        'O' : f'{intro}: {meas( "O" )} Aa^2 for O.' }
    for el in elements:
        msd_comment[el] += (
            f' The data file gives {m[el]:.5f} Aa^2 at 293 K'
            f' ({vs( m, el )}). Curves made with OCLIMAX from the 2018'
            ' version of phonondb, which are too soft at low energies (see'
            f' the heat capacity), give {mo[el]:.5f} ({vs( mo, el )}).' )
    t, c, _ = nikitov()
    at = [ int( np.argmin( abs( t - x ) ) ) for x in ( 10.74, 19.84, 40.52,
                                                       67.41 ) ]
    def over( ff ):
        r = cv_mol( ff, t ) / c - 1
        return ', '.join( f'{100 * r[i]:.0f}% at {t[i]:.0f} K' for i in at )
    lo = t < 6
    ratio = cv_mol( f, t[lo] ) / c[lo]
    ts, cs, us = sagi( tmax = 300 )
    cp_comment = (
        'Heat capacity of a single crystal of pure Y3Al5O12 (grown by the'
        ' Bridgman method) measured by relaxation calorimetry (PPMS) by'
        f' {NIKITOV}, read off Figs. 3 ({t[0]:.0f} to 11 K) and 4 (12 to'
        f' {t[-1]:.0f} K) of the publication by a script: no table of these'
        ' values was found. The uncertainty of the digitisation is about 1%'
        ' above 12 K and 1 to 5% from 6 down to 3 K, the publication gives'
        ' no uncertainty of the measurement. Above 67 K the curve of pure'
        ' YAG is hidden behind those of the other garnets of their Fig. 1.'
        ' At 298 and 300 K, Cp of sintered YAG measured by DSC by'
        f' {SAGI} (expanded uncertainty {100 * us[0] / cs[0]:.1f}%). The'
        ' harmonic Cv of the data file agrees on average with the measured'
        f' C from 3 to 6 K ({rel( ratio.mean(), 1 )}, the points scatter by'
        f' {100 * ratio.std() / ratio.mean():.0f}% there). Its Debye'
        ' temperature for T -> 0 is'
        f' {debye_t3( cv_mol( f, [ 2.0 ] )[0] / 8 ):.0f} K (measured about'
        f' {debye_t3( np.mean( ( c / t**3 )[( t > 6 ) & ( t < 12 )] ) ):.0f}'
        f' K). It is above the measured C by {over( f )}: its modes below'
        ' about 20 meV are too soft. Curves made with OCLIMAX from the 2018'
        f' version of phonondb are softer, above it by {over( fo )}. At 298 K'
        ' the Cv of the data file is'
        f' {rel( cv_mol( f, ts[:1] )[0], cs[0] )} from the Cp'
        f' of {SAGI}, within its uncertainty. Towards room temperature Cp'
        ' exceeds the harmonic Cv by thermal expansion, so the plot stops'
        ' there.' )
    sites = data_sites()
    where = { 'Al1' : ' on 16a', 'Al2' : ' on 24d' }
    def uij_text( lbls, comps = None ):
        # The uij of the curves and of the refinements at 293 K.
        cur, mes = [], { n : [] for n in refinements }
        for lbl in lbls:
            el, _, uu = sites[lbl]
            fu = file_uij( f, el, uu )
            cs = comps or cif_sites[lbl][1]
            at = where.get( lbl, '' )
            cur.append( ', '.join( f'{c} {fu[c]:.4f}' for c in cs )
                        + ' Aa^2' + at )
            for n in refinements:
                if not ( n == 'cod_4312142.cif' and lbl == 'Al2' ):
                    mes[n].append( ', '.join( refinement( n )[lbl][2][c]
                                              for c in cs ) + at )
        return ( 'At 293 K the curves give ' + '; '.join( cur ) + '. '
                 + '. '.join( f'{cod( n )} has ' + '; '.join( v )
                              for n, v in mes.items() if v ) + '.' )
    shape = ( 'The curves have the shape of the uij of the site in'
              f' {fn}, scaled to the mean squared displacement of its phonon'
              ' spectrum.' )
    xray = ( 'X-ray refinements of single crystals of pure YAG at 293 K'
             ' (Dobrzycki et al. 2004).' )
    o_at = ( 'The values are at the position ('
             + ', '.join( f'{x:g}' for x in sites['O1'][1] ) + ') of O, the'
             ' one nearest to that of the refinements.' )
    uij_plots = [
        ( 'Y', 'uij_y', f'{xray} {shape} By symmetry U33 = U22 and U12 ='
          f' U13 = 0. {uij_text( [ "Y1" ] )}', 9 ),
        ( 'Al', 'uij_al', f'{xray} {shape} By symmetry U22 = U33 = U11 and'
          ' U13 = U23 = U12 on 16a (0, 0, 0), and U33 = U22 and no'
          ' off-diagonal components on 24d (3/8, 0, 1/4). Al on 24d of COD'
          ' 4312142 is left out (below the zero-point motion).'
          f' {uij_text( [ "Al1", "Al2" ] )}', 10 ),
        ( 'O, diagonal', 'uij_o', f'{xray} {shape} {o_at}'
          f' {uij_text( [ "O1" ], components[:3] )}', 9 ),
        ( 'O, off-diagonal', 'uij_o_offdiag', f'{xray} {shape} {o_at}'
          f' {uij_text( [ "O1" ], components[3:] )}', 9 ) ]
    def data( suffix, extra = '' ):
        return ''.join( f'[[plot.data]]\nliterature = "{i}_{suffix}"\n'
                        f'{extra}\n' for n, i in refinements.items()
                        if suffix != 'al' or n in ue['Al'] )
    out = f'''\
# Validation of {fn} against the heat capacity of a
# single crystal (read off figures) and of a sintered sample, and the
# displacements (msd and uij) of Y, Al and O from X-ray diffraction on
# single crystals.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 2
xmax = 310

[[plot.data]]
literature = "nikitov2024_yag"
divide_by = 20
gamma = [0, 0]

[[plot.data]]
literature = "sagi2016_yag"
divide_by = 20
gamma = [0, 0]

'''
    for el in elements:
        element = f'element = "{el}"\n'
        out += f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment[el] )}
xmin = 5
xmax = 1000

{data( el.lower(), element )}'''
    max_reason = 'A curve for each component and a series for each refinement.'
    for title, suffix, comment, n in uij_plots:
        out += f'''\
[[plot]]
kind = "uij"
title = "anisotropic displacements of {title}"
cfg = [""]
comment = {q( comment )}
xmin = 5
xmax = 1000
max_shown = {n}
max_shown_reason = {q( max_reason )}

{data( suffix )}'''
    return out + '''\
[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of YAG was found."
'''

def datalib():
    # Files for ncrystal-datalib, for the proposed file as the data file:
    # validation plots, the heat capacities of Nikitov et al. 2024 and of
    # Sagi and Hayun 2016, and the displacements of Dobrzycki et al. 2004.
    compare.export_validation( fn, validation() )
    export_heat_capacity()
    ref = { 'authors' : [ 'L.Dobrzycki', 'E.Bulska', 'D.A.Pawlak',
                          'Z.Frukacz', 'K.Woźniak' ], 'title' : 'Structure'
            ' of YAG crystals doped/substituted with erbium and ytterbium',
            'publication' : 'Inorganic Chemistry 43 (2004) 7656-7664',
            'year' : 2004, 'doi' : '10.1021/ic049920z' }
    ue = ueqs()
    sites = data_sites()
    for name, ident in refinements.items():
        how = ( ' in pure Y3Al5O12 at 293 K, from X-ray diffraction (Mo Ka)'
                ' on a single crystal, refined with a correction for'
                f' extinction, as given in COD entry'
                f' {cod( name ).removeprefix( "COD " )}.' )
        for el in elements:
            if name not in ue[el]:
                continue
            u, e = ue[el][name]
            what = { 'Y' : 'Y', 'O' : 'O',
                     'Al' : 'Al, averaged over its sites 16a and 24d by'
                     ' multiplicity (2 and 3)' }[el]
            compare.export_literature(
                f'{ident}_{el.lower()}', ref, 'Mean squared displacement'
                f' (Ueq) of {what}' + how, 'msd',
                [ { 'temperatures_K' : [ 293.0 ],
                    'msd_AA2' : [ round( u, 6 ) ],
                    'msd_err_AA2' : [ round( e, 6 ) ] } ] )
        r = refinement( name )
        def series( lbls, comps = None, r = r ):
            out = []
            for lbl in lbls:
                el, pos, _ = sites[lbl]
                for c in comps or cif_sites[lbl][1]:
                    v, e = num( r[lbl][2][c] )
                    out.append( { 'site' : el, 'position' : pos,
                                  'component' : c,
                                  'temperatures_K' : [ 293.0 ],
                                  'uij_AA2' : [ v ],
                                  **( { 'uij_err_AA2' : [ e ] } if e
                                      else {} ) } )
            return out
        al = [ 'Al1' ] + ( [ 'Al2' ] if name in ue['Al'] else [] )
        for suffix, what, s in (
                ( 'uij_y', 'U11, U22 (= U33) and U23 of Y',
                  series( [ 'Y1' ] ) ),
                ( 'uij_al', 'U11 and U12 of Al on 16a' + (
                    ', and U11 and U22 of Al on 24d' if len( al ) > 1 else
                    f' (those of Al on 24d, Ueq {r["Al2"][1]} Aa^2, are'
                    ' below the zero-point motion and left out)' ),
                  series( al ) ),
                ( 'uij_o', 'U11, U22 and U33 of O',
                  series( [ 'O1' ], components[:3] ) ),
                ( 'uij_o_offdiag', 'U12, U13 and U23 of O',
                  series( [ 'O1' ], components[3:] ) ) ):
            compare.export_literature(
                f'{ident}_{suffix}', ref, f'Anisotropic displacements {what}'
                + how + ' The position is that of the site in'
                f' {fn} nearest to that of the refinement.', 'uij', s )

def export_heat_capacity():
    t, c, _ = nikitov()
    compare.export_literature(
        'nikitov2024_yag', { 'authors' : [ 'S.A.Nikitov', 'A.V.Taranov',
                                           'E.N.Khazanov', 'E.V.Charnaya',
                                           'M.V.Likholetova',
                                           'E.V.Shevchenko' ],
                             'title' : 'Heat capacity and features of the'
                             ' phonon spectrum of single crystals of solid'
                             ' solutions of yttrium-lutetium aluminum'
                             ' garnets', 'publication' : 'Acoustical'
                             ' Physics 70 (2024) 259-263', 'year' : 2024,
                             'doi' : '10.1134/S1063771024601559' },
        'Heat capacity of a single crystal of pure Y3Al5O12 (x = 0, grown by'
        ' the Bridgman method, a plate 0.3 mm thick) per mol of Y3Al5O12,'
        ' measured by relaxation calorimetry (PPMS). Read off the figures of'
        ' the publication (open access, CC BY 4.0), which gives no table: C'
        f' from {t[0]:g} to 10.74 K from the lower panel of Fig. 3, and C/T^3'
        f' from 11.93 to {t[-1]:g} K from Fig. 4, multiplied by T^3. The'
        ' uncertainty of the digitisation is about 1% from Fig. 4 and 0.0002'
        ' J/(K mol) from Fig. 3 (1% at 6 K, 5% at 3 K). The publication gives'
        ' no uncertainty of the measurement.', 'heat_capacity',
        [ { 'temperatures_K' : t, 'cp_J_per_K_mol' : [
            float( f'{x:.4g}' ) for x in c ] } ],
        stated_at = ( 'https://link.springer.com/article/10.1134/'
                      'S1063771024601559' ),
        internal_note = 'Digitised by a script from the raster images of the'
        ' figures in the PDF (marker centres, axes from the vector tick marks'
        ' of the pages), see input/nikitov2024_fig3.csv and'
        ' input/nikitov2024_fig4.csv of the Y3Al5O12_sg230_YAG material.' )
    ts, cs, us = sagi()
    compare.export_literature(
        'sagi2016_yag', { 'authors' : [ 'S.Sagi', 'S.Hayun' ],
                          'title' : 'High-temperature heat capacity of'
                          ' SPS-processed Y3Al5O12 (YAG) and Nd:YAG',
                          'publication' : 'The Journal of Chemical'
                          ' Thermodynamics 93 (2016) 123-126', 'year' : 2016,
                          'doi' : '10.1016/j.jct.2015.09.035' },
        'Heat capacity Cp per mol of Y3Al5O12 of a sample made by spark'
        ' plasma sintering (99.995%, purity stated by the supplier) and'
        ' treated in oxygen, measured by differential scanning calorimetry'
        ' from 298 to 1600 K, from the ThermoML file of the publication in'
        ' the ThermoML archive of NIST TRC (https://trc.nist.gov/ThermoML/'
        '10.1016/j.jct.2015.09.035.json, data set 2): smoothed values of a'
        ' fit, with the expanded uncertainties evaluated there.',
        'heat_capacity', [ { 'temperatures_K' : ts, 'cp_J_per_K_mol' : cs,
                             'cp_err_J_per_K_mol' : us } ],
        stated_at = 'https://www.nist.gov/open/license' )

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
                                             for v in s['axes'] ) )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_uij( plt )
    check_uij()
    plot_vdos( plt )
    plot_msd( plt )
    plot_xs( plt )
    plot_heat_capacity( plt )
    heat_capacity_numbers()
    datalib()
    summary()

if __name__ == '__main__':
    main()
