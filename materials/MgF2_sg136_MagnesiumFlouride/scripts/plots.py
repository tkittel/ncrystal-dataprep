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
# curves (also per principal axis of the displacements), heat capacity
# against Todd (1949), heat capacity and entropy against NIST-JANAF, msd
# against neutron and X-ray diffraction, single crystal cross sections
# against Barker et al. (2008), powder cross sections against EXFOR, and
# zone centre frequencies, sound velocities and the dispersion against
# Almairac and Benoit (1974). Also a check of the uij with independent
# structure factors, and the files for ncrystal-datalib.

import csv
import itertools
import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fractions

from ncdataprep import compare, matutils, plots, review

elements = ( 'Mg', 'F' )
OLD = compare.old( 'phonondb 2018 and OCLIMAX (Ramic)' )
NEW = compare.proposed( 'own DFPT (LDA), measured cell' )
MP = compare.candidate( 'Materials Project mp-1249 (pheasy)' )
PDB = compare.candidate( 'phonondb mp-1249 (PBEsol)' )
DFPT = compare.candidate( 'own DFPT (LDA), relaxed cell' )
fn_pdb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_dfpt = fn.replace( '.ncmat', '_dfpt.ncmat' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
cifs = ( ( 'COD 9007434 (Baur 1956)', 'cod_9007434.cif' ),
         ( 'COD 9009075 (Wyckoff 1963)', 'cod_9009075.cif' ),
         ( 'COD 1526229 (Haines et al. 2001, 1.7 GPa)', 'cod_1526229.cif' ),
         ( 'mp-1249 (relaxed)', 'mp-1249.cif' ) )
# Atoms of MgF2 per barn and metre in the crystals of Barker et al. (2008,
# Table 2: N=3.071 MgF2 per b and m).
barker_N = 3 * 3.071
# Ueq (Aa^2) of the X-ray refinements of J. P. Vidal, G. Vidal-Valat, M.
# Galtier and K. Kurki-Suonio, Acta Cryst. A37 (1981) 826, Table 2 (300K),
# from U11=U22 and U33, and of W. H. Baur, Acta Cryst. B32 (1976) 2200
# (Table 4, beta11 and beta33 x1e4, room temperature taken as 293K).
vidal1981_u = { 'Mg' : ( 0.0054, 0.0039 ), 'F' : ( 0.0084, 0.0069 ) }
vidal1981 = { el : ( 2 * u11 + u33 ) / 3
              for el, ( u11, u33 ) in vidal1981_u.items() }
# Ueq (Aa^2) of the lattice dynamics in the same table (U11=U22, U33).
vidal1981_ld = { el : ( 2 * u11 + u33 ) / 3 for el, ( u11, u33 ) in
                 { 'Mg' : ( 0.0066, 0.0046 ), 'F' : ( 0.0065, 0.0068 ) }
                 .items() }
baur1976_beta = { 'Mg' : ( 71, 158 ), 'F' : ( 96, 215 ) }
baur1976 = { el : ( 2e-4 * b11 * 4.6213**2 + 1e-4 * b33 * 3.0519**2 )
             / ( 6 * np.pi**2 ) for el, ( b11, b33 ) in baur1976_beta.items() }
phonondb_uuid = '1c3552f6-be5d-42a4-a73d-ee485ca5ddc5'
directions = ( 'Gamma-M', 'Gamma-X', 'Gamma-Z' )
exfor_sets = ( ( '21660011', 'Koester 1979, powder' ),
               ( '21660023', 'Koester 1979, powder, with water' ) )
# Directions of Table 5 of Almairac and Benoit (1974) as in the dispersion
# plot, with the wave vector at xi=1 (reciprocal lattice units, xi as in
# Fig. 4: 0.5 at Z, X and M).
sound_dirs = { '[001]' : ( 'Gamma-Z', [ 0, 0, 1 ] ),
               '[100]' : ( 'Gamma-X', [ 1, 0, 0 ] ),
               '[110]' : ( 'Gamma-M', [ 1, 1, 0 ] ) }
uij_comps = ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' )

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ), ( NEW, out( fn ) ),
             ( MP, out( fn_mp ) ), ( PDB, out( fn_pdb ) ),
             ( DFPT, out( fn_dfpt ) ) )

def dfpt_keys():
    # Keys of the own DFPT results (output/<key>.json): at the measured cell
    # (proposed) and at the relaxed one.
    return ( 'dfpt_measured', 'dfpt' )

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader( line for line in inp( f ).read_text()
                                 .splitlines() if not line.startswith( '#' ) ) )

def todd():
    # T (K) and Cp (J/(K mol MgF2)) of Todd (1949), without the extrapolated
    # row.
    return produce.todd()

def table9( model ):
    # {T: {element: (Ubar, esd)}} (Aa^2) of a column of Table 9 of
    # Vidal-Valat et al. (1979), esd 0 where none is printed.
    res = {}
    for r in rows( 'vidalvalat1979_table9.csv' ):
        el, _, q = r['row_label'].partition( ' ' )
        if q == 'Ubar' and r['model'] == model:
            e = 1e-4 * float( r['esd'] ) if r['esd'] else 0.0
            res.setdefault( float( r['T_K'] ), {} )[el] = ( float(
                r['value'] ), e )
    return res

def table34( model ):
    # {T: {(element, component): (U, esd)}} (Aa^2) of a model of Tables 3
    # and 4 of Vidal-Valat et al. (1979), F at (x,x,0). F U11 of model (2)
    # at 300K is printed 0.074 for 0.0074 (Table 9): fixed.
    res = {}
    for r in rows( 'vidalvalat1979_tables3-4.csv' ):
        el, _, c = r['row_label'].partition( ' ' )
        if r['model'] != model or c not in uij_comps:
            continue
        v = float( r['value'] )
        if ( el, c, model, r['T_K'] ) == ( 'F', 'U11', 'Model (2)', '300' ):
            v /= 10
        res.setdefault( float( r['T_K'] ), {} )[( el, c )] = (
            v, 1e-4 * float( r['esd'] ) )
    return res

def extinction_range( el ):
    # Lowest and highest U/U(model 1) - 1 of U11 and U33 of an element at 52
    # and 300K, for models (3) and (2) of Vidal-Valat et al. (1979).
    m1 = table34( 'Model (1)' )
    res = []
    for model in ( 'Model (3)', 'Model (2)' ):
        r = [ u[( el, c )][0] / m1[t][( el, c )][0] - 1
              for t, u in table34( model ).items() for c in ( 'U11', 'U33' ) ]
        res.append( ( min( r ), max( r ) ) )
    return res

def ueq_extinction_range( el ):
    # Lowest and highest Ubar/Ubar(model 1) - 1 of an element at 52 and
    # 300K, for models (3) and (2) of Vidal-Valat et al. (1979, Table 9).
    m1 = table9( 'Model (1)' )
    res = []
    for model in ( 'Model (3)', 'Model (2)' ):
        r = [ u[el][0] / m1[t][el][0] - 1
              for t, u in table9( model ).items() ]
        res.append( ( min( r ), max( r ) ) )
    return res

def msd_comment( el ):
    # Comment of the msd plot of an element.
    ( lo3, hi3 ), ( lo2, hi2 ) = ueq_extinction_range( el )
    vv = table9( 'Model (1)' )[300][el][0]
    calc = { lbl : review.msd_at( f, 300 )[el] for lbl, f in
             ( ( fn, out( fn ) ), ( 'Materials Project', out( fn_mp ) ),
               ( 'phonondb', out( fn_pdb ) ) ) }
    return ( 'Single crystal diffraction. The neutron values (Vidal-Valat et'
             ' al.) are corrected for strong extinction: the other'
             ' extinction models of the publication give'
             f' {-100 * hi3:.0f} to {-100 * lo3:.0f}% or {-100 * hi2:.0f} to'
             f' {-100 * lo2:.0f}% less. The X-ray values of Vidal et al.'
             ' (1981) agree with them, but their scale and extinction were'
             ' fitted with the neutron displacements fixed. Those of Baur'
             ' (1976, a refinement of the data of Niederauer and Gottlicher'
             ' 1970) are larger, with nearly spherical ellipsoids against the'
             ' anisotropic ones of both others. Those of Baur and Khan (1971,'
             ' extra) are not corrected for extinction (uncorrected'
             ' extinction lowers refined displacements). At 300 K'
             f' {fn} is {calc[fn] / vv - 1:.0%} above the neutron value, the'
             f' Materials Project {calc["Materials Project"] / vv - 1:.0%}'
             f' and phonondb {calc["phonondb"] / vv - 1:.0%}, all below'
             ' Baur (1976). The lattice dynamics of'
             ' Galtier (1978, extra) is a shell model, not a measurement: the'
             ' one of Vidal et al. (1981, Table 2) gives'
             f' {vidal1981_ld[el]:.4f} Å² at 300 K.' )

def cod9007534_uij():
    # {element: uij} of COD 9007534 (Baur and Khan 1971), U12 of F for the
    # position of the CIF, (x,x,0).
    lines = inp( 'cod_9007534.cif' ).read_text().splitlines()
    i = lines.index( '_atom_site_aniso_U_23' ) + 1
    res = {}
    while len( p := lines[i].split() ) == 7:
        res[p[0]] = [ float( x ) for x in p[1:] ]
        i += 1
    return res

def model_uij( t ):
    # {(element, component): U} (Aa^2) of the proposed file at t (K) for the
    # sites as listed: their uij scaled to the msd of the VDOS, checked
    # against those NCrystal gives for a symmetry image (U12 up to sign).
    info = NC.createInfo( f'{out( fn )};temp={t}K' )
    msd = review.msd_at( out( fn ), t )
    q = { ai.atomData.displayLabel() : s['uij'] for ai, ( s, ) in
          zip( info.atominfos, info._query( 'sites' ), strict = True ) }
    res = {}
    for el, *_, u0 in produce.site_list():
        u = np.array( u0 ) * msd[el] / ( sum( u0[:3] ) / 3 )
        assert np.allclose( np.abs( u ), np.abs( q[el] ), rtol = 1e-6 )
        res.update( zip( ( ( el, c ) for c in uij_comps ), u,
                         strict = True ) )
    return res

def sound_vs( key ):
    # [(propagation, polarisation, ultrasonic velocity (km/s), calculated /
    # measured - 1)] of Table 5 of Almairac and Benoit (1974) against the
    # force constants of key (output/phonons.json, or output/<key>.json for
    # the own DFPT).
    res = ( json.loads( out( f'{key}.json' ).read_text() )
            if key in dfpt_keys() else review.phonopy_results( key ) )
    vs = []
    for r, s in zip( rows( 'almairac1974_table5.csv' ), res['sound'],
                     strict = True ):
        u = float( r['Ultrasonic measurements (Aleksandrov 1969)']
                   .split( '+-' )[0] )
        vs.append( ( r['Wave propagation'], r['Polarization'], u,
                     s[2] / u - 1 ) )
    return vs

def barker( fig ):
    # {T: (wavelength (nm), Sigma (1/m))} of a figure of Barker et al.
    # (fig2: Sigma, fig3: Sigma/lambda, converted to Sigma).
    out = {}
    for r in rows( f'barker2008_{fig}.csv' ):
        wl = float( r['wavelength_nm'] )
        v = float( r.get( 'Sigma_per_m' ) or wl * float(
            r['Sigma_over_lambda_per_m_per_nm'] ) )
        out.setdefault( float( r['T_K'] ), [] ).append( ( wl, v ) )
    return { t : ( np.array( [ x[0] for x in sorted( v ) ] ),
                   np.array( [ x[1] for x in sorted( v ) ] ) )
             for t, v in out.items() }

def structures():
    s = review.structures( matutils.subdir( 'results' ) / fn, inp( fn ),
                           'NCrystal 4.4.6 (COD 9007534, c=3.0159)',
                           [ ( lbl, inp( f ), None ) for lbl, f in cifs ] )
    review.print_distances( s, ( ( 'Mg', 'F', 6 ), ) )
    review.plot_structures( s, 2, 'MgF2', wl = np.linspace( 0.5, 7.0, 651 ) )

def check_uij():
    def flip( el, u ):
        return [ *u[:3], -u[3], *u[4:] ] if el == 'F' else u
    review.check_uij( matutils.subdir( 'results' ) / fn, produce.site_list(),
                      produce.hall, flip, 'U12 of F negated' )

def with_uij( uij ):
    # The results file with other uij (None: isotropic), Bragg only.
    c = NC.NCMATComposer( matutils.subdir( 'results' ) / fn )
    c.set_atomsites( [ ( el, *p, *( [ uij[el] ] if uij[el] else [] ) )
                       for el, p in produce.sites.items() ] )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_uij():
    # Bragg cross sections with the uij of phonondb (file), of COD 9007534
    # (X-ray) and without uij.
    plt = plots.plt()
    cifu = cod9007534_uij()
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = with_uij( { s[0] : s[4] for s in produce.site_list() }
                    ).scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'file (uij of phonondb)' )
    for i, ( lbl, u ) in enumerate( (
            ( 'uij of COD 9007534 (X-ray)', cifu ),
            ( 'no uij', { 'Mg' : None, 'F' : None } ) ) ):
        xs = with_uij( u ).scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, lw = 1, color = f'C{i+1}', label = lbl )
        axs[1].plot( wl, xs - ref, lw = 1, color = f'C{i+1}', label = lbl )
        print( f'Bragg, {lbl}: max |difference| to the file '
               f'{np.abs( xs - ref ).max():.3f} barn/atom' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'MgF2 at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'Difference to the file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )

def plot_vdos():
    review.plot_vdos( [ ( lbl, { e : compare.full_vdos( f, e )
                                 for e in elements } )
                        for lbl, f in dyn() ], fractions, 0.085 )

def plot_vdos_axes():
    # VDOS of phonondb (source of the uij shapes) per principal axis of the
    # displacements of each site.
    plt = plots.plt()
    f = out( 'vdos_phonondb.txt' )
    keys = f.read_text().splitlines()[2].split()[3:]
    d = np.loadtxt( f )
    E, ph = d[:,0], dict( zip( keys, d[:,1:].T, strict = True ) )
    st = review.phonopy_results()['sites']
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, ( lbl, title ) in zip( axs, ( ( 'F', 'F at (.3028,.3028,0)' ),
                                          ( 'Mg', 'Mg at (0,0,0)' ) ),
                                   strict = True ):
        for a in sorted( st[lbl]['axes'], key = lambda a: -a['U'] ):
            g = ph[a['name']]
            em = 1e3 * np.trapezoid( E * g, E )
            ax.plot( 1e3 * E, g / 1e3, lw = 1, label = (
                f"{a['name']}: U={a['U']:.4f} Aa^2 at 293K, mean E "
                f'{em:.1f} meV' ) )
        ax.plot( 1e3 * E, ph[lbl] / 1e3, 'k:', lw = 1, label = 'average' )
        ax.set_ylabel( 'VDOS per axis [1/meV]' )
        ax.set_title( f'{title}, phonondb', loc = 'left' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 80 )
    plots.save( fig, 'vdos_axes.svg' )

def plot_heatcapacity():
    # Cv of the candidates against Cp of Todd (1949), per mol of atoms, and
    # Cv/Cp-1 with the stated accuracy (0.3%). Printed: Cv/Cp-1.
    plt = plots.plt()
    T, cp = todd()
    cp = cp / 3
    Tc = np.linspace( 20, 320, 300 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = lbl, **st )
        r = compare.cv_file( f, T ) / cp - 1
        axs[1].plot( T, 100 * r, marker = 'o', ms = 2.5, **st )
        print( f'{lbl}: Cv/Cp-1 ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True )
            if np.isclose( t, [ 54.22, 62.12, 71.12, 80.02, 95.3, 115.0,
                                156.3, 206.0, 256.2, 296.5 ],
                           atol = 0.6 ).any() ) )
    axs[0].plot( T, cp, 'ko', ms = 2.5, label = compare.measured(
        'Cp, Todd 1949 (powder)' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].fill_between( [ 50, 300 ], -0.3, 0.3, color = '0.85', lw = 0 )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 20, 320 )
    plots.save( fig, 'heatcapacity.svg' )

def plot_thermo():
    review.plot_thermo( dyn(), 'F-072', 3, 1500,
                        ( 100, 200, 298.15, 500, 1000, 1500 ) )
    S, dS = produce.todd_s298
    for lbl, f in dyn():
        s0, s = 3 * compare.entropy_file( f, [ 51.0, 298.16 ] )
        print( f'{lbl}: S(298.16K) {s:.2f} J/(K mol MgF2), Todd 1949 '
               f'{S:.2f}({100 * dS:.0f}), {s / S - 1:+.1%}; S(51K) {s0:.2f},'
               f' gain from 51 to 298.16K {s - s0:.2f}, measured'
               f' {produce.todd_ds:.2f},'
               f' {( s - s0 ) / produce.todd_ds - 1:+.2%}' )

def plot_msd():
    # msd of the candidates against the Ueq of single crystal diffraction,
    # and the lattice dynamics of Galtier (1978, in Table 9 of Vidal-Valat
    # et al.) and of Vidal et al. (1981, Table 2).
    vv = table9( 'Model (1)' )
    meas = [ ( compare.measured( f'Vidal-Valat 1979, neutron, {t:g}K' ), t,
               { e : u[0] for e, u in v.items() } )
             for t, v in vv.items() ]
    meas += [
        ( compare.measured( 'Vidal 1981, X-ray, 300K' ), 300, vidal1981 ),
        ( compare.measured( 'Baur 1976, X-ray, RT' ), 293, baur1976 ),
        ( compare.measured( 'Baur and Khan 1971, X-ray' ), 300,
          { e : u[0] for e, u in
            table9( 'Baur & Khan (1971) (X-ray)' )[300].items() } ) ]
    calc = [ ( f'Galtier 1978, lattice dynamics, {t:g}K', t,
               { e : u[0] for e, u in v.items() } )
             for t, v in table9( 'Galtier (1978)' ).items() ]
    calc.append( ( 'Vidal 1981, lattice dynamics, 300K', 300, vidal1981_ld ) )
    review.plot_msd( dyn(), elements, meas, calc, tmax = 600 )
    for lbl, t, u in meas + calc:
        print( f'{lbl}: ' + ', '.join(
            f'{e} {u[e]:.5f} ' + ' '.join(
                f'{v[e] / u[e] - 1:+.0%}' for v in
                ( review.msd_at( f, t ) for _, f in dyn() ) )
            for e in elements ) + ' (curves in the order of dyn() / data'
               ' - 1)' )

def xs_per_m( f, T, wl ):
    # Sigma (1/m) of a data file without Bragg scattering at T (K),
    # wavelengths in nm, for the crystals of Barker et al.
    m = NC.load( f'{f};temp={T}K;bragg=0' )
    return barker_N * compare.total_xs( m, 10 * wl )

def plot_barker():
    # Sigma/lambda of the candidates (no Bragg scattering) against the single
    # crystals of Barker et al. (Fig. 2: time of flight at 293 and 77K, open
    # symbols, Fig. 3: monochromatic beams, closed). Printed: mean ratio
    # measured/calculated in wavelength bins.
    plt = plots.plt()
    f2, f3 = barker( 'fig2' ), barker( 'fig3' )
    wl = np.linspace( 0.25, 2.0, 351 )
    fig, axs = plt.subplots( 2, 2, figsize = ( 6.4, 6.0 ),
                             layout = 'constrained' )
    bins = ( 0.1, 0.2, 0.3, 0.45, 0.65, 0.9, 1.5, 2.01 )
    for ax, T in zip( axs.flat, ( 77, 293, 373, 523 ), strict = True ):
        ymax = 0.0
        for ( lbl, f ), st in zip( dyn(), compare.styles(
                [ lb for lb, _ in dyn() ] ), strict = True ):
            y = xs_per_m( f, T, wl ) / wl
            ymax = max( ymax, 1.25 * y[ wl >= 0.3 ].max() )
            ax.plot( wl, y, label = lbl if T == 77 else None, **st )
            for name, d, src in ( ( 'Fig. 2', f2, 'time of flight' ),
                                  ( 'Fig. 3', f3, 'monochromatic' ) ):
                if T not in d:
                    continue
                w, s = d[T]
                r = s / xs_per_m( f, T, w )
                print( f'{T}K, {name} ({src}) / {lbl}: ' + ', '.join(
                    f'{lo:g}-{hi:g}nm {r[( w >= lo ) & ( w < hi )].mean():.3f}'
                    for lo, hi in itertools.pairwise( bins )
                    if ( ( w >= lo ) & ( w < hi ) ).any() ) )
        for d, mk, lbl in ( ( f2, 'o', 'Barker 2008, time of flight '
                              '(Fig. 2)' ),
                            ( f3, 's', 'Barker 2008, monochromatic '
                              '(Fig. 3)' ) ):
            if T in d:
                w, s = d[T]
                ax.plot( w, s / w, mk, ms = 2.5, color = 'k',
                         mfc = 'none' if mk == 'o' else 'k',
                         label = compare.measured( lbl ) if T == 293
                         else None )
        # absorption alone (0.0822 b per MgF2 at 0.1798 nm):
        ax.axhline( barker_N / 3 * 0.0822 / 0.1798, color = '0.6', lw = 0.5,
                    ls = ':' )
        ax.set_title( f'{T}K', loc = 'left' )
        ax.set_xlim( 0.25, 2.0 )
        ax.set_ylim( 0, ymax )
    for ax in axs[:,0]:
        ax.set_ylabel( 'Sigma / wavelength [1/(m nm)]' )
    for ax in axs[1]:
        ax.set_xlabel( 'Neutron wavelength [nm]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'xs_barker.svg' )

def plot_exfor():
    # Powder cross sections of Koester et al. (1979, EXFOR, per MgF2)
    # against the candidates at 293K.
    plt = plots.plt()
    E = np.geomspace( 1e-4, 10, 800 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        m = NC.load( f'{f};temp=293.15K' )
        ax.plot( E, compare.total_xs( m, NC.ekin2wl( E ) ), label = lbl,
                 **st )
        for s, _ in exfor_sets:
            e, xs, _ = compare.exfor( s )
            print( f'EXFOR {s} / {lbl}: ' + ', '.join(
                f'{x:g}eV {y / 3 / compare.total_xs( m, NC.ekin2wl( x ) ):.3f}'
                for x, y in zip( e, xs, strict = True ) ) )
    for ( s, lbl ), mk in zip( exfor_sets, 'os', strict = True ):
        e, xs, cols = compare.exfor( s )
        ax.errorbar( e, xs / 3, np.asarray( cols['DATA-ERR'] ) / 3, fmt = mk,
                     ms = 4, color = 'k', mfc = 'none',
                     label = compare.measured( f'{lbl} ({s}), /3' ) )
    ax.set_xscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Total cross section [barn/atom]' )
    ax.set_xlim( E[0], E[-1] )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'xs_exfor.svg' )

def plot_xs():
    # Total cross sections of the old and proposed file, polycrystal and
    # without Bragg scattering, at 293.15 and 77K.
    plt = plots.plt()
    wl = np.linspace( 0.3, 8.0, 1540 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    files = ( ( 'NCrystal 4.4.6 file', inp( fn ) ),
              ( 'proposed file', out( fn ) ) )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files, ( '--', '-' ), strict = True ):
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

def zone_centre():
    # Frequencies at Gamma and sound velocities of the force constants
    # (output/phonons.json, output/dfpt.json) against Almairac and Benoit
    # (1974, Tables 4 and 5), printed.
    t4 = rows( 'almairac1974_table4.csv' )
    res = { k : review.phonopy_results( k ) for k in ( 'phonondb', 'mp' ) }
    for k in dfpt_keys():
        res[k] = json.loads( out( f'{k}.json' ).read_text() )
    meas = {}
    for r in t4:
        v = [ r[k] for k in ( 'Raman (Porto et al 1967)',
                              'Infrared (Barker 1964)', 'Neutrons' ) if r[k] ]
        meas.setdefault( r['Assignment'].split()[0], [] ).append(
            ( r['Assignment'], v[0] if v else '' ) )
    print( 'Gamma (THz), measured (Table 4, Raman/IR/neutron):',
           ', '.join( f'{a} {v}' for x in meas.values() for a, v in x ) )
    for k, v in res.items():
        print( f'{k}: Gamma ' + ', '.join( f'{lbl} {f:.2f}' for lbl, f in
                                           v['gamma']['modes'] )
               + '; LO ' + ', '.join(
                   f'{d} ' + ' '.join( f'{f:.2f}' for f in x )
                   for d, x in v['gamma']['lo'].items() ) )
    sv = { k : sound_vs( k ) for k in res }
    for i, ( d, p, u, _ ) in enumerate( sv['mp'] ):
        print( f'sound {d} {p}: ultrasonic {u:.3f} km/s, ' + ', '.join(
            f'{k} {v[i][3]:+.1%}' for k, v in sv.items() ) )

def dispersion():
    # Points of Almairac and Benoit (1974, Fig. 4): {direction: [(label,
    # xi, f (THz), unsure)]}.
    res = {}
    for r in rows( 'almairac1974_fig4.csv' ):
        res.setdefault( r['direction'], [] ).append(
            ( r['representation'], float( r['xi'] ),
              float( r['frequency_THz'] ), r['symbol_unsure'] == '1' ) )
    return res

def calc_bands():
    # {key: bands} of the calculations (output/phonons.json, dfpt.json).
    res = { k : review.phonopy_results( k )['bands']
            for k in ( 'phonondb', 'mp' ) }
    for k in dfpt_keys():
        res[k] = json.loads( out( f'{k}.json' ).read_text() )['bands']
    return res

def plot_dispersion():
    # Branches of the calculations against the points of Almairac and Benoit
    # (1974, Fig. 4), and, printed, the mean and rms of f/f_calc-1 against
    # the nearest calculated branch at the xi of each point above 1 THz (an
    # optimistic measure, as a point can be matched to the wrong branch).
    plt = plots.plt()
    meas = dispersion()
    calc = calc_bands()
    lbl = { 'phonondb' : PDB, 'mp' : MP, 'dfpt' : DFPT,
            'dfpt_measured' : NEW }
    fig, axs = plt.subplots( 1, 3, figsize = ( 9.6, 4.2 ), sharey = True,
                             layout = 'constrained' )
    lbls = tuple( lb for lb, _ in dyn() )
    sts = dict( zip( lbls, compare.styles( lbls ), strict = True ) )
    for ax, dn in zip( axs, directions, strict = True ):
        for k, b in calc.items():
            st = sts[lbl[k]]
            for i, f in enumerate( b[dn]['branches'] ):
                ax.plot( b[dn]['xi'], f, lw = 0.8, color = st['color'],
                         ls = st.get( 'ls', '-' ),
                         label = lbl[k] if i == 0 and dn == directions[0]
                         else None )
        reps = sorted( { r[0] for r in meas[dn] } )
        for rep, mk in zip( reps, 'sodv', strict = False ):
            p = [ r for r in meas[dn] if r[0] == rep ]
            ax.plot( [ r[1] for r in p ], [ r[2] for r in p ], mk,
                     ms = 4, mfc = 'none', mec = 'k',
                     label = f'{rep} (measured)' )
        ax.set_title( dn, fontsize = 9 )
        ax.set_xlim( 0, 0.5 )
        ax.set_xlabel( 'xi [r.l.u.]' )
        ax.legend( [ h for h in ax.get_lines() if 'measured' in
                     h.get_label() ], [ h.get_label() for h in ax.get_lines()
                                        if 'measured' in h.get_label() ],
                   frameon = False, fontsize = 6, loc = 'upper left',
                   ncols = 2 )
    calc_lines = [ h for h in axs[0].get_lines()
                   if h.get_label() in lbl.values() ]
    fig.legend( calc_lines, [ h.get_label() for h in calc_lines ],
                loc = 'outside upper center', ncols = 4, frameon = False,
                fontsize = 7 )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, 21 )
    plots.save( fig, 'dispersion.svg' )
    for k, b in calc.items():
        dev = { dn : [] for dn in directions }
        for dn in directions:
            xi = np.array( b[dn]['xi'] )
            br = np.array( b[dn]['branches'] )
            for _, x, f, _u in meas[dn]:
                if f < 1.0:
                    continue
                fc = np.array( [ np.interp( x, xi, y ) for y in br ] )
                dev[dn].append( f / fc[np.abs( fc - f ).argmin()] - 1 )
        allv = np.concatenate( [ dev[dn] for dn in directions ] )
        low = np.concatenate( [ [ v for v, ( _, _, f, _u ) in zip(
            dev[dn], ( m for m in meas[dn] if m[2] >= 1.0 ), strict = True )
                                  if f < 4.0 ] for dn in directions ] )
        print( f'dispersion {k}: below 4 THz mean {low.mean():+.1%} rms '
               f'{np.sqrt( ( low**2 ).mean() ):.1%} ({len( low )} points)' )
        print( f'dispersion {k}: f/f_calc-1 mean {allv.mean():+.1%} rms '
               f'{np.sqrt( ( allv**2 ).mean() ):.1%} ({len( allv )} points); '
               + ', '.join( f'{dn} {np.mean( dev[dn] ):+.1%}/'
                            f'{np.sqrt( np.mean( np.square( dev[dn] ) ) ):.1%}'
                            for dn in directions ) )

def summary():
    review.summary( [ ( 'NCrystal 4.4.6', inp( fn ) ),
                      *( ( lbl, f ) for lbl, f in dyn() ) ], elements )
    review.phonopy_summary( ( 'phonondb', 'mp' ) )
    for k in dfpt_keys():
        d = json.loads( out( f'{k}.json' ).read_text() )
        print( f'own DFPT ({k}): cell', d['cell'], 'pressure (kbar)',
               d['dft'].get( 'pressure_kbar', 0 ), 'atoms',
               d['dft']['atoms'], 'check at A (direct, interpolated):',
               d['check_A'] )

bands_d2 = { k : max( review.phonopy_results( k )['bands'][dn]
                      ['max_second_difference'] for dn in directions )
             for k in ( 'phonondb', 'mp' ) }
bands_d2['dfpt_measured'] = max(
    b['max_second_difference'] for b in json.loads(
        out( 'dfpt_measured.json' ).read_text() )['bands'].values() )

# Numbers for the comments of the validation plots: sound velocities of
# the proposed file, the Materials Project and phonondb against the
# ultrasonic ones, and uij at 52 and 300K of the proposed file and of
# Vidal-Valat et al. (1979).
def soft_wave( vs ):
    return next( x for x in vs if x[:2] == ( '[110]', '[1-10]' ) )
sv_new = sound_vs( 'dfpt_measured' )
sv_soft = soft_wave( sv_new )
sv_new_rest = [ x[3] for x in sv_new if x is not sv_soft ]
sv_mp_soft = soft_wave( sound_vs( 'mp' ) )[3]
assert sv_mp_soft < -1 # imaginary
sv_pdb = [ x[3] for x in sound_vs( 'phonondb' ) ]
assert max( sv_pdb ) < 0
vectors = ', '.join( f'"{d}" = {v}'
                     for d, v in sorted( sound_dirs.values() ) )
uij_calc = { t : model_uij( t ) for t in ( 52, 300 ) }
uij_vv = table34( 'Model (1)' )

# Numbers for the comments and reasons of the validation file, per
# candidate: Cv/Cp - 1 from 54 to 115K (Todd), entropy gain from 51 to
# 298.16K over the measured one - 1, and measured / calculated - 1 of the
# time of flight data at 293K from 0.1 to 0.3 nm (mean of the bins 0.1-0.2
# and 0.2-0.3 nm). Also the msd at 300K of the Materials Project over that
# of the proposed file - 1.
cand = { 'new' : out( fn ), 'mp' : out( fn_mp ), 'pdb' : out( fn_pdb ),
         'dfpt' : out( fn_dfpt ) }
def cv_range( f ):
    T, cp = todd()
    k = ( T > 50 ) & ( T < 120 )
    r = 100 * ( 3 * compare.cv_file( f, T[k] ) / cp[k] - 1 )
    return f'{r.min():+.1f} to {r.max():+.1f}'
def ds_rel( f ):
    s0, s = 3 * compare.entropy_file( f, [ 51.0, 298.16 ] )
    return f'{( s - s0 ) / produce.todd_ds - 1:+.1%}'
def tof_range( f ):
    w, sm = barker( 'fig2' )[293]
    r = [ ( sm[k] / xs_per_m( f, 293, w[k] ) ).mean() - 1
          for k in ( ( w >= lo ) & ( w < hi )
                     for lo, hi in ( ( 0.1, 0.2 ), ( 0.2, 0.3 ) ) ) ]
    return f'{100 * min( r ):+.1f} to {100 * max( r ):+.1f}%'
cvr = { k : cv_range( f ) for k, f in cand.items() }
dsr = { k : ds_rel( f ) for k, f in cand.items() }
tof = { k : tof_range( f ) for k, f in cand.items() }
msd_mp = review.msd_at( out( fn_mp ), 300 )
msd_prop = review.msd_at( out( fn ), 300 )
msdr = { el : f'{msd_mp[el] / msd_prop[el] - 1:.0%}' for el in elements }
print( 'Validation numbers:', cvr, dsr, tof, msdr )

def uij_comment( el ):
    # Comment of the uij plot of an element (U12 of curve and data checked
    # to agree in sign at 300K).
    assert uij_calc[300][( el, 'U12' )] * uij_vv[300][( el, 'U12' )][0] > 0
    def calc( c, t ):
        return f'{uij_calc[t][( el, c )]:.4f}'
    def meas( c, t ):
        u, e = uij_vv[t][( el, c )]
        return f'{u:.4f}({round( 1e4 * e )})'
    ( lo3, hi3 ), ( lo2, hi2 ) = extinction_range( el )
    s = ( 'Single crystal diffraction: neutrons at 52 and 300 K (Vidal-Valat'
          ' et al., corrected for strong extinction: the other extinction'
          ' models of the publication give U11 and U33'
          f' {-100 * hi3:.0f} to {-100 * lo3:.0f}% or {-100 * hi2:.0f} to'
          f' {-100 * lo2:.0f}% lower), and X-rays at room temperature (extra).'
          f' The curves have the shape of the uij of {fn} at all'
          ' temperatures, scaled to the msd of its phonon spectrum.' )
    if el == 'Mg':
        r = uij_calc[52][( el, 'U11' )] / uij_calc[52][( el, 'U33' )]
        rm = uij_vv[52][( el, 'U11' )][0] / uij_vv[52][( el, 'U33' )][0]
        return s + ( f' At 300 K they give U11 {calc( "U11", 300 )} and U33'
                     f' {calc( "U33", 300 )} Å², measured'
                     f' {meas( "U11", 300 )} and {meas( "U33", 300 )}. At 52'
                     f' K the measured shape is rounder (U11/U33 {rm:.2f},'
                     f' against {r:.2f}) and U12 is {meas( "U12", 52 )},'
                     f' against {calc( "U12", 52 )}.' )
    return s + ( f' At 300 K they give U11, U33 and U12 of'
                 f' {calc( "U11", 300 )}, {calc( "U33", 300 )} and'
                 f' {calc( "U12", 300 )} Å², measured {meas( "U11", 300 )},'
                 f' {meas( "U33", 300 )} and {meas( "U12", 300 )}. At 52 K'
                 f' they give {calc( "U11", 52 )}, {calc( "U33", 52 )} and'
                 f' {calc( "U12", 52 )} Å², measured {meas( "U11", 52 )},'
                 f' {meas( "U33", 52 )} and {meas( "U12", 52 )}: the measured'
                 ' displacements are rounder at 52 K.' )

validation = f"""\
# Validation of {fn} against the total cross
# sections of single crystals and powders, the heat capacity, the entropy,
# the displacements (msd and uij) from neutron and X-ray diffraction, and
# the phonon dispersion with the frequencies at the zone centre and the
# sound velocities.

[[datafile]]
file = "{fn_mp}"
label = "Materials Project"
reason = "VDOS from the force constants of the Materials Project \
(pheasy, mp-1249, with Born charges). These force constants are unstable: \
the shear wave along [110] has imaginary frequencies near the zone centre \
(down to -1.5 THz), left out of the spectrum. Its heat capacity is closer \
to the measured one from 54 to 115K (Cv/Cp-1 {cvr['mp']}%, against \
{cvr['new']}%), its entropy gain from 51 to 298K too ({dsr['mp']}, \
against {dsr['new']}), and so is its cross section for thermal neutrons \
at 293K (time of flight data over the curve from 0.1 to 0.3 nm \
{tof['mp']}, against {tof['new']}). But it fits the measured dispersion \
less well (rms 7.3% against 3.6%), and its displacements at 300K are \
{msdr['Mg']} (Mg) and {msdr['F']} (F) larger than those of {fn}, which \
are already above the neutron values."
extra = true

[[datafile]]
file = "{fn_pdb}"
label = "phonondb (PBEsol)"
reason = "VDOS from the phonon calculation of phonondb (PBEsol, mp-1249, \
with Born charges), for comparison: as the curves of NCrystal 4.4.6, which \
come from an earlier version of the same calculation, its heat capacity is \
too high (Cv/Cp-1 {cvr['pdb']}% from 54 to 115K), as the calculated \
acoustic and low optical phonons are 1 to 11% softer than measured."
extra = true

[[datafile]]
file = "{fn_dfpt}"
label = "DFPT (LDA), relaxed cell"
reason = "VDOS from the same DFPT calculation as {fn}, but at the cell \
relaxed with the LDA, with a volume 2.5% below the measured one: there \
the soft B1g mode is 20% low and the modes above 8 THz are 1 to 7% high, \
so the heat capacity is 2 to 3% below the measured one above 150K (and \
up to 3.2% above it from 54 to 95K) and the entropy gain from 51 to 298K \
differs by {dsr['dfpt']}. Its displacements are the closest to the neutron \
values."
extra = true

[[plot]]
kind = "total_xs"
title = "single crystals, 293K and 77K, time of flight"
cfg = ["bragg=0", "temp=77K;bragg=0"]
comment = "Time of flight transmission of single crystals (Barker et al., \
digitised): compare them with the curves without Bragg scattering. At 77K the \
measured cross section from 0.3 to 1.5 nm is 18 to 32% below the curve, and \
little above absorption alone. The incoherent elastic scattering of Mg in the \
curves (incoherent cross section 0.08(6) b) is already larger than all the \
scattering measured, so the treatment of coherent inelastic scattering in the \
incoherent approximation cannot explain the difference alone: a smaller \
incoherent cross section of Mg or a smaller absorption (5% of it would be \
enough at 1 nm) can. At 293K from 0.1 to 0.3 nm the measurements over \
the curve are {tof['new']}, over those of the Materials Project \
{tof['mp']}. Below 0.2 nm the measurements may include some Bragg \
scattering of the crystals, which would raise them, so this range weighs \
less than the cold one."
xmin = 2e-4
xmax = 0.1

[[plot.data]]
literature = "barker2008_mgf2_tof"
divide_by = 3
note = "single crystal"

[[plot]]
kind = "total_xs"
title = "single crystals, 77K to 523K, monochromatic"
cfg = ["bragg=0", "temp=373K;bragg=0", "temp=523K;bragg=0"]
extra_cfg = ["temp=77K;bragg=0"]
comment = "Monochromatic beams (wavelength spread 15%) through single \
crystals (Barker et al., digitised): compare them with the curves without \
Bragg scattering. At 293K they are 3 to 8% below the time of flight \
data."
xmin = 2e-4
xmax = 0.02

[[plot.data]]
literature = "barker2008_mgf2_mono"
divide_by = 3
note = "single crystal"
extra_temperatures = [77]

[[plot]]
kind = "total_xs"
title = "powders"
cfg = [""]
comment = "Powder of Koester et al. at 0.68 meV and at 1.26 and 5.19 eV. \
The value at 0.68 meV is raised by water in the powder (its measured \
absorption is 50% above that of MgF2)."
xmin = 1e-4

[[plot.data]]
exfor = "21660011"
divide_by = 3
note = "powder"

[[plot.data]]
exfor = "21660023"
divide_by = 3
note = "powder, with water"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "A harmonic heat capacity (Cv) cannot exceed the measured Cp: \
Cp-Cv is about 1% at 300K and less below. No data file stays below the \
measured Cp (accuracy 0.3%) from 54 to 115K. Cv/Cp-1 there: \
{cvr['new']}% ({fn}), {cvr['mp']}% (Materials Project), {cvr['pdb']}% \
(phonondb), {cvr['dfpt']}% (DFPT at the relaxed cell)."
xmin = 20
xmax = 320

[[plot.data]]
literature = "todd1949_mgf2"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Entropy at 298.16K from the measured heat capacity of Todd \
(54 to 296K), of which 0.54 cal/(K mol), or 4%, is extrapolated below \
51K. All data files put less below 51K (0.46 to 0.49 cal/(K mol)), \
although their heat capacity is above the measured one at 54K, so the \
extrapolation is probably too high. The measured part, the gain from 51 to \
298.16K (13.14 cal/(K mol)), is a better test: {fn} gives \
{dsr['new']}, the Materials Project {dsr['mp']}, phonondb {dsr['pdb']} \
and the DFPT at the relaxed cell {dsr['dfpt']}. A harmonic gain should be \
a little below the measured one (by about 0.5% if Cp-Cv is 1% at 300K)."
xmin = 20
xmax = 320

[[plot.data]]
literature = "todd1949_mgf2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Mg"
cfg = [""]
comment = "{msd_comment( 'Mg' )}"
xmin = 5
xmax = 600

[[plot.data]]
literature = "vidalvalat1979_mgf2_mg"
element = "Mg"

[[plot.data]]
literature = "galtier1978_mgf2_mg"
element = "Mg"
extra = true

[[plot.data]]
literature = "vidal1981_mgf2_mg"
element = "Mg"

[[plot.data]]
literature = "baur1976_mgf2_mg"
element = "Mg"

[[plot.data]]
literature = "baurkhan1971_mgf2_mg"
element = "Mg"
extra = true

[[plot]]
kind = "msd"
title = "displacements of F"
cfg = [""]
comment = "{msd_comment( 'F' )}"
xmin = 5
xmax = 600

[[plot.data]]
literature = "vidalvalat1979_mgf2_f"
element = "F"

[[plot.data]]
literature = "galtier1978_mgf2_f"
element = "F"
extra = true

[[plot.data]]
literature = "vidal1981_mgf2_f"
element = "F"

[[plot.data]]
literature = "baur1976_mgf2_f"
element = "F"

[[plot.data]]
literature = "baurkhan1971_mgf2_f"
element = "F"
extra = true

[[plot]]
kind = "uij"
title = "anisotropic displacements of Mg"
cfg = [""]
comment = "{uij_comment( 'Mg' )}"
xmin = 5
xmax = 600

[[plot.data]]
literature = "vidalvalat1979_mgf2_uij_mg"

[[plot.data]]
literature = "vidal1981_mgf2_uij_mg"
extra = true

[[plot.data]]
literature = "baur1976_mgf2_uij_mg"
extra = true

[[plot.data]]
literature = "baurkhan1971_mgf2_uij_mg"
extra = true

[[plot]]
kind = "uij"
title = "anisotropic displacements of F"
cfg = [""]
comment = "{uij_comment( 'F' )}"
xmin = 5
xmax = 600

[[plot.data]]
literature = "vidalvalat1979_mgf2_uij_f"

[[plot.data]]
literature = "vidal1981_mgf2_uij_f"
extra = true

[[plot.data]]
literature = "baur1976_mgf2_uij_f"
extra = true

[[plot.data]]
literature = "baurkhan1971_mgf2_uij_f"
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of MgF2 was found."

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-M", "Gamma-X", "Gamma-Z"]
direction_vectors = {{ {vectors} }}
comment = "Measured at room temperature, against the branches of the \
calculations behind the phonon spectra of {fn} (own DFPT \
at the measured cell), {fn_mp} (Materials Project) and \
{fn_pdb} (phonondb). xi is along (xi,xi,0), (xi,0,0) and \
(0,0,xi) in reciprocal lattice units of the tetragonal cell. At the zone \
centre: Raman, infrared and neutron frequencies, the infrared ones with \
the longitudinal optical modes (up to 18.75 THz). Lines from the zone \
centre: ultrasonic sound velocities. The calculation of {fn} gives them within \
{min( sv_new_rest ):+.0%} to {max( sv_new_rest ):+.0%}, apart from the \
shear wave along [110] polarised along [1-10] ({sv_soft[2]:.2f} km/s), \
{sv_soft[3]:.0%} too fast (imaginary in the Materials Project), and \
phonondb {-100 * max( sv_pdb ):.0f} to {-100 * min( sv_pdb ):.0f}% too \
slow."

[[plot.data]]
literature = "almairac1974_mgf2"

[[plot.data]]
literature = "porto1967_mgf2"

[[plot.data]]
literature = "almairac1974_mgf2_sound"

[[plot.data]]
literature = "ncrystal_dataprep_dfpt_mgf2"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through \
crossings by eigenvector overlap: the largest second difference along a \
branch is {bands_d2['dfpt_measured']:.2f} THz, and the curves were checked \
by eye."
vdos_of_cfg = ""

[[plot.data]]
literature = "materialsproject_mp1249_mgf2"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through \
crossings by eigenvector overlap, imaginary frequencies given as \
negative: the largest second difference along a branch is \
{bands_d2['mp']:.2f} THz, where the imaginary shear branch along Gamma-M \
turns real, and the curves were checked by eye."
vdos_of_datafile = "{fn_mp}"

[[plot.data]]
literature = "togo_phonondb_mp1249_mgf2"
line = true
line_reason = "Branches at steps of 0.01 in xi, followed through \
crossings by eigenvector overlap: the largest second difference along a \
branch is {bands_d2['phonondb']:.2f} THz, and the curves were checked by \
eye."
vdos_of_datafile = "{fn_pdb}"
"""

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

OWN = { 'authors' : [ 'NCrystal developers' ], 'title' : 'Phonons of MgF2,'
        f' DFPT calculation for {fn}', 'publication' : 'ncrystal-dataprep'
        ' (materials/MgF2_sg136_MagnesiumFlouride)', 'year' : 2026,
        'url' : 'https://github.com/tkittel/ncrystal-dataprep/blob/HEAD/'
        'materials/MgF2_sg136_MagnesiumFlouride/README.md#own-calculation' }

VV = ref( [ 'G.Vidal-Valat', 'J.-P.Vidal', 'C.M.E.Zeyen',
            'K.Kurki-Suonio' ], 'Neutron diffraction study of magnesium'
          ' fluoride single crystals', 'Acta Crystallographica B35 (1979)'
          ' 1584-1590', 1979, '10.1107/S0567740879007184' )

VIDAL = ref( [ 'J.P.Vidal', 'G.Vidal-Valat', 'M.Galtier', 'K.Kurki-Suonio' ],
             'X-ray study of the charge distribution in MgF2',
             'Acta Crystallographica A37 (1981) 826-837', 1981,
             '10.1107/S0567739481001824' )
BAUR = ref( [ 'W.H.Baur' ], 'Rutile-type compounds. V. Refinement of MnO2'
            ' and MgF2', 'Acta Crystallographica B32 (1976) 2200-2204', 1976,
            '10.1107/S0567740876007371' )
BK = ref( [ 'W.H.Baur', 'A.A.Khan' ], 'Rutile-type compounds. IV. SiO2, GeO2'
          ' and a comparison with other rutile-type structures',
          'Acta Crystallographica B27 (1971) 2133-2139', 1971,
          '10.1107/S0567740871005466' )
ALMAIRAC = ref( [ 'R.Almairac', 'C.Benoit' ], 'Lattice dynamics of magnesium'
                ' fluoride', 'Journal of Physics C 7 (1974) 2614-2626', 1974,
                '10.1088/0022-3719/7/15/011' )

def export_msd():
    vv, gal = table9( 'Model (1)' ), table9( 'Galtier (1978)' )
    bk = table9( 'Baur & Khan (1971) (X-ray)' )[300]
    for el in elements:
        e = el.lower()
        T = sorted( vv )
        compare.export_literature(
            f'vidalvalat1979_mgf2_{e}', VV,
            f'Mean squared displacement (Ubar) of {el} in MgF2 at 52 and'
            ' 300 K, from neutron diffraction on a single crystal (D9 at the'
            ' ILL), Table 9 of the publication, their model (1) (isotropic'
            ' extinction of type I, strong: y down to 0.47). Other extinction'
            ' models of the publication give values 10% lower (model 3) or'
            ' much lower (model 2, worse fit).',
            'msd', [ { 'temperatures_K' : T,
                       'msd_AA2' : [ vv[t][el][0] for t in T ],
                       'msd_err_AA2' : [ vv[t][el][1] for t in T ] } ] )
        T = sorted( gal )
        compare.export_literature(
            f'galtier1978_mgf2_{e}', VV,
            f'Mean squared displacement (Ubar) of {el} in MgF2 at 52 and'
            ' 300 K from the lattice dynamics of M. Galtier (1978, a model'
            ' fitted to the measured phonons), as given in Table 9 of the'
            ' publication. A calculation, not a measurement: the lattice'
            ' dynamics of the same group in J. P. Vidal et al., Acta Cryst.'
            ' A37 (1981) 826, Table 2, gives'
            f' {vidal1981_ld[el]:.4f} Aa^2 at 300 K.'
            + ( ' The printed 52 K values of Mg are not'
                                ' consistent with each other: their mean is'
                                ' 0.0025, not 0.0027.' if el == 'Mg'
                                else '' ),
            'msd', [ { 'temperatures_K' : T,
                       'msd_AA2' : [ gal[t][el][0] for t in T ] } ],
            calculated = True )
        compare.export_literature(
            f'vidal1981_mgf2_{e}', VIDAL,
            f'Mean squared displacement (Ueq) of {el} in MgF2 at 300 K, from'
            ' the anisotropic displacements (U11, U33) of X-ray diffraction'
            ' (Mo Ka) on a single crystal sphere, Table 2 of the publication,'
            ' corrected for extinction and thermal diffuse scattering.',
            'msd', [ { 'temperatures_K' : [ 300.0 ],
                       'msd_AA2' : [ round( vidal1981[el], 5 ) ] } ] )
        compare.export_literature(
            f'baur1976_mgf2_{e}', BAUR,
            f'Mean squared displacement (Ueq) of {el} in MgF2 at room'
            ' temperature (taken as 293 K), from the anisotropic beta of'
            ' X-ray diffraction (Mo Ka) on a single crystal, Table 4 of the'
            ' publication, with a=4.6213 and c=3.0519 Aa.',
            'msd', [ { 'temperatures_K' : [ 293.0 ],
                       'msd_AA2' : [ round( baur1976[el], 5 ) ] } ] )
        compare.export_literature(
            f'baurkhan1971_mgf2_{e}', BK,
            f'Mean squared displacement (Ubar) of {el} in MgF2 at room'
            ' temperature, from X-ray diffraction on a single crystal, as'
            ' given in Table 9 of G. Vidal-Valat et al., Acta Cryst. B35'
            ' (1979) 1584 (at 300 K). No correction for extinction.',
            'msd', [ { 'temperatures_K' : [ 300.0 ],
                       'msd_AA2' : [ bk[el][0] ] } ] )

def export_barker():
    br = ref( [ 'J.G.Barker', 'D.F.R.Mildner', 'J.A.Rodriguez',
                'P.Thiyagarajan' ], 'Neutron transmission of single-crystal'
              ' magnesium fluoride', 'Journal of Applied Crystallography 41'
              ' (2008) 1003-1008', 2008, '10.1107/S0021889808032858' )
    def series( d ):
        return [ { 'temperature_K' : t,
                   'energy_eV' : [ round( float( x ), 7 ) for x in
                                   NC.wl2ekin( 10 * w ) ],
                   'xs_barn' : [ round( float( x ), 4 ) for x in
                                 s / ( barker_N / 3 ) ] }
                 for t, ( w, s ) in sorted( d.items() ) ]
    common = ( ' Digitised from the figure of the publication. The measured'
               ' attenuation coefficients Sigma (1/m) are given as cross'
               ' sections per MgF2, Sigma/N with N = 3.071 MgF2 per barn and'
               ' metre (Table 2 of the publication).' )
    compare.export_literature(
        'barker2008_mgf2_tof', br,
        'Total cross section of single crystals of MgF2 (prisms, 108 to'
        ' 127 mm thick) by time of flight transmission: SAND at IPNS at'
        ' 293 K and DCS at the NCNR at 77 K, Fig. 2 of the publication.'
        + common, 'total_xs', series( barker( 'fig2' ) ) )
    compare.export_literature(
        'barker2008_mgf2_mono', br,
        'Total cross section of single crystals of MgF2 with monochromatic'
        ' beams (wavelength spread 15%) on SANS instruments and a perfect'
        ' crystal diffractometer of the NCNR, at 77, 293, 373 and 523 K,'
        ' Fig. 3 of the publication (closed symbols).' + common,
        'total_xs', series( barker( 'fig3' ) ) )

def export_dispersion():
    # Literature data for the dispersion plot: the points of Almairac and
    # Benoit (Fig. 4: one series per direction and representation, without
    # those at Gamma, Table 4: one series per representation and method at
    # Gamma) and the branches of the own DFPT at the measured cell, of
    # phonondb and of the Materials Project (one series per branch).
    series = []
    n = unsure = 0
    for dn, allpts in dispersion().items():
        pts = [ x for x in allpts if x[1] > 0 ]
        n += len( pts )
        unsure += sum( x[3] for x in pts )
        for rep in sorted( { p[0] for p in pts } ):
            p = sorted( ( x for x in pts if x[0] == rep ),
                        key = lambda x: ( x[1], x[2] ) )
            series.append( { 'temperature_K' : 293.0, 'direction' : dn,
                             'branch' : rep,
                             'xi' : [ x[1] for x in p ],
                             'frequency_THz' : [ x[2] for x in p ] } )
    gamma = {}
    for r in rows( 'almairac1974_table4.csv' ):
        for col, method in ( ( 'Infrared (Barker 1964)', 'IR' ),
                             ( 'Neutrons', 'neutron' ) ):
            if r[col]:
                gamma.setdefault( ( r['Assignment'], method ), [] ).append(
                    float( r[col] ) )
    series += [ { 'temperature_K' : 293.0, 'direction' : 'Gamma',
                  'branch' : b, 'method' : m, 'xi' : [ 0.0 ] * len( f ),
                  'frequency_THz' : sorted( f ) }
                for ( b, m ), f in gamma.items() ]
    compare.export_literature(
        'almairac1974_mgf2', ALMAIRAC,
        'Phonon frequencies of a single crystal of MgF2 measured at room'
        ' temperature by inelastic neutron scattering (triple-axis'
        ' spectrometer IN2 at the ILL), together with those of Kahn et al.'
        ' (1968), as shown in Fig. 4 of the publication (the symbols of Kahn'
        ' et al. are not told apart from the others), along (xi,xi,0),'
        ' (xi,0,0) and (0,0,xi) in reciprocal lattice units, one series per'
        ' direction and representation (from the symbol, named as in the'
        ' caption of the figure, Lambda1, Lambda4 and Lambda5 being "not'
        ' polarised"). Digitised from the figure (about 0.015 THz), with'
        f' {unsure} of the {n} symbols unclear (square or round). The'
        ' publication gives the accuracy of its own points as better than 3%'
        ' apart from the lowest acoustic frequencies. At the zone centre'
        ' (Gamma), the frequencies of Table 4 of the publication rather than'
        ' the points of the figure: infrared (Barker 1964, transverse and'
        ' longitudinal optical modes) and neutron (this publication), one'
        ' series per representation and method (the Raman frequencies of'
        ' the table are those of Porto et al. 1967, kept as a data set of'
        ' their own). Room temperature taken as 293K.',
        'dispersion', series )
    for key, ident, reference, origin, stated_at in (
            ( 'phonondb', 'togo_phonondb_mp1249_mgf2', ref(
                [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' ),
              'Phonon branches of MgF2 calculated with phonopy from the force'
              ' constants of phonondb (A. Togo, PBEsol, with the non-analytic'
              ' term from Born charges), entry mp-1249,'
              f' https://mdr.nims.go.jp/datasets/{phonondb_uuid}, the same'
              f' calculation as the phonon spectra of {fn_pdb}',
              f'https://mdr.nims.go.jp/datasets/{phonondb_uuid}' ),
            ( 'mp', 'materialsproject_mp1249_mgf2', ref(
                [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                  'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                  'K.A.Persson' ], 'Commentary: The Materials Project: A'
                ' materials genome approach to accelerating materials'
                ' innovation', 'APL Materials 1 (2013) 011002', 2013,
                '10.1063/1.4812323' ),
              'Phonon branches of MgF2 calculated with phonopy from the force'
              ' constants of the Materials Project (pheasy, with the'
              ' non-analytic term from Born charges, imaginary frequencies'
              ' given as negative), entry mp-1249,'
              ' https://www.materialsproject.org/materials/mp-1249, the same'
              f' calculation as the phonon spectra of {fn_mp}',
              'https://next-gen.materialsproject.org/about/terms' ) ):
        export_bands( review.phonopy_results( key )['bands'], ident,
                      reference, origin, 'CC-BY-4.0', stated_at )
    d = json.loads( out( 'dfpt_measured.json' ).read_text() )
    export_bands(
        d['bands'], 'ncrystal_dataprep_dfpt_mgf2', OWN,
        'Phonon branches of MgF2 calculated with phonopy from the force'
        ' constants of a DFPT calculation (Quantum ESPRESSO, LDA,'
        ' norm-conserving pseudopotentials, with the non-analytic term from'
        ' the calculated Born charges and dielectric tensor) at the measured'
        f' cell (a = {d["cell"][0]:.4f}, c = {d["cell"][2]:.4f} Aa), the'
        f' calculation behind the phonon spectra of {fn}. How it was done:'
        ' the section Own calculation of the reference', 'Apache-2.0',
        'https://github.com/tkittel/ncrystal-dataprep' )

def export_bands( bands, ident, reference, origin, terms, stated_at ):
    series = [ { 'direction' : dn, 'xi' : b['xi'],
                 'frequency_THz' : [ x + 0.0 for x in f ] }
               for dn, b in bands.items() for f in b['branches'] ]
    compare.export_literature(
        ident, reference, origin + ', along (xi,xi,0) (Gamma-M), (xi,0,0)'
        ' (Gamma-X) and (0,0,xi) (Gamma-Z) as Almairac and Benoit 1974,'
        ' xi in steps of 0.01, one series per branch, followed through'
        ' crossings by the overlap of the eigenvectors at neighbouring'
        ' wave vectors.', 'dispersion', series, terms = terms,
        stated_at = stated_at, calculated = True )

def porto():
    # {representation: wavenumber (1/cm)} of MgF2 of Porto et al. (1967,
    # Table I), and, printed, the difference to the Raman column of Table 4
    # of Almairac and Benoit (1974, THz).
    res = { r['symmetry'] : float( r['MgF2'] )
            for r in rows( 'porto1967_table1.csv' ) }
    alm = { r['Assignment'] : float( r['Raman (Porto et al 1967)'] )
            for r in rows( 'almairac1974_table4.csv' )
            if r['Raman (Porto et al 1967)'] }
    c = 299792458e2 * 1e-12   # THz per 1/cm
    print( 'Raman, Porto 1967 (1/cm, THz) against Almairac 1974 Table 4'
           ' (THz): ' + ', '.join(
               f'{k} {v:g} {c * v:.3f} {alm[k]:.2f}' for k, v in res.items() ) )
    return res

def export_porto():
    compare.export_literature(
        'porto1967_mgf2', ref(
            [ 'S.P.S.Porto', 'P.A.Fleury', 'T.C.Damen' ], 'Raman spectra of'
            ' TiO2, MgF2, ZnF2, FeF2, and MnF2', 'Physical Review 154 (1967)'
            ' 522-526', 1967, '10.1103/PhysRev.154.522' ),
        'Frequencies of the Raman-active phonons of a single crystal of MgF2'
        ' at the zone centre at room temperature (taken as 293 K), Table I'
        ' of the publication, one series per representation.',
        'dispersion', [ { 'temperature_K' : 293.0, 'direction' : 'Gamma',
                          'branch' : k, 'method' : 'Raman', 'xi' : [ 0.0 ],
                          'wavenumber_invcm' : [ v ] }
                        for k, v in porto().items() ] )

def export_sound():
    # Sound velocities of Table 5 of Almairac and Benoit (1974), ultrasonic
    # only, one series per direction and branch.
    series = []
    for r in rows( 'almairac1974_table5.csv' ):
        v, e = ( 1e3 * float( x ) for x in
                 r['Ultrasonic measurements (Aleksandrov 1969)'].split( '+-' ) )
        d, pol = r['Wave propagation'], r['Polarization']
        series.append( { 'temperature_K' : 293.0,
                         'direction' : sound_dirs[d][0],
                         'branch' : 'LA' if pol == d else f'TA {pol}',
                         'velocity_m_per_s' : round( v ),
                         'velocity_err_m_per_s' : round( e ),
                         'method' : 'ultrasound' } )
    compare.export_literature(
        'almairac1974_mgf2_sound', ALMAIRAC,
        'Sound velocities of MgF2 at room temperature (taken as 293 K), from'
        ' the ultrasonic measurements of Aleksandrov et al. (1969) as given'
        ' in Table 5 of the publication, along [001] (Gamma-Z), [100]'
        ' (Gamma-X) and [110] (Gamma-M), one series per wave, with the'
        ' polarisation of the transverse waves (TA) in its label. The neutron'
        ' values of the table (omega/q at a tenth of the zone) are left out.',
        'sound_velocity', series )

def export_uij():
    # uij against the temperature, one data set per source and site: U11 (=
    # U22), U33 and U12 as measured (U13 = U23 = 0 by symmetry), F with its
    # position as listed in the data file, (x,x,0) as published (the website
    # gives the uij of the file at the position of the data).
    vv = table34( 'Model (1)' )
    bk = cod9007534_uij()
    for el in elements:
        e = el.lower()
        pos = ( { 'position' : list( produce.sites[el] ) } if el == 'F'
                else {} )
        def one( comp, temps, values, errs = None, el = el, pos = pos ):
            s = { 'site' : el, **pos, 'component' : comp,
                  'temperatures_K' : temps, 'uij_AA2' : values }
            if errs:
                s['uij_err_AA2'] = errs
            return s
        T = sorted( vv )
        compare.export_literature(
            f'vidalvalat1979_mgf2_uij_{e}', VV,
            f'Anisotropic displacements of {el} in MgF2 at 52 and 300 K, from'
            ' neutron diffraction on a single crystal (D9 at the ILL), Tables'
            ' 3 and 4 of the publication, their model (1) (isotropic'
            ' extinction of type I, strong: y down to 0.47). Other extinction'
            ' models of the publication give U11 and U33 up to'
            f' {-100 * extinction_range( el )[0][0]:.0f}% lower (model 3) or'
            ' much lower (model 2, worse fit).',
            'uij', [ one( c, T, [ vv[t][( el, c )][0] for t in T ],
                          [ vv[t][( el, c )][1] for t in T ] )
                     for c in ( 'U11', 'U33', 'U12' ) ] )
        compare.export_literature(
            f'vidal1981_mgf2_uij_{e}', VIDAL,
            f'Anisotropic displacements U11 (= U22) and U33 of {el} in MgF2 at'
            ' 300 K, from X-ray diffraction (Mo Ka) on a single crystal'
            ' sphere, Table 2 of the publication, corrected for extinction and'
            ' thermal diffuse scattering.',
            'uij', [ one( c, [ 300.0 ], [ u ] ) for c, u in
                     zip( ( 'U11', 'U33' ), vidal1981_u[el], strict = True ) ] )
        b11, b33 = baur1976_beta[el]
        compare.export_literature(
            f'baur1976_mgf2_uij_{e}', BAUR,
            f'Anisotropic displacements U11 (= U22) and U33 of {el} in MgF2 at'
            ' room temperature (taken as 293 K), from X-ray diffraction (Mo'
            ' Ka) on a single crystal, converted from beta11 and beta33 of'
            ' Table 4 of the publication with a=4.6213 and c=3.0519 Aa.',
            'uij', [ one( c, [ 293.0 ], [ round(
                1e-4 * b * L**2 / ( 2 * np.pi**2 ), 5 ) ] )
                     for c, b, L in ( ( 'U11', b11, 4.6213 ),
                                      ( 'U33', b33, 3.0519 ) ) ] )
        u = bk[el]
        compare.export_literature(
            f'baurkhan1971_mgf2_uij_{e}', BK,
            f'Anisotropic displacements U11 (= U22) and U12 of {el} in MgF2 at'
            ' room temperature (taken as 293 K), from a refinement of X-ray'
            ' film data (hk0 reflections) without correction for extinction,'
            ' as given in COD 9007534 from Table 1 of the publication. U33 is'
            ' left out: it was not refined.',
            'uij', [ one( 'U11', [ 293.0 ], [ u[0] ] ),
                     one( 'U12', [ 293.0 ], [ u[3] ] ) ] )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, measured data and the other data files.
    compare.export_validation( fn, validation )
    compare.export_datafile( fn_mp )
    compare.export_datafile( fn_pdb )
    compare.export_datafile( fn_dfpt )
    todd_ref = ref( [ 'S.S.Todd' ], 'Heat capacities at low temperatures'
                    ' and entropies of magnesium and calcium fluorides',
                    'Journal of the American Chemical Society 71 (1949)'
                    ' 4115-4116', 1949, '10.1021/ja01180a068' )
    T, cp = todd()
    compare.export_literature(
        'todd1949_mgf2', todd_ref,
        'Heat capacity of MgF2 (powder) per mol of MgF2 from 54 to 296 K by'
        ' adiabatic calorimetry, Table I of the publication (converted from'
        ' cal with 1 cal = 4.1840 J). Stated accuracy 0.3%. The extrapolated'
        ' value at 298.16 K is left out.',
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : [ round( x, 3 )
                                                  for x in cp ] } ] )
    S, dS = produce.todd_s298
    compare.export_literature(
        'todd1949_mgf2_entropy', todd_ref,
        'Entropy of MgF2 at 298.16 K per mol of MgF2, 13.68(7) cal/(K mol)'
        ' (converted with 1 cal = 4.1840 J), the integral of Cp/T of the'
        ' measured heat capacity (54 to 296 K), of which 0.54 cal/(K mol) is'
        ' extrapolated below 51 K with Debye and Einstein functions.',
        'entropy', [ { 'temperatures_K' : [ 298.16 ],
                       's_J_per_K_mol' : [ round( S, 2 ) ],
                       's_err_J_per_K_mol' : [ round( dS, 2 ) ] } ] )
    export_msd()
    export_barker()
    export_dispersion()
    export_porto()
    export_sound()
    export_uij()

def main():
    structures()
    check_uij()
    plot_uij()
    plot_vdos()
    plot_vdos_axes()
    plot_heatcapacity()
    plot_thermo()
    plot_msd()
    plot_barker()
    plot_exfor()
    plot_xs()
    zone_centre()
    plot_dispersion()
    summary()
    datalib()

if __name__ == '__main__':
    main()
