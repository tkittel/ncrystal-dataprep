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
# curves (of the file, of the shell model fitted to the measured phonon
# frequencies, of phonondb and of the Materials Project), msd against the
# measured Debye-Waller factors, heat capacity and entropy against the
# calorimetry of Eastman and Milner 1933 and the NBS tables, phonon
# dispersion against the frequencies measured by Dorner et al. 1976, sound
# velocities against the elastic constants of Barber et al. 1985, total
# cross sections, and the cross sections of the free elements against EXFOR.
# Printed: the numbers of the README. Also the files for ncrystal-datalib,
# for the proposed file (VDOS of the shell model) as the data file:
# validation plots, the data they show, and the alternative data file.

import csv
import functools
import json

import NCrystal as NC
import numpy as np
import shellmodel as sm
from produce import cell_phonondb, fn, fn_mp, fn_phonondb, phonondb_url
from scipy.optimize import brentq

from ncdataprep import compare, matutils, phonons, plots, review

elements = ( 'Ag', 'Br' )
B2MSD = 1 / ( 8 * np.pi**2 )
CAL = 4.184 # J per thermochemical calorie
INVCM = 0.0299792458 # THz per cm^-1
TROOM = 293.0 # room temperature of the Debye-Waller factors
RHO_BARBER = 6476.0 # kg/m^3, density used by Barber et al. 1985

def table( name ):
    # Rows (dicts of text) of a csv file in input/, comments left out.
    with ( matutils.subdir( 'input' ) / name ).open() as fh:
        return list( csv.DictReader( line for line in fh
                                     if not line.startswith( '#' ) ) )

def eastman():
    # Eastman and Milner 1933, Table III: T (K) and Cp (J/(K mol AgBr)).
    rows = table( 'eastman1933_table3_agbr.csv' )
    return ( np.array( [ float( r['T_K'] ) for r in rows ] ),
             CAL * np.array( [ float( r['Cp_cal_per_K_mol'] )
                               for r in rows ] ) )

def eastman_s():
    # S(298)-S(0) of Eastman and Milner and its uncertainty (J/(K mol)).
    r = table( 'eastman1933_entropy_agbr.csv' )[0]
    return CAL * float( r['S_cal_per_K_mol'] ), CAL * float(
        r['err_cal_per_K_mol'] )

def wagman():
    return table( 'wagman1982_agbr.csv' )[0]

def srinivas():
    r = table( 'srinivas1984_agbr.csv' )[0]
    return float( r['B_mean'] ), float( r['B_mean_err'] )

def hull():
    # Hull and Keen 1999, Table II, phase I: rows with floats.
    return [ { k : float( v ) for k, v in r.items() }
             for r in table( 'hull1999_table2_agbr.csv' ) ]

def butt1993():
    return table( 'butt1993_table1_agbr.csv' )[0]

def lowndes():
    return { int( r['T_K'] ) : r for r in table( 'lowndes1969_agbr.csv' ) }

def barber():
    # Barber et al. 1985, Table 1, this work: {T: row of floats}.
    return { int( r['T_K'] ) : { k : float( v ) for k, v in r.items()
                                 if k != 'note' }
             for r in table( 'barber1985_table1_agbr.csv' )
             if not r['note'] }

def stdlib():
    return matutils.subdir( 'results' ) / fn

def proposed():
    return matutils.subdir( 'output' ) / fn

def alt_phonondb():
    return matutils.subdir( 'output' ) / fn_phonondb

def alt_mp():
    return matutils.subdir( 'output' ) / fn_mp

LBL_SHELL = 'shell model fitted to the frequencies at 85 K'
LBL_PDB = 'phonondb mp-23231 (PBEsol, with NAC)'
LBL_MP = 'Materials Project mp-23231 (pheasy, with NAC)'

def vdos_files():
    return ( ( compare.old( 'phonondb 2018, OCLIMAX (Ramic)' ), stdlib() ),
             ( compare.proposed( LBL_SHELL ), proposed() ),
             ( compare.candidate( LBL_PDB ), alt_phonondb() ),
             ( compare.candidate( LBL_MP ), alt_mp() ) )

def short( lbl ):
    return { 0 : 'file', 1 : 'shell', 2 : 'phonondb', 3 : 'mp' }[
        [ x for x, _ in vdos_files() ].index( lbl ) ]

def pc( x ):
    return f'{round( 100 * x, 1 ) + 0.0:+.1f}%'

def listed( xs ):
    t = list( xs )
    return ', '.join( t[:-1] ) + ' and ' + t[-1]

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def mean_b( msd ):
    # Mass weighted mean B (Aa^2) of msd {element: Aa^2}.
    m = { e : NC.atomDB( e ).averageMassAMU() for e in elements }
    return sum( m[e] * msd[e] for e in elements ) / sum( m.values() ) / B2MSD

# ---------------------------------------------------------------- structure

def plot_structures():
    inp = matutils.subdir( 'input' )
    s = review.structures( proposed(), stdlib(),
                           'AgBr_sg225_SilverBromide.ncmat, NCrystal 4.4.6',
                           [ ( 'COD 9008596 (Wyckoff 1963, a=5.7745)',
                               inp / 'cod_9008596.cif', None ),
                             ( 'COD 9011682 (Hull and Keen 1999, a=5.7721)',
                               inp / 'cod_9011682.cif', None ),
                             ( 'COD 1509151 (Takahashi et al. 1987,'
                               ' a=5.7403)', inp / 'cod_1509151.cif', None ),
                             ( 'mp-23231 (DFT, a=5.7843)',
                               inp / 'mp-23231.cif', None ) ] )
    s[0] = ( 'proposed file (a=5.7745)', *s[0][1:] )
    review.print_distances( s, [ ( 'Ag', 'Br', 6 ) ] )
    review.plot_structures( s, 0, 'AgBr' )

# ---------------------------------------------------------------- VDOS

def plot_vdos():
    E, nonac = review.read_curves( matutils.subdir( 'output' )
                                   / 'vdos_phonondb_nonac.txt' )
    curves = [ ( lbl, { e : compare.full_vdos( f, e ) for e in elements } )
               for lbl, f in vdos_files() ]
    curves.append( ( compare.candidate( 'phonondb mp-23231 without NAC'
                                        ' (force constants of the file)' ),
                     { e : ( E, nonac[e] ) for e in elements } ) )
    review.plot_vdos( curves, { 'Ag' : 0.5, 'Br' : 0.5 }, 0.019 )
    for lbl, f in vdos_files():
        tot = sum( 0.5 * np.trapezoid( x * g, x ) for x, g in (
            compare.full_vdos( f, e ) for e in elements ) )
        print( f'{lbl}: mean energy of the total VDOS {1e3 * tot:.2f} meV' )

def low_energy():
    # Weight below 3meV, the Debye temperature of the E^2 part below the
    # grid, and mean energies, per element, of the curves (printed).
    out = {}
    for lbl, f in vdos_files():
        grid = { e : tuple( v[0] ) for e, v in review.old_curves( f ).items() }
        inv = 0.0
        for e in elements:
            E, g = compare.full_vdos( f, e )
            e0 = grid[e][0]
            i = np.searchsorted( E, e0 )
            inv += 0.5 * g[i] / E[i]**2 / 3
            sel = E <= 0.003
            print( f'{lbl}, {e}: weight below 3 meV '
                   f'{np.trapezoid( g[sel], E[sel] ):.3f}, mean energy '
                   f'{1e3 * np.trapezoid( E * g, E ):.2f} meV, grid from '
                   f'{1e3 * e0:.2f} meV' )
        out[short( lbl )] = inv**( -1 / 3 ) / compare.KB
        print( f'{lbl}: Debye temperature of the E^2 part below the grid '
               f'{out[short( lbl )]:.1f} K' )
    return out

# ---------------------------------------------------------------- msd

def measured_b():
    # Measured (and recommended) room temperature B (Aa^2) of Ag and Br:
    # [(label, {element: (B, err)})].
    b, eb = srinivas()
    h = hull()[0]
    bt = butt1993()
    return [ ( 'Srinivas and Sirdeshmukh 1984, X-ray powder (mean of Ag and'
               ' Br)', dict.fromkeys( elements, ( b, eb ) ) ),
             ( 'Hull and Keen 1999, X-ray powder, diamond anvil cell, 0 GPa',
               { 'Ag' : ( h['B_Ag'], h['B_Ag_err'] ),
                 'Br' : ( h['B_Br'], h['B_Br_err'] ) } ),
             ( 'Butt et al. 1993, recommended (lattice dynamical model)',
               { 'Ag' : ( float( bt['B_plus'] ), None ),
                 'Br' : ( float( bt['B_minus'] ), None ) } ) ]

def plot_msd():
    b, _ = srinivas()
    h = hull()[0]
    review.plot_msd(
        vdos_files(), elements,
        [ ( compare.measured( f'B={b} Aa^2 (mean of Ag and Br), Srinivas and'
                              ' Sirdeshmukh 1984' ), TROOM,
            dict.fromkeys( elements, b * B2MSD ) ),
          ( compare.measured( 'Hull and Keen 1999 (0 GPa)' ), TROOM,
            { 'Ag' : h['B_Ag'] * B2MSD, 'Br' : h['B_Br'] * B2MSD } ) ],
        [ ( 'phonopy, phonondb mp-23231 (61^3 mesh)', TROOM,
            { e : v['msd'] for e, v in review.phonopy_results(
                'phonondb' )['elements'].items() } ) ], tmax = 700 )

def msd_room():
    # msd at room temperature of the candidates: {short label: {element:
    # msd}}.
    return { short( lbl ) : review.msd_at( f, TROOM )
             for lbl, f in vdos_files() }

def plot_msd_room():
    # Measured room temperature msd of Ag and Br, each with its uncertainty,
    # against the candidates at 293K.
    plt = plots.plt()
    meas = measured_b()
    cand = msd_room()
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.0 ), sharey = True,
                             layout = 'constrained' )
    for ax, e in zip( axs, elements, strict = True ):
        for i, ( _, v ) in enumerate( meas ):
            b, eb = v[e]
            ax.errorbar( [ b * B2MSD ], [ i ], xerr = [ ( eb or 0 ) * B2MSD ],
                         fmt = 'o', color = 'k', ms = 4, capsize = 2,
                         mfc = 'k' if eb else 'none' )
        for ( lbl, _ ), st in zip( vdos_files(), compare.styles(
                [ x for x, _ in vdos_files() ] ), strict = True ):
            ax.axvline( cand[short( lbl )][e], label = lbl, **st )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( f'msd at {TROOM:g} K [Aa^2]' )
        ax.set_xscale( 'log' )
    axs[0].set_yticks( range( len( meas ) ) )
    axs[0].set_yticklabels( [ x for x, _ in meas ], fontsize = 5 )
    axs[0].invert_yaxis()
    fig.legend( *axs[1].get_legend_handles_labels(), loc = 'outside lower'
                ' center', ncols = 2, frameon = False, fontsize = 6 )
    plots.save( fig, 'msd_room.svg' )
    b, eb = srinivas()
    for k, c in cand.items():
        mb = mean_b( c )
        print( f'{k}: msd at {TROOM:g} K Ag {c["Ag"]:.5f}, Br {c["Br"]:.5f},'
               f' B Ag {c["Ag"] / B2MSD:.2f}, Br {c["Br"] / B2MSD:.2f}, mass'
               f' weighted mean B {mb:.3f} ({pc( mb / b - 1 )} from Srinivas'
               f' {b}({eb})); against Hull and Keen 0 GPa: Ag'
               f' {c["Ag"] / B2MSD / hull()[0]["B_Ag"]:.2f} times, Br'
               f' {c["Br"] / B2MSD / hull()[0]["B_Br"]:.2f} times' )

# ---------------------------------------------------------------- thermo

def debye_cv( cvm, t ):
    # Debye temperature of the Debye model with the heat capacity cvm (J/(K
    # mol atoms)) at temperature t (nan where Cp exceeds what a Debye model
    # can give, near and above 3R).
    f = lambda th: compare.cv( *compare.debye_vdos( th ), t ) - cvm # noqa: E731
    if f( 10 ) * f( 2000 ) > 0:
        return float( 'nan' )
    return brentq( f, 10, 2000 )

def cp_numbers():
    # Cv of the candidates against Cp of Eastman and Milner (per mol of
    # atoms): T, measured, {short label: Cv}.
    T, cp = eastman()
    return T, cp / 2, { short( lbl ) : compare.cv_file( f, T )
                        for lbl, f in vdos_files() }

def plot_heatcapacity():
    plt = plots.plt()
    T, cp, calc = cp_numbers()
    Tc = np.geomspace( 5, 300, 70 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( vdos_files(), compare.styles(
            [ x for x, _ in vdos_files() ] ), strict = True ):
        c = compare.cv_file( f, Tc )
        axs[0].plot( Tc, [ debye_cv( x, t ) for x, t in zip(
            c, Tc, strict = True ) ], label = lbl, **st )
        axs[1].plot( T, 100 * ( calc[short( lbl )] / cp - 1 ), marker = 'o',
                     ms = 2.5, label = lbl, **st )
    axs[0].plot( T, [ debye_cv( x, t ) for x, t in zip( cp, T,
                                                         strict = True ) ],
                 'ko', ms = 3, mfc = 'none', label = compare.measured(
                     'Eastman and Milner 1933 (Cp)' ) )
    axs[0].set_ylabel( 'Debye temperature\nfrom Cv or Cp [K]' )
    axs[1].set_ylabel( 'Cv / Cp(measured) - 1 [%]' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 5, 320 )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'heatcapacity.svg' )
    for i, t in enumerate( T ):
        th = debye_cv( cp[i], t )
        print( f'T={t:g}K: Cp {cp[i]:.4g} J/(K mol atoms), '
               + ( f'Debye temperature {th:.1f} K' if np.isfinite( th ) else
                   'above the Debye model' ) + '; Cv/Cp-1 ' + ', '.join(
                   f'{k} {pc( v[i] / cp[i] - 1 )}'
                   for k, v in calc.items() ) )
    for k, v in calc.items():
        lo = T < 61
        print( f'{k}: Cv/Cp-1 from 24 to 60 K: mean'
               f' {pc( np.mean( v[lo] / cp[lo] - 1 ) )}, rms'
               f' {100 * np.sqrt( np.mean( ( v[lo] / cp[lo] - 1 )**2 ) ):.1f}%'
               )

def entropy_numbers():
    # Harmonic entropy at 298.15K of the candidates (J/(K mol AgBr)) and the
    # measured ones.
    s, es = eastman_s()
    out = { short( lbl ) : 2 * compare.entropy_file( f, [ 298.15 ] )[0]
            for lbl, f in vdos_files() }
    sw = float( wagman()['S'] )
    for k, v in out.items():
        print( f'{k}: S(298.15K) {v:.2f} J/(K mol AgBr), against Eastman and'
               f' Milner {s:.2f}({es:.2f}) {v - s:+.2f}, NBS {sw} {v - sw:+.2f}'
               )
    return out, s, es, sw

# ---------------------------------------------------------------- dispersion

# Paths: name, direction of shellmodel.py, start and step (units of 2pi/a)
# and largest xi.
paths = { 'Gamma-X' : ( 'xi00', ( 0, 0, 0 ), ( 1, 0, 0 ), 1.0 ),
          'Gamma-K-X' : ( 'xixi0', ( 0, 0, 0 ), ( 1, 1, 0 ), 1.0 ),
          'Gamma-L' : ( 'xixixi', ( 0, 0, 0 ), ( 1, 1, 1 ), 0.5 ),
          'X-W-X' : ( '1xi0', ( 1, 0, 0 ), ( 0, 1, 0 ), 1.0 ) }
branch_names = { 'xi00' : ( 'LA', 'TA', 'LO', 'TO' ),
                 'xixi0' : ( 'LA', 'T1A', 'T2A', 'LO', 'T1O', 'T2O' ),
                 'xixixi' : ( 'LA', 'TA', 'LO', 'TO' ),
                 '1xi0' : ( 'LA', 'T1A', 'T2A', 'LO', 'T1O', 'T2O' ) }

@functools.cache
def phonopy_obj( key ):
    inp = matutils.subdir( 'input' )
    if key == 'mp':
        return phonons.load_mp( inp / 'mp-23231_force_constants.json.xz' )
    ph = phonons.load( inp / 'phonondb_mp-23231_phonopy_params.yaml.xz' )
    if key == 'nonac':
        ph.nac_params = None
    return ph

def phonopy_modes( key ):
    # Frequencies (THz) and eigenvectors of a phonopy calculation at wave
    # vectors hs (units of 2pi/a of its cubic cell).
    ph = phonopy_obj( key )
    def f( hs ):
        ph.run_qpoints( hs @ ph.primitive.cell.T
                        / ( 2 * ph.primitive.cell[0][1] ),
                        with_eigenvectors = True )
        return ph.qpoints.frequencies, ph.qpoints.eigenvectors
    return f

@functools.cache
def shell_model( key = 'shellmodel' ):
    return json.loads( ( matutils.subdir( 'output' )
                         / f'{key}_fit.json' ).read_text() )

LBL_ROOM = 'shell model refitted at 295 K (check)'

def calcs():
    # The calculations compared with the measured frequencies: key, label,
    # modes.
    return ( ( 'shell', LBL_SHELL, sm.model_modes( shell_model()['model'] ) ),
             ( 'phonondb', LBL_PDB, phonopy_modes( 'phonondb' ) ),
             ( 'nonac', 'phonondb without NAC (force constants of the file)',
               phonopy_modes( 'nonac' ) ),
             ( 'mp', LBL_MP, phonopy_modes( 'mp' ) ),
             ( 'room', LBL_ROOM, sm.model_modes(
                 shell_model( 'shellmodel295' )['model'] ) ) )

def bands( fmodes ):
    # Branches (THz) along the paths at xi in steps of 0.01 (1e-3 for xi=0,
    # with the LO-TO splitting): {path: (xi, {branch: frequencies})}.
    out = {}
    for name, ( dn, h0, h, xmax ) in paths.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        hs = np.asarray( h0, float ) + np.outer( np.maximum( xi, 1e-3 ), h )
        f, v = fmodes( hs )
        lab = [ sm.label( dn, f[i], v[i] ) for i in range( len( xi ) ) ]
        out[name] = ( xi, { b : np.array( [ f[i][lab[i][b]] for i in range(
            len( xi ) ) ] ) for b in branch_names[dn] } )
    return out

def deviations():
    # Relative differences of each calculation to the measured frequencies
    # (each mode once): {key: array}, and the points.
    pts = sm.unique( sm.dorner() )
    meas = np.array( [ p['frequency'] for p in pts ] )
    return pts, { k : sm.at_points( m, pts ) / meas - 1
                  for k, _, m in calcs() }

def stats( d ):
    return ( f'mean {100 * d.mean():+.1f}%, rms '
             f'{100 * np.sqrt( np.mean( d**2 ) ):.1f}%, at most '
             f'{100 * d[np.argmax( np.abs( d ) )]:+.1f}%' )

def offby( d ):
    return ( f'{pc( d.mean() )} on average (rms'
             f' {100 * np.sqrt( np.mean( d**2 ) ):.1f}%, at most'
             f' {pc( d[np.argmax( np.abs( d ) )] )})' )

def plot_dispersion( b ):
    plt = plots.plt()
    pts = sm.dorner()
    buh = sm.buhrer( 295 )
    widths = [ np.linalg.norm( h ) * xm for _, _, h, xm in paths.values() ]
    fig, axs = plt.subplots( 1, 4, figsize = ( 7.6, 3.8 ), sharey = True,
                             width_ratios = widths, layout = 'constrained' )
    st = { 'shell' : { 'color' : 'C3', 'lw' : 1.4 },
           'phonondb' : { 'color' : 'C0', 'lw' : 1.0, 'ls' : '--' },
           'nonac' : { 'color' : '0.55', 'lw' : 0.8, 'ls' : ':' },
           'mp' : { 'color' : 'C2', 'lw' : 0.8, 'ls' : '-.' },
           'room' : { 'color' : 'C1', 'lw' : 0.8, 'ls' : (0, (5, 1, 1, 1)) } }
    for ax, ( name, ( dn, _, h, xm ) ) in zip( axs, paths.items(),
                                               strict = True ):
        s = np.linalg.norm( h )
        for k, lbl, _ in calcs():
            xi, br = b[k][name]
            for j, f in enumerate( br.values() ):
                ax.plot( xi * s, f, label = lbl if j == 0 else None,
                         **st[k] )
        p = [ x for x in pts if x['direction'] == dn ]
        ax.errorbar( [ x['xi'] * s for x in p ],
                     [ x['frequency'] for x in p ],
                     yerr = [ x['err'] for x in p ], fmt = 'o', ms = 3,
                     color = 'k', mfc = 'none', capsize = 1.5, lw = 0.8,
                     label = compare.measured( 'Dorner et al. 1976, 85 K' ) )
        p = [ x for x in buh if x['direction'] == dn ]
        ax.errorbar( [ x['xi'] * s for x in p ],
                     [ x['frequency'] for x in p ],
                     yerr = [ x['err'] for x in p ], fmt = '^', ms = 3,
                     color = 'k', capsize = 1.5, lw = 0.8,
                     label = compare.measured( 'Buhrer 1975, 295 K' ) )
        ax.set_title( name.replace( 'Gamma', 'G' ), loc = 'left',
                      fontsize = 8 )
        ax.set_xlim( 0, s * xm )
        ax.set_xlabel( '|q| a/2pi', fontsize = 7 )
    lw = lowndes()
    for t, mk in ( ( 2, 's' ), ( 290, 'D' ) ):
        axs[0].plot( [ 0.0 ], [ float( lw[t]['omega_TO_invcm'] ) * INVCM ],
                     mk, ms = 4, color = 'k', clip_on = False,
                     label = compare.measured( f'TO, infrared, {t} K'
                                               ' (Lowndes and Martin 1969)' ) )
    axs[0].set_ylabel( 'Frequency [THz]' )
    axs[0].set_ylim( 0, 4.6 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower'
                ' center', ncols = 2, frameon = False, fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )

def dispersion_numbers():
    pts, dev = deviations()
    ac = np.array( [ p['branch'].endswith( 'A' ) for p in pts ] )
    fit = np.array( [ p['direction'] in sm.fitted for p in pts ] )
    for k, lbl, _ in calcs():
        d = dev[k]
        print( f'{lbl}: against Dorner et al. ({len( d )} modes) {stats( d )};'
               f' acoustic {stats( d[ac] )}; optic {stats( d[~ac] )};'
               f' along X-W-X {stats( d[~fit] )}' )
    sel = { ( 'xi00', 'TO', 0.0 ) : 'TO(Gamma)',
            ( 'xi00', 'LO', 0.0 ) : 'LO(Gamma)',
            **{ ( 'xi00', b, 1.0 ) : f'{b}(X)'
                for b in ( 'TA', 'LA', 'TO', 'LO' ) },
            **{ ( 'xixixi', b, 0.5 ) : f'{b}(L)'
                for b in ( 'TA', 'LA', 'TO', 'LO' ) },
            ( '1xi0', 'LA', 0.5 ) : 'LA(W)', ( '1xi0', 'LO', 0.5 ) : 'LO(W)' }
    out = {}
    for i, p in enumerate( pts ):
        k = ( p['direction'], p['branch'], p['xi'] )
        if k in sel:
            out[sel[k]] = ( p['frequency'], { c : float( dev[c][i] )
                                              for c in dev } )
    for k, ( f, v ) in out.items():
        print( f'{k}: measured {f} THz, ' + ', '.join(
            f'{c} {pc( x )}' for c, x in v.items() ) )
    lw = lowndes()
    for k, _, m in calcs():
        to = float( np.sort( m( np.array( [ [ 1e-3, 0, 0 ] ] ) )[0][0] )[3] )
        print( f'{k}: TO(Gamma) {to:.3f} THz, against infrared: ' + ', '.join(
            f'{t} K {float( r["omega_TO_invcm"] ) * INVCM:.3f} THz'
            f' {pc( to / ( float( r["omega_TO_invcm"] ) * INVCM ) - 1 )}'
            for t, r in lw.items() ) )
    return dev, out

def rms( d ):
    return float( np.sqrt( np.mean( d**2 ) ) )

def buhrer_numbers():
    # Each calculation against the energies of Buhrer 1975 at 80 and 295 K,
    # per kind of branch, the measured change from 80 to 295 K, and the 80 K
    # values against those of Dorner et al. at 85 K. Returns {T: {key:
    # (mean, rms)}}, {kind: (n, change)} and {T: {key: {kind: rms}}}.
    pts = sm.buhrer()
    kinds = ( 'LA', 'TA', 'LO', 'TO' )
    out, per = {}, {}
    for t in ( 80, 295 ):
        p = [ x for x in pts if x['T'] == t ]
        meas = np.array( [ x['frequency'] for x in p ] )
        kd = np.array( [ x['kind'] for x in p ] )
        out[t], per[t] = {}, {}
        for k, lbl, m in calcs():
            d = sm.at_points( m, p ) / meas - 1
            out[t][k] = ( float( d.mean() ), rms( d ) )
            per[t][k] = { c : ( int( ( kd == c ).sum() ), float(
                d[kd == c].mean() ), rms( d[kd == c] ) ) for c in kinds
                          if ( kd == c ).any() }
            print( f'{lbl}: against Buhrer 1975 at {t} K ({len( d )} modes)'
                   f' {stats( d )}; ' + '; '.join(
                       f'{c} ({n}) mean {pc( x )} rms {100 * y:.1f}%'
                       for c, ( n, x, y ) in per[t][k].items() ) )
    at = { ( x['printed'], x['xi'] ) : x for x in pts if x['T'] == 80 }
    pairs = [ ( at[( x['printed'], x['xi'] )], x ) for x in pts
              if x['T'] == 295 and ( x['printed'], x['xi'] ) in at ]
    r = np.array( [ b['energy'] / a['energy'] - 1 for a, b in pairs ] )
    kd = np.array( [ a['kind'] for a, _ in pairs ] )
    soft = { c : ( int( ( kd == c ).sum() ), float( r[kd == c].mean() ) )
             for c in kinds if ( kd == c ).any() }
    print( f'Buhrer 1975, 295 K against 80 K ({len( r )} modes at both):'
           f' {stats( r )}; ' + '; '.join(
               f'{c} ({n}) {pc( x )}' for c, ( n, x ) in soft.items() ) )
    soft['all'] = ( len( r ), float( r.mean() ) )
    dn = { ( x['direction'], x['branch'], x['xi'] ) : x
           for x in sm.unique( sm.dorner() ) }
    pd = [ ( x, dn[( x['direction'], x['branch'], x['xi'] )] ) for x in pts
           if x['T'] == 80 and ( x['direction'], x['branch'], x['xi'] ) in dn ]
    r = np.array( [ a['frequency'] / b['frequency'] - 1 for a, b in pd ] )
    print( f'Buhrer 1975 at 80 K against Dorner et al. at 85 K ({len( r )}'
           f' modes at both): {stats( r )}' )
    # LA at xi <= 0.2 against the line of the sound velocity of Barber et
    # al. at 77 or 300 K (E = hbar v q, with the a0 of Buhrer's Table 1).
    a0 = { int( x['T_K'] ) : float( x['a0_A'] )
           for x in table( 'buhrer1975_table1_agbr.csv' ) }
    for x in pts:
        if x['kind'] == 'LA' and x['xi'] <= 0.2 and x['direction'] in (
                'xi00', 'xixixi' ):
            ev = elastic_velocities( 77 if x['T'] == 80 else 300 )
            v = ev[0 if x['direction'] == 'xi00' else 5][2]
            q = 2 * np.pi / a0[x['T']] * x['xi'] * np.linalg.norm(
                sm.directions[x['direction']][1] )
            e = 1e13 * 6.582119569e-13 * v * q
            print( f'Buhrer 1975 {x["T"]} K {x["printed"]} xi={x["xi"]}:'
                   f' {x["energy"]} meV, sound velocity line {e:.2f} meV'
                   f' ({pc( x["energy"] / e - 1 )})' )
    return out, soft, per

def room_check( soft ):
    # Checks, not candidates: the VDOS of the shell model refitted at 295 K
    # (scripts/shellmodel.py), and the curves of the proposed file with all
    # energies scaled by the mean change of the energies measured by Buhrer
    # 1975 from 80 to 295 K. msd at 293 K, mean B and S(298.15 K) (J/(K mol
    # AgBr), Cv against the Cp of Eastman and Milner. Returns {key: (msd, B,
    # S, mean and rms of Cv/Cp-1 from 24 to 60 K, Cv/Cp-1 at 289 K)}.
    from produce import composer, msd_293
    from produce import curves as pcurves
    x = 1 + soft['all'][1]
    sets = { 'refit' : pcurves( 'shellmodel295' ),
             'scaled' : { el : phonons.warped( cv, lambda E: x * E )
                          for el, cv in pcurves( 'shellmodel' ).items() } }
    out = {}
    fit = shell_model( 'shellmodel295' )
    print( f'{LBL_ROOM}: {fit["fit"]["points"]} modes at 295 K, rms'
           f' {100 * fit["fit"]["rms_deviation"]:.1f}%, chi^2 per point'
           f' {fit["fit"]["chi2_per_point"]:.1f}, parameters ' + ', '.join(
               f'{k} {fit["model"][k]:.3f}' for k in sm.names_room ) )
    for k, cv in sets.items():
        c = composer( '' )
        for el, v in cv.items():
            c.set_dyninfo_vdos( el, *v )
        m = msd_293( c )
        S = 2 * review.entropy( cv, dict.fromkeys( elements, 0.5 ), 298.15 )
        T, cp = eastman()
        lo = T < 61
        cvs = np.array( [ sum( compare.cv( *compare.full_curve( *cv[el] ),
                                           t ) for el in elements )
                          for t in T ] ) / cp - 1
        out[k] = ( m, mean_b( m ), S, float( cvs[lo].mean() ),
                   rms( cvs[lo] ), float( cvs[-1] ) )
        print( f'{k} (x{x:.3f} for scaled): msd at 293 K ' + ', '.join(
            f'{e} {v:.4f}' for e, v in m.items() )
               + f' Aa^2, mean B {mean_b( m ):.2f} Aa^2, S(298.15 K) {S:.2f}'
               f' J/(K mol AgBr), Cv/Cp-1 from 24 to 60 K mean'
               f' {pc( cvs[lo].mean() )} rms {100 * rms( cvs[lo] ):.1f}%, at'
               f' {T[-1]:g} K {pc( cvs[-1] )}' )
    return out

# ---------------------------------------------------------------- sound

SOUND = ( ( 'Gamma-X', '[100]', ( 1, 0, 0 ), ( 1, 0, 0 ) ),
          ( 'Gamma-X', '[010]', ( 1, 0, 0 ), ( 0, 1, 0 ) ),
          ( 'Gamma-K-X', '[110]', ( 1, 1, 0 ), ( 1, 1, 0 ) ),
          ( 'Gamma-K-X', '[001]', ( 1, 1, 0 ), ( 0, 0, 1 ) ),
          ( 'Gamma-K-X', '[1-10]', ( 1, 1, 0 ), ( 1, -1, 0 ) ),
          ( 'Gamma-L', '[111]', ( 1, 1, 1 ), ( 1, 1, 1 ) ),
          ( 'Gamma-L', '[1-10]', ( 1, 1, 1 ), ( 1, -1, 0 ) ) )

def elastic_velocities( t ):
    # Sound velocities (km/s) of the elastic constants of Barber et al. at
    # t (K), with their density: [(direction, polarisation, v)].
    r = barber()[t]
    c11, c12, c44 = ( 1e11 * r[k] for k in ( 'C11', 'C12', 'C44' ) )
    c = ( c11, c44, ( c11 + c12 + 2 * c44 ) / 2, c44, ( c11 - c12 ) / 2,
          ( c11 + 2 * c12 + 4 * c44 ) / 3, ( c11 - c12 + c44 ) / 3 )
    return [ ( d, p, float( np.sqrt( x / RHO_BARBER ) / 1e3 ) )
             for ( d, p, _, _ ), x in zip( SOUND, c, strict = True ) ]

def model_sound( fmodes, a, k = 0.005 ):
    # Sound velocities (km/s) of SOUND of a calculation fmodes (wave vectors
    # in units of 2pi/a of a cubic cell of a (Aa)), at |q| = 2pi k (1/Aa),
    # from the acoustic mode with the largest weight along the polarisation.
    out = []
    for _, _, dirn, pol in SOUND:
        d = np.array( dirn, float ) / np.linalg.norm( dirn )
        p = np.array( pol, float ) / np.linalg.norm( pol )
        f, v = fmodes( np.array( [ k * a * d ] ) )
        f, v = f[0], v[0]
        w = [ sum( abs( p @ v[3*i:3*i+3, j] )**2 for i in range( 2 ) )
              for j in range( 3 ) ]
        out.append( float( f[int( np.argmax( w ) )] / k / 10 ) )
    return out

def sound_all():
    # {key: [v]} of the calculations, in the order of SOUND.
    a = { 'shell' : shell_model()['model']['a'],
          'room' : shell_model( 'shellmodel295' )['model']['a'] }
    out = {}
    for k, _, m in calcs():
        ac = a.get( k ) or 2 * phonopy_obj( k ).primitive.cell[0][1]
        out[k] = model_sound( m, ac )
    return out

def debye_limit( r ):
    # Debye temperature (K) at 0K of the elastic constants of a row of
    # Barber et al., averaging 1/v^3 over directions (Christoffel).
    c11, c12, c44 = ( 1e11 * r[k] for k in ( 'C11', 'C12', 'C44' ) )
    rng = np.random.default_rng( 1 )
    d = rng.normal( size = ( 20000, 3 ) )
    d /= np.linalg.norm( d, axis = 1 )[:,None]
    inv3 = []
    for x in d:
        G = np.empty( ( 3, 3 ) )
        for i in range( 3 ):
            for j in range( 3 ):
                G[i,j] = ( ( c11 - c44 ) * x[i]**2 + c44 if i == j
                           else ( c12 + c44 ) * x[i] * x[j] )
        v = np.sqrt( np.linalg.eigvalsh( G ) / RHO_BARBER )
        inv3.append( ( v**-3 ).mean() )
    vm = np.mean( inv3 )**( -1 / 3 )
    nd = 2 * RHO_BARBER / ( ( 107.8682 + 79.904 ) * 1.66053906660e-27 )
    hbar, kb = 1.054571817e-34, 1.380649e-23
    return hbar * vm * ( 6 * np.pi**2 * nd )**( 1 / 3 ) / kb

def sound_numbers():
    calc = sound_all()
    out = {}
    for t in ( 77, 300 ):
        ev = elastic_velocities( t )
        out[t] = { k : np.array( [ x / v for x, ( _, _, v ) in zip(
            calc[k], ev, strict = True ) ] ) - 1 for k in calc }
        print( f'Debye temperature of the elastic constants at {t} K'
               f' (density {RHO_BARBER / 1e3} g/cm3): '
               f'{debye_limit( barber()[t] ):.1f} K' )
        for i, ( d, p, v ) in enumerate( ev ):
            print( f'sound {d} {p} at {t} K: {v:.3f} km/s, ' + ', '.join(
                f'{k} {calc[k][i]:.3f} ({pc( out[t][k][i] )})'
                for k in calc ) )
        for k in calc:
            print( f'{k}: sound velocities against {t} K: {stats( out[t][k] )}'
                   )
    return calc, out

# ---------------------------------------------------------------- xs

def plot_xs():
    review.plot_xs( [ ( 'NCrystal 4.4.6', stdlib(), '-' ),
                      ( 'proposed (shell model)', proposed(), '--' ),
                      ( 'phonondb', alt_phonondb(), ':' ) ], ( 293.15, 77 ) )
    wl = np.array( [ 0.6, 0.8, 1.0, 1.5, 2.0, 4.0 ] )
    for f, k in ( ( proposed(), 'proposed' ),
                  ( alt_phonondb(), 'phonondb' ) ):
        for t in ( 293.15, 77 ):
            a, b = ( review.load( x, ';comp=bragg', t ).scatter.xsect(
                wl = wl ) for x in ( f, stdlib() ) )
            print( f'Bragg at {t:g}K, {k}/NCrystal 4.4.6 - 1 at '
                   + ', '.join( f'{w:g}' for w in wl ) + ' Aa: '
                   + ' '.join( f'{100 * ( x / y - 1 ):+.1f}%' for x, y in
                               zip( a, b, strict = True ) ) )
            wlt = np.geomspace( 0.3, 10, 60 )
            a, b = ( compare.total_xs( review.load( x, '', t ), wlt )
                     for x in ( f, stdlib() ) )
            c = a / b - 1
            print( f'total at {t:g}K: {k}/NCrystal 4.4.6 - 1 from'
                   f' {100 * c.min():+.2f}% to {100 * c.max():+.2f}%'
                   ' (0.3 to 10 Aa)' )
            a, b = ( compare.total_xs( review.load( x, ';bragg=0', t ), wlt )
                     for x in ( f, stdlib() ) )
            c = a / b - 1
            print( f'total without Bragg at {t:g}K: {k}/NCrystal 4.4.6 - 1'
                   f' from {100 * c.min():+.2f}% to {100 * c.max():+.2f}%' )

def plot_elements():
    # Cross sections of free Ag and Br atoms (NCrystal element data, as a
    # free gas at 293K) against EXFOR: Br of liquid bromine (Egelstaff and
    # Taylor 1950) and Koester et al. 1981, Ag of silver metal.
    plt = plots.plt()
    sets = { 'Br' : ( ( '21376002', 'Egelstaff and Taylor 1950, liquid Br2' ),
                      ( '21842019', 'Koester et al. 1981' ) ),
             'Ag' : ( ( '11762003', 'Allen et al., Ag metal' ),
                      ( '10501006', 'Malik et al., Ag metal' ),
                      ( '11947002', 'Wood et al., Ag metal' ) ) }
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    E = np.geomspace( 0.003, 12, 300 )
    for ax, ( el, ss ) in zip( axs, sets.items(), strict = True ):
        m = NC.load( f'freegas::{el}/1gcm3/{el}_is_{el}' )
        ax.plot( E, m.scatter.xsect( ekin = E ) + m.absorption.xsect(
            ekin = E ), 'C3', lw = 1.2,
                 label = f'NCrystal element data, free {el} atoms' )
        for ( s, lbl ), mk in zip( ss, 'osd', strict = False ):
            x, y, _ = compare.exfor( s )
            y = np.asarray( y, float )
            sel = ( x >= 0.003 ) & ( x <= 12 )
            ax.plot( x[sel], y[sel], mk, ms = 3, mfc = 'none', color = 'k',
                     label = compare.measured( f'EXFOR {s}, {lbl}' ) )
            xs = m.scatter.xsect( ekin = x ) + m.absorption.xsect( ekin = x )
            r = xs / y
            for lo, hi in ( ( 0.003, 0.3 ), ( 0.3, 1 ), ( 1, 12 ) ):
                k = ( x >= lo ) & ( x < hi )
                if k.any():
                    print( f'{el}, EXFOR {s}: NCrystal/measured {lo:g} to'
                           f' {hi:g} eV: mean {r[k].mean():.3f}, from'
                           f' {r[k].min():.3f} to {r[k].max():.3f}'
                           f' ({k.sum()} points)' )
        ax.set_xscale( 'log' )
        ax.set_yscale( 'log' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylabel( 'Total cross section [barn/atom]' )
        ax.legend( frameon = False, fontsize = 7 )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    plots.save( fig, 'elements.svg' )

# ---------------------------------------------------------------- datalib

def ref( authors, title, publication, year, doi = None, url = None ):
    out = { 'authors' : authors, 'title' : title,
            'publication' : publication, 'year' : year }
    if doi:
        out['doi'] = doi
    if url:
        out['url'] = url
    return out

dorner_ref = ref( [ 'B.Dorner', 'W.von der Osten', 'W.Buhrer' ], 'Lattice'
                  ' dynamics of AgBr', 'Journal of Physics C: Solid State'
                  ' Physics 9 (1976) 723-732', 1976,
                  '10.1088/0022-3719/9/5/013' )
eastman_ref = ref( [ 'E.D.Eastman', 'R.T.Milner' ], 'The entropy of a'
                   ' crystalline solution of silver bromide and silver'
                   ' chloride in relation to the third law of'
                   ' thermodynamics', 'The Journal of Chemical Physics 1'
                   ' (1933) 444-456', 1933, '10.1063/1.1749317' )
wagman_ref = ref( [ 'D.D.Wagman', 'W.H.Evans', 'V.B.Parker', 'R.H.Schumm',
                    'I.Halow', 'S.M.Bailey', 'K.L.Churney', 'R.L.Nuttall' ],
                  'The NBS tables of chemical thermodynamic properties.'
                  ' Selected values for inorganic and C1 and C2 organic'
                  ' substances in SI units', 'Journal of Physical and'
                  ' Chemical Reference Data 11 (1982) Supplement 2', 1982,
                  url = 'https://srd.nist.gov/JPCRD/jpcrdS2Vol11.pdf' )
srinivas_ref = ref( [ 'K.Srinivas', 'D.B.Sirdeshmukh' ], 'X-ray'
                    ' determination of the Debye-Waller factors and Debye'
                    ' temperatures of AgCl and AgBr', 'Pramana 23 (1984)'
                    ' 595-597', 1984, '10.1007/BF02846681' )
hull_ref = ref( [ 'S.Hull', 'D.A.Keen' ], 'Pressure-induced phase'
                ' transitions in AgCl, AgBr, and AgI', 'Physical Review B 59'
                ' (1999) 750-761', 1999, '10.1103/PhysRevB.59.750' )
butt_ref = ref( [ 'N.M.Butt', 'J.Bashir', 'M.Nasir Khan' ], 'Compilation of'
                ' temperature factors of cubic compounds', 'Acta'
                ' Crystallographica A49 (1993) 171-174', 1993,
                '10.1107/S0108767392006974' )
barber_ref = ref( [ 'R.Barber', 'J.R.Buchanan', 'L.S.Cain' ], 'The'
                  ' second-order elastic constants of AgBr from 77 to 300 K',
                  'Journal of Physics and Chemistry of Solids 46 (1985)'
                  ' 249-252', 1985, '10.1016/0022-3697(85)90038-1' )
buhrer_ref = ref( [ 'W.Buhrer' ], 'Crystal dynamics of silver bromide at 80'
                  ' and 295 K', 'physica status solidi (b) 68 (1975)'
                  ' 739-748', 1975, '10.1002/pssb.2220680235' )
lowndes_ref = ref( [ 'R.P.Lowndes', 'D.H.Martin' ], 'Dielectric dispersion'
                   ' and the structures of ionic lattices', 'Proceedings of'
                   ' the Royal Society of London A 308 (1969) 473-496', 1969,
                   '10.1098/rspa.1969.0021' )

def validation( dev, sel, snd, ent, buh, soft, per, room ):
    T, cp, calc = cp_numbers()
    msd = msd_room()
    b, eb = srinivas()
    h = hull()[0]
    lo = T < 61
    def lowt( k ):
        return pc( np.mean( calc[k][lo] / cp[lo] - 1 ) )
    def at( k, t ):
        i = int( np.argmin( np.abs( T - t ) ) )
        return pc( calc[k][i] / cp[i] - 1 )
    s, es, sw = ent[1], ent[2], ent[3]
    ext = CAL * float( table( 'eastman1933_entropy_agbr.csv' )[0][
        'extrapolated_part_cal_per_K_mol'] )
    mb = { k : mean_b( msd[k] ) for k in ( 'shell', 'phonondb' ) }
    reason_pdb = (
        'VDOS of phonondb mp-23231 (PBEsol, with the LO-TO splitting from its'
        f' Born charges, relaxed cell a = {cell_phonondb():.4f} Aa). Its'
        ' phonon frequencies are off by'
        f' {offby( dev["phonondb"] )} from those measured at 85 K by Dorner'
        f' et al. 1976 ({fn}: {offby( dev["shell"] )}), with the transverse'
        f' acoustic branch at L {pc( sel["TA(L)"][1]["phonondb"] )} off. Its'
        f' harmonic Cv is {lowt( "phonondb" )} from the Cp of Eastman and'
        f' Milner 1933 from 24 to 60 K on average ({fn}: {lowt( "shell" )}).'
        f' Its mass weighted mean B at {TROOM:g} K is {mb["phonondb"]:.2f}'
        f' Aa^2, against {b}({eb * 100:.0f}) Aa^2 measured by Srinivas and'
        f' Sirdeshmukh 1984 ({fn}: {mb["shell"]:.2f} Aa^2).' )
    cp_comment = (
        'Heat capacity Cp of AgBr measured by Eastman and Milner 1933 from'
        f' 24 to 289 K (adiabatic calorimetry, means over 2 to 5 K) and the'
        f' value of the NBS tables at 298.15 K ({wagman()["Cp"]} J/(K mol)).'
        ' The harmonic Cv of the curves is off from the measured Cp by'
        f' {lowt( "shell" )} from 24 to 60 K on average (alternative'
        f' phonondb: {lowt( "phonondb" )}), by {at( "shell", 100 )} at 102 K'
        f' and {at( "shell", 289 )} at 289 K. Above 60 K Cp exceeds the'
        ' harmonic Cv more and more (thermal expansion and anharmonicity).' )
    s_comment = (
        'Entropy S(298 K) - S(0) of AgBr from the calorimetry of Eastman and'
        f' Milner 1933, {s:.2f}({100 * es:.0f}) J/(K mol) (of which {ext:.2f}'
        ' J/(K'
        ' mol) below 24 K from fitted Debye and Einstein functions), and'
        ' S(298.15'
        f' K) of the NBS tables, {sw} J/(K mol). The harmonic entropy of the'
        f' curves at 298.15 K is {ent[0]["shell"]:.2f} J/(K mol), that of'
        f' phonondb {ent[0]["phonondb"]:.2f} J/(K mol),'
        f' {s - ent[0]["shell"]:.2f} and {s - ent[0]["phonondb"]:.2f} J/(K'
        ' mol) below the calorimetry.'
        ' The measured entropy'
        ' also holds thermal expansion and anharmonicity, which lower the'
        ' phonon energies as the temperature rises.' )
    def msd_comment( el ):
        return (
            f'Room temperature Debye-Waller factors of AgBr, shown at'
            f' {TROOM:g} K: the mean of Ag and Br from X-ray powder'
            f' diffraction (Srinivas and Sirdeshmukh 1984, B = {b}'
            f'({eb * 100:.0f}) Aa^2, the odd reflections too weak to separate'
            ' the ions) and, on request, B of each ion from X-ray powder'
            ' diffraction in a diamond anvil cell at 0 GPa (Hull and Keen'
            f' 1999, B = {h[f"B_{el}"]}({h[f"B_{el}_err"] * 10:.0f}) Aa^2)'
            ' and the recommended value of Butt et al. 1993, from a lattice'
            f' dynamical model. At {TROOM:g} K the msd of the curves is'
            f' {msd["shell"][el]:.4f} Aa^2 (B = {msd["shell"][el] / B2MSD:.2f}'
            f' Aa^2), their mass weighted mean B {mb["shell"]:.2f} Aa^2. The'
            ' phonon energies measured at 295 K (Buhrer 1975) are'
            f' {pc( -soft["all"][1] ).lstrip( "+" )} lower than at 80 K: the'
            ' curves with all energies lowered so give a mean B of'
            f' {room["scaled"][1]:.2f} Aa^2, but a heat capacity'
            f' {pc( room["scaled"][3] ).lstrip( "+" )} above the measured one'
            ' from 24 to 60 K.' )
    def msd_plot( el ):
        return f'''[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 700

[[plot.data]]
literature = "srinivas1984_agbr"
element = "{el}"
note = "mean of Ag and Br"

[[plot.data]]
literature = "hull1999_agbr_{el.lower()}"
element = "{el}"
extra = true

[[plot.data]]
literature = "butt1993_agbr_{el.lower()}"
element = "{el}"
extra = true

'''
    lw = lowndes()
    to_change = ( float( lw[290]['omega_TO_invcm'] )
                  / float( lw[2]['omega_TO_invcm'] ) - 1 )
    sd77 = snd[1][77]
    disp_comment = (
        'Phonon frequencies of AgBr measured at 85 K by inelastic neutron'
        ' scattering on a single crystal (Dorner et al. 1976, Table 1, with'
        ' the branch labels as published), the transverse optic frequency at'
        ' 2 and 290 K from infrared transmission (Lowndes and Martin 1969),'
        ' and the sound velocities of the elastic constants measured at 77'
        ' and 300 K (Barber et al. 1985), against the branches of the shell'
        f' model behind the VDOS of {fn} (fitted to the measured frequencies'
        ' along [xi00], [xixi0] and [xixixi]) and of phonondb mp-23231'
        ' (PBEsol, with the LO-TO splitting). Over all measured modes the'
        f' frequencies of the shell model are off by {offby( dev["shell"] )},'
        f' those of phonondb by {offby( dev["phonondb"] )}. The sound'
        ' velocities of the shell model are off from those at 77 K by'
        f' {offby( sd77["shell"] )}, those of phonondb by'
        f' {offby( sd77["phonondb"] )}. The transverse optic frequency'
        f' changes by {pc( to_change )} from 2 to 290 K. At 295 K (Buhrer'
        ' 1975, neutrons, his values at 80 K on request) the energies are'
        f' {pc( soft["all"][1] )} from those at 80 K on average (longitudinal'
        f' optic {pc( soft["LO"][1] )}, the other branches'
        f' {pc( max( soft[c][1] for c in ( "LA", "TA", "TO" ) ) )} to'
        f' {pc( min( soft[c][1] for c in ( "LA", "TA", "TO" ) ) )}). The shell'
        f' model is off from them by {pc( buh[295]["shell"][0] )} on average'
        f' (rms {100 * buh[295]["shell"][1]:.1f}%, transverse acoustic'
        f' {pc( per[295]["shell"]["TA"][1] )}), phonondb by'
        f' {pc( buh[295]["phonondb"][0] )} (rms'
        f' {100 * buh[295]["phonondb"][1]:.1f}%, transverse acoustic'
        f' {pc( per[295]["phonondb"]["TA"][1] )}): no harmonic calculation'
        ' follows this softening. The low wave vector LA values of the'
        ' publication scatter around the lines of the sound velocities.' )
    branch_reason = (
        'Each mode is named by its polarisation: along the line (L) or across'
        ' it (T, along [xixi0] and [1xi0] T1 polarised along [001], as in the'
        ' publication, and T2 the other), the lower of each pair acoustic'
        ' (A), the higher optic (O). Along [1xi0] (X-W-X) the polarisations'
        ' along and across the line mix, and each mode is named by the'
        ' larger part.' )
    line_reason = 'Branches computed at steps of 0.01 in xi, smooth'
    plots_msd = ''.join( msd_plot( el ) for el in elements )
    dvec = ( '{ "Gamma-X" = [1, 0, 0], "Gamma-K-X" = [1, 1, 0],'
             ' "Gamma-L" = [1, 1, 1] }' )
    return f'''\
# Validation of {fn} against the calorimetry of Eastman and
# Milner and the NBS tables, the measured Debye-Waller factors, the phonon
# frequencies of Dorner et al. and Buhrer and the elastic constants of Barber
# et al.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason_pdb )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 320

[[plot.data]]
literature = "eastman1933_agbr"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "wagman1982_agbr"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 700

[[plot.data]]
literature = "eastman1933_agbr_entropy"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "wagman1982_agbr_entropy"
divide_by = 2
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L", "X-W-X"]
direction_vectors = {dvec}
comment = {q( disp_comment )}

[[plot.data]]
literature = "dorner1976_agbr"

[[plot.data]]
literature = "buhrer1975_agbr"
extra_temperatures = [80]

[[plot.data]]
literature = "lowndes1969_agbr"

[[plot.data]]
literature = "barber1985_agbr"

[[plot.data]]
literature = "ncrystal_dataprep_shellmodel_agbr"
line = true
line_reason = {q( line_reason )}
vdos_of_cfg = ""
branch_reason = {q( branch_reason )}

[[plot.data]]
literature = "togo_phonondb_mp23231_agbr"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_phonondb}"
branch_reason = {q( branch_reason )}
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of AgBr was found. The'
                     ' measured phonon frequencies are in the plot of the'
                     ' phonon dispersion.' )}
'''

def bands_series( x ):
    return [ { 'direction' : name, 'branch' : br, 'xi' : xi.tolist(),
               'frequency_THz' : [ round( float( y ), 3 ) + 0.0 for y in f ] }
             for name, ( xi, d ) in x.items() for br, f in d.items() ]

def datalib( b, dev, sel, snd, ent, buh, soft, per, room ):
    compare.export_validation( fn, validation( dev, sel, snd, ent, buh,
                                               soft, per, room ) )
    compare.export_datafile( fn_phonondb )
    T, cp = eastman()
    compare.export_literature(
        'eastman1933_agbr', eastman_ref,
        'Heat capacity Cp of AgBr per mol of AgBr from 24 to 289 K, measured'
        ' by adiabatic calorimetry on 0.6511 mol in 1928, means over'
        ' intervals of 2 to 5 K at their mean temperature, Table III of the'
        ' publication (converted from calories, taken as 4.184 J). No'
        ' uncertainty is given.', 'heat_capacity', [ {
            'temperatures_K' : T.tolist(),
            'cp_J_per_K_mol' : [ round( float( x ), 4 ) for x in cp ] } ] )
    s, es = eastman_s()
    compare.export_literature(
        'eastman1933_agbr_entropy', eastman_ref,
        'Entropy S(298 K) - S(0) of AgBr per mol of AgBr, from the heat'
        ' capacity of Table III of the publication integrated graphically,'
        ' with Debye and Einstein functions fitted up to 50 K below the'
        ' lowest measured temperature (0.90 cal/(K mol) of the total), and'
        ' the uncertainty the authors give, less than 0.1 cal/(K mol) (text'
        ' of p. 449, converted from calories, taken as 4.184 J).', 'entropy',
        [ { 'temperatures_K' : [ 298.0 ],
            's_J_per_K_mol' : [ round( s, 3 ) ],
            's_err_J_per_K_mol' : [ round( es, 3 ) ] } ] )
    w = wagman()
    for k, quantity, col in ( ( '', 'heat_capacity', 'cp_J_per_K_mol' ),
                              ( '_entropy', 'entropy', 's_J_per_K_mol' ) ):
        compare.export_literature(
            f'wagman1982_agbr{k}', wagman_ref,
            ( 'Heat capacity Cp' if not k else 'Entropy' ) + ' of'
            ' crystalline AgBr at 298.15 K and 0.1 MPa per mol of AgBr, from'
            ' the NBS tables (p. 2-160). An evaluation of calorimetry, so'
            ' shown as calculated.', quantity, [ {
                'temperatures_K' : [ 298.15 ],
                col : [ float( w['Cp' if not k else 'S'] ) ] } ],
            calculated = True )
    bm, ebm = srinivas()
    compare.export_literature(
        'srinivas1984_agbr', srinivas_ref,
        'Mean Debye-Waller factor B of Ag and Br in AgBr at room temperature'
        ' (taken as 293 K), from the integrated intensities of the Bragg'
        ' reflections of a powder measured with an X-ray diffractometer'
        ' (Table 1 of the publication). The odd reflections were too weak to'
        ' separate the two ions.', 'debye_waller_b', [ {
            'temperatures_K' : [ TROOM ], 'b_AA2' : [ bm ],
            'b_err_AA2' : [ ebm ] } ] )
    h = hull()[0]
    bt = butt1993()
    for el, x in ( ( 'Ag', 'plus' ), ( 'Br', 'minus' ) ):
        compare.export_literature(
            f'hull1999_agbr_{el.lower()}', hull_ref,
            f'Isotropic temperature factor B of {el} in AgBr at ambient'
            ' temperature (taken as 293 K) and 0 GPa, from Rietveld refinement'
            ' of X-ray powder diffraction (0.4868 Aa, synchrotron) of a'
            ' sample in a diamond anvil cell (Table II of the publication).',
            'debye_waller_b', [ { 'temperatures_K' : [ TROOM ],
                                  'b_AA2' : [ h[f'B_{el}'] ],
                                  'b_err_AA2' : [ h[f'B_{el}_err'] ] } ] )
        compare.export_literature(
            f'butt1993_agbr_{el.lower()}', butt_ref,
            f'Recommended temperature factor B of {el} in AgBr at room'
            ' temperature (293 K), Table 1 of the publication, from the'
            ' lattice dynamical model of Dorner et al. 1976 and the mean B of'
            ' Srinivas and Sirdeshmukh 1984, without uncertainty. Not a'
            ' measurement of each ion, so shown as calculated.',
            'debye_waller_b', [ { 'temperatures_K' : [ TROOM ],
                                  'b_AA2' : [ float( bt[f'B_{x}'] ) ] } ],
            calculated = True )
    series = []
    for p in sm.dorner():
        if p['xi'] < 1e-6 and p['direction'] != '1xi0':
            continue
        name = next( k for k, v in paths.items() if v[0] == p['direction'] )
        s = next( ( s for s in series if s['direction'] == name
                    and s['branch'] == p['branch'] ), None )
        if s is None:
            s = { 'temperature_K' : 85.0, 'direction' : name,
                  'branch' : p['branch'], 'xi' : [], 'frequency_THz' : [],
                  'frequency_err_THz' : [] }
            series.append( s )
        s['xi'].append( p['xi'] )
        s['frequency_THz'].append( p['frequency'] )
        s['frequency_err_THz'].append( p['err'] )
    g = { p['branch'] : p for p in sm.dorner()
          if p['xi'] < 1e-6 and p['direction'] == 'xi00' }
    series += [ { 'temperature_K' : 85.0, 'direction' : 'Gamma',
                  'branch' : br, 'xi' : [ 0.0 ],
                  'frequency_THz' : [ g[br]['frequency'] ],
                  'frequency_err_THz' : [ g[br]['err'] ],
                  'method' : 'neutron' } for br in ( 'TO', 'LO' ) ]
    compare.export_literature(
        'dorner1976_agbr', dorner_ref,
        'Phonon frequencies of a single crystal of AgBr at 85 K measured by'
        ' coherent inelastic neutron scattering (triple-axis), with the'
        ' uncertainties printed, Table 1 of the publication, along (xi,0,0)'
        ' (Gamma-X), (xi,xi,0) (Gamma-K-X), (xi,xi,xi) (Gamma-L) and (1,xi,0)'
        ' (X-W-X), xi in units of 2 pi/a, with the branch labels as published'
        ' (along (xi,xi,0) and (1,xi,0) T1 polarised along [001]). The'
        ' frequencies at the zone centre are given once (direction Gamma).'
        ' The value 0.89 THz at (1,0.1,0) has a broken second digit in the'
        ' print.', 'dispersion', series )
    series = []
    for p in sm.buhrer():
        d, br = p['printed']
        name = 'Gamma' if d == 'Gamma' else next(
            k for k, v in paths.items() if v[0] == p['direction'] )
        s = next( ( s for s in series if s['temperature_K'] == p['T']
                    and s['direction'] == name and s['branch'] == br ), None )
        if s is None:
            s = { 'temperature_K' : float( p['T'] ), 'direction' : name,
                  'branch' : br, 'xi' : [], 'energy_meV' : [],
                  'energy_err_meV' : [] }
            if name == 'Gamma':
                s['method'] = 'neutron'
            series.append( s )
        s['xi'].append( p['xi'] )
        s['energy_meV'].append( p['energy'] )
        s['energy_err_meV'].append( p['err_meV'] )
    compare.export_literature(
        'buhrer1975_agbr', buhrer_ref,
        'Phonon energies of a single crystal of AgBr at 80 and 295 K measured'
        ' by coherent inelastic neutron scattering (triple axis), with the'
        ' statistical errors printed, Tables 2a and 2b of the publication,'
        ' along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X), (xi,xi,xi)'
        ' (Gamma-L) and, at 80 K only, (1,xi,0) (X-W-X), xi in units of 2'
        ' pi/a, and at the zone centre (direction Gamma). Branch labels as'
        ' published: by the irreducible representation of the wave vector,'
        ' the upper of each pair optic and the lower acoustic whatever the'
        ' polarisation (along (xi,xi,0) TO1 and TA1 are polarised along'
        ' [001], along (1,xi,0) TO1 continues the LO mode at X). The value'
        ' 12.4 meV at (1,0.7,0), LO, 80 K, is printed "12 4".', 'dispersion',
        series )
    lw = lowndes()
    compare.export_literature(
        'lowndes1969_agbr', lowndes_ref,
        'Transverse optic frequency of AgBr at the zone centre at 2 and 290'
        ' K, from the minimum of the infrared transmission of thin films'
        ' (Table 3 of the publication, uncertainty about 0.5%).',
        'dispersion', [ {
            'temperature_K' : float( t ), 'direction' : 'Gamma',
            'branch' : 'TO', 'xi' : [ 0.0 ],
            'wavenumber_invcm' : [ float( r['omega_TO_invcm'] ) ],
            'wavenumber_err_invcm' : [ round( 0.005 * float(
                r['omega_TO_invcm'] ), 2 ) ], 'method' : 'IR' }
                         for t, r in lw.items() ] )
    compare.export_literature(
        'barber1985_agbr', barber_ref,
        'Sound velocities of AgBr at 77 and 300 K from the adiabatic elastic'
        ' constants C11, C12 and C44 measured by the ultrasonic pulse echo'
        ' method on single crystals (Table 1 of the publication, error under'
        ' 0.3%), as v = sqrt(C/rho) with the density 6.476 g/cm^3 of the'
        ' publication, along [100], [110] and [111], one series per wave,'
        ' with the polarisation of the transverse waves (TA) in its label.',
        'sound_velocity', [ {
            'temperature_K' : float( t ), 'direction' : d,
            'branch' : 'LA' if p == { 'Gamma-X' : '[100]', 'Gamma-K-X' :
                                      '[110]', 'Gamma-L' : '[111]' }[d]
            else f'TA {p}', 'velocity_m_per_s' : round( 1e3 * v ),
            'method' : 'elastic constants' }
                            for t in ( 77, 300 )
                            for d, p, v in elastic_velocities( t ) ] )
    along = ( ', along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X), (xi,xi,xi)'
              ' (Gamma-L) and (1,xi,0) (X-W-X) in units of 2 pi/a of the cubic'
              ' cell, xi in steps of 0.01 (1e-3 for xi = 0, with the LO-TO'
              ' splitting), the modes named by their polarisation (L along'
              ' the line, T across it, along (xi,xi,0) and (1,xi,0) T1 along'
              ' [001] and T2 the other, A the lower and O the higher of each'
              ' pair, along (1,xi,0) by the larger part of the mixed'
              ' polarisations), one series per branch (one of the two'
              ' degenerate transverse branches along Gamma-X and Gamma-L).' )
    uuid = phonondb_url.rsplit( '/', 1 )[1]
    togo = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                ' phonopy and phono3py', 'Journal of the Physical Society of'
                ' Japan 92 (2023) 012001', 2023, '10.7566/JPSJ.92.012001' )
    compare.export_literature(
        'togo_phonondb_mp23231_agbr', togo,
        'Phonon branches of AgBr calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-23231, {phonondb_url}, the same'
        f' calculation as the phonon spectra of {fn_phonondb}, at its relaxed'
        f' cell (a = {cell_phonondb():.4f} Aa)' + along, 'dispersion',
        bands_series( b['phonondb'] ), terms = 'CC-BY-4.0',
        stated_at = f'https://mdr.nims.go.jp/datasets/{uuid}',
        calculated = True )
    fit = shell_model()
    own = ref( [ 'NCrystal developers' ], 'Shell model of AgBr fitted to'
               f' measured phonon frequencies, for {fn}',
               'ncrystal-dataprep (materials/AgBr_sg225_SilverBromide)',
               2026, url = 'https://github.com/tkittel/ncrystal-dataprep/'
               'blob/HEAD/materials/AgBr_sg225_SilverBromide/README.md'
               '#own-calculation' )
    compare.export_literature(
        'ncrystal_dataprep_shellmodel_agbr', own,
        'Phonon branches of AgBr from a shell model of the form of Cowley et'
        ' al., Physical Review 131 (1963) 1030 (both ions polarisable,'
        ' nearest neighbour and Br-Br short range forces, nine parameters),'
        ' fitted to the phonon frequencies measured at 85 K by Dorner et al.'
        ' 1976 along (xi,0,0), (xi,xi,0) and (xi,xi,xi) (Table 1, rms'
        f' deviation {100 * fit["fit"]["rms_deviation"]:.1f}%) and to the'
        ' high frequency dielectric constant at 2 K of Lowndes and Martin'
        f' 1969, at a = {fit["model"]["a"]} Aa, the model behind the VDOS of'
        f' {fn}' + along + ' How it was done: the section Own calculation of'
        ' the reference.', 'dispersion', bands_series( b['shell'] ),
        calculated = True, terms = 'Apache-2.0',
        stated_at = 'https://github.com/tkittel/ncrystal-dataprep' )

def main():
    plot_structures()
    plot_vdos()
    low_energy()
    plot_msd()
    plot_msd_room()
    plot_heatcapacity()
    ent = entropy_numbers()
    b = { k : bands( m ) for k, _, m in calcs() }
    plot_dispersion( b )
    dev, sel = dispersion_numbers()
    buh, soft, per = buhrer_numbers()
    room = room_check( soft )
    snd = sound_numbers()
    plot_xs()
    plot_elements()
    datalib( b, dev, sel, snd, ent, buh, soft, per, room )
    review.summary( [ ( 'NCrystal 4.4.6', stdlib() ),
                      ( 'proposed (shell model)', proposed() ),
                      ( 'phonondb', alt_phonondb() ),
                      ( 'Materials Project', alt_mp() ) ], elements )

if __name__ == '__main__':
    main()
