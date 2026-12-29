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

# Fetches the input files: the data file as it is in NCrystal, the CIF files
# of the three UF6 structures in COD (Levy et al. 1976, single crystal

# Plots for the README: Bragg cross sections of the structures compared, the
# effect of the uij, VDOS curves, heat capacity and entropy against the
# calorimetry of Furukawa and Reilly 1970 (and NIST-JANAF), msd against
# temperature, total cross sections of the file of NCrystal and of the
# proposed one, and the total cross sections of N2 gas and Be metal in EXFOR
# against the element data of NCrystal. Also a check of the uij with
# independent structure factors, and the files for ncrystal-datalib:
# validation plots, the data of the publications and the data files of the
# alternatives.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fractions

from ncdataprep import compare, matutils, plots, review

elements = ( 'Be', 'N' )
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic)' )
PROP = compare.proposed( 'VDOS of NCrystal 4.4.6, uij of phonondb' )
ALT_PDB = compare.candidate( 'phonondb mp-18337 (PBEsol)' )
ALT_MP = compare.candidate( 'Materials Project mp-18337 (pheasy)' )
JANAF = 'Be-061'
WL = np.linspace( 0.5, 12.0, 1151 )
TEMPS = ( 20, 30, 50, 70, 100, 150, 200, 250, 298.15 )

def old_file():
    return matutils.subdir( 'input' ) / fn

def prop_file():
    return matutils.subdir( 'output' ) / fn

def pdb_file():
    return matutils.subdir( 'output' ) / produce.fn_pdb

def mp_file():
    return matutils.subdir( 'output' ) / produce.fn_mp

def dyn():
    # The VDOS candidates (the proposed file has the curves of NCrystal
    # 4.4.6).
    return [ ( PROP, prop_file() ), ( ALT_PDB, pdb_file() ),
             ( ALT_MP, mp_file() ) ]

def pct( x, digits = 0 ):
    v = round( 100 * x, digits )
    return f'{v:+.{digits}f}%' if v else '0%'

def q( text ):
    return json.dumps( text, ensure_ascii = False )

# ---------------------------------------------------------------- structure

def structures():
    inp = matutils.subdir( 'input' )
    n = review.load( prop_file(), ';comp=bragg' )
    out = [ ( 'proposed file (uij of phonondb)', n, '-' ),
            ( 'NCrystal 4.4.6 file (COD 7222775, no uij)',
              review.load( old_file(), ';comp=bragg' ), '-' ) ]
    for lbl, f in ( ( 'COD 7222775 (Reckeweg 2003)', 'cod_7222775.cif' ),
                    ( 'mp-18337 (relaxed)', 'mp-18337.cif' ) ):
        out.append( ( lbl, plots.bragg_from_cif( inp / f, n.info ),
                      '--' if lbl.startswith( 'mp-' ) else ':' ) )
    return out

def bragg_rms( a, b ):
    return float( np.sqrt( np.mean( ( b - a )**2 ) ) / np.mean( a ) )

def isotropic( f, name ):
    # The data file f without its uij, registered in memory as name.
    lines = [ ln.split( ' uij ' )[0] for ln in f.read_text().splitlines() ]
    NC.registerInMemoryFileData( name, '\n'.join( lines ) + '\n' )
    return name

def uij_effect():
    # Bragg cross sections of the proposed file with and without uij (rms and
    # largest difference over the mean, 0.5-12 Aa), and the same with the
    # uij of the Materials Project instead, at 293.15 and 20K.
    iso = isotropic( prop_file(), 'be3n2_isotropic.ncmat' )
    out = {}
    for T in ( 293.15, 20 ):
        a = review.load( prop_file(), ';comp=bragg', T ).scatter.xsect(
            wl = WL )
        b = review.load( iso, ';comp=bragg', T ).scatter.xsect( wl = WL )
        out[T] = ( bragg_rms( a, b ), float( np.abs( b - a ).max()
                                             / np.mean( a ) ) )
        tot = [ compare.total_xs( review.load( f, '', T ), WL )
                for f in ( prop_file(), iso ) ]
        print( f'{T:g}K: Bragg cross section without uij against the'
               f' proposed file: rms {out[T][0]:.2%}, largest'
               f' {out[T][1]:.2%} of the mean, total at most'
               f' {np.abs( tot[1] / tot[0] - 1 ).max():.2%}' )
    return out

def uij_check():
    # Structure factors of the proposed file against an independent sum over
    # its sites with their uij, and with the U23 of N1 and the off-diagonal
    # components of Be negated (which must fail).
    def flip( _el, u ):
        return [ *u[:3], -u[3], -u[4], -u[5] ]
    review.check_uij( prop_file(), produce.site_list(), produce.hall, flip,
                      'off-diagonal components negated' )

def uij_table():
    # Principal values (msd along the principal axes, Aa^2) and anisotropy
    # of the sites in phonondb and in the Materials Project at 293 and 20K.
    for key in ( 'phonondb', 'mp' ):
        p = review.phonopy_results( key )
        for lbl, s in p['sites'].items():
            w = [ v['U'] for v in s['axes'] ]
            u20 = p['uij_20K'][lbl]
            U = np.array( [ [ u20[0], u20[3], u20[4] ],
                            [ u20[3], u20[1], u20[5] ],
                            [ u20[4], u20[5], u20[2] ] ] )
            w20 = np.linalg.eigvalsh( U )
            print( f'{key}, {lbl}: principal values at 293K '
                   + ' '.join( f'{x:.5f}' for x in sorted( w ) )
                   + f' Aa^2, anisotropy {matutils.anisotropy( w ):.3f}'
                   f' (20K: {matutils.anisotropy( w20 ):.3f}), axes '
                   + ' '.join( v['name'] for v in s['axes'] ) )

# ----------------------------------------------------------------- dynamics

def vdos():
    E, g = review.read_curves( matutils.subdir( 'output' )
                               / 'vdos_phonondb.txt' )
    Em, gm = review.read_curves( matutils.subdir( 'output' )
                                 / 'vdos_mp.txt' )
    review.plot_vdos( [
        ( PROP, { e : compare.full_vdos( prop_file(), e )
                  for e in elements } ),
        ( ALT_PDB, { e : ( E, g[e] ) for e in elements } ),
        ( ALT_MP, { e : ( Em, gm[e] ) for e in elements } ) ],
                      fractions, 0.14 )

def low_energy_weight():
    # Weight and share of the msd at 293K (1/E coth(E/2kT)) of the curves
    # below the start of the grid of the file (31.5 meV).
    e0 = 0.0314989
    for lbl, f in dyn():
        txt = []
        for e in elements:
            E, g = compare.full_vdos( f, e )
            w = E > 1e-6
            m = np.zeros_like( E )
            x = E[w] / ( 2 * compare.KB * 293.15 )
            m[w] = g[w] / E[w] / np.tanh( x )
            lo = np.less_equal( E, e0 )
            share = np.trapezoid( m[lo], E[lo] ) / np.trapezoid( m, E )
            txt.append( f'{e} weight {np.trapezoid( g[lo], E[lo] ):.4f},'
                        f' msd share {share:.3f}' )
        print( f'{lbl}, below 31.5 meV: ' + ', '.join( txt ) )

def cv5( f, T ):
    return 5 * compare.cv_file( f, T )

def s5( f, T ):
    return 5 * compare.entropy_file( f, T )

def thermo_numbers():
    # Cv/Cp-1 and S/S_meas-1 of the candidates at the temperatures of Table
    # 4 of Furukawa and Reilly 1970, and against NIST-JANAF.
    T, cp, S = produce.furukawa()
    c = { lbl : cv5( f, T ) for lbl, f in dyn() }
    s = { lbl : s5( f, T ) for lbl, f in dyn() }
    return T, cp, S, c, s

def janaf_rows():
    T, cp, S = compare.janaf( JANAF, tmin = 100, tmax = 300 )
    return T, cp, S

def thermo():
    T, cp, S, c, s = thermo_numbers()
    compare.plot_thermo( list( dyn() ), T, cp / 5, S / 5,
                         'Furukawa and Reilly 1970', 315 )
    plt = plots.plt()
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for ( lbl, _ ), st in zip( dyn(), compare.styles( [ lb for lb, _
                                                        in dyn() ] ),
                               strict = True ):
        ax.plot( T, 100 * ( c[lbl] / cp - 1 ), label = lbl, **st )
    Tj, cpj, _ = janaf_rows()
    ax.axhline( 0, color = 'k', lw = 0.5 )
    ax.fill_between( T, -np.where( T > 100, 0.5, 1.0 ),
                     np.where( T > 100, 0.5, 1.0 ), color = '0.85',
                     label = 'uncertainty of Cp (Furukawa and Reilly)' )
    ax.plot( Tj, 100 * ( cpj / np.interp( Tj, T, cp ) - 1 ), 'ks', ms = 4,
             mfc = 'none', label = compare.measured(
                 'NIST-JANAF (Justice), Cp/Cp(Furukawa)-1' ) )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'Cv / Cp - 1 [%]' )
    ax.set_xlim( 0, 315 )
    ax.legend( frameon = False, fontsize = 7 )
    ax.set_title( 'Harmonic Cv against Cp of Furukawa and Reilly 1970',
                  loc = 'left' )
    plots.save( fig, 'heatcapacity.svg' )
    for t in [ x for x in TEMPS if x in list( T ) ]:
        i = list( T ).index( t )
        print( f'{t:g}K: Cp {cp[i]:.4g}, S {S[i]:.4g} J/(K mol Be3N2), '
               + ', '.join( f'{lbl}: Cv {pct( c[lbl][i] / cp[i] - 1, 1 )},'
                            f' S {pct( s[lbl][i] / S[i] - 1, 1 )}'
                            for lbl, _ in dyn() ) )
    for t, x in zip( Tj, cpj, strict = True ):
        i = int( np.argmin( np.abs( T - t ) ) )
        print( f'NIST-JANAF {t:g}K: Cp {x:.3f} ({pct( x / cp[i] - 1, 1 )}'
               ' from Furukawa and Reilly), ' + ', '.join(
                   f'{lbl}: Cv {pct( float( cv5( f, [ t ] )[0] ) / x - 1, 1 )}'
                   for lbl, f in dyn() ) )

def msd():
    review.plot_msd( [ ( OLD, old_file() ), *dyn() ], elements, [],
                     tmin = 5, tmax = 600 )
    for lbl, f in [ ( OLD, old_file() ), *dyn() ]:
        m = { t : review.msd_at( f, t ) for t in ( 20, 293.15 ) }
        print( f'{lbl}: msd ' + ', '.join(
            f'{t:g}K ' + ' '.join( f'{e} {x:.5f}' for e, x in v.items() )
            for t, v in m.items() ) + ' Aa^2' )
    # Uiso of Reckeweg et al. 2003 (X-ray powder, 293K, N1 and N2
    # constrained to each other) against the msd of the curves at 293K.
    for r in produce.rows( 'reckeweg2003_table2.csv' ):
        u = float( r['uiso_pm2'] ) * 1e-4
        e = 'Be' if r['atom'] == 'Be' else 'N'
        print( f'Reckeweg 2003 {r["atom"]}: Uiso {u:.4f}({r["uiso_err_pm2"]})'
               f' Aa^2, constrained {r["constrained"]}, ' + ', '.join(
                   f'{u / review.msd_at( f, 293 )[e]:.2f} x msd of {lbl}'
                   for lbl, f in [ ( OLD, old_file() ), *dyn()[1:] ] ) )
    for k in ( 'phonondb', 'mp' ):
        p = review.phonopy_results( k )
        print( f'phonopy, {k}, mesh {p["mesh"]}: msd at 293K ' + ' '.join(
            f'{e} {v["msd"]:.5f}' for e, v in p['elements'].items() )
               + ', 20K ' + ' '.join( f'{e} {v:.5f}' for e, v
                                      in p['msd_20K'].items() ) + ' Aa^2' )

# ----------------------------------------------------- cross sections

def xs():
    review.plot_xs( [ ( OLD, old_file(), '--' ), ( PROP, prop_file(), '-' ) ],
                    ( 293.15, 20 ) )

def xs_numbers():
    # Differences of the total cross sections of the proposed file and of
    # the alternatives to the file of NCrystal, 0.5 to 12 Aa.
    for T in ( 293.15, 20 ):
        ref = compare.total_xs( review.load( old_file(), '', T ), WL )
        for lbl, f in dyn():
            d = compare.total_xs( review.load( f, '', T ), WL ) / ref - 1
            print( f'{T:g}K, total, {lbl} against NCrystal 4.4.6: mean'
                   f' {np.mean( d ):+.2%}, from {d.min():+.2%} to'
                   f' {d.max():+.2%}' )
        nb = [ compare.total_xs( review.load( f, ';bragg=0', T ), WL )
               for f in ( old_file(), prop_file(), pdb_file(), mp_file() ) ]
        print( f'{T:g}K, without Bragg at 1, 4 and 12 Aa: ' + ', '.join(
            ' '.join( f'{np.interp( w, WL, x ):.3f}' for w in ( 1, 4, 12 ) )
            for x in nb ) + ' barn/atom (4.4.6, proposed, phonondb, MP)' )

def element_exfor():
    # Total cross sections of N2 gas and Be metal in EXFOR from 0.5 to 10 eV
    # (per atom, above the phonon and molecular energies, below resonances)
    # against free atoms of the element data of NCrystal (bound cross section
    # times (A/(A+1))^2, and absorption as 1/v).
    for el, subs in ( ( 'N', ( '11150004', '13728002' ) ),
                      ( 'Be', ( '13733002', ) ) ):
        ad = NC.atomDB( el )
        A = ad.averageMassAMU() / 1.00866491595
        for s in subs:
            E, xs_, _ = compare.exfor( s )
            E, xs_ = np.asarray( E ), np.asarray( xs_, dtype = float )
            sel = ( E >= 0.5 ) & ( E <= 10 )
            free = ad.scatteringXS() * ( A / ( A + 1 ) )**2 \
                + ad.captureXS() * np.sqrt( 0.0253 / E[sel] )
            r = xs_[sel] / free
            print( f'EXFOR {s} ({el}): measured / NCrystal (free atom) from'
                   f' 0.5 to 10 eV: {r.mean():.4f} (scatter {r.std():.3f},'
                   f' {sel.sum()} points)' )

# ------------------------------------------------------- ncrystal-datalib

def validation():
    T, cp, S, c, s = thermo_numbers()
    i = { t : list( T ).index( t ) for t in ( 20, 50, 100, 150, 200,
                                              298.15 ) }
    def dc( lbl, t, digits = 0 ):
        return pct( c[lbl][i[t]] / cp[i[t]] - 1, digits )
    def ds( lbl, t ):
        return pct( s[lbl][i[t]] / S[i[t]] - 1, 1 )
    def below( lbl, t, digits = 0 ):
        return f'{100 * ( 1 - c[lbl][i[t]] / cp[i[t]] ):.{digits}f}%'
    Tj, cpj, Sj = janaf_rows()
    j100 = cpj[ list( Tj ).index( 100 ) ] / cp[i[100]] - 1
    sj = Sj[ list( Tj ).index( 298.15 ) ]
    m = { lbl : review.msd_at( f, 293 ) for lbl, f in dyn() }
    def dm( lbl, e ):
        return pct( m[lbl][e] / m[PROP][e] - 1, 1 )
    tot = {}
    ref = compare.total_xs( review.load( prop_file(), '', 293.15 ), WL )
    for lbl, f in dyn()[1:]:
        tot[lbl] = float( np.abs( compare.total_xs( review.load(
            f, '', 293.15 ), WL ) / ref - 1 ).max() )
    pdb_reason = (
        'VDOS from the PBEsol phonon calculation of mp-18337 in phonondb'
        ' (force constants of the conventional cell of 80 atoms, without'
        ' Born charges), the calculation behind the VDOS curves of'
        f' {fn}, there processed with OCLIMAX and extended below 31.5 meV'
        ' as E^2. Its harmonic heat capacity is further below the measured'
        f' one at all temperatures: {dc( ALT_PDB, 20 )} at 20 K,'
        f' {dc( ALT_PDB, 50 )} at 50 K, {dc( ALT_PDB, 100, 1 )} at 100 K'
        f' and {dc( ALT_PDB, 200, 1 )} at 200 K ({fn}: {dc( PROP, 20 )},'
        f' {dc( PROP, 50 )}, {dc( PROP, 100, 1 )} and'
        f' {dc( PROP, 200, 1 )}), and its entropy at 298.15 K is'
        f' {ds( ALT_PDB, 298.15 )} from the measured one'
        f' ({ds( PROP, 298.15 )}). Its mean squared displacements at 293 K'
        f' are {dm( ALT_PDB, "Be" )} (Be) and {dm( ALT_PDB, "N" )} (N) from'
        f' those of {fn}, and its total cross sections at 293 K differ from'
        f' them by at most {tot[ALT_PDB]:.1%}.' )
    mp_reason = (
        'VDOS from the force constants of the Materials Project (mp-18337,'
        ' pheasy, supercell of 320 atoms, with Born charges). Its harmonic'
        ' heat capacity is closer to the measured one below 100 K'
        f' ({dc( ALT_MP, 20 )} at 20 K, {dc( ALT_MP, 50 )} at 50 K,'
        f' {dc( ALT_MP, 100, 1 )} at 100 K, against {dc( PROP, 20 )},'
        f' {dc( PROP, 50 )} and {dc( PROP, 100, 1 )} for {fn}), but further'
        f' from it above 150 K ({dc( ALT_MP, 150, 1 )} at 150 K,'
        f' {dc( ALT_MP, 200, 1 )} at 200 K and {dc( ALT_MP, 298.15, 1 )} at'
        f' 298.15 K, against {dc( PROP, 150, 1 )}, {dc( PROP, 200, 1 )} and'
        f' {dc( PROP, 298.15, 1 )}), and its entropy at 298.15 K is'
        f' {ds( ALT_MP, 298.15 )} from the measured one'
        f' ({ds( PROP, 298.15 )}). Its mean squared displacements at 293 K'
        f' are {dm( ALT_MP, "Be" )} (Be) and {dm( ALT_MP, "N" )} (N) from'
        f' those of {fn}, and its total cross sections at 293 K differ from'
        f' them by at most {tot[ALT_MP]:.2%}.' )
    cp_comment = (
        'Adiabatic calorimetry of Furukawa and Reilly on a powder of 96.2'
        ' wt% Be3N2, corrected for its 3.7 wt% BeO and 0.04 wt% Be,'
        ' smoothed values from 20 to 315 K (estimated uncertainty 1% below'
        ' 100 K and 0.5% above). A water analysis, set aside by the'
        ' authors, would mean 2.7 wt% Be(OH)2 in the sample, not corrected'
        f' for. The harmonic Cv of {fn} is below Cp by {below( PROP, 20 )}'
        f' at 20 K, {below( PROP, 50 )} at 50 K, {below( PROP, 100, 1 )} at'
        f' 100 K and {below( PROP, 200, 1 )} at 200 K. Below 100 K it depends'
        ' mostly on the phonons below 30 meV, where its VDOS curves are'
        ' extended as E^2. phonondb (extra curve) gives'
        f' {dc( ALT_PDB, 20 )}, {dc( ALT_PDB, 50 )}, {dc( ALT_PDB, 100, 1 )}'
        f' and {dc( ALT_PDB, 200, 1 )}, the force constants of the'
        f' Materials Project (extra curve) {dc( ALT_MP, 20 )},'
        f' {dc( ALT_MP, 50 )}, {dc( ALT_MP, 100, 1 )} and'
        f' {dc( ALT_MP, 200, 1 )}. NIST-JANAF (extra), from the calorimetry'
        f' of Justice on another sample, is {pct( j100, 1 )} from Furukawa'
        ' and Reilly at 100 K. Cp-Cv is not known: no thermal expansion of'
        ' Be3N2 has been measured.' )
    soft = ( S[i[298.15]] - s[PROP][i[298.15]] ) / ( 15 * compare.R )
    s_comment = (
        'Entropy from the heat capacity measured by Furukawa and Reilly'
        ' (extrapolated below 20 K with a Debye function), with'
        f' S(298.15 K) = {S[i[298.15]]:.2f}(30) J/(K mol). The harmonic'
        f' entropy of {fn} is {ds( PROP, 100 )}, {ds( PROP, 200 )} and'
        f' {ds( PROP, 298.15 )} from it at 100, 200 and 298.15 K, that of'
        f' phonondb {ds( ALT_PDB, 100 )}, {ds( ALT_PDB, 200 )} and'
        f' {ds( ALT_PDB, 298.15 )}, that of the Materials Project'
        f' {ds( ALT_MP, 100 )}, {ds( ALT_MP, 200 )} and'
        f' {ds( ALT_MP, 298.15 )}. At 298.15 K this means phonon energies'
        f' about {soft:.1%}'
        f' too high on average for {fn}. NIST-JANAF (extra), from the'
        f' calorimetry of Justice, gives {sj:.2f} J/(K mol) at 298.15 K.' )
    return f'''\
# Validation of {fn} against the heat capacity
# and entropy measured by Furukawa and Reilly 1970 (and NIST-JANAF).

[[datafile]]
file = "{produce.fn_pdb}"
label = "phonondb (PBEsol)"
reason = {q( pdb_reason )}
extra = true

[[datafile]]
file = "{produce.fn_mp}"
label = "Materials Project (pheasy)"
reason = {q( mp_reason )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 10
xmax = 315

[[plot.data]]
literature = "furukawa1970_be3n2"
divide_by = 5
gamma = [0, 0]

[[plot.data]]
literature = "janaf_be061_be3n2"
divide_by = 5
gamma = [0, 0]
extra = true

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 10
xmax = 315

[[plot.data]]
literature = "furukawa1970_be3n2_entropy"
divide_by = 5
gamma = [0, 0]

[[plot.data]]
literature = "janaf_be061_be3n2_entropy"
divide_by = 5
gamma = [0, 0]
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum, phonon dispersion, Raman or \
infrared frequencies, elastic constants or reliable atomic displacements of \
alpha-Be3N2 were found, and no total cross sections of Be3N2 below 0.1 MeV \
are in EXFOR."
'''

def datalib():
    compare.export_validation( fn, validation() )
    for f in ( produce.fn_pdb, produce.fn_mp ):
        compare.export_datafile( f )
    T, cp, S = produce.furukawa()
    fref = { 'authors' : [ 'G.T.Furukawa', 'M.L.Reilly' ],
             'title' : 'Heat capacity and thermodynamic properties of'
             ' alpha-beryllium nitride, Be3N2, from 20 to 315 K',
             'publication' : 'Journal of Research of the National Bureau of'
             ' Standards A 74 (1970) 617-629', 'year' : 1970,
             'doi' : '10.6028/jres.074A.049' }
    origin = (
        ' of alpha-Be3N2 per mol of Be3N2, from 20 to 315 K, from Table 4'
        ' of the publication: adiabatic calorimetry of a powder of 96.23'
        ' wt% Be3N2, 3.73 wt% BeO and 0.04 wt% Be (from the chemical'
        ' analyses, a water analysis set aside), corrected for the BeO and'
        ' Be, smoothed. Estimated uncertainty 1% below 100 K and 0.5% above.'
        ' Rows below 20 K (extrapolated) left out.' )
    compare.export_literature(
        'furukawa1970_be3n2', fref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ] )
    compare.export_literature(
        'furukawa1970_be3n2_entropy', fref, 'Entropy (integral of Cp/T,'
        ' extrapolated below 20 K with a Debye function)' + origin,
        'entropy', [ { 'temperatures_K' : T.tolist(),
                       's_J_per_K_mol' : S.tolist() } ] )
    Tj, cpj, Sj = janaf_rows()
    jref = { 'authors' : [ 'M.W.Chase' ],
             'title' : 'NIST-JANAF Thermochemical Tables, Fourth Edition,'
             ' table Be-061 (beryllium nitride, alpha)',
             'publication' : 'Journal of Physical and Chemical Reference'
             ' Data, Monograph 9 (1998)', 'year' : 1998,
             'doi' : '10.18434/T42S31' }
    jorigin = (
        ' of alpha-Be3N2 per mol of Be3N2, from 100 to 300 K, from table'
        ' Be-061 of NIST-JANAF, based below 310 K on the adiabatic'
        ' calorimetry of B. H. Justice (25 to 310 K). An evaluation, so'
        ' shown as calculated.' )
    compare.export_literature(
        'janaf_be061_be3n2', jref, 'Heat capacity Cp' + jorigin,
        'heat_capacity', [ { 'temperatures_K' : Tj.tolist(),
                             'cp_J_per_K_mol' : cpj.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_be061_be3n2_entropy', jref, 'Entropy' + jorigin, 'entropy',
        [ { 'temperatures_K' : Tj.tolist(),
            's_J_per_K_mol' : Sj.tolist() } ], calculated = True )

def main():
    s = structures()
    review.plot_structures( s, 0, 'Be3N2' )
    review.print_distances( s, [ ( 'Be', 'N', 4 ) ] )
    a = s[0][1].scatter.xsect( wl = WL )
    for lbl, m, _ in s[1:]:
        print( f'Bragg {lbl}: rms difference to the proposed file'
               f' {bragg_rms( a, m.scatter.xsect( wl = WL ) ):.2%}' )
    uij_check()
    uij_effect()
    uij_table()
    vdos()
    low_energy_weight()
    thermo()
    msd()
    xs()
    xs_numbers()
    element_exfor()
    review.summary( [ ( OLD, old_file() ), *dyn() ], elements )
    datalib()

if __name__ == '__main__':
    main()
