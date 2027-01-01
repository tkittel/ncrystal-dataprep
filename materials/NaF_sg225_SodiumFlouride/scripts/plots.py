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
# curves (of the file of NCrystal 4.4.6, of the shell model of Buyers 1967,
# proposed, and of phonondb), msd against the B of Howard and Jones 1977,
# of Sharma 1974 (corrected in 1975), those recommended by Butt et al. 1993
# and the Uiso of a CIF file, heat
# capacity below 25 K against Birch et al. 1979, heat capacity and entropy
# against NIST-JANAF, and total cross sections of the file of NCrystal
# 4.4.6, the file of results/ and the proposed file. Also phonon
# frequencies against the measured ones, and the files for ncrystal-datalib,
# for the proposed file (VDOS of the shell model) as the data file:
# validation plots, the data of NIST-JANAF, Birch et al. 1979, Buyers 1967,
# Howard and Jones 1977, Sharma 1975, Butt et al. 1993 and Lowndes and Martin
# 1969, the branches of the shell model and of phonondb, and the phonondb
# data file. Also the TO and LO frequencies against those of Lowndes and
# Martin, and the msd at 293 K split by phonon energy.

import csv
import functools
import itertools
import json

import NCrystal as NC
import numpy as np
from produce import a, cell_phonondb, fn, fn_phonondb
from scipy.optimize import linear_sum_assignment
from shellmodel import model

from ncdataprep import compare, matutils, phonons, plots, rocksalt

janaf_table = 'F-033'
elements = ( 'Na', 'F' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/5cd3f5f6-cf68-4b2e-a68c-'
                 '260039764f96' )

def files():
    # The file of NCrystal 4.4.6, that of results/ (cell corrected, VDOS of
    # NCrystal 4.4.6), the proposed one (VDOS of the shell model) and the
    # phonondb alternative.
    return ( ( 'NCrystal 4.4.6', matutils.subdir( 'input' ) / fn ),
             ( 'cell corrected, VDOS of NCrystal 4.4.6',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed, VDOS of shell model VI', matutils.subdir( 'output' )
               / fn ),
             ( 'VDOS of phonondb', matutils.subdir( 'output' )
               / fn_phonondb ) )

def vdos_files():
    # The VDOS candidates, with the corrected cell.
    return ( ( compare.old( 'phonondb 2018, OCLIMAX (Ramic)' ),
               files()[1][1] ),
             ( compare.proposed( 'shell model VI, Buyers 1967' ),
               files()[2][1] ),
             ( compare.candidate( 'phonondb mp-682 (PBEsol, with LO-TO)' ),
               files()[3][1] ) )

def value( text ):
    # A number as printed, with its esd in the last digits in brackets, as
    # (value, esd or None), e.g. '901(5)' -> (901, 5).
    v, _, e = text.partition( '(' )
    if not e:
        return float( v ), None
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), int( e.rstrip( ')' ) ) / 10**d

# B = 8 pi^2 <u^2>:
B2MSD = 1 / ( 8 * np.pi**2 )

def howard():
    # {scattering factors: {element: (B, esd)}} in Aa^2 of Howard and Jones
    # 1977 (X-ray, about 20 C), Table 3, and their result Bbar (key 'Bbar',
    # the same for both elements, with half its 95% confidence limit).
    f = matutils.subdir( 'input' ) / 'howard1977_table3.csv'
    with f.open() as fh:
        rows = list( csv.DictReader(
            line for line in fh if not line.startswith( '#' ) ) )
    out = {}
    for r in rows:
        bb = { e : value( r[f'B_{e}'] ) for e in elements }
        out[r['scattering_factors']] = { e : ( v / 1e3, u / 1e3 / ( 2 if
            r['scattering_factors'] == 'Bbar' else 1 ) ) for e, ( v, u )
                                         in bb.items() }
    return out

def table( name ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    f = matutils.subdir( 'input' ) / name
    with f.open() as fh:
        return list( csv.DictReader( line for line in fh
                                     if not line.startswith( '#' ) ) )

def butt():
    # {element: (B, esd)} in Aa^2 recommended at 293K by Butt et al. 1993
    # (Table 1, row NaF, from four sources, Howard and Jones 1977 one of
    # them).
    r = { x['quantity'] : ( float( x['value'] ), float( x['esd'] ) )
          for x in table( 'butt1993_table1_naf.csv' ) }
    return { 'Na' : r['B+ (Na)'], 'F' : r['B- (F)'] }

def sharma():
    # {element: (B, esd)} in Aa^2 of Sharma 1974 as corrected by the erratum
    # of 1975 (X-ray, single crystal, room temperature).
    return { r['element'] : value( r['B_AA2'] )
             for r in table( 'sharma1975_text.csv' ) }

# R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969) 473
# (input/lowndes1969_naf.csv): eps0, TO frequency (cm^-1, infrared) and
# eps_inf at 2 and 290 K. The LO frequency follows from the
# Lyddane-Sachs-Teller relation, omega_LO = omega_TO sqrt(eps0/eps_inf).
INVCM = 0.0299792458 # THz per cm^-1

def lowndes():
    return { int( r['T_K'] ) : { k : float( v ) for k, v in r.items() }
             for r in table( 'lowndes1969_naf.csv' ) }

def lowndes_modes():
    # {T: (TO, LO)} in THz, LO from the Lyddane-Sachs-Teller relation.
    return { t : ( r['omega_TO_invcm'] * INVCM, r['omega_TO_invcm'] * INVCM
                   * np.sqrt( r['eps0'] / r['eps_inf'] ) )
             for t, r in lowndes().items() }

def lowndes_numbers():
    # TO and LO frequencies (THz, LO as the limit along [100]) of the shell
    # model and of phonondb, against those of Lowndes and Martin per
    # temperature, and the top of the curves of the file of NCrystal 4.4.6
    # (no LO-TO splitting) against the LO frequency.
    lw = lowndes_modes()
    g = {}
    for key in ( 'buyers', 'phonondb' ):
        f = modes( key, np.array( [ [ 0.0, 0, 0 ], [ 1e-4, 0, 0 ] ] ) )[0]
        g[key] = ( float( f[0][3] ), float( f[1][5] ) )
    top = compare.full_vdos( files()[1][1], 'Na' )[0][-1] / 4.135667696e-3
    rel = { t : { **{ k : ( v[0] / to - 1, v[1] / lo - 1 )
                      for k, v in g.items() }, 'file top' : top / lo - 1 }
            for t, ( to, lo ) in lw.items() }
    return lw, g, top, rel

# Birch et al. 1979: limiting Debye temperatures at 0 K (K) from Cp and
# from the elastic constants at 4 K of Lewis et al. (1967), Table 2, and the
# coefficient b of the linear thermal expansion alpha = b T^3 of White and
# Collins (1973, K^-4), with the molar volume (cm3/mol NaF) and adiabatic
# bulk modulus (GPa) at 4 K of Table 2 (p. 465).
BIRCH_THETA = ( 488.0, 2.0 )
BIRCH_THETA_EL = ( 491.5, 2.4 )
BIRCH_B, BIRCH_V, BIRCH_BS = 1.34e-11, 14.7, 51.43
# Ranges (K) of the mean Cv/Cp - 1 against Birch et al. (lo <= T < hi, the
# last row of the table, 20.05 K, included).
lowtemp_ranges = ( ( 2, 5 ), ( 5, 10 ), ( 10, 20.05 ) )

def birch():
    # T (K) and Cp (J/(K mol atoms)) of Table 1(a) of Birch et al. 1979.
    r = table( 'birch1979_table1a.csv' )
    return ( np.array( [ float( x['T_K'] ) for x in r ] ),
             np.array( [ 1e-3 * float( x['Cp_mJ_per_K_mol'] ) / 2
                         for x in r ] ) )

def birch_cp_minus_cv( T ):
    # Cp - Cv = T V (3 alpha)^2 Bs (J/(K mol atoms)) with alpha = b T^3.
    return ( T * 1e-6 * BIRCH_V * ( 3 * BIRCH_B * T**3 )**2 * 1e9 * BIRCH_BS
             / 2 )

def lowtemp_numbers():
    # Against Birch et al., per data file of vdos_files(): Cv/Cp-1 at the
    # rows, its mean over each of lowtemp_ranges, and the Debye temperature
    # at 0 K (as NCrystal extends the curves, E^2 below their grid, from
    # Cv/T^3 at 1 K).
    T, cp = birch()
    masks = compare.in_ranges( T, lowtemp_ranges )
    out = {}
    for lbl, f in vdos_files():
        d = compare.cv_file( f, T ) / cp - 1
        out[lbl] = { 'rows' : d,
                     'ranges' : [ float( d[k].mean() ) for k in masks ],
                     'theta0' : float( compare.debye_from_t3(
                         compare.cv_file( f, [ 1.0 ] )[0] ) ) }
    return out

def plot_lowtemp( plt ):
    # Apparent Debye temperatures of the candidates and Cv/Cp-1 against the
    # Cp of Birch et al. from 1 to 25 K (band: their scatter of 1.5%).
    T, cp = birch()
    Tc = np.linspace( 1, 25, 97 )
    vf = vdos_files()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( vf, compare.styles( [ lb for lb, _ in vf ] ),
                               strict = True ):
        axs[0].plot( Tc, compare.debye_from_cv( Tc, compare.cv_file( f, Tc ) ),
                     label = lbl, **st )
        axs[1].plot( T, 100 * ( compare.cv_file( f, T ) / cp - 1 ),
                     **{ **st, 'marker' : 'o', 'ms' : 2 } )
    axs[0].plot( T, compare.debye_from_cv( T, cp ), 'ko', ms = 3, mfc = 'none',
                 label = compare.measured( 'Birch et al. 1979 (Cp, single'
                                           ' crystal)' ) )
    axs[0].errorbar( [ 0.3 ], [ BIRCH_THETA[0] ], [ BIRCH_THETA[1] ],
                     fmt = 'k*', ms = 7, label = compare.measured(
                         'Birch et al. 1979, limit at 0K' ) )
    axs[0].errorbar( [ 0.6 ], [ BIRCH_THETA_EL[0] ], [ BIRCH_THETA_EL[1] ],
                     fmt = 'kD', ms = 4, mfc = 'none', label =
                     compare.measured( 'elastic constants at 4K (Lewis et al.'
                                       ' 1967, in Birch et al.)' ) )
    axs[0].set_ylabel( 'Apparent Debye temperature [K]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].fill_between( [ 0, 25 ], [ -1.5, -1.5 ], [ 1.5, 1.5 ],
                         color = '0.85', label = 'scatter of Birch et al.'
                         ' (1.5%)' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp(Birch et al.) - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 25 )
    axs[1].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'lowtemp.svg' )
    print( 'Birch et al.: Debye temperatures of the rows from '
           f'{compare.debye_from_cv( T, cp ).min():.0f} to '
           f'{compare.debye_from_cv( T, cp ).max():.0f} K, (Cp-Cv)/Cp at'
           f' 20.05 K {birch_cp_minus_cv( T[-1] ) / cp[-1]:.1e}' )
    for lbl, d in lowtemp_numbers().items():
        print( f'{lbl}: theta0 {d["theta0"]:.1f} K, mean Cv/Cp-1 ' + ', '.join(
            f'{lo:g}-{hi:g}K {100 * x:+.1f}%' for ( lo, hi ), x in zip(
                lowtemp_ranges, d['ranges'], strict = True ) )
               + f', rows {100 * d["rows"].min():+.1f} to'
               f' {100 * d["rows"].max():+.1f}%' )

# Phonon frequencies (THz) of NaF at room temperature measured by W. J. L.
# Buyers, Phys. Rev. 153 (1967) 923: text (p. 925, keys of shellmodel.py,
# X for (0,0,1)), Table II (optical modes extrapolated to q=0) and Table V
# (wave vectors as in shellmodel.py).
measured = { 'Gamma (LO)' : ( ( 'LO', 12.65, 0.35 ), ( 'TO', 7.51, 0.08 ) ),
             'X' : ( ( 'TA', 4.39, 0.04 ), ),
             '(0,0,0.984)' : ( ( 'LO', 8.52, 0.15 ), ),
             '(0,0,0.972)' : ( ( 'LA', 7.94, 0.18 ), ),
             '(0.488,0.488,0.488)' : ( ( 'TO', 6.19, 0.07 ), ),
             '(0.988,0.988,0)' : ( ( 'LA', 7.65, 0.08 ), ) }
table5 = ( 6.02, 5.20, 4.53, 3.80, 9.14, 3.87, 5.29, 3.72, 5.16, 5.41, 8.09,
           8.98, 6.55 )
table5_model = ( 6.02, 5.15, 4.41, 3.77, 9.28, 3.74, 5.34, 3.68, 5.28, 5.22,
                 8.68, 9.03, 6.26 )

def read_curves():
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'data file, COD 9007457 (Deshpande 1961, a=4.634)', new,
                 '-' ),
               ( 'NCrystal 4.4.6, COD 9008679 (Wyckoff 1963, a=4.62)',
                 cif( 'cod_9008679.cif' ), '-' ),
               ( 'COD 1562978 (Shirako et al. 2012, a=4.6391)',
                 cif( 'cod_1562978.cif' ), ':' ),
               ( 'COD 1011141 (Barth and Lunde 1927, a=4.614)',
                 cif( 'cod_1011141.cif' ), ':' ),
               ( 'mp-682 (DFT, a=4.572)', cif( 'mp-682.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 6.0, 2601 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'NaF at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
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
    axs[1].set_xlim( 0, 60 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def plot_msd( plt ):
    # msd against the Uiso at 300K of COD 1562978 (Shirako et al. 2012,
    # synchrotron powder diffraction, with their uncertainties).
    shirako = { 'Na' : ( 0.005, 0.003 ), 'F' : ( 0.012, 0.005 ) }
    T = np.linspace( 10, 600, 60 )
    vf = vdos_files()
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in vf ]
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.8 ),
                             layout = 'constrained', sharey = True )
    for k, ( ax, el ) in enumerate( zip( axs, elements, strict = True ) ):
        last = k == 1
        for ( lbl, _ ), m, st in zip( vf, msd, compare.styles(
                [ lb for lb, _ in vf ] ), strict = True ):
            ax.plot( T, [ x[el] for x in m ], label = lbl if last else None,
                     **st )
        ax.errorbar( [ 300 ], [ shirako[el][0] ], shirako[el][1], fmt = 'o',
                     ms = 3, color = 'k', mfc = 'none', label =
                     compare.measured( 'COD 1562978 (Uiso, Shirako et al.'
                                       ' 2012, side phase)' )
                     if last else None )
        bb, eb = howard()['Bbar'][el]
        ax.errorbar( [ 293 ], [ bb * B2MSD ], 2 * eb * B2MSD, fmt = 's',
                     ms = 3, color = 'k', label = compare.measured(
                         'Howard and Jones 1977 (X-ray, mean B/(8 pi^2),'
                         ' 95% limits)' ) if last else None )
        bs, es = sharma()[el]
        ax.errorbar( [ 295 ], [ bs * B2MSD ], es * B2MSD, fmt = '^',
                     ms = 3, color = 'k', mfc = 'none', label =
                     compare.measured( 'Sharma 1974, corrected 1975 (X-ray,'
                                       ' room temperature)' )
                     if last else None )
        bt, et = butt()[el]
        ax.errorbar( [ 293 ], [ bt * B2MSD ], et * B2MSD, fmt = 'd',
                     ms = 4, color = 'k', mfc = 'none', label =
                     compare.measured( 'Butt et al. 1993, recommended at'
                                       ' 293K (4 sources)' )
                     if last else None )
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    for lbl, f in vf:
        m = msd_at( f, 293 )
        dev = { e : 100 * ( m[e] / ( butt()[e][0] * B2MSD ) - 1 )
                for e in elements }
        print( f'{lbl}: msd at 293K against Butt et al. ' + ', '.join(
            f'{e} {m[e]:.5f} ({dev[e]:+.1f}%)' for e in elements ) )
        print( f'{lbl}: msd at 293K against Sharma (corrected) ' + ', '.join(
            f'{e} {100 * ( m[e] / ( b * B2MSD ) - 1 ):+.1f}%'
            f' ({( m[e] - b * B2MSD ) / ( u * B2MSD ):+.1f} sigma)'
            for e, ( b, u ) in sharma().items() ) )
    print( 'Sharma 1975, msd B/(8 pi^2): ' + ', '.join(
        f'{e} {b * B2MSD:.5f}({1e5 * u * B2MSD:.0f})'
        for e, ( b, u ) in sharma().items() ) + ' Aa^2' )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 50 )
    sel = T <= 1200
    dev = compare.plot_thermo( vdos_files(), T[sel], cp[sel] / 2, S[sel] / 2,
                               'NIST-JANAF', 1200, name = 'heatcapacity.svg' )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T[sel], dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 1000 ) ) )

def frequencies():
    # Measured phonon frequencies against shell model VI (as recalculated)
    # and phonondb (same branch as the model frequency closest to the
    # measured one).
    d = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                    .read_text() )['frequencies_THz']
    mo, ph = d['model'], d['phonondb']
    rows = [ ( k, b, f, e ) for k, v in measured.items() for b, f, e in v ]
    keys = [ k for k in mo if k.startswith( '(' ) ][:len( table5 )]
    rows += [ ( k, 'Table V', f, None ) for k, f in zip( keys, table5,
                                                        strict = True ) ]
    dev = { 'model' : [], 'phonondb' : [] }
    for k, b, f, e in rows:
        i = int( np.argmin( np.abs( np.asarray( mo[k] ) - f ) ) )
        dev['model'].append( mo[k][i] / f - 1 )
        dev['phonondb'].append( ph[k][i] / f - 1 )
        print( f'{k} {b}: measured {f:.2f}'
               + ( f'({1e2 * e:.0f})' if e else '' ) + f' THz '
               f'({4.135667696 * f:.1f} meV), model {mo[k][i]:.2f}, '
               f'phonondb {ph[k][i]:.2f}' )
    for k, v in dev.items():
        print( f'{k}: mean deviation {np.mean( v ):+.3f}, rms '
               f'{np.sqrt( np.mean( np.square( v ) ) ):.3f}, max '
               f'{max( v, key = abs ):+.3f}' )
    near = [ min( mo[k], key = lambda x, m = m : abs( x - m ) ) - m
             for k, m in zip( keys, table5_model, strict = True ) ]
    print( 'Table V: model of Buyers against ours: max difference '
           f'{max( map( abs, near ) ):.3f} THz' )
    lw, g, top, rel = lowndes_numbers()
    mev = 4.135667696
    for t, ( to, lo ) in lw.items():
        print( f'Lowndes and Martin, {t} K: TO {to:.3f} THz ({to * mev:.2f}'
               f' meV), LO (Lyddane-Sachs-Teller) {lo:.3f} THz'
               f' ({lo * mev:.2f} meV). ' + ', '.join(
                   f'{k} TO {g[k][0]:.3f} ({100 * rel[t][k][0]:+.1f}%) LO'
                   f' {g[k][1]:.3f} ({100 * rel[t][k][1]:+.1f}%)'
                   for k in g ) + f'; top of the curves of NCrystal 4.4.6'
               f' {top:.3f} THz ({100 * rel[t]["file top"]:+.1f}%)' )

def plot_xs( plt ):
    # Total cross sections of the file of NCrystal 4.4.6, that of results/
    # and the proposed one, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:3], ( '-', '--', ':' ),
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
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            msd = ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                             for a in info.atominfos )
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K'
                   f' [Aa^2]: {msd}' )
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['elements']
    for el in elements:
        for lbl, f in files()[1:]:
            E, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( E * g, E ):.2f} meV' )
        print( f'{el}, phonopy: msd at 293K {ph[el]["msd"]:.5f} Aa^2, mean '
               f'energy {1e3 * ph[el]["mean_energy"]:.2f} meV' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def signed( xs ):
    # Relative differences as percentages with signs, in a list in words.
    t = [ f'{round( 100 * x, 1 ) + 0.0:+.1f}%' for x in xs ]
    return ', '.join( t[:-1] ) + ' and ' + t[-1]

def thermo_numbers():
    # Cv/Cp-1 and the relative change of the phonon energies implied by the
    # entropy (compare.softening_file, positive where the measured entropy is
    # lower), per data file (VDOS of NCrystal 4.4.6, the shell model and
    # phonondb), at the temperatures of NIST-JANAF from 100 to 1200K (per mol of
    # atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1200 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 2 ) - 1,
                          compare.softening_file( f, T, S / 2 ) )
                        for _, f in files()[1:] ]

# Directions of the dispersion plot: wave vector at xi=1 (units of 2 pi/a)
# and the largest xi, and the measured points on them (direction, xi).
directions = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-K-X' : ( ( 1, 1, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }
points = { 'Gamma (LO)' : ( 'Gamma', 0.0 ), 'X' : ( 'Gamma-X', 1.0 ),
           '(0,0,0.984)' : ( 'Gamma-X', 0.984 ),
           '(0,0,0.972)' : ( 'Gamma-X', 0.972 ),
           '(0.488,0.488,0.488)' : ( 'Gamma-L', 0.488 ),
           '(0.988,0.988,0)' : ( 'Gamma-K-X', 0.988 ) }
def track( f, v ):
    # Branches through crossings: at each step the order of the modes with
    # the largest overlap of the eigenvectors with those of the step before.
    f, v = np.array( f ), np.array( v )
    for i in range( 1, len( f ) ):
        ov = np.abs( np.conj( v[i-1] ).T @ v[i] )**2
        _, col = linear_sum_assignment( -ov )
        v[i], f[i] = v[i][:,col], f[i][col]
    return f

@functools.cache
def phonondb():
    return phonons.load( matutils.subdir( 'input' )
                         / 'phonondb_mp-682_phonopy_params.yaml.xz' )

def modes( key, hs ):
    # Frequencies (n,6, THz) and eigenvectors (n,6,6: cation xyz, anion
    # xyz; modes in columns) of the shell model (at its a=4.62Aa) or of
    # phonondb (at its relaxed cell) at wave vectors hs (n,3, units of
    # 2 pi/a).
    if key == 'buyers':
        return rocksalt.modes( model, 2 * np.pi / model['a'] * hs )
    ph = phonondb()
    ph.run_qpoints( hs @ ph.primitive.cell.T / ( 2 * ph.primitive.cell[0][1] ),
                    with_eigenvectors = True )
    return ph.qpoints.frequencies, ph.qpoints.eigenvectors

def bands():
    # Branches (THz) of the shell model and of phonondb along the
    # directions, at xi in steps of 0.01. At xi=0 the limit along the
    # direction (LO split from TO).
    # {key: {direction: {'xi', 'branches', 'max_second_difference'}}}
    out = { 'buyers' : {}, 'phonondb' : {} }
    for name, ( h, xmax ) in directions.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        hs = np.outer( np.maximum( xi, 1e-4 ), h )
        for key, d in out.items():
            x = track( *modes( key, hs ) )
            order = np.argsort( x[1] )
            d[name] = {
                'xi' : xi.tolist(), 'branches' : x.T[order],
                'max_second_difference' : float( np.abs( np.diff(
                    x, 2, axis = 0 ) ).max() ) }
    return out

# The wave vectors where the measured LA mode is the higher of the two
# modes polarised along the wave vector (beyond K, near X: the lower is
# near 4.3THz in both calculations, the measured frequency 7.65THz).
higher_la = ( '(0.988,0.988,0)', )

def at_points( key ):
    # Frequencies of the measured branches at the measured wave vectors,
    # named as by Buyers by their polarisation: the two modes polarised
    # most along the wave vector are LA and LO (in order of frequency), the
    # other four TA, TA, TO and TO.
    out = {}
    for k, v in measured.items():
        dn, x = points[k]
        h = np.array( directions['Gamma-X' if dn == 'Gamma' else dn][0],
                      float ) * max( x, 1e-4 )
        f, e = ( y[0] for y in modes( key, h[None,:] ) )
        u = h / np.linalg.norm( h )
        lw = [ sum( abs( u @ e[3*i:3*i+3,j] )**2 for i in range( 2 ) )
               for j in range( 6 ) ]
        lng = sorted( np.argsort( lw )[-2:], key = lambda j: f[j] )
        trn = sorted( ( j for j in range( 6 ) if j not in lng ),
                      key = lambda j: f[j] )
        names = { 'LA' : lng[0], 'LO' : lng[1], 'TA' : trn[0],
                  'TO' : trn[2] }
        if k in higher_la:
            names['LA'] = lng[1]
        out[k] = { br : float( f[names[br]] ) for br, _, _ in v }
    return out

def lower_la( key ):
    # The lower of the two modes polarised along (0.988,0.988,0) (THz).
    h = np.array( [ [ 0.988, 0.988, 0 ] ] )
    f, e = ( y[0] for y in modes( key, h ) )
    u = h[0] / np.linalg.norm( h[0] )
    lw = [ sum( abs( u @ e[3*i:3*i+3,j] )**2 for i in range( 2 ) )
           for j in range( 6 ) ]
    return float( min( f[j] for j in np.argsort( lw )[-2:] ) )

def deviations( key ):
    # Relative differences to the measured frequencies: (point, branch,
    # difference).
    calc = at_points( key )
    return [ ( k, br, calc[k][br] / f - 1 ) for k, v in measured.items()
             for br, f, _ in v ]

# The curves of the file of NCrystal 4.4.6, named by their source in the
# texts of the validation page (which describe the proposed file as
# published).
OCLIMAX = ( 'the VDOS calculated with OCLIMAX from the phonondb input files'
            ' of 2018 (by K. Ramic)' )

# Edges (meV) of the bands of phonon energy for the split of the msd at
# 293 K (the last band open).
msd_edges = ( 0, 10, 20, 30 )

def msd_bands( f, el, t = 293.0 ):
    # Contributions (Aa^2) of the bands of msd_edges to the msd of el at t
    # (K) of the data file f: the msd of NCrystal shared out as the integral
    # of g(E)/E coth(E/2kT) over each band (curves with the E^2 extension
    # below their grid).
    E, g = ( np.asarray( x ) for x in compare.full_vdos( f, el ) )
    e = np.linspace( 0, 1e3 * E[-1], 40001 )[1:]
    w = np.interp( e, 1e3 * E, g ) / e / np.tanh( e / ( 2 * 8.617333262e-2
                                                         * t ) )
    edges = [ *msd_edges, e[-1] + 1 ]
    parts = np.array( [ np.trapezoid( w[( e >= lo ) & ( e < hi )],
                                      e[( e >= lo ) & ( e < hi )] )
                        for lo, hi in itertools.pairwise( edges ) ] )
    return msd_at( f, t )[el] * parts / parts.sum()

def print_msd_bands():
    bands_txt = [ f'{lo}-{hi} meV'
                  for lo, hi in itertools.pairwise( msd_edges ) ]
    bands_txt.append( f'above {msd_edges[-1]} meV' )
    p, s = files()[3][1], files()[2][1]
    for el in elements:
        d = msd_bands( p, el ) - msd_bands( s, el )
        m = msd_at( s, 293 )[el]
        print( f'{el}: msd at 293K, phonondb minus shell model by phonon'
               ' energy: ' + ', '.join(
                   f'{t} {x:+.5f} Aa^2 ({100 * x / m:+.1f}%)'
                   for t, x in zip( bands_txt, d, strict = True ) )
               + f', total {d.sum():+.5f} Aa^2 ({100 * d.sum() / m:+.1f}%)' )

def validation( b ):
    # The validation page, for the proposed file (VDOS of the shell model of
    # Buyers 1967) as the data file: k 's' is the data file, 'p' phonondb,
    # 'o' the curves of the file of NCrystal 4.4.6 (by source).
    T, ( ( co, so ), ( csm, ssm ), ( cpd, spd ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 1000, 1200 ) }
    ks = ( at[100], at[298.15], at[1000] )
    i3 = at[298.15]
    spread = ( max( co[i3], cpd[i3], csm[i3] )
               - min( co[i3], cpd[i3], csm[i3] ) )
    devs = { k : deviations( k ) for k in b }
    low_la = { k : lower_la( k ) for k in b }
    worst = { k : max( d, key = lambda x: abs( x[2] ) )
              for k, d in devs.items() }
    ta_x = { k : next( x[2] for x in d if x[:2] == ( 'X', 'TA' ) )
             for k, d in devs.items() }
    def worst_txt( k ):
        p, br, _ = worst[k]
        return f'{br} at {p.split()[0]}'
    msd = { k : msd_at( f, 293 ) for k, ( _, f ) in zip(
        ( 'o', 's', 'p' ), files()[1:], strict = True ) }
    split = { el : msd_bands( files()[3][1], el )
              - msd_bands( files()[2][1], el ) for el in elements }
    lo = { k : max( max( br ) for br in b[k]['Gamma-X']['branches'] )
           for k in b }
    e_old = compare.full_vdos( files()[1][1], 'Na' )[0]
    smaller = pct( cell_phonondb() / a - 1 )
    hj, bt, sh = howard(), butt(), sharma()
    lt = dict( zip( ( 'o', 's', 'p' ), lowtemp_numbers().values(),
                    strict = True ) )
    def ltr( k ):
        return signed( lt[k]['ranges'] )
    def rows( k ):
        r = lt[k]['rows']
        return f'{signed( [ r.min(), r.max() ] ).replace( " and ", " to " )}'
    n_out = int( ( np.abs( lt['s']['rows'] ) > 0.015 ).sum() )
    rng = ', '.join( f'{lo:g} to {hi:g}' for lo, hi in lowtemp_ranges[:-1] )
    rng += f' and {lowtemp_ranges[-1][0]:g} to 20 K'
    rel1 = lambda x, y: f'{100 * ( x / y - 1 ):+.1f}%' # noqa: E731
    lw, _, top, lrel = lowndes_numbers()
    to_fall = 1 - lw[290][0] / lw[2][0]
    def hdev( k, el ):
        bb, _ = hj['Bbar'][el]
        return rel1( msd[k][el], bb * B2MSD )
    def msd_comment( el ):
        bb, eb = hj['Bbar'][el]
        u, lim = bb * B2MSD, 2 * eb * B2MSD
        am2 = hj['AM2'][el]
        dev = { k : msd[k][el] / u - 1 for k in msd }
        inside = [ lbl for lbl, k in ( ( fn, 's' ),
                                        ( 'phonondb', 'p' ),
                                        ( 'the OCLIMAX curves', 'o' ) )
                   if abs( dev[k] ) * u < lim ]
        ins = ( f'{" and ".join( inside )}'
                f' {"is" if len( inside ) == 1 else "are"} within the limits'
                if inside else 'none is within the limits' )
        d = split[el]
        return (
            'Howard and Jones 1977 (X-ray diffraction on a single crystal'
            ' with Ag Ka and Mo Ka, at about 20 C, taken as 293 K, corrected'
            ' for thermal diffuse scattering and extinction): the mean'
            f' B = (B_Na + B_F)/2 = {bb:.3f} +- {2 * eb:.3f} Aa^2 (95%'
            ' confidence limits, which allow for the choice of scattering'
            ' factors), their result, shown for both elements, as the'
            ' difference between B_Na and B_F is not determined (their best'
            f' fit, with AM2 scattering factors, gives B_{el} ='
            f' {am2[0]:.3f}({1e3 * am2[1]:.0f}) Aa^2, Table 3). As a mean'
            f' squared displacement B/(8 pi^2): {u:.5f} +- {lim:.5f} Aa^2.'
            f' At 293 K {fn} (shell model of Buyers 1967) gives'
            f' {msd["s"][el]:.5f} Aa^2 ({hdev( "s", el )}) and the phonondb'
            f' curves {msd["p"][el]:.5f} Aa^2 ({hdev( "p", el )}).'
            f' {OCLIMAX[0].upper()}{OCLIMAX[1:]}, which ends at'
            f' {1e3 * e_old[-1]:.1f} meV without'
            f' the LO branch, gives {msd["o"][el]:.5f} Aa^2'
            f' ({hdev( "o", el )}): {ins}. Butt et al. 1993 recommend'
            f' B = {bt[el][0]:.2f}({100 * bt[el][1]:.0f}) Aa^2 at 293 K for'
            ' both elements, combined from four diffraction studies (this one'
            ' and Sharma 1974 among them, so not an independent value), or'
            f' {bt[el][0] * B2MSD:.5f} Aa^2: {fn}'
            f' {rel1( msd["s"][el], bt[el][0] * B2MSD )}, phonondb'
            f' {rel1( msd["p"][el], bt[el][0] * B2MSD )}, the OCLIMAX curves'
            f' {rel1( msd["o"][el], bt[el][0] * B2MSD )}. Sharma 1974 (X-ray'
            ' diffraction on a sphere ground from a single crystal at room'
            ' temperature, taken as 293 K, corrected for extinction and'
            ' thermal diffuse scattering), with the values corrected by the'
            f' erratum of 1975: B = {sh[el][0]:.3f}({1e3 * sh[el][1]:.0f})'
            f' Aa^2, or {sh[el][0] * B2MSD:.5f}({1e5 * sh[el][1] * B2MSD:.0f})'
            f' Aa^2: {fn} {rel1( msd["s"][el], sh[el][0] * B2MSD )},'
            f' phonondb {rel1( msd["p"][el], sh[el][0] * B2MSD )}, the'
            f' OCLIMAX curves {rel1( msd["o"][el], sh[el][0] * B2MSD )}.'
            f' The phonondb curves give {d.sum():.5f} Aa^2 more than {fn}:'
            f' {d[:2].sum():+.5f} Aa^2 from phonon energies below'
            f' {msd_edges[2]} meV, {d[2:].sum():+.5f} Aa^2 from those above.'
            f' Below {msd_edges[2]} meV their heat capacity below 20 K and'
            ' their TA frequency at X show them to be too soft, so their'
            ' agreement with the X-ray values can be accidental.' )
    reason_pdb = (
        'VDOS calculated with phonopy from phonondb mp-682 (PBEsol, with'
        ' Born charges, so with the LO-TO splitting). Its mean squared'
        f' displacements at 293 K are {hdev( "p", "Na" )} (Na) and'
        f' {hdev( "p", "F" )} (F) from the X-ray value of Howard and Jones'
        f' 1977, within its 95% limits ({fn}: {hdev( "s", "Na" )} and'
        f' {hdev( "s", "F" )}). But its acoustic modes are too soft: against'
        ' the heat capacity measured by Birch et al. 1979 its Cv is on'
        f' average {ltr( "p" )} off from {rng} ({fn}: {ltr( "s" )}), above'
        ' the measured Cp at every point, with a Debye temperature at 0 K of'
        f' {lt["p"]["theta0"]:.0f} K ({fn}: {lt["s"]["theta0"]:.0f} K,'
        f' measured {BIRCH_THETA[0]:.0f}({BIRCH_THETA[1]:.0f}) K), and its'
        f' TA frequency at X is {pct( ta_x["phonondb"] )} below that measured'
        f' at room temperature ({fn}: {pct( ta_x["buyers"] )} below). Its'
        f' msd excess over {fn} comes from phonon energies below'
        f' {msd_edges[2]} meV. It gives the frequencies measured along the'
        f' symmetry directions within {pct( worst["phonondb"][2] )} (for'
        f' {worst_txt( "phonondb" )}, {fn}: {pct( worst["buyers"][2] )}),'
        f' with the top of the LO branch at {lo["phonondb"]:.2f} THz ({fn}:'
        f' {lo["buyers"]:.2f} THz, measured'
        f' {measured["Gamma (LO)"][0][1]:.2f} THz), and the entropy of'
        ' NIST-JANAF implies phonon energies which differ from its own by'
        f' {signed( spd[k] for k in ks[:2] )} at 100 and 298.15 K ({fn}:'
        f' {signed( ssm[k] for k in ks[:2] )}).' )
    temps = ( 100, 200, 298.15 )
    assert min( csm[at[100]], cpd[at[100]], co[at[100]] ) > 0
    cp_comment = (
        'Birch et al. 1979 below 20 K (see the plot below 25 K), and'
        ' NIST-JANAF table F-033 (an evaluation of calorimetry). The harmonic'
        f' Cv of {fn} (shell model of Buyers 1967) is'
        f' {signed( csm[at[t]] for t in temps )} from Cp at 100, 200 and'
        ' 298.15 K, that of the phonondb curves'
        f' {signed( cpd[at[t]] for t in temps )} and that of {OCLIMAX}'
        f' {signed( co[at[t]] for t in temps )}. At 100 K all three are'
        ' above Cp, so none passes this check there (NIST-JANAF states no'
        ' uncertainty). The shell model describes the phonons at room'
        ' temperature, softer than at lower temperatures (the TO frequency'
        ' measured by Lowndes'
        f' and Martin 1969 falls by {pct( to_fall )} from 2 to 290 K). At'
        f' 298.15 K the three differ by at most {pct( spread )}, less than'
        ' Cp exceeds the harmonic Cv of any (by thermal expansion and'
        ' anharmonicity), so the plot ends at 300 K.' )
    s_comment = (
        'NIST-JANAF table F-033 (melting point 1269 K). The entropy implies'
        ' phonon energies which differ from those of'
        f' {fn} (shell model of Buyers 1967) by'
        f' {signed( ssm[k] for k in ks )} at 100, 298.15 and 1000 K, from'
        f' those of the phonondb curves by {signed( spd[k] for k in ks )}'
        f' and from those of {OCLIMAX} by {signed( so[k] for k in ks )},'
        ' positive where the measured entropy is lower. Above room'
        ' temperature the phonons soften (thermal expansion, anharmonicity),'
        ' which harmonic curves lack.' )
    order = ', '.join( f'{br} at {k.split()[0]}' for k, v in measured.items()
                       for br, _, _ in v )
    d_txt = ', and for '.join(
        f'{lbl} {signed( x[2] for x in devs[k] )}' for lbl, k in (
            ( fn, 'buyers' ), ( 'phonondb', 'phonondb' ) ) )
    r290 = lrel[290]
    def updown( x ):
        return f'{pct( x )} {"above" if x > 0 else "below"}'
    disp_comment_lowndes = (
        ' The transverse optic frequency at the zone centre measured by'
        ' infrared transmission (Lowndes and Martin 1969) is'
        f' {lw[290][0]:.2f} THz at 290 K and {lw[2][0]:.2f} THz at 2 K, and'
        ' the LO frequency from the Lyddane-Sachs-Teller relation with their'
        f' dielectric constants {lw[290][1]:.2f} and {lw[2][1]:.2f} THz. At'
        f' 290 K {fn} (shell model) is {updown( r290["buyers"][0] )} in TO'
        f' and {updown( r290["buyers"][1] )} in LO, phonondb'
        f' {updown( r290["phonondb"][0] )} and'
        f' {updown( r290["phonondb"][1] )}.'
        f' {OCLIMAX[0].upper()}{OCLIMAX[1:]} has no LO-TO splitting and ends'
        f' at {top:.2f} THz, {pct( r290["file top"] )} below that LO'
        ' frequency.' )
    disp_comment = (
        'Phonon frequencies of NaF at room temperature measured by Buyers'
        ' 1967 (inelastic neutron scattering on a single crystal): those'
        ' along the symmetry directions given in the text of the publication'
        ' and the optical frequencies at Gamma extrapolated from the'
        ' measured branches (Table II), against the branches of the shell'
        f' model VI of the publication, from which the curves of {fn} were'
        ' calculated, and of phonondb mp-682 (PBEsol, with Born charges,'
        f' {fn_phonondb}). The measured branches are given in figures only,'
        ' and the 13 frequencies of Table V are off the symmetry directions.'
        f' The differences to the measured frequencies ({order}), with the'
        ' modes named by their polarisation relative to the wave vector, are'
        ' for {d_txt}. At (0.988,0.988,0), beyond K, the measured LA mode is'
        ' taken as the higher of the two modes polarised along the wave'
        f' vector (the lower is at {low_la["buyers"]:.2f} THz in the shell'
        f' model and {low_la["phonondb"]:.2f} THz in phonondb). The shell'
        ' model is calculated at a = 4.62 Aa (with which it gives the model'
        ' frequencies of Table V of the publication), the phonondb'
        ' calculation at its relaxed cell, with a lattice parameter'
        f' {smaller} smaller than measured.'
        ).replace( '{d_txt}', d_txt ) + disp_comment_lowndes
    msd2 = max( d['max_second_difference'] for x in b.values()
                for d in x.values() )
    line_reason = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap: the largest second difference along a branch'
        f' is {msd2:.2f} THz, and the curves were checked by eye.' )
    lt_comment = (
        'Heat capacity of a single crystal of NaF from 2.3 to 20 K measured'
        ' by Birch et al. 1979 (scatter below 1.5%, limiting Debye'
        f' temperature {BIRCH_THETA[0]:.0f}({BIRCH_THETA[1]:.0f}) K, and'
        f' {BIRCH_THETA_EL[0]}({BIRCH_THETA_EL[1]}) K from the elastic'
        ' constants at 4 K). Cp - Cv is below 1e-5 of Cp there. On average'
        f' from {rng} the harmonic Cv of {fn} (shell model of Buyers 1967)'
        f' is {ltr( "s" )} from Cp, single points {rows( "s" )}'
        f' ({n_out} of {len( lt["s"]["rows"] )} beyond the scatter), with a'
        f' Debye temperature at 0 K of {lt["s"]["theta0"]:.0f} K. The'
        f' phonondb curves give {ltr( "p" )}, single points {rows( "p" )},'
        f' above Cp at every point ({lt["p"]["theta0"]:.0f} K): their'
        f' acoustic modes are too soft. {OCLIMAX[0].upper()}{OCLIMAX[1:]},'
        ' whose grid starts at 13.5 meV (NCrystal extends it as E^2 below),'
        f' gives {ltr( "o" )} ({lt["o"]["theta0"]:.0f} K).' )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 1200

[[plot.data]]
literature = "howard1977_naf"
element = "{el}"

[[plot.data]]
literature = "sharma1975_naf_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "butt1993_naf_{el.lower()}"
element = "{el}"

''' for el in elements )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# of NIST-JANAF, the measured phonon frequencies and displacements.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb mp-682 (PBEsol, with LO-TO)"
reason = {q( reason_pdb )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity below 25 K"
cfg = [""]
comment = {q( lt_comment )}
xmin = 1
xmax = 25

[[plot.data]]
literature = "birch1979_naf"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 1
xmax = 300

[[plot.data]]
literature = "birch1979_naf"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "janaf_f033_naf"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1200

[[plot.data]]
literature = "janaf_f033_naf_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L"]
comment = {q( disp_comment )}

[[plot.data]]
literature = "buyers1967_naf"

[[plot.data]]
literature = "lowndes1969_naf"

[[plot.data]]
literature = "buyers1967_naf_model"
line = true
line_reason = {q( line_reason )}
vdos_of_cfg = ""

[[plot.data]]
literature = "togo_phonondb_mp682_naf"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_phonondb}"

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of NaF is shown. The'
                     ' phonon frequencies measured by Buyers 1967 are in the'
                     ' plot of the phonon dispersion.' )}
'''

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    # Files for ncrystal-datalib, for the proposed file (VDOS of the shell
    # model) as the data file: validation plots, the data of NIST-JANAF,
    # Buyers 1967 and Howard and Jones 1977, the branches of the shell model
    # and of phonondb, and the phonondb data file.
    b = bands()
    compare.export_validation( fn, validation( b ) )
    compare.export_datafile( fn_phonondb )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table F-033 (sodium fluoride)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1200 )
    origin = ( ' of crystalline NaF per mol of NaF, from 100 to'
               f' {T[-1]:g} K, from table F-033 of NIST-JANAF (melting point'
               ' 1269 K). An evaluation of calorimetry, so shown as'
               ' calculated.' )
    compare.export_literature(
        'janaf_f033_naf', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_f033_naf_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    bref = ref( [ 'W.J.L.Buyers' ], 'Lattice dynamics of sodium fluoride',
                'Physical Review 153 (1967) 923-932', 1967,
                '10.1103/PhysRev.153.923' )
    series = []
    for k, v in measured.items():
        dn, xi = points[k]
        for br, f, err in v:
            sr = { 'temperature_K' : 293.0, 'direction' : dn, 'branch' : br,
                   'xi' : [ xi ], 'frequency_THz' : [ f ],
                   'frequency_err_THz' : [ err ] }
            if dn == 'Gamma':
                sr['method'] = 'neutron'
            series.append( sr )
    compare.export_literature(
        'buyers1967_naf', bref,
        'Phonon frequencies of a single crystal of NaF at room temperature'
        ' (taken as 293 K) measured by coherent inelastic neutron scattering'
        ' (time of flight, Chalk River), with their uncertainties: those'
        ' along the symmetry directions given in the text of the'
        ' publication (TA at (0,0,1), LO at (0,0,0.984), LA at (0,0,0.972),'
        ' TO at (0.488,0.488,0.488) and LA at (0.988,0.988,0) in units of'
        ' 2 pi/a, here along (xi,0,0), (xi,xi,xi) and (xi,xi,0)), and the'
        ' optical frequencies at Gamma extrapolated from the measured'
        ' branches (Table II). The measured branches are given in figures'
        ' only, and the frequencies of Table V are off the symmetry'
        ' directions. One series per branch and wave vector.', 'dispersion',
        series )
    along = ( ', along (xi,0,0) (Gamma-X), (xi,xi,0) (Gamma-K-X) and'
              ' (xi,xi,xi) (Gamma-L) in units of 2 pi/a of the cubic cell, xi'
              ' in steps of 0.01, one series per branch, followed through'
              ' crossings by the overlap of the eigenvectors at neighbouring'
              ' wave vectors. At xi = 0 the limit along the direction (LO'
              ' split from TO).' )
    def bands_series( x ):
        return [ { 'direction' : dn, 'xi' : d['xi'],
                   'frequency_THz' : [ round( float( y ), 3 ) + 0.0
                                       for y in br ] }
                 for dn, d in x.items() for br in d['branches'] ]
    compare.export_literature(
        'buyers1967_naf_model', bref,
        'Phonon branches of NaF calculated from the parameters of the shell'
        ' model VI of Table III of the publication (fitted to the measured'
        f' dispersion), at a = {model["a"]} Aa, with which the model gives'
        ' the model frequencies of Table V, the calculation behind the'
        f' phonon spectra of {fn}' + along, 'dispersion',
        bands_series( b['buyers'] ), calculated = True )
    bb, eb = howard()['Bbar']['Na']
    compare.export_literature(
        'howard1977_naf', ref(
            [ 'C.J.Howard', 'R.D.G.Jones' ], 'An X-ray diffraction study of'
            ' NaF', 'Acta Crystallographica A33 (1977) 776-783', 1977,
            '10.1107/S0567739477001922' ),
        'Mean isotropic thermal parameter Bbar = (B_Na + B_F)/2 of NaF, the'
        ' result of the publication (abstract and section 4.2), from X-ray'
        ' diffraction on a single crystal with Ag Ka and Mo Ka at about 20 C'
        ' (taken as 293 K), corrected for thermal diffuse scattering and'
        ' extinction, refined with each of the scattering factors the'
        ' authors find acceptable. The uncertainty is half their 95%'
        ' confidence limit (0.025 Aa^2). The difference between B_Na and B_F'
        ' is not determined, so the value stands for both elements.',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [ bb ],
                              'b_err_AA2' : [ round( eb, 5 ) ] } ] )
    sh = sharma()
    for el in elements:
        compare.export_literature(
            f'sharma1975_naf_{el.lower()}', ref(
                [ 'V.C.Sharma' ], 'The root-mean-square vibrational'
                ' displacements of sodium and fluorine ions in sodium'
                ' fluoride: erratum', 'Acta Crystallographica A31 (1975) 157',
                1975, '10.1107/S0567739475000307' ),
            f'Isotropic temperature factor B of {el} in NaF from X-ray'
            ' diffraction (Mo Ka, 61 independent reflections) on a sphere'
            ' ground from a single crystal at room temperature (taken as'
            ' 293 K), corrected for extinction and thermal diffuse'
            ' scattering, published in Acta Crystallographica A30 (1974) 299'
            ' (doi 10.1107/S0567739474000659) and corrected in this erratum'
            ' (the values of 1974, B_Na 0.860 and B_F 0.880 Aa^2, are'
            ' replaced).', 'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [ sh[el][0] ],
                'b_err_AA2' : [ sh[el][1] ] } ] )
    lr = lowndes()
    compare.export_literature(
        'lowndes1969_naf', ref(
            [ 'R.P.Lowndes', 'D.H.Martin' ], 'Dielectric dispersion and the'
            ' structures of ionic lattices', 'Proceedings of the Royal'
            ' Society of London A 308 (1969) 473-496', 1969,
            '10.1098/rspa.1969.0021' ),
        'Optic frequencies of NaF at the zone centre at 2 and 290 K: TO from'
        ' the minimum of the infrared transmission of thin films (Table 3 of'
        ' the publication, uncertainty about 0.5%), LO from the'
        ' Lyddane-Sachs-Teller relation omega_LO = omega_TO'
        ' sqrt(eps0/eps_inf), with the static dielectric constant eps0 of'
        ' single crystals (Table 2, better than 0.5%) and the high frequency'
        ' one eps_inf from refractive indices (Table 6), uncertainty about'
        ' 0.6%.', 'dispersion', [
            s for t, r in lr.items() for s in (
                { 'temperature_K' : float( t ), 'direction' : 'Gamma',
                  'branch' : 'TO', 'xi' : [ 0.0 ],
                  'wavenumber_invcm' : [ r['omega_TO_invcm'] ],
                  'wavenumber_err_invcm' : [ round(
                      0.005 * r['omega_TO_invcm'], 1 ) ], 'method' : 'IR' },
                { 'temperature_K' : float( t ), 'direction' : 'Gamma',
                  'branch' : 'LO', 'xi' : [ 0.0 ], 'wavenumber_invcm' : [
                      round( r['omega_TO_invcm'] * np.sqrt(
                          r['eps0'] / r['eps_inf'] ), 1 ) ],
                  'wavenumber_err_invcm' : [ round(
                      0.006 * r['omega_TO_invcm'] * np.sqrt(
                          r['eps0'] / r['eps_inf'] ), 1 ) ] } ) ] )
    bt = butt()
    for el in elements:
        compare.export_literature(
            f'butt1993_naf_{el.lower()}', ref(
                [ 'N.M.Butt', 'J.Bashir', 'M.Nasir Khan' ], 'Compilation of'
                ' temperature factors of cubic compounds', 'Acta'
                ' Crystallographica A49 (1993) 171-174', 1993,
                '10.1107/S0108767392006974' ),
            f'Recommended temperature factor B of {el} in NaF at room'
            ' temperature (293 K), Table 1 of the publication, combined from'
            ' the X-ray diffraction studies of Meisalo and Merisalo 1966,'
            ' Pathak and Trivedi 1974, Sharma 1974 and Howard and Jones 1977,'
            ' with and without correction for thermal diffuse scattering.',
            'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [ bt[el][0] ],
                'b_err_AA2' : [ bt[el][1] ] } ] )
    T, cp = birch()
    compare.export_literature(
        'birch1979_naf', ref(
            [ 'J.A.Birch', 'J.G.Collins', 'G.K.White' ], 'Heat capacities and'
            ' Grueneisen parameters for NaF and NaBr below 25 K', 'Australian'
            ' Journal of Physics 32 (1979) 463-467', 1979,
            '10.1071/PH790463' ),
        'Heat capacity Cp of a single crystal of NaF (40.78 g, from Harshaw)'
        ' from 2.3 to 20 K, per mol of NaF, Table 1(a) of the publication'
        ' (all measured points, in printed order), converted from mJ/(K'
        ' mol). The scatter of the points is less than 1.5% (text of the'
        ' publication).', 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(),
            'cp_J_per_K_mol' : [ float( f'{2 * x:.5g}' ) for x in cp ] } ] )
    uuid = phonondb_url.rsplit( '/', 1 )[1]
    compare.export_literature(
        'togo_phonondb_mp682_naf', ref(
            [ 'A.Togo' ], 'First-principles phonon calculations with phonopy'
            ' and phono3py', 'Journal of the Physical Society of Japan 92'
            ' (2023) 012001', 2023, '10.7566/JPSJ.92.012001' ),
        'Phonon branches of NaF calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-682, {phonondb_url}, the same'
        f' calculation as the phonon spectra of {fn_phonondb}, at its relaxed'
        f' cell (a = {cell_phonondb():.4f} Aa)' + along, 'dispersion',
        bands_series( b['phonondb'] ), terms = 'CC-BY-4.0',
        stated_at = f'https://mdr.nims.go.jp/datasets/{uuid}',
        calculated = True )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_lowtemp( plt )
    plot_thermo()
    frequencies()
    print_msd_bands()
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
