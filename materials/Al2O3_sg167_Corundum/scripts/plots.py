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

# Plots for the README: Bragg cross sections of the structures compared, VDOS
# curves, heat capacity against Ditmars et al. (1982), Dai et al. (2016) and
# NIST-JANAF, entropy
# against Furukawa et al. (1956), msd against the X-ray displacements, phonon
# dispersion against Schober et al. (1993), neutron-weighted DOS against
# Loong (1999), total cross sections against EXFOR. Also a check of the uij
# with independent structure factors, and the files for ncrystal-datalib.

import functools
import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fractions
from scipy.interpolate import CubicSpline

from ncdataprep import compare, matutils, plots, review

elements = ( 'Al', 'O' )
OLD = compare.old( 'Lodziana and Parlinski 2003, Fig. 5' )
NEW = compare.proposed( 'phonondb mp-1143 (PBEsol)' )
MP = compare.candidate( 'Materials Project mp-1143 (pheasy)' )
DFPT = compare.candidate( 'own DFPT (LDA)' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
fn_dfpt = fn.replace( '.ncmat', '_dfpt.ncmat' )
# U12 of O in COD 9007498 and 9007496 is U11/2, where the site symmetry
# (and the printed U11, U22) give U22/2 (see README.md): fixed here.
cod_u12 = { 'cod_9007498.cif' : ( '0.00146', '0.001625' ),
            'cod_9007496.cif' : ( '0.00163', '0.001705' ) }
cifs = ( ( 'COD 9007498 (Kirfel 1990, MULSF, U12 of O fixed)',
           'cod_9007498.cif' ),
         ( 'COD 9007496 (Lewis 1982, U12 of O fixed)', 'cod_9007496.cif' ),
         ( 'COD 2101056 (Maslen 1993, synchrotron)', 'cod_2101056.cif' ),
         ( 'COD 2300448 (powder mixture, 298K)', 'cod_2300448.cif' ),
         ( 'COD 9007634 (Ishizawa 1980, 300K)', 'cod_9007634.cif' ),
         ( 'COD 9008081 (Wyckoff)', 'cod_9008081.cif' ),
         ( 'mp-1143 (relaxed)', 'mp-1143.cif' ) )
# Ueq (Aa^2) of the measured uij (Kirfel and Eichhorn 1990, Table 6; Lewis
# et al. 1982, Table 3, room temperature taken as 293K):
ueq = ( ( 'Kirfel 1990, synchrotron (MUSY, Ueq)', 295,
          { 'Al' : 0.00243, 'O' : 0.00285 } ),
        ( 'Lewis 1982, Mo and Ag (Ueq)', 293,
          { 'Al' : 0.00285, 'O' : 0.00343 } ) )
# Rows of Ishizawa et al. (2006) used: 23C (after heating), 600 and 900C.
# Left out: 300C (called an artefact in the publication: the adhesive of the
# mount gave powder rings) and 1900C (quoted from Ishizawa et al. 1980).
ishizawa_used = ( 23, 600, 900 )

def ishizawa():
    # (T in K, {element: Uiso}) of the rows used of Ishizawa et al. (2006).
    out = []
    for line in inp( 'ishizawa2006_tables4-5.csv' ).read_text().splitlines():
        if line.startswith( ( '#', 'T_C' ) ):
            continue
        p = line.split( ',' )
        if int( p[0] ) in ishizawa_used:
            out.append( ( int( p[0] ) + 273.15, {
                'Al' : float( p[4].split( '(' )[0] ),
                'O' : float( p[11].split( '(' )[0] ) } ) )
    return out

def furukawa():
    # T, Cp and S (per mol of Al2O3) of Furukawa et al. (1956), Table 5.
    T, cp, _, S, _ = np.loadtxt( inp( 'furukawa1956_table5.csv' ),
                                 delimiter = ',', comments = '#',
                                 skiprows = 8, unpack = True )
    return T, cp, S

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ),
             ( NEW, out( fn ) ),
             ( MP, out( fn_mp ) ), ( DFPT, out( fn_dfpt ) ) )

def cif( f ):
    t = inp( f ).read_text()
    if f in cod_u12:
        old, new = cod_u12[f]
        lines = t.split( '\n' )
        i = next( i for i, x in enumerate( lines ) if x.startswith( 'O ' )
                  and len( x.split() ) == 7 and x.split()[4] == old )
        p = lines[i].split()
        p[4] = new
        lines[i] = ' '.join( p )
        t = '\n'.join( lines )
    return t

def structures():
    s = review.structures( matutils.subdir( 'results' ) / fn, inp( fn ),
                           'old file', [ ( lbl, cif( f ), None )
                                         for lbl, f in cifs ] )
    review.print_distances( s, ( ( 'Al', 'O', 6 ), ) )
    review.plot_structures( s, 2, 'Corundum' )

def check_uij():
    f = matutils.subdir( 'results' ) / fn
    def flip( el, u ):
        return list( u[:4] ) + [ -x for x in u[4:] ] if el == 'O' else u
    review.check_uij( f, produce.site_list(), produce.hall, flip,
                      'U13 and U23 of O negated' )

def plot_vdos():
    review.plot_vdos( [ ( lbl, { e : compare.full_vdos( f, e )
                                 for e in elements } )
                        for lbl, f in dyn() ], fractions, 0.115 )

def ditmars():
    return np.loadtxt( inp( 'ditmars1982_table2.csv' ), delimiter = ',',
                       comments = '#', skiprows = 8, unpack = True )

def dai():
    # Cp of sapphire measured by Dai et al. 2016 (data set 5 of the ThermoML
    # file), per mol of Al2O3: T (K), Cp and expanded uncertainty (95%).
    d = json.loads( inp( 'dai2016_thermoml.json' ).read_text() )
    p = next( p for p in d['PureOrMixtureData']
              if p['nPureOrMixtureDataNumber'] == 5 )
    return np.array( [ ( v['VariableValue'][0]['nVarValue'],
                         v['PropertyValue'][0]['nPropValue'],
                         v['PropertyValue'][0]['CombinedUncertainty']
                         ['nCombExpandUncertValue'] )
                       for v in p['NumValues'] ] ).T

def ditmars_cp( T ):
    # Cp of Ditmars et al. at T (10 to 1020K), interpolated as ln Cp against
    # ln T.
    t, cp = ditmars()
    return np.exp( CubicSpline( np.log( t ), np.log( cp ) )( np.log( T ) ) )

# Linear thermal expansion coefficients (1e-6/K) of alpha-Al2O3 at 293 and
# 300K, perpendicular (ab) and parallel (c) to the c axis: recommended
# values of G. K. White and R. B. Roberts, High Temp. High Press. 15 (1983)
# 321, as tabulated in the NIST Structural Ceramics Database (NIST SRD 30,
# https://doi.org/10.18434/T4F30D), citation Z00627.
white_T = ( 293, 300 )
white_ab = ( 5.06, 5.15 )
white_c = ( 5.80, 5.90 )

def cp_cv( T = 298.15 ):
    # Printed: (Cp - Cv)/Cv = T V alpha.c.alpha / Cp at T, which holds exactly
    # with the adiabatic elastic constants c (Tefft 1966 at 298.2K, Table 1)
    # and the measured Cp (Ditmars et al.), alpha from white_*, V from the
    # density of the proposed data file (Cv here: at constant strain).
    a = np.array( [ np.interp( T, white_T, white_ab ) ] * 2
                  + [ np.interp( T, white_T, white_c ), 0, 0, 0 ] ) * 1e-6
    C = stiffness( tefft()[0] )
    V = 101.9613e-3 / ( 1e3 * NC.createInfo( out( fn ) ).density )
    aca = a @ C @ a
    r = T * V * aca / ditmars_cp( T )
    print( f'Cp - Cv at {T:g}K: alpha_V {1e6 * a.sum():.2f}e-6/K (White and'
           f' Roberts 1983), alpha.c.alpha/alpha_V^2'
           f' {aca / a.sum()**2 / 1e9:.1f} GPa (Tefft 1966), V'
           f' {1e6 * V:.3f} cm^3/mol: (Cp-Cv)/Cv {100 * r:.2f}%, Cv/Cp-1'
           f' {-100 * r / ( 1 + r ):+.2f}%' )

def plot_heatcapacity():
    # Cv of the candidates against Cp of Ditmars et al. (per mol of atoms),
    # and Cv/Cp-1, from 10K, and below 10K against Cp of Dai et al. 2016,
    # with Dai et al. over Ditmars et al. Printed: Cv/Cp-1 and the share of
    # Al and O in Cv at a few temperatures.
    plt = plots.plt()
    T, cp = ditmars()
    cp = cp / 5
    td, cd, ud = dai()
    cd, ud = cd / 5, ud / 5
    lo = td < 10
    rd = cd[~lo] / ditmars_cp( td[~lo] ) * 5 - 1
    hi = ( td[~lo] > 26.5 ) & ( td[~lo] < 400 )
    print( f'Dai et al. 2016: uncertainty (95%) {100 * ( ud / cd ).min():.1f}'
           f' to {100 * ( ud / cd ).max():.1f}%; Cp/Ditmars-1'
           f' {100 * rd[~hi].min():+.1f} to {100 * rd[~hi].max():+.1f}% at'
           f' {td[~lo][~hi].min():g} to {td[~lo][~hi].max():g}K,'
           f' {100 * rd[hi].min():+.1f} to {100 * rd[hi].max():+.1f}% at'
           f' {td[~lo][hi].min():g} to {td[~lo][hi].max():g}K' )
    cp_cv()
    Tc = np.geomspace( 1.8, 1050, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = lbl, **st )
        r = compare.cv_file( f, T ) / cp - 1
        axs[1].plot( T, 100 * r, marker = 'o', ms = 2.5, **st )
        print( f'{lbl}: Cv/Cp-1 ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True )
            if t in ( 10, 20, 30, 50, 100, 150, 200, 298.15, 400, 600,
                      1000 ) ) )
        rl = compare.cv_file( f, td[lo] ) / cd[lo] - 1
        axs[1].plot( td[lo], 100 * rl, 'o', ms = 2.5, mfc = 'none',
                     color = st['color'] )
        print( f'  Cv/Cp-1 of Dai et al. below 10K '
               f'{100 * rl.min():+.1f} to {100 * rl.max():+.1f}%'
               f' (from {td[lo][1]:g}K {100 * rl[1:].min():+.1f} to'
               f' {100 * rl[1:].max():+.1f}%):', ', '.join(
                   f'{t:g}K {100 * x:+.1f}%' for t, x in zip(
                       td[lo], rl, strict = True ) ) )
        for t in ( 50, 100, 298.15 ):
            print( f'  {t:g}K, Cv per mol of atoms of each element: '
                   + ', '.join(
                f'{e} {compare.cv( *compare.full_vdos( f, e ), t ):.3f}'
                for e in elements ) )
    axs[0].plot( T, cp, 'ko', ms = 2.5, label = compare.measured(
        'Cp, Ditmars et al. 1982 (SRM 720)' ) )
    axs[0].plot( td, cd, 'ks', ms = 3, mfc = 'none', label = compare.measured(
        'Cp, Dai et al. 2016' ) )
    axs[1].plot( td[~lo], 100 * rd, 'kx', ms = 3, label = compare.measured(
        'Cp of Dai et al. 2016 over that of Ditmars et al. 1982' ) )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    # stated accuracy of the measurements (10% near 10K, 1% near 50K, 0.1%
    # from 100 to 350K):
    axs[1].fill_between( [ 10, 50, 100, 350 ], [ -10, -1, -0.1, -0.1 ],
                         [ 10, 1, 0.1, 0.1 ], color = '0.85', lw = 0 )
    # below 10K (open circles), against Dai et al., with their uncertainty:
    axs[1].fill_between( td[lo], -100 * ud[lo] / cd[lo],
                         100 * ud[lo] / cd[lo], color = '0.92', lw = 0 )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]\n(Cp of Dai et al. below 10K)' )
    axs[1].set_ylim( -35, 45 )
    axs[1].legend( frameon = False, fontsize = 7 )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 1.8, 1050 )
    plots.save( fig, 'heatcapacity.svg' )

def plot_thermo():
    review.plot_thermo( dyn(), 'Al-096', 5, 1500,
                        ( 100, 200, 298.15, 500, 1000, 1500 ) )

def plot_msd():
    ph = review.phonopy_results()['elements']
    meas = [ ( compare.measured( lbl ), t, u ) for lbl, t, u in ueq ] + [
        ( compare.measured( f'Ishizawa 2006, {t:.0f}K (Uiso)' ), t, u )
        for t, u in ishizawa() ]
    review.plot_msd( dyn(), elements, meas,
                     [ ( 'phonopy, phonondb force constants', 293,
                         { e : v['msd'] for e, v in ph.items() } ) ],
                     tmax = 1200 )
    for lbl, t, u in meas:
        print( f'{lbl}: ' + ', '.join(
            f'{e} {u[e]:.5f} ' + ' '.join(
                f'{v[e] / u[e] - 1:+.0%}' for v in
                ( review.msd_at( f, t ) for _, f in dyn() ) )
            for e in elements ) + ' (curves in the order of dyn() / measured'
               ' - 1)' )

# uij of O compared on the website: the independent components at the
# position of O listed in the data file.
uij_shown = ( 'U11', 'U22', 'U33', 'U23' )
uij_names = ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' )
# Ishizawa et al. (2006, Table 3) have O at x,0,1/4 with x = 0.69364 and Al
# at 0,0,z with z = 0.352, i.e. the structure of the data file shifted by
# (0,0,1/2), an operation of the normaliser of R-3c.
ishizawa_o_x = 0.69364

def esd( s, scale = 1.0 ):
    # Value and esd of a text like 0.00358(8), times scale.
    v, _, e = s.rstrip( ')' ).partition( '(' )
    d = len( v.partition( '.' )[2] )
    return scale * float( v ), scale * ( int( e ) * 10.0**-d if e else 0.0 )

def o_uij():
    # Measured uij of O (CIF convention, Aa^2) at the position given by each
    # source, the components not printed from the relations of the site
    # x,0,1/4 (U12 = U22/2, U23 = 2 U13): [(ident, label, position, origin
    # shift to the data file, [(T, uij, esd)])], esd of U11, U22, U33, U13.
    def full( u11, u22, u33, u13 = None, u23 = None ):
        # (uij, esd) from (value, esd) pairs.
        u13 = u13 or ( u23[0] / 2, u23[1] / 2 )
        p = ( u11, u22, u33, u13 )
        return ( u11[0], u22[0], u33[0], u22[0] / 2, u13[0], 2 * u13[0] ), \
            tuple( x[1] for x in p )
    lines = [ x for x in inp( 'lewis1982_table3.csv' ).read_text()
              .splitlines() if x.startswith( 'O,' ) ]
    p = lines[0].split( ',' )
    lewis = full( *( esd( x ) for x in p[2:5] ), u13 = esd( p[5] ) )
    r = next( x.split( ',' ) for x in inp( 'kirfel1990_table6.csv' )
              .read_text().splitlines() if x.startswith( 'MUSY,' ) )
    kirfel = full( *( esd( x, 1e-5 ) for x in r[5:8] ),
                   u23 = esd( r[8], 1e-5 ) )
    ish = []
    for line in inp( 'ishizawa2006_tables4-5.csv' ).read_text().splitlines():
        if line.startswith( ( '#', 'T_C' ) ):
            continue
        p = line.split( ',' )
        if int( p[0] ) in ishizawa_used:
            # (printed U12 and U13 agree with the relations within 1e-5)
            u, e = full( *( esd( x ) for x in p[5:8] ), u23 = esd( p[10] ) )
            assert abs( esd( p[8] )[0] - u[3] ) < 1.1e-5
            assert abs( esd( p[9] )[0] - u[4] ) < 1.1e-5
            ish.append( ( int( p[0] ) + 273.15, u, e ) )
    # (positions with the x of the data file, for the check of o_uij_shown)
    x = produce.sites['O'][0]
    assert abs( 1 - x - ishizawa_o_x ) < 1e-3
    return ( ( 'kirfel1990_al2o3_uij', 'Kirfel 1990, synchrotron (MUSY)',
               ( x, 0, 0.25 ), ( 0, 0, 0 ), [ ( 295.0, *kirfel ) ] ),
             ( 'lewis1982_al2o3_uij', 'Lewis 1982, Mo and Ag',
               ( x, 0, 0.25 ), ( 0, 0, 0 ), [ ( 293.0, *lewis ) ] ),
             ( 'ishizawa2006_al2o3_uij', 'Ishizawa 2006',
               ( 1 - x, 0, 0.25 ), ( 0, 0, 0.5 ), ish ) )

def sites_o( f, temp = 295 ):
    # uij (Aa^2, CIF convention) of O of a data file as NCrystal gives them,
    # at the position listed in the data file.
    i = NC.createInfo( f'{f};temp={temp}K' )
    s, = next( a for a in i.atominfos
               if a.atomData.displayLabel() == 'O' ).sites
    return tuple( move_op( s['position'], produce.sites['O'] ) @ s['uij'] )

def move_op( pos, target, shift = ( 0, 0, 0 ) ):
    # Linear map of uij (CIF convention) of a site at pos to target, a
    # position of the same orbit once the origin is shifted by shift, by the
    # operation of the space group of the data file which maps one to the
    # other.
    import spglib
    N = np.diag( np.linalg.norm( np.linalg.inv( review._lattice(
        produce.cell ) ), axis = 1 ) )
    Ni = np.linalg.inv( N )
    sym = spglib.get_symmetry_from_database( produce.hall )
    R = next( R for R, t in zip( sym['rotations'], sym['translations'],
                                 strict = True )
              for d in [ R @ np.asarray( pos ) + t + shift
                         - np.asarray( target ) ]
              if np.allclose( d - np.round( d ), 0, atol = 1e-6 ) )
    def tf( v ):
        U = np.array( [ [ v[0], v[3], v[4] ], [ v[3], v[1], v[5] ],
                        [ v[4], v[5], v[2] ] ] )
        S = Ni @ R @ N @ U @ N @ R.T @ Ni
        return np.array( [ S[0,0], S[1,1], S[2,2], S[0,1], S[0,2], S[1,2] ] )
    return np.array( [ tf( v ) for v in np.eye( 6 ) ] ).T

def moved( u, e, pos, target, shift ):
    # uij and esd of O at pos (esd of U11, U22, U33, U13 as in o_uij) moved
    # to target (as move_op).
    M = move_op( pos, target, shift )
    # (uij from U11, U22, U33, U13 at x,0,1/4)
    J = np.array( [ [ 1, 0, 0, 0 ], [ 0, 1, 0, 0 ], [ 0, 0, 1, 0 ],
                    [ 0, 0.5, 0, 0 ], [ 0, 0, 0, 1 ], [ 0, 0, 0, 2 ] ] )
    assert np.allclose( J @ np.asarray( u )[[ 0, 1, 2, 4 ]], u )
    return tuple( M @ u ), tuple( np.sqrt( ( M @ J )**2
                                           @ np.asarray( e )**2 ) )

@functools.cache
def o_uij_shown():
    # o_uij() moved to the position of O listed in the data file (no change
    # but for Ishizawa et al., unchanged too): (position, [(ident, label,
    # [(T, uij, esd)])]). Checked:
    # the relations of the site there, and the squared structure factors of
    # the moved uij in NCrystal against an independent sum with the uij at
    # the position of the source (also with U13 and U23 negated there, to
    # show that the check is sensitive to them).
    target = tuple( produce.sites['O'] )
    al = ( 'Al', produce.sites['Al'], review._isotropic_uij( out( fn ) ) )
    res = []
    for ident, lbl, pos, shift, rows in o_uij():
        mv = []
        for T, u, e in rows:
            m, me = moved( u, e, pos, target, shift )
            assert np.allclose( m, u, atol = 1e-12 )
            assert np.allclose( review._site_average(
                m, target, produce.cell, produce.hall, 12 ), m, atol = 1e-9 )
            o = f'  O {target[0]:g} {target[1]:g} {target[2]:g} uij ' + \
                ' '.join( f'{x:.8g}' for x in m )
            t = out( fn ).read_text().splitlines()
            k = next( i for i, x in enumerate( t ) if x.startswith( '  O ' ) )
            t[k] = o
            v = f'uijcheck_{ident}_{T:g}.ncmat'
            NC.registerInMemoryFileData( v, '\n'.join( t ) + '\n' )
            for txt, uu in ( ( 'as given', u ), ( 'U13, U23 negated',
                                                   ( *u[:4], -u[4], -u[5] ) ) ):
                dev, n = compare.check_uij( v, [ al, ( 'O', pos, uu ) ],
                                            produce.hall )
                print( f'uij check, {lbl} {T:g}K, {txt}: max deviation of F^2'
                       f' {dev:.1e} ({n} hkl)' )
            mv.append( ( T, m, me ) )
        res.append( ( ident, lbl, mv ) )
    return target, res

def plot_uij():
    # uij of O (at the position listed in the data file) of the candidates
    # against temperature, with the measured ones. Printed: the candidates
    # against the measurements at 295K, and the measurements against each
    # other.
    plt = plots.plt()
    target, meas = o_uij_shown()
    print( f'uij of O shown at {target}, components '
           + ', '.join( uij_shown ) )
    T = np.linspace( 5, 1200, 48 )
    idx = [ uij_names.index( c ) for c in uij_shown ]
    fig, axs = plt.subplots( 2, 2, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    axs = axs.flatten()
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        u = np.array( [ sites_o( f, t ) for t in T ] )
        for ax, k in zip( axs, idx, strict = True ):
            ax.plot( T, u[:, k], label = lbl if ax is axs[0] else None,
                     **st )
        u295 = sites_o( f )
        print( f'{lbl}: uij of O at 295K ' + ', '.join(
            f'{uij_names[k]} {u295[k]:.5f}' for k in idx ) )
        for _, ml, rows in meas:
            for t, m, _ in rows:
                c = sites_o( f, t )
                print( f'  / {ml} {t:g}K - 1: ' + ', '.join(
                    f'{uij_names[k]} {c[k] / m[k] - 1:+.0%}' for k in idx ) )
    for ( _, ml, rows ), mk in zip( meas, 'osd', strict = True ):
        for ax, k in zip( axs, idx, strict = True ):
            ax.errorbar( [ r[0] for r in rows ], [ r[1][k] for r in rows ],
                         yerr = [ r[2][k] for r in rows ], fmt = mk, ms = 4,
                         mfc = 'none', color = 'k', lw = 0.6, label =
                         compare.measured( ml ) if ax is axs[0] else None )
        print( f'{ml}: ' + '; '.join( f'{t:g}K ' + ', '.join(
            f'{uij_names[k]} {m[k]:.5f}({e[k]:.5f})' for k in idx )
            for t, m, e in rows ) )
    ref = meas[0][2][0][1]
    for _, ml, rows in meas[1:]:
        print( f'{ml} {rows[0][0]:g}K / Kirfel 1990 - 1: ' + ', '.join(
            f'{uij_names[k]} {rows[0][1][k] / ref[k] - 1:+.0%}'
            for k in idx ) )
    for _, ml, rows in meas:
        print( f'{ml}: U33/U11 ' + ', '.join(
            f'{t:g}K {m[2] / m[0]:.2f}' for t, m, _ in rows ) )
    for ax, c in zip( axs, uij_shown, strict = True ):
        ax.set_title( f'O {c}', loc = 'left' )
        ax.axhline( 0, color = 'k', lw = 0.5 )
        ax.set_xlim( 0, 1200 )
    for ax in axs[2:]:
        ax.set_xlabel( 'Temperature [K]' )
    for ax in axs[::2]:
        ax.set_ylabel( 'uij [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'uij.svg' )

def plot_entropy():
    # Harmonic entropy of the candidates against Furukawa et al. (1956), per
    # mol of atoms, and their ratio. Printed: the ratio and the mean change
    # of the phonon energies (dln E) the measured entropy implies
    # (compare.softening, meaningful from about 200K). NIST-JANAF as a check.
    plt = plots.plt()
    T, _, S = furukawa()
    S = S / 5
    sel = T >= 20
    Tj, _, Sj = compare.janaf( 'Al-096', tmin = 100, tmax = 1200 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        s = compare.entropy_file( f, T[sel] )
        axs[0].plot( T[sel], s, label = lbl, **st )
        r = s / S[sel] - 1
        axs[1].plot( T[sel], 100 * r, **st )
        c = { e : compare.full_vdos( f, e ) for e in elements }
        d = sum( fractions[e] * compare.softening(
            *c[e], T[sel], S[sel] ) for e in elements )
        print( f'{lbl}: S/S(Furukawa 1956)-1 and dlnE: ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}% {100 * y:+.1f}%'
            for t, x, y in zip( T[sel], r, d, strict = True )
            if t in ( 20, 30, 50, 100, 200, 298.16, 500, 800, 1000,
                      1200 ) ) )
    print( 'NIST-JANAF S / Furukawa 1956 S - 1: ' + ', '.join(
        f'{t:g}K {s / np.interp( t, T, 5 * S ) - 1:+.4f}'
        for t, s in zip( Tj, Sj, strict = True )
        if t in ( 100, 200, 298.15, 500, 1000, 1200 ) ) )
    axs[0].plot( T[sel], S[sel], 'ko', ms = 2, label = compare.measured(
        'Furukawa 1956 (calorimetry)' ) )
    axs[0].plot( Tj, Sj / 5, 'k+', ms = 4, label = 'NIST-JANAF (check)' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Entropy [J/(K mol atoms)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'S / S(Furukawa) - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( 20, 1200 )
    plots.save( fig, 'entropy.svg' )

def plot_loong():
    # Neutron-weighted DOS (compare.neutron_weighted, Gaussian FWHM 4 meV as
    # an assumed resolution) of the candidates against the generalized DOS
    # of Loong (1999, Fig. 7, digitised), each scaled to the area of the
    # data over the energies measured. Printed: mean energy over that range
    # and rms difference relative to the mean of the data.
    plt = plots.plt()
    E, g = np.loadtxt( inp( 'loong1999_fig7.csv' ), delimiter = ',',
                       comments = '#', skiprows = 12, unpack = True )
    Ef = np.linspace( 0, 130, 1301 )
    rng = ( Ef >= E.min() ) & ( Ef <= E.max() )
    area = np.trapezoid( g, E )
    mean = np.trapezoid( g * E, E ) / area
    print( f'Loong 1999: {len( E )} points, {E.min():.1f} to {E.max():.1f} '
           f'meV, mean energy {mean:.1f} meV' )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        c = { e : compare.full_vdos( f, e ) for e in elements }
        nw = compare.neutron_weighted( c, fractions, Ef, 4.0 )
        nw *= area / np.trapezoid( nw[rng], Ef[rng] )
        axs[0].plot( Ef, nw, label = lbl, **st )
        at = np.interp( E, Ef, nw )
        axs[1].plot( E, at - g, **{ **st, 'marker' : 'o', 'ms' : 2 } )
        m = np.trapezoid( nw[rng] * Ef[rng], Ef[rng] ) / area
        rms = np.sqrt( np.mean( ( at - g )**2 ) ) / np.mean( g )
        print( f'{lbl}: mean energy {m:.1f} meV ({m / mean - 1:+.1%}), rms '
               f'difference {rms:.0%} of the mean' )
    axs[0].plot( E, g, 'ko', ms = 2.5, mfc = 'none', label = compare.measured(
        'Loong 1999, 10K (digitised)' ) )
    axs[0].set_ylabel( 'Neutron-weighted DOS\n[arb. units]' )
    axs[0].set_ylim( 0, 1.6 * g.max() )
    axs[0].legend( frameon = False, fontsize = 6, loc = 'upper left' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Calculated - measured' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 130 )
    plots.save( fig, 'loong.svg' )

def plot_dispersion():
    # Calculated branches (xi in steps of 0.01, followed through crossings)
    # along the three directions against the frequencies measured at 20K
    # (Schober et al. 1993, Tables 5-11).
    plt = plots.plt()
    d = json.loads( out( 'phonons.json' ).read_text() )
    d['dfpt'] = json.loads( out( 'dfpt.json' ).read_text() )
    meas = d['phonondb']['schober']['rows']
    cands = ( ( NEW, 'phonondb' ), ( MP, 'mp' ), ( DFPT, 'dfpt' ) )
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 4.4 ), sharey = True,
                             layout = 'constrained' )
    for ax, ( name, tabs ) in zip( axs, dirs.items(), strict = True ):
        for ( lbl, key ), st in zip( cands, compare.styles(
                [ c[0] for c in cands ] ), strict = True ):
            b = d[key]['bands'][name]
            for i, f in enumerate( b['branches'] ):
                ax.plot( b['xi'], f, label = lbl if i == 0 else None,
                         **{ **st, 'lw' : 0.8 } )
        r = [ x for x in meas if x[0] in tabs ]
        ax.errorbar( [ x[2] for x in r ], [ x[4] for x in r ],
                     yerr = [ x[5] for x in r ], fmt = 'o', ms = 2.5,
                     mfc = 'none', color = 'k', lw = 0.6,
                     label = compare.measured( 'Schober 1993, 20K' ) )
        ax.set_title( name, loc = 'left' )
        ax.set_xlabel( 'xi (rhombohedral)' )
        ax.set_xlim( 0, 0.5 )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, 28 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    for _, key in cands:
        s = d[key]['schober']
        # optical: measured above 8.5 THz against the nearest mode. Acoustic:
        # weighted mean of measured/calculated, and chi^2/n about it.
        opt = np.array( [ r[6] / r[4] - 1 for r in s['rows'] if r[4] > 8.5 ] )
        ac = np.array( [ ( r[4] / r[7], r[5] / r[7] ) for r in s['rows']
                         if r[7] is not None ] )
        w = 1 / ac[:, 1]**2
        m = np.sum( w * ac[:, 0] ) / np.sum( w )
        chi2 = np.sum( w * ( ac[:, 0] - m )**2 ) / ( len( ac ) - 1 )
        print( f'{key}: optical (above 8.5 THz) {100 * opt.mean():+.1f}% (rms '
               f'{100 * np.sqrt( np.mean( opt**2 ) ):.1f}%, {len( opt )} '
               f'values), acoustic measured/calculated {m:.3f} +- '
               f'{np.sqrt( 1 / np.sum( w ) ):.3f} (chi^2/n {chi2:.2f})' )
        print( f'{key} against Schober 1993: nearest calculated frequency '
               f'{100 * s["nearest_mean_rel"]:+.1f}% (rms '
               f'{100 * s["nearest_rms_rel"]:.1f}%), acoustic branches '
               f'(xi 0.15-0.25) {100 * s["acoustic_mean_rel"]:+.1f}% '
               f'+- {100 * s["acoustic_sem_rel"]:.1f}% '
               f'({s["acoustic_n"]} values)' )
        for name, b in d[key]['bands'].items():
            print( f'{key} {name}: {len( b["branches"] )} branches of '
                   f'{len( b["xi"] )} points, largest step '
                   f'{b["max_step"]:.3f} THz, largest second difference '
                   f'{b["max_second_difference"]:.3f} THz (xi '
                   f'{b["xi_max_second_difference"]:.2f}), order changed at '
                   f'{b["reordered_steps"]} steps' )

phonondb_uuid = '085cd23e-52cd-43fa-8d44-27371dcc82d5'
# Tables of Schober et al. by direction.
dirs = { 'Gamma-Z' : ( 5, 6, 7 ), 'Gamma-A' : ( 8, 9 ),
         'Gamma-D' : ( 10, 11 ) }
# Labels of the representations of the acoustic modes along each direction
# (Table 2 of Schober et al.): polarised in the plane through the direction
# and the c axis (or along the direction, Gamma-Z: LA), and polarised along
# the 2-fold axis perpendicular to it (Gamma-Z: TA).
sound_reps = { 'Gamma-Z' : ( 'Lambda1', 'Lambda3' ),
               'Gamma-A' : ( 'Sigma1', 'Sigma2' ),
               'Gamma-D' : ( "Sigma'1", "Sigma'2" ) }
# Sign of s14 of Tefft (1966) in the axes of the data file (x along a, z
# along c): negative, as all calculations show, and as the slow TA measured
# by Schober et al. along Gamma-A and Gamma-D fits better
# (sound_velocities() prints both signs).
s14_sign = -1
# Wave vectors at xi = 1 along the directions of Schober et al., hexagonal
# indices (as direction_vectors on the website).
direction_vectors = { 'Gamma-Z' : ( 0, 0, 3 ), 'Gamma-A' : ( -1, 1, 1 ),
                      'Gamma-D' : ( 1, -1, 2 ) }

def tefft():
    # Elastic compliances (s11, s33, s44, s12, s13, s14 in 1e-12 m^2/N) and
    # their standard deviations, at 298.2K, from Tefft (1966, Table 1), whose
    # first row is printed as 273.2K but is at 25C (text p. 279).
    line = next( x for x in inp( 'tefft1966_table1.csv' ).read_text()
                 .splitlines() if x.startswith( '273.2,' ) )
    v = [ x.split( '±' ) for x in line.split( ',' )[1:] ]
    return ( np.array( [ float( a ) for a, _ in v ] ),
             np.array( [ float( b ) for _, b in v ] ) )

def stiffness( s ):
    # Elastic constants (Pa, 6x6 in Voigt notation, x along a, z along c) of
    # compliances s (as tefft()).
    s11, s33, s44, s12, s13, s14 = s * 1e-12
    S = np.array( [ [ s11, s12, s13, s14, 0, 0 ], [ s12, s11, s13, -s14, 0, 0 ],
                    [ s13, s13, s33, 0, 0, 0 ], [ s14, -s14, 0, s44, 0, 0 ],
                    [ 0, 0, 0, 0, s44, 2 * s14 ],
                    [ 0, 0, 0, 0, 2 * s14, 2 * ( s11 - s12 ) ] ] )
    return np.linalg.inv( S )

def christoffel( s, n, rho ):
    # Phase velocities (m/s, ascending) and polarisations (columns) of plane
    # waves along n (cartesian, x along a, z along c) from compliances s (as
    # tefft(), s14 as in these axes) and density rho (kg/m^3).
    C = stiffness( s )
    vo = ( ( 0, 5, 4 ), ( 5, 1, 3 ), ( 4, 3, 2 ) )   # Voigt index of ij
    n = np.asarray( n ) / np.linalg.norm( n )
    G = np.array( [ [ sum( C[vo[i][j], vo[k][m]] * n[j] * n[m]
                           for j in range( 3 ) for m in range( 3 ) )
                      for k in range( 3 ) ] for i in range( 3 ) ] )
    w, e = np.linalg.eigh( G )
    return np.sqrt( w / rho ), e

def hex_cart( hh ):
    # Cartesian wave vector (1/Aa, no 2pi) of hexagonal indices hh.
    return np.asarray( hh, dtype = float ) @ np.linalg.inv(
        review._lattice( produce.cell ) )

def direction_hex( name, xi = 0.5 ):
    # Hexagonal indices of xi along a direction of Schober et al.
    from phonons import M, directions
    return np.linalg.solve( M, xi * np.array( directions[name],
                                              dtype = float ) )

def sound_modes( s, name, rho ):
    # (label, LA or TA, velocity) of the acoustic modes along a direction,
    # from christoffel(), labelled by sound_reps (ascending within a label).
    n = hex_cart( direction_hex( name ) )
    v, e = christoffel( s, n, rho )
    nn = n / np.linalg.norm( n )
    axes = [ np.array( [ np.cos( a ), np.sin( a ), 0 ] )
             for a in np.radians( ( 0, 60, 120 ) ) ]
    ax = [ u for u in axes if abs( u @ nn ) < 1e-9 ]
    out = []
    for i in range( 3 ):
        odd = name != 'Gamma-Z' and abs( e[:, i] @ ax[0] ) > 1 - 1e-9
        lt = 'LA' if abs( e[:, i] @ nn ) > 0.7 else 'TA'
        lbl = sound_reps[name][1 if odd or ( name == 'Gamma-Z' and
                                              lt == 'TA' ) else 0]
        out.append( ( lbl, lt, float( v[i] ) ) )
    return sorted( out, key = lambda x: ( x[0], x[2] ) )

def calc_velocities( key ):
    # Velocities (m/s) of the acoustic branches of a calculation near Gamma
    # along each direction, (4 v(0.01) - v(0.02))/3 with v = nu/k: {name:
    # [(label or None, velocity)]}, labelled by output/branch_labels.json
    # where it has them (ascending within a label, or overall).
    d = json.loads( out( 'dfpt.json' if key == 'dfpt' else 'phonons.json' )
                    .read_text() )
    b = d['bands'] if key == 'dfpt' else d[key]['bands']
    labels = json.loads( out( 'branch_labels.json' ).read_text() ).get( key )
    res = {}
    for name in dirs:
        xi = np.array( b[name]['xi'] )
        f = np.array( b[name]['branches'] )
        i1, i2 = ( int( np.argmin( abs( xi - x ) ) ) for x in ( 0.01, 0.02 ) )
        k1, k2 = ( np.linalg.norm( hex_cart( direction_hex( name, xi[i] ) ) )
                   for i in ( i1, i2 ) )
        ac = np.argsort( f[:, i1] )[:3]
        lb = [ labels[name]['branches'][i]['label'] if labels else None
               for i in ac ]
        v = 100 * ( 4 * f[ac, i1] / k1 - f[ac, i2] / k2 ) / 3
        res[name] = sorted( zip( lb, v.tolist(), strict = True ),
                            key = lambda x: ( x[0] or '', x[1] ) )
    return res

def sound_velocities():
    # Sound velocities of Tefft (1966) at 298.2K along the directions of
    # Schober et al., with the density of the data file: [(direction,
    # label, LA or TA, velocity, error)], errors from the standard
    # deviations of the compliances (taken as independent). Printed: the
    # calculations against them, and the velocities with s14 of the other
    # sign.
    s, ds = tefft()
    s = s * [ 1, 1, 1, 1, 1, s14_sign ]
    rho = 1e3 * NC.createInfo( out( fn ) ).density
    print( f'Tefft 1966 at 298.2K, density {rho:.1f} kg/m^3 (data file)' )
    res = []
    for name in dirs:
        m = sound_modes( s, name, rho )
        dv = np.zeros( 3 )
        for j in range( 6 ):
            sj = s.copy()
            sj[j] += ds[j]
            dv += ( np.array( [ x[2] for x in sound_modes( sj, name, rho ) ] )
                    - [ x[2] for x in m ] )**2
        flip = sound_modes( s * [ 1, 1, 1, 1, 1, -1 ], name, rho )
        for ( lbl, lt, v ), e, ( _, _, vf ) in zip( m, np.sqrt( dv ), flip,
                                                     strict = True ):
            res.append( ( name, lbl, lt, v, float( e ) ) )
            print( f'  {name} {lbl} ({lt}): {v:.0f} +- {e:.0f} m/s'
                   f' (s14 of the other sign: {vf:.0f}, {vf / v - 1:+.1%})' )
    for key in ( 'phonondb', 'mp', 'dfpt' ):
        c = calc_velocities( key )
        rel = []
        for name in dirs:
            meas = [ x for x in res if x[0] == name ]
            if c[name][0][0] is None:
                pairs = zip( sorted( meas, key = lambda x: x[3] ),
                             [ x[1] for x in c[name] ], strict = True )
            else:
                pairs = zip( meas, [ x[1] for x in c[name] ], strict = True )
                assert [ x[1] for x in meas ] == [ x[0] for x in c[name] ]
            for mm, vc in pairs:
                rel.append( ( vc / mm[3] - 1, f'{name} {mm[1]} ({mm[2]})' ) )
        print( f'{key} / Tefft 1966 - 1: ' + ', '.join(
            f'{w} {r:+.1%}' for r, w in rel ) )
    # Schober et al.: lowest branch along Gamma-A and Gamma-D (Tables 8 and
    # 10) against the slow TA of the elastic constants, for both signs.
    rows = json.loads( out( 'phonons.json' ).read_text()
                       )['phonondb']['schober']['rows']
    for sg in ( 1, -1 ):
        r = []
        for name, t in ( ( 'Gamma-A', 8 ), ( 'Gamma-D', 10 ) ):
            vt = min( x[2] for x in sound_modes(
                s * [ 1, 1, 1, 1, 1, sg ], name, rho ) )
            x = next( x for x in rows if x[0] == t and x[2] == 0.1
                      and x[3] == 1 )
            k = np.linalg.norm( hex_cart( direction_hex( name, 0.1 ) ) )
            r.append( f'{name} {x[4] / ( vt * k / 100 ):.3f}' )
        print( f'Schober 1993 at xi 0.1 / slow TA of Tefft 1966 (s14 of sign'
               f' {sg * s14_sign:+d}): ' + ', '.join( r ) )
    return res

def export_sound():
    # Literature data: sound_velocities(), one series per mode (one for the
    # two transverse modes along Gamma-Z).
    for name, e in direction_vectors.items():
        assert np.allclose( direction_hex( name, 1 ), e )
    series = []
    for name, lbl, _, v, e in sound_velocities():
        x = { 'temperature_K' : 298.2, 'direction' : name, 'branch' : lbl,
              'velocity_m_per_s' : round( v ),
              'velocity_err_m_per_s' : round( e ),
              'method' : 'elastic constants' }
        if x not in series:
            series.append( x )
    compare.export_literature(
        'tefft1966_al2o3_sound', ref(
            [ 'W.E.Tefft' ], 'Elastic constants of synthetic single crystal'
            ' corundum', 'Journal of Research of the National Bureau of'
            ' Standards 70A (1966) 277-280', 1966, '10.6028/jres.070A.024' ),
        'Sound velocities (phase velocities) of corundum at 298.2 K from'
        ' the elastic compliances of Table 1 of the publication (resonance'
        ' of single crystal rods, first row, printed as 273.2 K but at'
        ' 25 C as the text says), inverted to elastic constants, with the'
        ' density 3.991 g/cm^3 of the cell of Kirfel and Eichhorn 1990'
        ' (295 K), along the directions of Schober et al. 1993: Gamma-Z'
        ' [xi,xi,xi], Gamma-A [0,xi,0] and Gamma-D [xi,0,xi] in reciprocal'
        ' units of the rhombohedral cell. s14 is taken as -0.491e-12 m^2/N'
        ' (c14 = +23.6 GPa) in axes with x along the a axis and z along the'
        ' c axis of the hexagonal cell with Al at 0,0,0.352 and O at'
        ' 0.306,0,1/4. The calculations of phonon branches shown with these'
        ' data agree with this sign, as do the slowest branches measured by'
        ' Schober et al. 1993 along Gamma-A and Gamma-D at xi 0.1 (1% and 12%'
        ' above, against 5% below and 28% above with the other sign, which'
        ' changes the velocities along Gamma-A and Gamma-D by 5 to 13%, but'
        ' not those along Gamma-Z). Each wave is labelled by its representation'
        ' as in Schober et al.: along Gamma-Z Lambda1 is longitudinal and'
        ' Lambda3 the two transverse waves, along Gamma-A and Gamma-D the'
        ' faster Sigma1 (Sigma\'1) wave is quasi-longitudinal, the slower'
        ' quasi-transverse, and Sigma2 (Sigma\'2) is transverse, polarised'
        ' along the 2-fold axis. Errors from the standard deviations of the'
        ' compliances, taken as independent.',
        'sound_velocity', series )

exfor_sets = ( ( '31743002', 'Cantargi 2015' ),
               ( '13761006', 'Harvey 1977, thick' ),
               ( '14302002', 'Mildner 1993' ) )

def plot_exfor():
    # Total cross sections of single crystals (per atom) against the old and
    # proposed curves without Bragg scattering, at 293K. Printed: mean
    # ratios measured/old in energy ranges.
    plt = plots.plt()
    E = np.geomspace( 1e-3, 100, 400 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ), sharex = True,
                             layout = 'constrained' )
    curves = {}
    for ( lbl, f ), st in zip( dyn()[:2], compare.styles(
            [ OLD, NEW ] ), strict = True ):
        m = NC.load( f'{f};temp=293K;bragg=0' )
        curves[lbl] = m
        axs[0].plot( E, compare.total_xs( m, NC.ekin2wl( E ) ), label = lbl,
                     **st )
    ref = curves[OLD]
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        Ed, y, _ = compare.exfor( s )
        y = y / 5
        sel = ( Ed >= 1e-3 ) & ( Ed <= 100 )
        Ed, y = Ed[sel], y[sel]
        if len( Ed ) > 400:
            # thin out for the plot only
            k = np.linspace( 0, len( Ed ) - 1, 400 ).astype( int )
            Ep, yp = Ed[k], y[k]
        else:
            Ep, yp = Ed, y
        mk = { 'marker' : 'osdv'[i], 'ms' : 2, 'mfc' : 'none', 'lw' : 0,
               'color' : ( 'C0', 'C1', 'C2', 'C4' )[i] }
        axs[0].plot( Ep, yp, label = compare.measured( f'{lbl} ({s})' ),
                     **mk )
        r = y / compare.total_xs( ref, NC.ekin2wl( Ed ) )
        axs[1].plot( Ep, yp / compare.total_xs( ref, NC.ekin2wl( Ep ) ),
                     **mk )
        print( f'EXFOR {s} ({lbl}) / old curve (bragg=0): ' + ', '.join(
            f'{lo:g}-{hi:g}eV {np.median( r[( Ed >= lo ) & ( Ed < hi )] ):.3f}'
            for lo, hi in ( ( 1e-3, 0.01 ), ( 0.01, 0.1 ), ( 0.1, 1 ),
                            ( 1, 10 ), ( 10, 100 ) )
            if ( ( Ed >= lo ) & ( Ed < hi ) ).sum() ) )
    p = compare.total_xs( curves[NEW], NC.ekin2wl( E ) ) / \
        compare.total_xs( ref, NC.ekin2wl( E ) )
    axs[1].plot( E, p, **compare.style( NEW ) )
    for lo, hi in ( ( 1e-3, 0.01 ), ( 0.01, 0.1 ), ( 0.1, 1 ) ):
        s = ( lo <= E ) & ( hi > E )
        print( f'proposed / old curve (bragg=0), {lo:g}-{hi:g}eV: '
               f'{p[s].min():.3f} to {p[s].max():.3f}' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Total cross section [barn/atom]' )
    axs[0].set_title( 'Single crystals at 293K, curves without Bragg '
                      'scattering', loc = 'left', fontsize = 8 )
    axs[0].legend( frameon = False, fontsize = 6.5 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.5, 1.5 )
    axs[1].set_ylabel( 'Ratio to the old curve' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( 1e-3, 100 )
    plots.save( fig, 'exfor.svg' )

def summary():
    review.summary( [ ( 'old file (NCrystal stdlib)', inp( fn ) ),
                      *( ( lbl, f ) for lbl, f in dyn() ) ], elements )
    review.phonopy_summary( ( 'phonondb', 'mp' ) )
    for lbl, f in dyn():
        print( f'{lbl}: msd at 295K ' + ', '.join(
            f'{e} {v:.5f}' for e, v in review.msd_at( f, 295 ).items() ) )
    u = produce.uij_measured( produce.kirfel()['MUSY'] )
    for k in ( 'IAMSY', 'MUSY', 'IAMLSF', 'MULSF' ):
        v = produce.uij_measured( produce.kirfel()[k] )
        print( f'Kirfel 1990 {k}: ' + ', '.join(
            f'{e} Ueq {review.ueq( produce.cellt, v[e] ):.5f} anisotropy '
            f'{produce.anisotropy( v[e] ):.3f}' for e in elements ) )
    print( 'O uij in the file (MUSY, symmetrised):', review.symmetrised_uij(
        u['O'], produce.sites['O'], produce.cell, produce.hall ) )

validation = f"""\
# Validation of {fn} against measured total cross
# sections of single crystals, the heat capacity, the entropy and the
# displacements from X-ray diffraction.

[[datafile]]
file = "{fn_dfpt}"
label = "DFPT (LDA)"
reason = "VDOS from our own DFPT calculation (Quantum ESPRESSO, LDA, with \
the non-analytic term), for comparison: closest to the measured phonons, \
with the heat capacity within 1.3% of the measured one from 10 to 300K \
(Al2O3_sg167_Corundum.ncmat: up to 11% above it), the measured branches \
within 0.3% on average and the mean energy of the measured spectrum \
within 1.1%. But its displacements are 3 to 4% below those of \
Al2O3_sg167_Corundum.ncmat, and its single crystal cross section is 4 to \
8% below the measured one from 0.03 to 1 eV."
extra = true

[[datafile]]
file = "{fn_mp}"
label = "Materials Project"
reason = "VDOS from the force constants of the Materials Project \
(mp-1143, with the non-analytic term from its Born charges), for \
comparison: heat capacity and displacements within 1% of \
Al2O3_sg167_Corundum.ncmat, as close to the measured phonon branches, but \
sound velocities near the zone centre -8 to +3% off the elastic ones \
(Al2O3_sg167_Corundum.ncmat -4 to +3%)."
extra = true

[[plot]]
kind = "total_xs"
title = "single crystals"
cfg = ["", "bragg=0"]
comment = "The measurements are on single crystals of sapphire: compare \
them with the curves without Bragg scattering (bragg=0)."

[[plot.data]]
exfor = "31743002"
divide_by = 5
note = "single crystal"

[[plot.data]]
exfor = "13761006"
divide_by = 5
note = "single crystal, noisy"
extra = true

[[plot.data]]
exfor = "14302002"
divide_by = 5
note = "single crystals, 20 to 40% below the other measurements"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "A harmonic heat capacity (Cv) can not exceed the measured Cp: \
where it does, the phonon energies are too low. Above 500K the curves \
differ by under 1.5%, and Cp exceeds them by up to 5% at 1000K (thermal \
expansion, anharmonicity), so the plot stops there. Below 10 K, where \
Ditmars et al. 1982 are accurate to 10%, the relaxation calorimetry of \
Dai et al. 2016 (uncertainty 7 to 9%) is up to 5% below the curve of \
Al2O3_sg167_Corundum.ncmat from 2.15 K, and within 3.2% of that of \
DFPT (LDA). Dai et al. are 0.3 to 1.7% above Ditmars et al. at 10 to 26 K \
and within 1% from 29 to 398 K."
xmin = 2
xmax = 500

[[plot.data]]
literature = "ditmars1982_al2o3"
divide_by = 5
gamma = [0, 0]

[[plot.data]]
literature = "dai2016_al2o3"
divide_by = 5
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Entropy integrated from the measured heat capacity (Furukawa et \
al. 1956). A curve above the data has phonon energies that are too low: \
Al2O3_sg167_Corundum.ncmat is 4 to 11% high from 30 to 300K. At high \
temperature the measured entropy also holds thermal expansion and \
anharmonicity, which the harmonic curves lack (0.6 to 2.4% below the data \
at 1200K)."
xmin = 30
xmax = 1200

[[plot.data]]
literature = "furukawa1956_al2o3_entropy"
divide_by = 5
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Al"
cfg = [""]
comment = "X-ray diffraction of single crystals: Kirfel and Eichhorn and \
Lewis et al. at room temperature (17% apart), and Ishizawa et al. at 296, \
873 and 1173K (isotropic). The values of Ishizawa et al. are 10 to 12% \
above Al2O3_sg167_Corundum.ncmat at all three temperatures: they show \
that the rise with temperature is harmonic up to 1173K, but not the \
scale."
xmin = 5
xmax = 1200

[[plot.data]]
literature = "kirfel1990_al2o3_al"
element = "Al"

[[plot.data]]
literature = "lewis1982_al2o3_al"
element = "Al"

[[plot.data]]
literature = "ishizawa2006_al2o3_al"
element = "Al"

[[plot]]
kind = "msd"
title = "displacements of O"
cfg = [""]
comment = "X-ray diffraction of single crystals: Kirfel and Eichhorn and \
Lewis et al. at room temperature (20% apart), and Ishizawa et al. at 296, \
873 and 1173K (isotropic). The values of Ishizawa et al. are 11 to 14% \
above Al2O3_sg167_Corundum.ncmat at all three temperatures, like those \
of Al."
xmin = 5
xmax = 1200

[[plot.data]]
literature = "kirfel1990_al2o3_o"
element = "O"

[[plot.data]]
literature = "lewis1982_al2o3_o"
element = "O"

[[plot.data]]
literature = "ishizawa2006_al2o3_o"
element = "O"

[[plot]]
kind = "uij"
title = "anisotropic displacements of O"
cfg = [""]
comment = "X-ray diffraction of single crystals: Kirfel and Eichhorn at \
295K (synchrotron, corrected for thermal diffuse scattering), Ishizawa et \
al. at 296, 873 and 1173K, and Lewis et al. at room temperature (on \
request). The curves have the shape of the refinement of Kirfel and \
Eichhorn, scaled to the mean squared displacement of the phonon spectrum \
of O. At room temperature the diagonal components of \
Ishizawa et al. are 32 to 39% above those of Kirfel and Eichhorn, and \
those of Lewis et al. 18 to 23%. In all three U33 is the largest, 12 to \
20% above U11."
xmin = 5
xmax = 1200
max_shown = 12
max_shown_reason = "A curve and a series of each data set shown for each \
of the four independent components of the uij of O."

[[plot.data]]
literature = "kirfel1990_al2o3_uij"

[[plot.data]]
literature = "ishizawa2006_al2o3_uij"

[[plot.data]]
literature = "lewis1982_al2o3_uij"
note = "no correction for thermal diffuse scattering"
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "The measured spectrum of corundum (Loong 1999, 10K) is \
neutron-weighted, which these plots cannot show for a compound."
comment = "Weighted by the neutron cross sections, the measured spectrum \
(Loong 1999) has a mean energy 4% above that of \
Al2O3_sg167_Corundum.ncmat. The measured branches are in the phonon \
dispersion plot."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-Z", "Gamma-A", "Gamma-D"]
direction_vectors = {{ "Gamma-Z" = [0, 0, 3], "Gamma-A" = [-1, 1, 1], \
"Gamma-D" = [1, -1, 2] }}
comment = "Measured at 20K, against the branches of the calculations \
behind the phonon spectra of Al2O3_sg167_Corundum.ncmat (phonondb, \
mp-1143) and of Al2O3_sg167_Corundum_mp.ncmat (Materials Project). xi is \
along the reciprocal vectors of the rhombohedral cell, as in the \
measurement. Lines from the zone centre: sound velocities from the \
elastic constants of Tefft (1966) at 298K. Near the zone centre phonondb \
gives them within -4 to +3%, and the Materials Project within -8 to +3%. \
The DFPT behind Al2O3_sg167_Corundum_dfpt.ncmat (branches not shown) \
gives them within -3 to +4%."

[[plot.data]]
literature = "schober1993_al2o3"

[[plot.data]]
literature = "tefft1966_al2o3_sound"

[[plot.data]]
literature = "togo_phonondb_mp1143_al2o3"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through \
crossings by eigenvector overlap: the largest second difference along a \
branch is under 0.1 THz, and the curves were checked by eye."
branch_reason = "Each branch is labelled by the representation of the \
little group of its wave vector: the characters of phonopy's irreducible \
representations (with the phase of the glide planes removed), decomposed \
by Table 2 of Schober et al., are integers to 3e-8 at xi 0.01 to 0.49, the \
label is the same all along every branch, the counts per representation \
are those of the publication, and the mapping is confirmed by the \
polarisation of the acoustic modes and by the A1g and A2u modes named in \
the publication."
vdos_of_cfg = ""

[[plot.data]]
literature = "materialsproject_mp1143_al2o3"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through \
crossings by eigenvector overlap: the largest second difference along a \
branch is 0.15 THz, at an avoided crossing near 19 THz, and the curves were \
checked by eye."
branch_reason = "Each branch is labelled by the representation of the \
little group of its wave vector: the characters of phonopy's irreducible \
representations (with the phase of the glide planes removed), decomposed \
by Table 2 of Schober et al., are integers to 3e-8 at xi 0.01 to 0.49, the \
label is the same all along every branch, the counts per representation \
are those of the publication, and the mapping is confirmed by the \
polarisation of the acoustic modes and by the A1g and A2u modes named in \
the publication."
vdos_of_datafile = "{fn.replace( '.ncmat', '_mp.ncmat' )}"
"""

def export_dispersion():
    # Literature data for the dispersion plot: Schober et al. (one series
    # per table, i.e. per representation of a direction) and the dense
    # branches of phonondb and of the Materials Project (one series per
    # branch), all labelled by representation (output/branch_labels.json).
    T = 20.0
    rows = json.loads( out( 'phonons.json' ).read_text()
                       )['phonondb']['schober']['rows']
    labels = json.loads( out( 'branch_labels.json' ).read_text() )
    series = []
    for name, tabs in dirs.items():
        for t in tabs:
            r = sorted( ( x for x in rows if x[0] == t ),
                        key = lambda x: ( x[2], x[4] ) )
            series.append( { 'temperature_K' : T, 'direction' : name,
                             'branch' : r[0][1],
                             'xi' : [ x[2] for x in r ],
                             'frequency_THz' : [ x[4] for x in r ],
                             'frequency_err_THz' : [ x[5] for x in r ] } )
    compare.export_literature(
        'schober1993_al2o3', {
            'authors' : [ 'H.Schober', 'D.Strauch', 'B.Dorner' ],
            'title' : 'Lattice dynamics of sapphire (Al2O3)',
            'publication' : 'Zeitschrift fuer Physik B 92 (1993) 273-283',
            'year' : 1993, 'doi' : '10.1007/BF01308745' },
        'Phonon frequencies of a single crystal of sapphire measured at 20 K'
        ' by inelastic neutron scattering (triple-axis spectrometers IN1 and'
        ' IN3 at the ILL), all values of Tables 5 to 11 of the publication,'
        ' along Gamma-Z [xi,xi,xi], Gamma-A [0,xi,0] and Gamma-D [xi,0,xi]'
        ' in reciprocal units of the rhombohedral cell, one series per table'
        ' (representation of a direction, labelled with the names of Table 2'
        ' of the publication). Uncertainties as given in brackets,'
        ' else 0.3 THz, as stated in the publication. Nothing is left out,'
        ' but the publication notes a poor wave vector resolution, which'
        ' can raise the acoustic frequencies at the smallest xi (0.05 and'
        ' 0.1), and signals near 17.5 to 20 THz of spurious origin.',
        'dispersion', series )
    d = json.loads( out( 'phonons.json' ).read_text() )
    for key, ident, ref, origin, stated_at in (
            ( 'phonondb', 'togo_phonondb_mp1143_al2o3', {
                'authors' : [ 'A.Togo' ],
                'title' : 'First-principles phonon calculations with'
                ' phonopy and phono3py',
                'publication' : 'Journal of the Physical Society of Japan 92'
                ' (2023) 012001', 'year' : 2023,
                'doi' : '10.7566/JPSJ.92.012001' },
              'Phonon branches of corundum calculated with phonopy from the'
              ' force constants of phonondb (A. Togo, PBEsol, 2x2x1'
              ' supercell of the hexagonal cell, with the non-analytic term'
              ' from Born charges), entry mp-1143,'
              f' https://mdr.nims.go.jp/datasets/{phonondb_uuid}, the same'
              ' calculation as the phonon spectra of'
              ' Al2O3_sg167_Corundum.ncmat',
              'https://mdr.nims.go.jp/datasets/' + phonondb_uuid ),
            ( 'mp', 'materialsproject_mp1143_al2o3', {
                'authors' : [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen',
                              'W.D.Richards', 'S.Dacek', 'S.Cholia',
                              'D.Gunter', 'D.Skinner', 'G.Ceder',
                              'K.A.Persson' ],
                'title' : 'Commentary: The Materials Project: A materials'
                ' genome approach to accelerating materials innovation',
                'publication' : 'APL Materials 1 (2013) 011002',
                'year' : 2013, 'doi' : '10.1063/1.4812323' },
              'Phonon branches of corundum calculated with phonopy from the'
              ' force constants of the Materials Project (pheasy, 3x3x3'
              ' supercell of the rhombohedral cell, with the non-analytic'
              ' term from Born charges),'
              ' entry mp-1143, https://www.materialsproject.org/materials/'
              'mp-1143, the same calculation as the phonon spectra of the'
              ' data file Al2O3_sg167_Corundum_mp.ncmat',
              'https://next-gen.materialsproject.org/about/terms' ) ):
        series = []
        for name, b in d[key]['bands'].items():
            lab = labels[key][name]
            assert lab['same_as_phonons_json']
            series += [ { 'direction' : name, 'branch' : bl['label'],
                          'xi' : b['xi'],
                          'frequency_THz' : [ x + 0.0 for x in f ] }
                        for f, bl in zip( b['branches'], lab['branches'],
                                          strict = True ) ]
        compare.export_literature(
            ident, ref, origin + ', along the directions of Schober et al.'
            ' 1993 (reciprocal units of the rhombohedral cell), xi in steps'
            ' of 0.01, one series per branch, followed through crossings by'
            ' the overlap of the eigenvectors at neighbouring wave vectors,'
            ' each labelled by its representation as in Schober et al.',
            'dispersion', series, terms = 'CC-BY-4.0', stated_at = stated_at,
            calculated = True )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

kirfel_ref = ref( [ 'A.Kirfel', 'K.Eichhorn' ], 'Accurate structure analysis'
                  ' with synchrotron radiation. The electron density in Al2O3'
                  ' and Cu2O', 'Acta Crystallographica A46 (1990) 271-284',
                  1990, '10.1107/S0108767389012596' )
lewis_ref = ref( [ 'J.Lewis', 'D.Schwarzenbach', 'H.D.Flack' ], 'Electric'
                 ' field gradients and charge density in corundum,'
                 ' alpha-Al2O3', 'Acta Crystallographica A38 (1982) 733-739',
                 1982, '10.1107/S0567739482001478' )
ishizawa_ref = {
    'authors' : [ 'N.Ishizawa', 'S.Kondo', 'H.Hibino', 'S.Igarashi',
                  'M.Nakamura', 'R.Saho' ],
    'title' : 'Development of high-temperature single-crystal X-ray'
    ' diffraction system for electron density distribution analyses',
    'publication' : 'Annual Report of the Ceramics Research Laboratory,'
    ' Nagoya Institute of Technology 6 (2006) 12-18', 'year' : 2006,
    'url' : 'http://www.crl.nitech.ac.jp/ar/2006/02ishizawa0319.pdf' }

def export_uij():
    # Literature data for the uij plot: the measured uij of O at the
    # position listed in the data file (o_uij_shown), one series per
    # component of uij_shown.
    target, meas = o_uij_shown()
    pos = [ float( f'{x:.6g}' ) for x in target ]
    origins = {
        'kirfel1990_al2o3_uij' : ( kirfel_ref, 'Anisotropic displacements of'
            ' O in sapphire at 295 K, from the refinement MUSY of synchrotron'
            ' X-ray data on a single crystal sphere (Table 6 of the'
            ' publication, corrected for thermal diffuse scattering), the'
            ' best of their four refinements. The publication prints U11,'
            ' U22, U33 and U23 for O at x,0,1/4 (U12 = U22/2, U13 = U23/2).'
            ' Left out: the refinement IAMSY of the same data'
            ' (within 1%), and the refits of the data of Lewis et al. 1982'
            ' (IAMLSF, MULSF), which is shown separately.' ),
        'lewis1982_al2o3_uij' : ( lewis_ref, 'Anisotropic displacements of O'
            ' in sapphire at room temperature (taken as 293 K), from the'
            ' refinement f2 of Mo and Ag X-ray data on single crystal'
            ' spheres (Table 3 of the publication, no correction for thermal'
            ' diffuse scattering mentioned). The publication prints U11, U22,'
            ' U33 and U13 for O at x,0,1/4 (U12 = U22/2, U23 = 2 U13):'
            ' shown are U11, U22, U33 and U23 = 2 U13. The diagonal'
            ' components are 18 to 23% above those of Kirfel and Eichhorn'
            ' 1990.' ),
        'ishizawa2006_al2o3_uij' : ( ishizawa_ref, 'Anisotropic displacements'
            ' of O in a sphere of corundum, from single crystal X-ray'
            ' diffraction (Mo Ka) at 23 C (after heating), 600 C and 900 C in'
            ' a hot gas stream, Table 5 of the publication (no correction for'
            ' thermal diffuse scattering or extinction mentioned). The'
            ' publication prints all six components for O at x,0,1/4 with x'
            ' = 0.694 and Al at 0,0,0.352 (the structure of the data file'
            ' shifted by 0,0,1/2), with U12 = U22/2 and U13 = U23/2 within'
            ' 0.00001 square angstrom: U12 and U13 are taken from U22 and'
            ' U23. The uij are the same at O 0.306,0,1/4 of the structure'
            ' without the shift (checked with structure factors). The'
            ' diagonal components at 23 C are 32'
            ' to 39% above those of Kirfel and Eichhorn 1990. Left out: 300'
            ' C (called an artefact of poor data in the publication) and'
            ' 1900 C (quoted from Ishizawa et al. 1980).' ) }
    for ident, _, rows in meas:
        series = []
        for c in uij_shown:
            k = uij_names.index( c )
            series.append( {
                'site' : 'O', 'position' : pos, 'component' : c,
                'temperatures_K' : [ r[0] for r in rows ],
                'uij_AA2' : [ float( f'{r[1][k]:.6g}' ) for r in rows ],
                'uij_err_AA2' : [ float( f'{r[2][k]:.2g}' ) for r in rows ] } )
        r, origin = origins[ident]
        compare.export_literature( ident, r, origin, 'uij', series )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, measured data and the Materials Project data file.
    compare.export_validation( fn, validation )
    compare.export_datafile( fn_mp )
    compare.export_datafile( fn_dfpt )
    export_dispersion()
    export_uij()
    export_sound()
    T, cp = ditmars()
    compare.export_literature(
        'ditmars1982_al2o3', ref(
            [ 'D.A.Ditmars', 'S.Ishihara', 'S.S.Chang', 'G.Bernstein',
              'E.D.West' ], 'Enthalpy and heat-capacity standard reference'
            ' material: synthetic sapphire (alpha-Al2O3) from 10 to 2250 K',
            'Journal of Research of the National Bureau of Standards 87'
            ' (1982) 159-163', 1982, '10.6028/jres.087.012' ),
        'Heat capacity of synthetic sapphire (NBS SRM 720), per mol of Al2O3,'
        ' from Table 2 of the publication, 10 to 1020 K (adiabatic'
        ' calorimetry below 380 K, drop calorimetry above, smoothed). Stated'
        ' accuracy: 10% near 10 K, about 1% near 50 K, better than 0.1% from'
        ' 100 to 350 K. Values above 1020 K are left out.',
        'heat_capacity', [ { 'temperatures_K' : T,
                             'cp_J_per_K_mol' : cp } ] )
    T, cp, u = dai()
    doi = '10.1016/j.jct.2015.08.031'
    compare.export_literature(
        'dai2016_al2o3', ref(
            [ 'R.Dai', 'S.Zhang', 'N.Yin', 'Z.-C.Tan', 'Q.Shi' ],
            'Low-temperature heat capacity and standard thermodynamic'
            ' functions of beta-D-(-)-arabinose (C5H10O5)', 'The Journal of'
            ' Chemical Thermodynamics 92 (2016) 60-65', 2016, doi ),
        'Heat capacity Cp of sapphire (a standard reference material,'
        ' 99.95%), per mol of Al2O3, measured by relaxation calorimetry from'
        f' {T.min():g} to {T.max():g} K (data set 5), from the ThermoML file'
        ' of the publication in the ThermoML archive of NIST TRC'
        f' (https://trc.nist.gov/ThermoML/{doi}.json), with the expanded'
        ' uncertainties (95%) evaluated there.', 'heat_capacity',
        [ { 'temperatures_K' : T, 'cp_J_per_K_mol' : cp,
            'cp_err_J_per_K_mol' : u } ],
        stated_at = 'https://www.nist.gov/open/license' )
    T, _, S = furukawa()
    keep = T >= 15
    compare.export_literature(
        'furukawa1956_al2o3_entropy', ref(
            [ 'G.T.Furukawa', 'T.B.Douglas', 'R.E.McCoskey',
              'D.C.Ginnings' ], 'Thermal properties of aluminum oxide from 0'
            ' to 1200 K', 'Journal of Research of the National Bureau of'
            ' Standards 57 (1956) 67-82', 1956, '10.6028/jres.057.008' ),
        'Entropy of synthetic sapphire (alpha-Al2O3), per mol of Al2O3, from'
        ' Table 5 of the publication (smoothed values, 15 to 1200 K), the'
        ' integral of Cp/T of their own adiabatic (13 to 380 K) and drop'
        ' (273 to 1173 K) calorimetry, with a Debye function below 13 K.'
        ' Rows below 15 K are left out (mostly the extrapolation). NIST-JANAF'
        ' (Al-096), based on later calorimetry of the same material, agrees'
        ' within 0.03% from 200 to 1200 K.',
        'entropy', [ { 'temperatures_K' : T[keep].tolist(),
                       's_J_per_K_mol' : S[keep].tolist() } ] )
    ish = ishizawa_ref
    for el in elements:
        compare.export_literature(
            f'ishizawa2006_al2o3_{el.lower()}', ish,
            f'Mean squared displacement (Uiso) of {el} in a sphere of'
            ' corundum, from single crystal X-ray diffraction (Mo Ka) at'
            ' 23 C (after heating), 600 C and 900 C in a hot gas stream,'
            ' Tables 4 and 5 of the publication (no correction for thermal'
            ' diffuse scattering or extinction mentioned). The value at 23 C'
            ' is 35% (Al) and 36% (O) above Kirfel and Eichhorn 1990. Left'
            ' out: 300 C (called an artefact of poor data in the publication)'
            ' and 1900 C (quoted from Ishizawa et al. 1980).',
            'msd', [ { 'temperatures_K' : [ t for t, _ in ishizawa() ],
                       'msd_AA2' : [ u[el] for _, u in ishizawa() ] } ] )
    kirfel, lewis = kirfel_ref, lewis_ref
    for el, uk, ul in ( ( 'Al', 0.00243, 0.00285 ),
                        ( 'O', 0.00285, 0.00343 ) ):
        compare.export_literature(
            f'kirfel1990_al2o3_{el.lower()}', kirfel,
            f'Mean squared displacement (Ueq) of {el} in sapphire at 295 K,'
            ' from the anisotropic displacements of the refinement MUSY of'
            ' synchrotron X-ray data on a single crystal sphere (Table 6 of'
            ' the publication, corrected for thermal diffuse scattering).'
            ' Left out: the refinement IAMSY of the same data (Ueq within 1%),'
            ' and refits of the data of Lewis et al. 1982 (IAMLSF, MULSF),'
            ' which is shown separately.',
            'msd', [ { 'temperatures_K' : [ 295.0 ], 'msd_AA2' : [ uk ] } ] )
        compare.export_literature(
            f'lewis1982_al2o3_{el.lower()}', lewis,
            f'Mean squared displacement (Ueq) of {el} in sapphire at room'
            ' temperature (taken as 293 K), from the anisotropic displacements'
            ' of the refinement f2 of Mo and Ag X-ray data on single crystal'
            ' spheres (Table 3 of the publication, no correction for thermal'
            ' diffuse scattering mentioned). About 15% (Al) and 20% (O) above'
            ' Kirfel and Eichhorn 1990.',
            'msd', [ { 'temperatures_K' : [ 293.0 ], 'msd_AA2' : [ ul ] } ] )

def main():
    structures()
    check_uij()
    plot_vdos()
    plot_heatcapacity()
    plot_thermo()
    plot_entropy()
    plot_msd()
    plot_uij()
    plot_dispersion()
    plot_loong()
    plot_exfor()
    summary()
    datalib()

if __name__ == '__main__':
    main()
