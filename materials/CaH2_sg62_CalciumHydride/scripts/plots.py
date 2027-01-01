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
# VDOS curves, the H curves against the neutron spectrum of CaH2 at 20K of
# Colognesi et al. 2007 (and the band energies of Morris et al. 2004 at
# 295K, printed), msd against the measured displacements of CaH2 and
# (with the mass of D for H) of CaD2, and total cross sections. Printed: the
# comparisons quoted in the README, and checks of the uij. Also the files
# for ncrystal-datalib, for the proposed file (VDOS from the force constants
# of the Materials Project, uij of Wu et al. 2007) as the data file:
# validation plots, the measured data and the alternative with the VDOS of
# phonondb.

import NCrystal as NC
import numpy as np
from produce import (
    best_scale,
    ca_rise,
    cell,
    colognesi,
    composer,
    element,
    fit_spectrum,
    fn,
    fn_phonondb,
    hall,
    measured_edges,
    msd,
    phonopy_cell,
    site_list,
    sites,
    spectrum_edges,
    to_file_setting,
    wu,
    wu_uij,
)

from ncdataprep import compare, matutils, plots, review

inp, out = matutils.subdir( 'input' ), matutils.subdir( 'output' )
T_lang = 150.0
# Lang et al. 2010 (COD 4103660), X-ray at 150K: uij of Ca (with esd), Uiso
# of H1 and H2.
lang_ca = ( [ 0.0053, 0.0058, 0.0063, 0.0, -0.00025, 0.0 ],
            [ 0.0003, 0.0003, 0.0003, 0.0, 0.00007, 0.0 ] )
lang_h = { 'H1' : ( 0.028, 0.005 ), 'H2' : ( 0.021, 0.005 ) }
# Verbraeken et al. 2009 (COD 7200685), CaD2, neutron powder at 298K, in
# the setting of Wu et al.: label: (x, z, U11, U22, U33, U13)
verbraeken = { 'Ca' : ( 0.2407, 0.1094, 0.0058, 0.0089, 0.0065, -0.0013 ),
               'D1' : ( 0.3553, 0.42652, 0.0189, 0.0136, 0.0116, 0.0013 ),
               'D2' : ( 0.9749, 0.67558, 0.0136, 0.0226, 0.0142, -0.0023 ) }
verbraeken_sites = { 'Ca' : 'Ca', 'D1' : 'H2', 'D2' : 'H1' }

def files():
    return { 'old' : matutils.subdir( 'results' ) / fn,
             'mp' : out / fn, 'phonondb' : out / fn_phonondb }

def labels():
    return { 'old' : compare.old( 'phonondb 2018 without LO-TO, OCLIMAX' ),
             'mp' : compare.proposed( 'Materials Project mp-23713 (pheasy,'
                                      ' with LO-TO)' ),
             'phonondb' : compare.candidate( 'phonondb mp-23713 (PBEsol, '
                                             'with LO-TO)' ) }

def anisotropy( u ):
    # (largest - smallest)/mean of the principal values of uij (CIF
    # convention) in the orthorhombic cell of the data file.
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    return matutils.anisotropy( np.linalg.eigvalsh( U ) )

def ueq( u ):
    return ( u[0] + u[1] + u[2] ) / 3

def verbraeken_uij():
    # uij of Verbraeken et al. in the setting of the data file, by label of
    # the data file.
    return { verbraeken_sites[s] : to_file_setting(
        ( v[0], 0.25, v[1] ), [ v[2], v[3], v[4], 0.0, v[5], 0.0 ],
        sites[verbraeken_sites[s]] )[1] for s, v in verbraeken.items() }

def calc_uij( key, temp ):
    # uij of phonopy with the mass of D for H (output/phonons.json) at temp.
    return review.phonopy_results( key )['deuterated'][f'{temp:g}']['sites']

def print_uij():
    # uij (setting of the data file) of the measurements and of phonopy (with
    # the mass of D for H), their Ueq and anisotropy.
    def show( name, d ):
        for lbl in sites:
            if lbl in d:
                u = d[lbl]
                print( f'  {name:34s} {lbl:3s} '
                       + ' '.join( f'{x:8.5f}' for x in ( u[0], u[1], u[2],
                                                          u[4] ) )
                       + f'  Ueq {ueq( u ):.5f} anisotropy '
                       f'{anisotropy( u ):.2f}' )
    print( 'uij (U11 U22 U33 U13, setting of the data file):' )
    for t in ( 9.0, 298.0 ):
        show( f'Wu 2007, CaD2, {t:g}K', wu_uij( t ) )
        for key in ( 'mp', 'phonondb' ):
            show( f'{key}, D masses, {t:g}K', calc_uij( key, t ) )
    show( 'Verbraeken 2009, CaD2, 298K', verbraeken_uij() )
    show( 'Lang 2010, CaH2, 150K (Ca)', { 'Ca' : lang_ca[0] } )
    for key in ( 'mp', 'phonondb' ):
        show( f'{key}, CaH2, 293K', { k : v['uij'] for k, v in
                                      review.phonopy_results( key )['sites']
                                      .items() } )

def check_uij():
    # The uij of the proposed file belong to its sites (structure factors
    # against an independent sum), and the transformation from the setting
    # of Wu et al. is right: the sites of the file taken to that setting by
    # (1/2-x, y, 1/2-z), each moved to the image nearest to the position of
    # the paper and given the uij of the paper as published, have the
    # structure factors of the file (U13 of D1 with the sign of the file).
    from produce import _ops, u13_sign
    f = files()['mp']
    review.check_uij( f, site_list(), hall, lambda _el, u: [
        u[0], u[1], u[2], u[3], -u[4], u[5] ], 'U13 with the other sign' )
    T = np.diag( [ -1, 1, -1 ] )
    rows = wu()[1][298.0]
    wsites = []
    for s, lbl in ( ( 'Ca1', 'Ca' ), ( 'D2', 'H1' ), ( 'D1', 'H2' ) ):
        r = rows[s]
        target = np.array( [ r['x'][0], 0.25, r['z'][0] ] )
        p = T @ np.asarray( sites[lbl] ) + np.array( [ 0.5, 0.0, 0.5 ] )
        imgs = [ R @ p + t for R, t in _ops() ]
        q = min( imgs, key = lambda v: np.linalg.norm(
            ( v - target + 0.5 ) % 1 - 0.5 ) )
        assert np.linalg.norm( ( q - target + 0.5 ) % 1 - 0.5 ) < 0.02
        wsites.append( ( element( lbl ), tuple( q % 1 ), [
            r['U11'][0], r['U22'][0], r['U33'][0], 0.0,
            u13_sign.get( s, 1.0 ) * r['U13'][0], 0.0 ] ) )
    # the same cell, the structure rotated by 180 degrees about b, so |F|^2
    # of (h, k, l) and (-h, k, -l) agree, which are equal in Pnma
    dev, n = compare.check_uij( f, wsites, hall )
    print( f'uij check, sites in the setting of Wu et al. with their uij: '
           f'max deviation of F^2 {dev:.1e} ({n} hkl)' )

def structures():
    m = files()['mp']
    cifs = [ ( 'COD 4103660 (Lang et al. 2010, X-ray, 150K)',
               inp / 'cod_4103660.cif', None ),
             ( 'COD 7200685 (Verbraeken et al. 2009, CaD2, 298K) [D->H]',
               inp / 'cod_7200685.cif', [ ( 'D', 'H' ) ] ),
             ( 'COD 1527087 (Andresen et al. 1977, CaD2) [D->H]',
               inp / 'cod_1527087.cif', [ ( 'D', 'H' ) ] ),
             ( 'COD 4030809 (Sichla and Jacobs 1996, CaD2, X-ray) [D->H]',
               inp / 'cod_4030809.cif', [ ( 'D', 'H' ) ] ),
             ( 'mp-23713 (PBE)', inp / 'mp-23713.cif', None ) ]
    s = review.structures( m, files()['old'], 'NCrystal 4.4.6', cifs )
    review.print_distances( s, [ ( 'Ca', 'H', 9 ), ( 'H', 'H', 1 ) ] )
    review.plot_structures( s, 0, 'CaH2' )

def vdos_curves():
    # VDOS curves (label, {element: (E eV, density)}) from E=0.
    out = []
    for key, lbl in labels().items():
        out.append( ( lbl, { el : compare.full_vdos( files()[key], el )
                             for el in ( 'Ca', 'H' ) } ) )
    return out

def plot_vdos():
    review.plot_vdos( vdos_curves(), { 'Ca' : 1 / 3, 'H' : 2 / 3 }, 0.16 )

def spectrum():
    # The H curves (broadened, with a fitted linear background) against the
    # spectrum of Colognesi et al. at 20K, with the half-height energies of
    # the band edges and the best energy scale printed.
    E, y = colognesi()
    m1, m2 = measured_edges()
    print( f'Colognesi et al. 2007, CaH2 at 20K: lower edge {m1:.2f}meV, '
           f'upper edge {m2:.2f}meV' )
    res = {}
    plt = plots.plt()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    ax.plot( E, y, 'k', lw = 1, label = compare.measured(
        'Colognesi et al. 2007, TOSCA, 20K (Fig. 3a)' ) )
    lb = labels()
    for ( key, f ), st in zip( files().items(), compare.styles(
            list( lb.values() ) ), strict = True ):
        c = review.old_curves( f )['H']
        q, model = fit_spectrum( c )
        e1, e2 = spectrum_edges( c )
        sb, qb = best_scale( c )
        res[key] = { 'rms' : q, 'edges' : ( e1, e2 ), 'scale' : sb,
                     'rms_best' : qb }
        print( f'{key}: rms deviation {q:.3f}, edges {e1:.2f} ({e1 - m1:+.2f})'
               f' and {e2:.2f} ({e2 - m2:+.2f}) meV, best energy scale '
               f'{sb:.3f} (rms {qb:.3f})' )
        ax.plot( E, model, label = lb[key], **st )
    ax.set_xlabel( 'Energy transfer [meV]' )
    ax.set_ylabel( 'Intensity [arbitrary units]' )
    ax.set_xlim( E[0], E[-1] )
    ax.set_title( 'H in CaH2: neutron spectrum at 20K and VDOS curves '
                  '(2% resolution,\nlinear background fitted)', fontsize = 9 )
    ax.legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'spectrum.svg' )
    return res

def morris():
    # {feature: (low, high)} (meV, None if not given) of the text of Morris
    # et al. 2004 (CaH2 at 295 and 10K).
    import csv
    def num( x ):
        return float( x ) if x else None
    return { r['feature'] : ( num( r['low_meV'] ), num( r['high_meV'] ) )
             for r in csv.DictReader(
                 line for line in ( inp / 'morris2004_text.csv' ).read_text()
                 .splitlines() if not line.startswith( '#' ) ) }

def h_bands( f ):
    # The H curve of data file f (meV): half-height edges and energy of the
    # largest value of the lower (55 to 105 meV) and upper (105 to 155 meV)
    # band, and the centroid of the upper band.
    E, g = compare.full_vdos( f, 'H' )
    E = 1e3 * E
    res = {}
    for key, lo, hi in ( ( 'lower', 55, 105 ), ( 'upper', 105, 155 ) ):
        s = compare.in_ranges( E, [ ( lo, hi ) ], closed = True )[0]
        x, y = E[s], g[s]
        a = np.where( y >= y.max() / 2 )[0]
        res[key] = ( float( x[a[0]] ), float( x[a[-1]] ),
                     float( x[np.argmax( y )] ),
                     float( np.trapezoid( x * y, x ) / np.trapezoid( y, x ) ) )
    return res

def print_morris():
    m = morris()
    print( 'Morris et al. 2004 (295 and 10K): ' + ', '.join(
        f'{k} {v[0]}-{v[1]}' for k, v in m.items() ) )
    for key, f in files().items():
        b = h_bands( f )
        print( f'  {key}: ' + ', '.join(
            f'{n} band {v[0]:.1f} to {v[1]:.1f} meV (half height), largest'
            f' at {v[2]:.1f}, centroid {v[3]:.1f}' for n, v in b.items() ) )

def msd_curve( key, T, deuterated = False ):
    return [ msd( key, t, deuterated ) for t in T ]

def measured_msd():
    # (label, T, {element: value}) of measured displacements of CaH2 and of
    # CaD2 (Ueq of the sites, mean of D1 and D2).
    _, rows = wu()
    out = { 'CaH2' : [ ( compare.measured( 'Lang et al. 2010, X-ray, Ueq' ),
                         T_lang, { 'Ca' : ueq( lang_ca[0] ),
                                   'H' : np.mean( [ v[0] for v in
                                                    lang_h.values() ] ) } ) ],
            'CaD2' : [] }
    for t in ( 9.0, 298.0 ):
        r = rows[t]
        out['CaD2'].append( ( compare.measured( f'Wu et al. 2007, {t:g}K, '
                                                'Uiso' ), t,
                              { 'Ca' : r['Ca1']['Uiso'][0],
                                'D' : 0.5 * ( r['D1']['Uiso'][0]
                                              + r['D2']['Uiso'][0] ) } ) )
    v = verbraeken_uij()
    out['CaD2'].append( ( compare.measured( 'Verbraeken et al. 2009, Ueq' ),
                          298.0, { 'Ca' : ueq( v['Ca'] ),
                                   'D' : 0.5 * ( ueq( v['H1'] )
                                                 + ueq( v['H2'] ) ) } ) )
    return out

def plot_msd():
    # msd of Ca and H (CaH2), and of Ca and D (with the mass of D for H,
    # CaD2), against the measured displacements.
    plt = plots.plt()
    T = np.linspace( 5, 600, 41 )
    lb = labels()
    keys = { 'CaH2' : ( 'old', 'mp', 'phonondb' ), 'CaD2' : ( 'mp',
                                                            'phonondb' ) }
    fig, axs = plt.subplots( 2, 2, figsize = ( 6.4, 6.4 ),
                             layout = 'constrained' )
    meas = measured_msd()
    for row, ( mat, els ) in enumerate( ( ( 'CaH2', ( 'Ca', 'H' ) ),
                                          ( 'CaD2', ( 'Ca', 'D' ) ) ) ):
        for key in keys[mat]:
            st = compare.styles( list( lb.values() ) )[ list( lb ).index(
                key ) ]
            if key == 'old':
                m = [ review.msd_at( files()['old'], t ) for t in T ]
            else:
                m = msd_curve( key, T, mat == 'CaD2' )
            for ax, el in zip( axs[row], els, strict = True ):
                ax.plot( T, [ x[el] for x in m ], label = lb[key] if row ==
                         0 and el == 'Ca' else None, **st )
        for ( lbl, t, u ), mk in zip( meas[mat], 'odv^', strict = False ):
            for ax, el in zip( axs[row], els, strict = True ):
                if el in u:
                    ax.plot( [ t ], [ u[el] ], mk, ms = 5, mfc = 'none',
                             color = 'k', label = lbl if el == 'Ca' else
                             None )
        for ax, el in zip( axs[row], els, strict = True ):
            ax.set_title( f'{el} in {mat}', loc = 'left' )
            ax.set_xlim( 0, T[-1] )
            ax.set_ylim( 0, None )
            ax.set_xlabel( 'Temperature [K]' )
        axs[row][0].set_ylabel( 'msd [Aa^2]' )
        axs[row][0].legend( frameon = False, fontsize = 5 )
    plots.save( fig, 'msd.svg' )

def print_msd():
    # The comparisons of the README: rise of the msd of Ca and D from 9 to
    # 298K (CaD2), msd at 9 and 298K and at 150K (CaH2).
    _, rows = wu()
    rise, err = ca_rise()
    d1 = rows[298.0]['D1']['Uiso'][0] - rows[9.0]['D1']['Uiso'][0]
    d2 = rows[298.0]['D2']['Uiso'][0] - rows[9.0]['D2']['Uiso'][0]
    ed = 0.5 * np.sqrt( sum( rows[t][s]['Uiso'][1]**2 for t in ( 9.0, 298.0 )
                            for s in ( 'D1', 'D2' ) ) )
    dm = 0.5 * ( d1 + d2 )
    print( f'Wu et al. 2007: rise of Uiso from 9 to 298K, Ca {rise:.5f}'
           f'({1e5 * err:.0f}), D {dm:.5f}({1e5 * ed:.0f}) (D1 {d1:.5f}, '
           f'D2 {d2:.5f}) Aa^2' )
    for t in ( 9.0, 298.0 ):
        r = rows[t]
        print( f'  {t:g}K: Uiso Ca {r["Ca1"]["Uiso"][0]:.5f}, D1 '
               f'{r["D1"]["Uiso"][0]:.5f}, D2 {r["D2"]["Uiso"][0]:.5f}' )
    for key in ( 'mp', 'phonondb' ):
        m9, m298 = msd( key, 9.0, True ), msd( key, 298.0, True )
        rc, rd = m298['Ca'] - m9['Ca'], m298['D'] - m9['D']
        print( f'{key} (D masses): rise Ca {rc:.5f} ({rc / rise - 1:+.1%}), '
               f'D {rd:.5f} ({rd / dm - 1:+.1%}); 9K Ca {m9["Ca"]:.5f}, D '
               f'{m9["D"]:.5f}; 298K Ca {m298["Ca"]:.5f}, D {m298["D"]:.5f}' )
    old = { t : review.msd_at( files()['old'], t ) for t in ( 9, 298 ) }
    r = { t : msd( 'phonondb', t, True )[ 'Ca' ] / msd( 'phonondb', t )['Ca']
          for t in ( 9.0, 298.0 ) }
    ro = old[298]['Ca'] * r[298.0] - old[9]['Ca'] * r[9.0]
    print( f'old file (Ca with the ratio CaD2/CaH2 of phonondb): rise Ca '
           f'{ro:.5f} ({ro / rise - 1:+.1%})' )
    for key, f in files().items():
        for t in ( T_lang, 293.15 ):
            m = review.msd_at( f, t )
            print( f'{key}: msd at {t:g}K Ca {m["Ca"]:.5f}, H {m["H"]:.5f}' )
    print( f'Lang et al. 2010 at 150K: Ueq Ca {ueq( lang_ca[0] ):.5f}, Uiso '
           f'H1 {lang_h["H1"][0]}, H2 {lang_h["H2"][0]}' )

def print_thermo():
    # Harmonic entropy at 298.15K (Wagman et al. 1982 give 42 J/(K mol), with
    # an uncertainty of 8 to 80 J/(K mol), so for information only) and
    # mean energies.
    review.summary( [ ( k, f ) for k, f in files().items() ], ( 'Ca', 'H' ) )

def uij_effect():
    # Coherent elastic cross sections of the proposed file with and without
    # its uij, at 293.15 and 20K.
    f = files()['mp']
    wl = np.linspace( 0.5, 8.0, 1501 )
    iso = composer( '', 'mp', with_uij = False )
    for t in ( 293.15, 20.0 ):
        a = NC.load( f'{f};temp={t}K;comp=coh_elas' ).scatter.xsect( wl = wl )
        b = iso.load( f'temp={t}K;comp=coh_elas' ).scatter.xsect( wl = wl )
        d = ( a - b ) / b.mean()
        print( f'uij at {t:g}K: coherent elastic changes by '
               f'{np.sqrt( np.mean( d**2 ) ):.2%} rms, {np.abs( d ).max():.2%}'
               ' max (relative to its mean, 0.5-8Aa)' )

def plot_xs():
    review.plot_xs( [ ( 'NCrystal 4.4.6', files()['old'], '-' ),
                      ( 'proposed', files()['mp'], '--' ) ], ( 293.15, 20.0 ) )
    wl = np.linspace( 0.3, 8.0, 386 )
    for t in ( 293.15, 20.0 ):
        a, b = ( compare.total_xs( NC.load( f'{files()[k]};temp={t}K' ), wl )
                 for k in ( 'old', 'mp' ) )
        d = b / a - 1
        print( f'total cross section at {t:g}K, proposed against 4.4.6: '
               f'{np.mean( d ):+.2%} mean, {d.min():+.2%} to {d.max():+.2%} '
               '(0.3-8Aa)' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

wu_ref = ref( [ 'H.Wu', 'W.Zhou', 'T.J.Udovic', 'J.J.Rush', 'T.Yildirim' ],
              'Structure and vibrational spectra of calcium hydride and '
              'deuteride', 'Journal of Alloys and Compounds 436 (2007) 51-55',
              2007, '10.1016/j.jallcom.2006.07.042' )
lang_ref = ref( [ 'D.A.Lang', 'J.V.Zaikina', 'D.D.Lovingood', 'T.E.Gedris',
                  'S.E.Latturner' ], 'Ca2LiC3H: a new complex carbide hydride'
                ' phase grown in metal flux', 'Journal of the American '
                'Chemical Society 132 (2010) 17523-17530', 2010,
                '10.1021/ja107436n' )
verbraeken_ref = ref( [ 'M.C.Verbraeken', 'E.Suard', 'J.T.S.Irvine' ],
                      'Structural and electrical properties of calcium and '
                      'strontium hydrides', 'Journal of Materials Chemistry '
                      '19 (2009) 2766', 2009, '10.1039/b820173k' )
col_ref = ref( [ 'D.Colognesi', 'G.Barrera', 'A.J.Ramirez-Cuesta',
                 'M.Zoppi' ], 'Hydrogen self-dynamics in orthorhombic '
               'alkaline earth hydrides through incoherent inelastic neutron '
               'scattering', 'Journal of Alloys and Compounds 427 (2007) '
               '18-24', 2007, '10.1016/j.jallcom.2006.03.031' )
ca_pos = list( sites['Ca'] )
components = ( ( 'U11', 0 ), ( 'U22', 1 ), ( 'U33', 2 ), ( 'U13', 4 ) )

def uij_series( u, e, temps ):
    # Series of uij literature data of Ca: u and e lists (per temperature)
    # of uij and esd (CIF order).
    return [ { 'site' : 'Ca', 'position' : ca_pos, 'component' : c,
               'temperatures_K' : list( temps ),
               'uij_AA2' : [ round( x[i], 6 ) + 0.0 for x in u ],
               'uij_err_AA2' : [ round( x[i], 6 ) + 0.0 for x in e ] }
             for c, i in components ]

def export_literature():
    _, rows = wu()
    T = ( 9.0, 298.0 )
    wu_origin = ( 'Rietveld refinement of neutron powder diffraction on CaD2 '
                  '(BT-1, NIST) at 9 and 298 K, Table 2 and its footnote, '
                  'with esd.' )
    compare.export_literature(
        'wu2007_cad2_ca', wu_ref, 'Uiso of Ca in CaD2 from the ' + wu_origin,
        'msd', [ { 'temperatures_K' : list( T ),
                   'msd_AA2' : [ rows[t]['Ca1']['Uiso'][0] for t in T ],
                   'msd_err_AA2' : [ rows[t]['Ca1']['Uiso'][1]
                                     for t in T ] } ] )
    u = [ wu_uij( t, True )['Ca'] for t in T ]
    compare.export_literature(
        'wu2007_cad2_uij_ca', wu_ref, 'Anisotropic displacements U11, U22, '
        'U33 and U13 of Ca in CaD2 (U12 = U23 = 0 by symmetry) from the '
        + wu_origin + ' The values are those of the paper, the position is '
        'that of its Ca site in the setting of CaH2_sg62_CalciumHydride.ncmat'
        ' (origin moved by (1/2, 0, 1/2) and x and z reversed, which leaves '
        'U13 of this site unchanged).', 'uij',
        uij_series( [ x[0] for x in u ], [ x[1] for x in u ], T ) )
    compare.export_literature(
        'lang2010_cah2_ca', lang_ref, 'Ueq of Ca in CaH2 from the single '
        'crystal X-ray refinement at 150 K, as given in COD entry 4103660.',
        'msd', [ { 'temperatures_K' : [ T_lang ], 'msd_AA2' : [ 0.0058 ],
                   'msd_err_AA2' : [ 0.0002 ] } ] )
    h = list( lang_h.values() )
    compare.export_literature(
        'lang2010_cah2_h', lang_ref, 'Mean of the Uiso of the two H sites of '
        'CaH2 (0.028(5) and 0.021(5) Aa^2) from the single crystal X-ray '
        'refinement at 150 K, as given in COD entry 4103660, with the esd '
        'of the mean.', 'msd',
        [ { 'temperatures_K' : [ T_lang ],
            'msd_AA2' : [ round( np.mean( [ v[0] for v in h ] ), 5 ) ],
            'msd_err_AA2' : [ round( np.sqrt( sum( v[1]**2 for v in h ) ) / 2,
                                     5 ) ] } ] )
    compare.export_literature(
        'lang2010_cah2_uij_ca', lang_ref, 'Anisotropic displacements U11, '
        'U22, U33 and U13 of Ca in CaH2 (U12 = U23 = 0 by symmetry) from the '
        'single crystal X-ray refinement at 150 K, as given in COD entry '
        '4103660, with esd.', 'uij',
        uij_series( [ lang_ca[0] ], [ lang_ca[1] ], [ T_lang ] ) )
    compare.export_literature(
        'verbraeken2009_cad2_ca', verbraeken_ref, 'Ueq of Ca in CaD2 from the '
        'anisotropic displacements of the Rietveld refinement of neutron '
        'powder diffraction (D1A, ILL) at 298 K, as given in COD entry '
        '7200685 (esd of U11, U22 and U33 0.0009 to 0.0011 Aa^2, so about '
        '0.0006 Aa^2 for Ueq).', 'msd',
        [ { 'temperatures_K' : [ 298.0 ], 'msd_AA2' : [ round( ueq(
            verbraeken_uij()['Ca'] ), 5 ) ], 'msd_err_AA2' : [ 0.0006 ] } ] )
    compare.export_literature(
        'verbraeken2009_cad2_uij_ca', verbraeken_ref, 'Anisotropic '
        'displacements U11, U22, U33 and U13 of Ca in CaD2 (U12 = U23 = 0 by'
        ' symmetry) from the Rietveld refinement of neutron powder '
        'diffraction (D1A, ILL) at 298 K, as given in COD entry 7200685, '
        'with esd. The values are those of the entry, the position is that '
        'of its Ca site in the setting of CaH2_sg62_CalciumHydride.ncmat '
        '(origin moved by (1/2, 0, 1/2) and x and z reversed, which leaves '
        'U13 of this site unchanged).', 'uij',
        uij_series( [ verbraeken_uij()['Ca'] ],
                    [ [ 0.0009, 0.0010, 0.0011, 0.0, 0.0006, 0.0 ] ],
                    [ 298.0 ] ) )
    E, y = colognesi()
    compare.export_literature(
        'colognesi2007_cah2_h', col_ref, 'Generalised self-inelastic '
        'structure factor of polycrystalline CaH2 at 20 K from incoherent '
        'inelastic neutron scattering (TOSCA, ISIS), Fig. 3a, from 62 to 146 '
        'meV (the bands of the H vibrations), in arbitrary units, digitised '
        'by a script (not by eye) from the figure. The authors removed the '
        'empty cell and their estimate of multiple scattering, but not '
        'multiphonon scattering or a background (the intensity between the '
        'bands is about a fifth of the peaks). Below 72 meV the spectrum has '
        'features of a Ca(OH)2 contamination (their Fig. 4).',
        'dos', [ { 'temperature_K' : 20.0, 'energy_meV' : [
            round( float( x ), 2 ) for x in E ], 'dos' : [
                round( float( v ), 1 ) for v in y ] } ] )

def pc( x ):
    return f'{100 * x:+.1f}%'

def validation():
    # The validation page, for the proposed file (VDOS from the force
    # constants of the Materials Project, uij of Wu et al. 2007) as the
    # data file, with the alternative with the VDOS of phonondb.
    _, rows = wu()
    rise, err = ca_rise()
    m1, m2 = measured_edges()
    ed = { k : spectrum_edges( review.old_curves( files()[k] )['H'] )
           for k in ( 'mp', 'phonondb' ) }
    sc = { k : best_scale( review.old_curves( files()[k] )['H'] )[0]
           for k in ( 'mp', 'phonondb' ) }
    hb = { k : h_bands( files()[k] ) for k in ( 'mp', 'phonondb' ) }
    d9 = { k : msd( k, 9.0, True ) for k in ( 'mp', 'phonondb' ) }
    d298 = { k : msd( k, 298.0, True ) for k in ( 'mp', 'phonondb' ) }
    rc = { k : d298[k]['Ca'] - d9[k]['Ca'] for k in d9 }
    dmeas = 0.5 * sum( rows[298.0][s]['Uiso'][0] - rows[9.0][s]['Uiso'][0]
                       for s in ( 'D1', 'D2' ) )
    rd = { k : d298[k]['D'] - d9[k]['D'] for k in d9 }
    d9meas = 0.5 * ( rows[9.0]['D1']['Uiso'][0] + rows[9.0]['D2']['Uiso'][0] )
    dmass = max( abs( d9['mp']['Ca'] / msd( 'mp', 9.0 )['Ca'] - 1 ),
                 abs( d298['mp']['Ca'] / msd( 'mp', 298.0 )['Ca'] - 1 ) )
    reason = ( 'A curve for each of the four components that are not zero by'
               ' symmetry, and the values of Wu et al. and of Lang et al. for '
               'each.' )
    m150 = { k : review.msd_at( files()[k], T_lang ) for k in ( 'mp',
                                                                'phonondb' ) }
    m293 = { k : review.msd_at( files()[k], 293.15 ) for k in ( 'mp',
                                                                'phonondb' ) }
    vol = { k : phonopy_cell( k )[1] for k in ( 'mp', 'phonondb' ) }
    ca9 = rows[9.0]['Ca1']['Uiso'][0]
    vu = verbraeken_uij()
    # uij of the curves of the data file for Ca at 298 K (shape of Wu et al.
    # at 298 K scaled to the msd of Ca) and at 150 K
    u298 = wu_uij( 298.0 )['Ca']
    s298 = msd( 'mp', 298.0 )['Ca'] / ueq( u298 )
    s150 = m150['mp']['Ca'] / ueq( u298 )
    def lst( u, s ):
        return ', '.join( f'{s * u[i]:.4f}' for _, i in components )
    datafile = (
        'VDOS from the PBEsol phonon calculation of phonondb (mp-23713, with '
        f'Born charges), made at a cell of {vol["phonondb"]:.1f} Aa^3 (the '
        f'Materials Project calculation of {fn}: {vol["mp"]:.1f} Aa^3, '
        f'measured at 150 K: {ueq_cell():.1f} Aa^3). Its H bands are higher in'
        f' energy: they fit the neutron spectrum of Colognesi et al. 2007 best'
        f' when scaled by {sc["phonondb"]:.3f} ({fn}: {sc["mp"]:.3f}). The '
        f'rise of the mean squared displacement of Ca from 9 to 298 K, with '
        f'the mass of D for H, is {rc["phonondb"]:.5f} Aa^2, measured in CaD2 '
        f'by Wu et al. 2007 {rise:.5f}({1e5 * err:.0f}) Aa^2 ({fn}: '
        f'{rc["mp"]:.5f} Aa^2). Mean squared displacements at 293 K: '
        f'{m293["phonondb"]["Ca"]:.4f} (Ca) and {m293["phonondb"]["H"]:.4f} '
        f'Aa^2 (H), {fn}: {m293["mp"]["Ca"]:.4f} and {m293["mp"]["H"]:.4f} '
        'Aa^2.' )
    vdos_comment = (
        'Neutron spectrum of polycrystalline CaH2 at 20 K of Colognesi et al.'
        ' 2007 (TOSCA, digitised from their Fig. 3a), with a background of '
        'about a fifth of the peaks, against the curve of H scaled to the '
        'same area. Two bands of H vibrations: the lower one mostly of the H '
        'with five Ca neighbours, the upper one of the H with four. Measured,'
        f' the lower band rises at {m1:.1f} meV (half height) and the upper '
        f'band falls at {m2:.1f} meV. In the curves of {fn} (VASP, at '
        f'a cell of {vol["mp"]:.1f} Aa^3, {pc( vol["mp"] / ueq_cell() - 1 )} '
        f'from the measured one at 150 K), the upper band falls at '
        f'{ed["mp"][1]:.1f} meV and the lower one rises at {ed["mp"][0]:.1f} '
        f'meV, {ed["mp"][0] - m1:.1f} meV above the measurement. The PBEsol '
        f'calculation of phonondb ({vol["phonondb"]:.1f} Aa^3) puts them at '
        f'{ed["phonondb"][1]:.1f} and {ed["phonondb"][0]:.1f} meV. Not'
        ' shown: the spectra of Morris et al. 2004 at 295 and 10 K (IN1,'
        ' figures only), whose text gives the bands at 70 to 100 and 110 to'
        ' 140 meV at 295 K, the strongest peak of the lower one just below'
        ' 80 meV, the centre of the upper one at 125 to 130 meV, and no'
        ' change from 295 to 10 K but sharper peaks. The curve of'
        f' {fn} has the centroid of its upper band at'
        f' {hb["mp"]["upper"][3]:.1f} meV, but the largest value of its'
        f' lower band at {hb["mp"]["lower"][2]:.1f} meV, at the top of the'
        ' band.' )
    ca_comment = (
        f'Uiso of Ca in CaD2 from neutron powder diffraction of Wu et al. 2007'
        f' at 9 and 298 K, Ueq of Verbraeken et al. 2009 (CaD2, neutron powder'
        f', 298 K), and Ueq of CaH2 from single crystal X-ray diffraction of '
        f'Lang et al. 2010 at 150 K. The mass of D for H changes the mean '
        f'squared displacement of Ca by less than {100 * dmass:.1f}%.'
        f' At 9 K, where the motion is mostly zero-point motion, Wu et al. '
        f'measure {ca9:.5f} Aa^2, {ca9 - d9["mp"]["Ca"]:.4f} Aa^2 more than '
        f'the curve ({d9["mp"]["Ca"]:.5f} Aa^2), a static or systematic part '
        'that is also in their value at 298 K. Their rise from 9 to 298 K, '
        f'{rise:.5f}({1e5 * err:.0f}) Aa^2, is free of it: the force '
        f'constants of the curves of {fn} give {rc["mp"]:.5f} Aa^2 '
        f'({pc( rc["mp"] / rise - 1 )}, with the mass of D for H), those of '
        f'phonondb {rc["phonondb"]:.5f} Aa^2 ({pc( rc["phonondb"] / rise - 1 )}'
        f'). At 150 K Lang et al. measure 0.0058(2) Aa^2 in CaH2, the curve '
        f'gives {m150["mp"]["Ca"]:.4f} Aa^2. The Ueq of Verbraeken et al., '
        f'{ueq( vu["Ca"] ):.5f} Aa^2, is '
        f'{pc( ueq( vu["Ca"] ) / rows[298.0]["Ca1"]["Uiso"][0] - 1 )} from '
        'that of Wu et al. at the same temperature.' )
    h_comment = (
        'Mean Uiso of the two H sites of CaH2 from single crystal X-ray '
        f'diffraction of Lang et al. 2010 at 150 K, {lang_h["H1"][0]}(5) and '
        f'{lang_h["H2"][0]}(5) Aa^2 (X-ray values of H are much less certain '
        f'than neutron ones). The curve of {fn} gives '
        f'{m150["mp"]["H"]:.4f} Aa^2 at 150 K. With the mass of D for H, the '
        f'force constants of the curves of {fn} give {d9["mp"]["D"]:.5f} Aa^2'
        f' at 9 K and a rise to '
        f'298 K of {rd["mp"]:.5f} Aa^2, against the mean Uiso of D in CaD2 of '
        f'Wu et al. 2007 of {d9meas:.5f} Aa^2 at 9 K and a rise of '
        f'{dmeas:.5f} Aa^2 ({pc( rd["mp"] / dmeas - 1 )}, phonondb '
        f'{pc( rd["phonondb"] / dmeas - 1 )}). The '
        'measured rise is larger than any harmonic calculation gives, a sign '
        'of anharmonic softening of the H vibrations. One VDOS describes both'
        ' H sites, whose displacements differ: Wu et al. measure Uiso of '
        f'{rows[298.0]["D1"]["Uiso"][0]:.4f} (four Ca neighbours) and '
        f'{rows[298.0]["D2"]["Uiso"][0]:.4f} Aa^2 (five) at 298 K.' )
    uij_comment = (
        'Wu et al. 2007 (CaD2, neutron powder, 9 and 298 K), Lang et al. 2010 '
        '(CaH2, single crystal X-ray, 150 K) and, on request, Verbraeken et '
        'al. 2009 (CaD2, neutron powder, 298 K). The curves have the shape of'
        f' the uij of Ca in {fn}, those of Wu et al. at 298 K, scaled to the '
        'mean squared displacement of its phonon spectrum: at 298 K U11, U22,'
        f' U33 and U13 of {lst( u298, s298 )} Aa^2 (measured '
        f'{", ".join( f"{u298[i]:.4f}" for _, i in components )} Aa^2), and '
        f'at 150 K {lst( u298, s150 )} Aa^2 (Lang et al.: '
        f'{", ".join( f"{lang_ca[0][i]:.4f}" for _, i in components )} Aa^2). '
        'The anisotropy (largest minus smallest principal value, over their '
        f'mean) is {anisotropy( u298 ):.2f} at 298 K (Verbraeken et al.: '
        f'{anisotropy( vu["Ca"] ):.2f}, Lang et al. at 150 K: '
        f'{anisotropy( lang_ca[0] ):.2f}). The H sites have the uij of D in '
        f'CaD2 of Wu et al. at 298 K, anisotropies '
        f'{anisotropy( wu_uij( 298.0 )["H1"] ):.2f} (five Ca neighbours) and '
        f'{anisotropy( wu_uij( 298.0 )["H2"] ):.2f} (four).' )
    return f"""# Validation of {fn} against the neutron spectrum
# of CaH2 and the displacements of Ca and H in CaH2 and CaD2.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = "{datafile}"
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
comment = "{vdos_comment}"

[[plot.data]]
literature = "colognesi2007_cah2_h"
element = "H"
note = "neutron spectrum, 20 K"

[[plot]]
kind = "msd"
title = "displacements of Ca"
cfg = [""]
comment = "{ca_comment}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "wu2007_cad2_ca"
element = "Ca"
note = "CaD2"

[[plot.data]]
literature = "verbraeken2009_cad2_ca"
element = "Ca"
note = "CaD2"

[[plot.data]]
literature = "lang2010_cah2_ca"
element = "Ca"

[[plot]]
kind = "msd"
title = "displacements of H"
cfg = [""]
comment = "{h_comment}"
xmin = 5
xmax = 1000

[[plot.data]]
literature = "lang2010_cah2_h"
element = "H"

[[plot]]
kind = "uij"
title = "anisotropic displacements of Ca"
cfg = [""]
comment = "{uij_comment}"
xmin = 5
xmax = 1000
max_shown = 12
max_shown_reason = "{reason}"

[[plot.data]]
literature = "wu2007_cad2_uij_ca"
note = "CaD2"

[[plot.data]]
literature = "lang2010_cah2_uij_ca"

[[plot.data]]
literature = "verbraeken2009_cad2_uij_ca"
note = "CaD2"
extra = true
"""

def ueq_cell():
    return cell['a'] * cell['b'] * cell['c']

def datalib():
    compare.export_validation( fn, validation() )
    export_literature()
    compare.export_datafile( fn_phonondb )

def main():
    print( 'cells of phonopy:', { k : ( [ round( x, 4 ) for x in
                                          phonopy_cell( k )[0] ],
                                        round( phonopy_cell( k )[1], 2 ) )
                                  for k in ( 'mp', 'phonondb' ) } )
    print_uij()
    check_uij()
    uij_effect()
    structures()
    plot_vdos()
    spectrum()
    print_morris()
    print_msd()
    plot_msd()
    print_thermo()
    plot_xs()
    datalib()

if __name__ == '__main__':
    main()
