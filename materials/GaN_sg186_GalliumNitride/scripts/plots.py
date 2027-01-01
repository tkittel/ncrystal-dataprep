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
# curves (of the file of NCrystal 4.4.6, of phonondb, proposed, and of the force
# constants of the Materials Project), msd against the X-ray displacements of
# Schulz and Thiemann 1977 and Xiong and Moss 1997, the phonon dispersion
# against Ruf et al. 2001 and the sound velocities of Polian et al. 1996, the
# heat capacity against Kremer et al. 2005 and Danilchenko et al. 2006 (read off
# their figures), and total cross sections of the file of NCrystal 4.4.6, the
# file of results/ and the proposed file. Printed: the numbers of the README
# (msd, entropy against Sedmidubsky et al. 2009, heat capacity, Debye
# temperatures, phonon energies). Also the files for ncrystal-datalib, for the
# proposed file (VDOS of phonondb) as the data file: validation plots, the
# measured data, the branches of phonondb and of the Materials Project, and the
# Materials Project data file.

import csv
import functools
import json

import NCrystal as NC
import numpy as np
from produce import cell, cell_of, fn, fn_mp, u
from scipy.optimize import linear_sum_assignment

from ncdataprep import compare, matutils, phonons, plots, review

elements = ( 'Ga', 'N' )
fractions = { 'Ga' : 0.5, 'N' : 0.5 }
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/cac95cd9-d717-4dd7-b051-'
                 'cd330d744e0a' )
# meV per cm-1 and per THz:
MEV_CM = 0.12398419843320026
MEV_THZ = 4.135667696923859
# B = 8 pi^2 <u^2>:
B2MSD = 1 / ( 8 * np.pi**2 )
# Room temperature of measurements without a stated temperature (K):
ROOM = 293.0

# Labels of the VDOS curves (see compare.old).
OLD = compare.old( 'phonondb 2015 + OCLIMAX (Ramic)' )
PROP = compare.proposed( 'phonondb mp-804 (PBEsol, with LO-TO)' )
ALT = compare.candidate( 'Materials Project mp-804 (pheasy)' )

# Displacements of Ga and N of a strained 2.5 um GaN film on sapphire from
# X-ray diffraction (42 independent peaks), corrected for first-order
# thermal diffuse scattering, extinction and multiple scattering neglected,
# Xiong and Moss 1997 (J. Appl. Phys. 82, 2308), Table I: B11 and B33
# (Aa^2), with T = exp[-(B11 (h^2+hk+k^2)/(3a^2) + B33 l^2/(4c^2))], so
# B = 8 pi^2 U. Given to 0.01 Aa^2 without uncertainties, temperature not
# stated.
xiong = { 'Ga' : ( 0.28, 0.26 ), 'N' : ( 0.38, 0.26 ) }

def value( text ):
    # A number as printed, with its esd in the last digits in brackets, as
    # (value, esd or None), e.g. '0.43(2)' -> (0.43, 0.02).
    v, _, e = text.partition( '(' )
    if not e:
        return float( v ), None
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), int( e.rstrip( ')' ) ) / 10**d

def read_csv( name ):
    # Rows of a CSV file of input/ (lines starting with # are comments).
    with ( matutils.subdir( 'input' ) / name ).open() as fh:
        return list( csv.DictReader( line for line in fh
                                     if not line.startswith( '#' ) ) )

def schulz():
    # {site: {'U', 'U11', 'U33': (value, esd)}} in Aa^2 of Table 2 of Schulz
    # and Thiemann 1977 (printed times 100).
    return { r['site'] : { k : tuple( x / 100 for x in value( r[k] ) )
                           for k in ( 'U', 'U11', 'U33' ) }
             for r in read_csv( 'schulz1977_table2.csv' ) }

def ueq( u11, u33 ):
    # Ueq of a site with U11=U22=2U12 and U13=U23=0 in a hexagonal cell.
    return ( 2 * u11 + u33 ) / 3

def schulz_ueq():
    # {site: (Ueq, esd)} from U11 and U33 of Schulz and Thiemann 1977.
    out = {}
    for s, d in schulz().items():
        ( a, ea ), ( c, ec ) = d['U11'], d['U33']
        out[s] = ( ueq( a, c ), np.hypot( 2 * ea, ec ) / 3 )
    return out

def xiong_msd():
    # {site: Beq/(8 pi^2)} of Xiong and Moss 1997.
    return { s : ueq( *b ) * B2MSD for s, b in xiong.items() }

def polian():
    # Elastic constants (GPa) with their errors of Polian et al. 1996.
    r = read_csv( 'polian1996_table1.csv' )[0]
    return { k.lower() : value( v ) for k, v in r.items() }

# The density (g/cm3) with which Polian et al. derived the elastic constants
# from the measured sound velocities (text, p. 3343):
RHO_POLIAN = 6.095
# Sound velocities from the elastic constants: direction, branch, constant.
sound = ( ( 'Gamma-M', 'LA', 'c11' ),
          ( 'Gamma-M', 'TA, polarised in the basal plane', 'c66' ),
          ( 'Gamma-M', 'TA, polarised along c', 'c44' ),
          ( 'Gamma-A', 'LA', 'c33' ),
          ( 'Gamma-A', 'TA', 'c44' ) )

def polian_velocities():
    # (velocity, error) in m/s of the waves of sound.
    c = polian()
    return [ ( np.sqrt( c[k][0] * 1e9 / ( RHO_POLIAN * 1e3 ) ),
               np.sqrt( c[k][0] * 1e9 / ( RHO_POLIAN * 1e3 ) ) * c[k][1]
               / ( 2 * c[k][0] ) ) for _, _, k in sound ]

def ruf():
    # The measured frequencies of Ruf et al. 2001 (cm-1), one per mode:
    # (point, mode, value, esd, 'IXS' or 'Raman', note), the Raman value of
    # Zhang et al. at Gamma where there is one (10 K), else the IXS value
    # (300 K).
    out = []
    for r in read_csv( 'ruf2001_table1.csv' ):
        src = 'Raman' if r['raman'] else 'IXS'
        v, e = value( r['raman'] or r['ixs'] )
        out.append( ( r['point'], r['mode'], v, e, src, r['note'] ) )
    return out

def ruf_all():
    # Every measured value of Ruf et al. 2001: (point, mode, value, esd,
    # 'IXS' or 'Raman', note).
    return [ ( r['point'], r['mode'], *value( r[src] ),
               'IXS' if src == 'ixs' else 'Raman',
               r['note'] if src == 'ixs' else '' )
             for r in read_csv( 'ruf2001_table1.csv' )
             for src in ( 'ixs', 'raman' ) if r[src] ]

def sedmidubsky():
    # Entropy at 298.15 K (J/(K mol GaN)) of Sedmidubsky et al. 2009.
    return float( read_csv( 'sedmidubsky2009_table1.csv' )[0]
                  ['S298_J_per_K_mol'] )

# Heat capacity of GaN single crystals of Kremer et al. 2005 (relaxation
# calorimetry, 20 to 300 K) and of Danilchenko et al. 2006 (heat flow and
# adiabatic calorimetry), read off the figures of their arXiv versions by a
# script (input/, see the headers of the files). Kremer et al. give no
# uncertainty below 300 K (1.5 to 2% for their DSC above). The digitisation
# is good to 0.1% below 100 K and 0.8% at 300 K.
KREMER = 'Kremer et al. 2005'
DANILCHENKO = 'Danilchenko et al. 2006'
# Temperature ranges (K) of the comparison in the README:
kremer_ranges = ( ( 20, 30 ), ( 30, 40 ), ( 40, 50 ), ( 50, 60 ), ( 60, 80 ),
                  ( 80, 100 ), ( 100, 150 ), ( 150, 200 ), ( 200, 250 ),
                  ( 250, 300 ) )
# Temperatures (K) of the comparisons in the summary and comments:
kremer_at = ( 25, 30, 40, 60, 100, 200 )

def kremer( panel = 'main' ):
    # T (K) and Cp (J/(K mol GaN)) of a panel of Fig. 4 of Kremer et al.
    # 2005 (main: 20 to 300 K, inset: 20 to 80 K), sorted by T.
    r = sorted( ( float( x['T_K'] ), float( x['Cp_over_T3_uJ_per_K4_mol'] ) )
                for x in read_csv( 'kremer2005_fig4.csv' )
                if x['panel'] == panel )
    T, c = np.array( r ).T
    return T, 1e-6 * c * T**3

def kremer_digitisation( T ):
    # Uncertainty of the digitisation of Kremer et al. (relative): 0.01 of
    # Cp/T^3 in the axis units, about 0.1% below 100 K and 0.8% at 300 K.
    T = np.asarray( T )
    return 0.01 / np.interp( T, *kremer_smooth() )

@functools.cache
def kremer_smooth():
    # Cp/T^3 (uJ/(K^4 mol)) of Kremer et al. on a grid of T (K), smoothed
    # by local quadratic fits over +-3 K.
    T, C = kremer()
    r = 1e6 * C / T**3
    grid = np.linspace( T[0], T[-1], 300 )
    out = []
    for t in grid:
        m = abs( T - t ) < 3
        out.append( np.polyval( np.polyfit( T[m] - t, r[m], 2 ), 0 ) )
    return grid, np.array( out )

def danilchenko():
    # T (K) and Cp (J/(K mol GaN)) of Danilchenko et al. 2006: their Fig. 1
    # (heat flow and adiabatic calorimetry, 18 to 293 K) and Fig. 2 (Cp/T
    # against T^2, adiabatic calorimetry below 50 K).
    f1 = np.array( sorted( ( float( x['T_K'] ), float( x['Cp_J_per_K_mol'] ) )
                           for x in read_csv( 'danilchenko2006_fig1.csv' ) )
                   ).T
    f2 = np.array( sorted(
        ( np.sqrt( float( x['T2_K2'] ) ),
          np.sqrt( float( x['T2_K2'] ) )
          * float( x['Cp_over_T_J_per_K2_mol'] ) )
        for x in read_csv( 'danilchenko2006_fig2.csv' )
        if float( x['T2_K2'] ) > 0 ) ).T
    return f1, f2

def cv_mol( f, T ):
    # Harmonic Cv per mol of GaN (2 atoms) of a data file.
    return 2 * compare.cv_file( f, np.asarray( T, dtype = float ) )

def kremer_entropy( tmax = 298.15 ):
    # Entropy (J/(K mol GaN)) at tmax from the Cp of Kremer et al. (main
    # panel, smoothed), with Cp/T^3 linear in T from the value of the
    # elastic constants of Polian et al. at 0 K to the first point.
    grid, r = kremer_smooth()
    c0 = compare.debye_t3( debye_polian(), 2 ) * 1e6
    t_lo = np.linspace( 0, grid[0], 200 )
    r_lo = c0 + ( r[0] - c0 ) * t_lo / grid[0]
    m = grid <= tmax
    tt = np.concatenate( ( t_lo, grid[m], [ tmax ] ) )
    rr = np.concatenate( ( r_lo, r[m], [ np.interp( tmax, grid, r ) ] ) )
    return 1e-6 * float( np.trapezoid( rr * tt**2, tt ) )

# Cp - Cv = alpha_v^2 B V T as estimated by Kremer et al. 2005 (Eqs. 6 and
# 7): volume expansion coefficient fitted above 200 K to the X-ray data of
# Wang and Reeber (1/K, T in K), B = 202.4 GPa, V = 13.76e-6 m3/mol.
def cp_minus_cv( T ):
    T = np.asarray( T, dtype = float )
    av = 15.59e-6 * ( 1 - 0.25e5 / T**2 + 0.50e9 / T**4 )
    return av**2 * 202.4e9 * 13.76e-6 * T

def plot_heat_capacity():
    # Cv/T^3 of the VDOS candidates against Cp/T^3 of Kremer et al. 2005
    # and Danilchenko et al. 2006, with the limit for T -> 0 of the
    # elastic constants of Polian et al. 1996, and Cv/Cp-1 against Kremer
    # et al. (band: the uncertainty of the digitisation).
    plt = plots.plt()
    T, C = kremer()
    Ti, Ci = kremer( 'inset' )
    ( T1, C1 ), ( T2, C2 ) = danilchenko()
    Tc = np.linspace( 2, 300, 600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.4 ),
                             layout = 'constrained' )
    labels = [ lbl for lbl, _ in vdos_files() ]
    for ( lbl, f ), st in zip( vdos_files(), compare.styles( labels ),
                               strict = True ):
        axs[0].plot( Tc, 1e6 * cv_mol( f, Tc ) / Tc**3, label = f'Cv, {lbl}',
                     **st )
        axs[1].plot( T, 100 * ( cv_mol( f, T ) / C - 1 ), label = lbl,
                     **st )
    meas = compare.measured( f'{KREMER} (read off Fig. 4)' )
    axs[0].plot( T, 1e6 * C / T**3, 'o', ms = 2, label = f'Cp, {meas}',
                 **compare.style( meas ) )
    axs[0].plot( Ti, 1e6 * Ci / Ti**3, 's', ms = 2, mfc = 'none',
                 color = 'k', label = f'Cp, {KREMER}, inset of Fig. 4' )
    axs[0].plot( T1, 1e6 * C1 / T1**3, '^', ms = 1.5, color = 'C2',
                 label = f'Cp, {DANILCHENKO}, Fig. 1 (not used, see README)' )
    axs[0].plot( T2, 1e6 * C2 / T2**3, 'v', ms = 1.5, color = 'C4',
                 label = f'Cp, {DANILCHENKO}, Fig. 2 (not used)' )
    th = debye_polian()
    axs[0].plot( [ 0, 12 ], [ compare.debye_t3( th, 2 ) * 1e6 ] * 2, 'k-',
                 lw = 2, label = 'T -> 0, elastic constants of'
                 f' Polian et al. 1996 ({th:.0f} K)' )
    axs[0].set_xlim( 0, 300 )
    axs[0].set_ylim( 0, 55 )
    axs[0].set_ylabel( 'C / T^3 [uJ/(K^4 mol GaN)]' )
    axs[1].fill_between( T, -100 * kremer_digitisation( T ),
                         100 * kremer_digitisation( T ), color = '0.8',
                         label = f'digitisation uncertainty of {KREMER}' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_xscale( 'log' )
    axs[1].set_xticks( [ 20, 30, 50, 100, 200, 300 ],
                       [ '20', '30', '50', '100', '200', '300' ] )
    axs[1].set_xlim( 19, 310 )
    axs[1].set_ylabel( f'Cv / Cp - 1 against {KREMER} [%]' )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
        ax.legend( frameon = False, fontsize = 6.5 )
    plots.save( fig, 'heatcapacity.svg' )

def heat_capacity_numbers():
    # The heat capacity comparisons of the README, printed.
    T, C = kremer()
    Ti, Ci = kremer( 'inset' )
    grid, r = kremer_smooth()
    d = Ci / np.interp( Ti, grid, 1e-6 * r * grid**3 ) - 1
    print( f'{KREMER}: inset against main panel {100 * d.mean():+.2f}% (rms'
           f' {100 * np.sqrt( np.mean( d**2 ) ):.2f}%), maximum of Cp/T^3'
           f' {r.max():.1f} uJ/(K^4 mol) at {grid[np.argmax( r )]:.1f} K,'
           f' S(298.15K) {kremer_entropy():.2f} J/(K mol GaN)'
           f' ({rel( kremer_entropy(), sedmidubsky(), 1 )} from Sedmidubsky'
           ' et al.)' )
    print( 'digitisation uncertainty: ' + ', '.join(
        f'{t} K {100 * kremer_digitisation( t ):.2f}%'
        for t in ( *kremer_at, 300 ) ) )
    t, c = T, C
    for lbl, f in vdos_files():
        x = cv_mol( f, t ) / c - 1
        print( f'{lbl}: Cv/Cp-1 against {KREMER}, means: ' + ', '.join(
            f'{a}-{b} K {100 * x[( t >= a ) & ( t < b )].mean():+.1f}%'
            for a, b in kremer_ranges ) )
        g = cv_mol( f, kremer_at ) / ( 1e-6 * np.interp( kremer_at, grid, r )
                                       * np.array( kremer_at )**3 ) - 1
        se = 2 * compare.entropy_file( f, [ 298.15 ] )[0]
        print( '  at ' + ', '.join( f'{t} K {100 * v:+.1f}%' for t, v in zip(
            kremer_at, g, strict = True ) ) + f'; S(298.15K) {se:.2f}'
            f' ({rel( se, kremer_entropy(), 1 )} from {KREMER})' )
    ( T1, C1 ), ( T2, C2 ) = danilchenko()
    # (Fig. 1 also with the centroids of the triangles, 2.5 K higher than
    # the centres of their bounding boxes, see the header of the file)
    for lbl, tt, cc in ( ( 'Fig. 1', T1, C1 ),
                         ( 'Fig. 1, centroids', T1 + 2.5, C1 ),
                         ( 'Fig. 2', T2, C2 ) ):
        m = ( tt >= grid[0] ) & ( tt <= grid[-1] )
        x = cc[m] / ( 1e-6 * np.interp( tt[m], grid, r ) * tt[m]**3 ) - 1
        print( f'{DANILCHENKO}, {lbl} against {KREMER}: ' + ', '.join(
            f'{a}-{b} K {100 * x[( tt[m] >= a ) & ( tt[m] < b )].mean():+.0f}%'
            for a, b in kremer_ranges
            if np.any( ( tt[m] >= a ) & ( tt[m] < b ) ) ) )
    lo = T2 < 15
    print( f'{DANILCHENKO}, Fig. 2: mean Cp/T^3 below 15 K'
           f' {1e6 * np.mean( C2[lo] / T2[lo]**3 ):.1f} uJ/(K^4 mol),'
           ' elastic constants'
           f' {compare.debye_t3( debye_polian(), 2 ) * 1e6:.1f}' )

def files():
    # The file of NCrystal 4.4.6, that of results/ (u corrected, VDOS of
    # NCrystal 4.4.6), the proposed one (VDOS of phonondb) and the
    # alternative (VDOS of the Materials Project).
    out = matutils.subdir( 'output' )
    return ( ( 'NCrystal 4.4.6', matutils.subdir( 'input' ) / fn ),
             ( 'u corrected, VDOS of NCrystal 4.4.6',
               matutils.subdir( 'results' ) / fn ),
             ( 'proposed, VDOS of phonondb', out / fn ),
             ( 'VDOS of the Materials Project', out / fn_mp ) )

def vdos_files():
    # The VDOS candidates, with the structure of results/.
    f = files()
    return ( ( OLD, f[1][1] ), ( PROP, f[2][1] ), ( ALT, f[3][1] ) )

@functools.cache
def calculations():
    # The phonopy objects of phonondb and of the Materials Project.
    return { k : load_calculation( k ) for k in ( 'phonondb', 'mp' ) }

def load_calculation( key, nac = True ):
    # The phonopy object of phonondb or of the Materials Project, with or
    # without the non-analytic term of the Born charges.
    inp = matutils.subdir( 'input' )
    if key == 'mp':
        return phonons.load_mp( inp / 'mp-804_force_constants.json.xz',
                                nac = nac )
    ph = phonons.load( inp / 'phonondb_mp-804_phonopy_params.yaml.xz' )
    if not nac:
        ph.nac_params = None
    return ph

def plot_structures():
    inp = matutils.subdir( 'input' )
    cifs = [ ( 'COD 9011658 (Xu and Ching 1993, u=0.375)',
               inp / 'cod_9011658.cif', None ),
             ( 'COD 7234259 (Cai et al. 2015, film)', inp / 'cod_7234259.cif',
               None ),
             ( 'COD 1535443 (Miwa and Fukumoto 1993, LDA)',
               inp / 'cod_1535443.cif', None ),
             ( 'mp-804 (relaxed, PBE)', inp / 'mp-804.cif', None ) ]
    s = review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                           'NCrystal 4.4.6 (u=0.375)', cifs )
    s[0] = ( f'data file (Schulz and Thiemann 1977, u={u})', *s[0][1:] )
    review.print_distances( s, ( ( 'Ga', 'N', 4 ), ) )
    review.plot_structures( s, 0, 'GaN' )

def plot_vdos():
    review.plot_vdos( [ ( lbl, { e : compare.full_vdos( f, e )
                                 for e in elements } )
                        for lbl, f in vdos_files() ], fractions, 0.1 )

def msd_at( f, t ):
    return review.msd_at( f, t )

def plot_msd():
    s = schulz_ueq()
    x = xiong_msd()
    review.plot_msd( vdos_files(), elements, [
        ( compare.measured( 'Schulz and Thiemann 1977 (X-ray, Ueq)' ), ROOM,
          { e : v[0] for e, v in s.items() } ),
        ( compare.measured( 'Xiong and Moss 1997 (X-ray, film, Beq/(8 pi^2))'
                            ), ROOM, x ) ], tmax = 1200 )

def plot_xs():
    f = files()
    review.plot_xs( ( ( f[0][0], f[0][1], '-' ), ( 'results/ (u=0.377)',
                                                   f[1][1], '--' ),
                      ( 'proposed (VDOS of phonondb)', f[2][1], ':' ) ),
                    ( 293.15, 20 ) )

# Directions of the dispersion plot: reduced wave vector at xi=1 (in
# reciprocal lattice units) and the zone boundary.
directions = { 'Gamma-M' : ( ( 1, 0, 0 ), 0.5 ),
               'Gamma-K' : ( ( 1, 1, 0 ), 1 / 3 ),
               'Gamma-A' : ( ( 0, 0, 1 ), 0.5 ) }
# The point of each zone boundary, as named by Ruf et al.:
points = { 'A' : 'Gamma-A', 'M' : 'Gamma-M', 'K' : 'Gamma-K' }

def bands( ph ):
    # Branches (THz) along the directions in steps of 0.01 of xi (and the
    # zone boundary), followed through crossings by the eigenvector overlap
    # of neighbouring wave vectors (phonopy's band connection), with the
    # largest second difference of a branch.
    out = {}
    for name, ( h, xmax ) in directions.items():
        xi = np.round( np.append( np.arange( 0, xmax - 1e-9, 0.01 ), xmax ),
                       4 )
        ph.run_band_structure( [ np.outer( xi, h ) ],
                               is_band_connection = True )
        f = np.array( ph.band_structure.frequencies[0] )
        out[name] = { 'xi' : xi.tolist(), 'branches' : f.T,
                      'max_second_difference' : float( np.abs( np.diff(
                          f[1:], 2, axis = 0 ) ).max() ) }
    return out

def at_point( ph, point ):
    # Frequencies (cm-1, sorted) at a zone boundary point, or at Gamma for
    # wave vectors along c ('Gamma') and along a* ('Gamma, along a*'), as
    # limits (LO split from TO where there are Born charges).
    if point.startswith( 'Gamma' ):
        d = [ 1, 0, 0 ] if 'a*' in point else [ 0, 0, 1 ]
        ph.run_qpoints( [ [ 0, 0, 0 ] ], nac_q_direction = d )
    else:
        h, x = directions[points[point]]
        ph.run_qpoints( [ np.array( h, float ) * x ] )
    return np.sort( ph.qpoints.frequencies[0] ) * MEV_THZ / MEV_CM

def gamma_modes( ph ):
    # {mode: [frequencies (cm-1), sorted]} at Gamma by irreducible
    # representation of phonopy (A1 and E1 as TO modes, the analytic part),
    # with A1(LO) and E1(LO) the highest modes for wave vectors along c and
    # along a* (none without Born charges, which have no LO-TO splitting).
    ph.run_irreps( [ 0, 0, 0 ], degeneracy_tolerance = 1e-3 )
    ir = ph.irreps
    names = { 'A1' : 'A1(TO)', 'E1' : 'E1(TO)' }
    out = {}
    for s, lab in zip( ir.band_indices, ir._ir_labels, strict = True ):
        if lab:
            out.setdefault( names.get( lab, lab ), [] ).append(
                float( ir.frequencies[s[0]] ) * MEV_THZ / MEV_CM )
    if ph.nac_params is not None:
        out['A1(LO)'] = [ float( at_point( ph, 'Gamma' )[-1] ) ]
        out['E1(LO)'] = [ float( at_point( ph, 'Gamma, along a*' )[-1] ) ]
    return { k : sorted( v ) for k, v in out.items() }

def matched( ph ):
    # The calculated frequency (cm-1) of each measured mode of ruf(): at
    # Gamma by irreducible representation (two E2 and two B1 modes in order
    # of frequency, None for LO modes without Born charges), elsewhere the
    # nearest modes (one each).
    meas = ruf()
    out = [ None ] * len( meas )
    g = gamma_modes( ph )
    for m, calc in g.items():
        idx = sorted( ( i for i, x in enumerate( meas )
                        if x[0] == 'Gamma' and x[1] == m ),
                      key = lambda i: meas[i][2] )
        for i, c in zip( idx, calc[-len( idx ):] if len( idx ) < len( calc )
                         else calc, strict = True ):
            out[i] = c
    for p in points:
        idx = [ i for i, x in enumerate( meas ) if x[0] == p ]
        calc = at_point( ph, p )
        cost = np.abs( calc[None,:] - np.array( [ meas[i][2]
                                                  for i in idx ] )[:,None] )
        r, c = linear_sum_assignment( cost )
        for a, b in zip( r, c, strict = True ):
            out[idx[a]] = float( calc[b] )
    return out

# Phonon energy separating the two bands (meV):
GAP = 50.0

def deviations( key ):
    # Relative differences of the calculated to the measured frequencies of
    # ruf(), with the mean and rms below and above the gap.
    # LO modes at Gamma are left out of the means for calculations without
    # Born charges.
    meas = ruf()
    calc = matched( calculations()[key] )
    d = np.array( [ np.nan if c is None else c / m[2] - 1
                    for c, m in zip( calc, meas, strict = True ) ] )
    low = np.array( [ m[2] * MEV_CM < GAP for m in meas ] )
    ok = ~np.isnan( d )
    return { 'all' : d, 'calc' : calc, 'low' : low,
             'mean_low' : float( d[low & ok].mean() ),
             'mean_high' : float( d[~low & ok].mean() ),
             'n_high' : int( ( ~low & ok ).sum() ),
             'rms' : float( np.sqrt( np.mean( d[ok]**2 ) ) ) }

def velocities( ph, q = 0.02 ):
    # Sound velocities (m/s) of a calculation for the waves of sound, from
    # the acoustic frequencies at |q| = q/Aa (smaller wave vectors are
    # affected by the non-analytic term in phonondb), along a* (Gamma-M)
    # and c (Gamma-A), the modes classified by their polarisation (along the
    # wave vector, along c, or in the basal plane across the wave vector).
    cell_ = ph.primitive.cell
    m = ph.primitive.masses
    out = {}
    for d, dn in ( ( np.linalg.inv( cell_ )[:, 0], 'Gamma-M' ),
                   ( np.array( [ 0.0, 0.0, 1.0 ] ), 'Gamma-A' ) ):
        n = d / np.linalg.norm( d )
        ph.run_qpoints( [ cell_ @ ( q * n ) ], with_eigenvectors = True )
        f, ev = ph.qpoints.frequencies[0], ph.qpoints.eigenvectors[0]
        for b in np.argsort( np.abs( f ) )[:3]:
            u = ( np.sqrt( m )[:, None]
                  * ev[:, b].reshape( -1, 3 ) ).sum( axis = 0 )
            along, c_, un = abs( u @ n ), abs( u[2] ), np.linalg.norm( u )
            if along >= max( c_, 0.5 * un ):
                key = 'c33' if dn == 'Gamma-A' else 'c11'
            elif dn == 'Gamma-M' and c_ >= 0.5 * un:
                key = 'c44'
            else:
                key = 'c66' if dn == 'Gamma-M' else 'c44'
            out[( dn, key )] = abs( f[b] ) * 1e12 / ( q * 1e10 )
    return [ out[( dn, k )] for dn, _, k in sound ]

def nac_velocities():
    # LA along c of both calculations with and without the non-analytic
    # term (Born charges), at several wave vectors (1/Aa): it depends on how
    # the dipole part is treated, more than any physical effect would
    # (piezoelectric stiffening, below 1%).
    i = [ k for _, _, k in sound ].index( 'c33' )
    for key in ( 'phonondb', 'mp' ):
        for nac in ( True, False ):
            ph = load_calculation( key, nac )
            print( f'{key}, {"with" if nac else "without"} Born charges: LA'
                   ' along c ' + ', '.join(
                       f'{velocities( ph, x )[i]:.0f} m/s at {x:g}/Aa'
                       for x in ( 0.01, 0.02, 0.03 ) ) )

def debye_polian():
    # Debye temperature (K) for T -> 0 from the elastic constants of Polian
    # et al. 1996 (mean of 1/v^3 of the three acoustic waves over all
    # directions, from the Christoffel equation), with the density of the
    # data file.
    c = { k : v[0] for k, v in polian().items() }
    C = np.zeros( ( 6, 6 ) )
    C[0,0] = C[1,1] = c['c11']
    C[2,2] = c['c33']
    C[3,3] = C[4,4] = c['c44']
    C[5,5] = c['c66']
    C[0,1] = C[1,0] = c['c12']
    C[0,2] = C[2,0] = C[1,2] = C[2,1] = c['c13']
    info = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    rho = info.density * 1e3
    t, p = np.meshgrid( ( np.arange( 90 ) + 0.5 ) * np.pi / 90,
                        np.arange( 36 ) * np.pi / 18, indexing = 'ij' )
    n = np.stack( [ np.sin( t ) * np.cos( p ), np.sin( t ) * np.sin( p ),
                    np.cos( t ) ], -1 )
    v = compare.christoffel( C * 1e9, rho, n )
    vm = ( np.sum( np.sin( t ) * np.sum( v**-3.0, axis = -1 ) )
           / np.sum( np.sin( t ) ) / 3 )**( -1 / 3 )
    V = info.structure_info['volume'] * 1e-30
    return 1.054571817e-34 / 1.380649e-23 * vm * ( 6 * np.pi**2 * 4 / V )**(
        1 / 3 )

def debye_curves( f ):
    # Debye temperature (K) for T -> 0 of the VDOS curves of a data file,
    # from the coefficient of E^2 of their total at low energy, as NCrystal
    # extends them below the grid (mean of g/E^2 from 2 to 5 meV, or at the
    # first point of a grid starting higher).
    E = np.linspace( 0.002, 0.005, 31 )
    tot = sum( fractions[e] * np.interp( E, *compare.full_vdos( f, e ) )
               for e in elements )
    return float( ( 3 / np.mean( tot / E**2 ) )**( 1 / 3 ) / 8.617333262e-5 )

def tmax_cv_t3( f ):
    # Temperature (K) of the maximum of Cv/T^3 of a data file.
    T = np.linspace( 20, 80, 601 )
    return float( T[np.argmax( compare.cv_file( f, T ) / T**3 )] )

def numbers():
    # The numbers of the README, printed.
    for lbl, f in files():
        for t in ( 293.15, 20 ):
            m = msd_at( f, t )
            print( f'{lbl}: msd at {t}K: ' + ', '.join(
                f'{e} {m[e]:.5f}' for e in elements ) + ' Aa^2' )
    for lbl, f in vdos_files():
        E = { e : compare.full_vdos( f, e ) for e in elements }
        print( f'{lbl}: mean energy ' + ', '.join(
            f'{e} {1e3 * np.trapezoid( x * g, x ):.2f}'
            for e, ( x, g ) in E.items() ) + ' meV, below 10 meV ' + ', '.join(
            f'{e} {np.trapezoid( g[x < 0.01], x[x < 0.01] ):.4f}'
            for e, ( x, g ) in E.items() ) )
    review.phonopy_summary( ( 'phonondb', 'mp' ) )
    s = schulz_ueq()
    x = xiong_msd()
    print( 'Schulz and Thiemann 1977, Ueq: ' + ', '.join(
        f'{e} {v:.5f}({1e5 * er:.0f})' for e, ( v, er ) in s.items() ) )
    print( 'Xiong and Moss 1997, Beq/(8 pi^2): ' + ', '.join(
        f'{e} {v:.5f}' for e, v in x.items() ) )
    for lbl, f in vdos_files():
        m = msd_at( f, ROOM )
        print( f'{lbl}: msd at {ROOM:g}K against Schulz and Thiemann '
               + ', '.join( f'{e} {m[e] / s[e][0] - 1:+.1%}'
                            for e in elements )
               + ', against Xiong and Moss ' + ', '.join(
                   f'{e} {m[e] / x[e] - 1:+.1%}' for e in elements ) )
    sch = schulz()
    print( 'Schulz and Thiemann 1977, U33/U11: ' + ', '.join(
        f'{e} {d["U33"][0] / d["U11"][0]:.2f}' for e, d in sch.items() )
           + '. Xiong and Moss 1997, B33/B11: ' + ', '.join(
               f'{e} {b[1] / b[0]:.2f}' for e, b in xiong.items() ) )
    S = sedmidubsky()
    for lbl, f in vdos_files():
        s = 2 * compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: S(298.15K) {s:.2f} J/(K mol GaN), '
               f'{s / S - 1:+.1%} against Sedmidubsky et al. 2009 ({S}); '
               f'Cv/T^3 maximum at {tmax_cv_t3( f ):.1f} K; Debye '
               f'temperature for T->0 {debye_curves( f ):.0f} K' )
    print( f'Debye temperature from the elastic constants of Polian et al.: '
           f'{debye_polian():.0f} K' )
    pv = polian_velocities()
    for key, ph in calculations().items():
        v = velocities( ph )
        print( f'{key}: sound velocities ' + ', '.join(
            f'{dn} {br} {x:.0f} ({x / p[0] - 1:+.1%})' for ( dn, br, _ ), x,
            p in zip( sound, v, pv, strict = True ) ) )
        d = deviations( key )
        print( f'{key}: against Ruf et al. 2001, mean below the gap '
               f'{d["mean_low"]:+.1%}, above {d["mean_high"]:+.1%}, rms '
               f'{d["rms"]:.1%}' )
        for m, c, x in zip( ruf(), d['calc'], d['all'], strict = True ):
            print( f'   {m[0]} {m[1]}: measured {m[2]} ({m[4]}), '
                   + ( 'no LO-TO splitting' if c is None else
                       f'calculated {c:.1f} cm-1 ({x:+.1%})' ) )
    print( 'Polian et al. 1996, sound velocities: ' + ', '.join(
        f'{dn} {br} {v:.0f}({e:.0f})' for ( dn, br, _ ), ( v, e ) in zip(
            sound, pv, strict = True ) ) + ' m/s' )
    nac_velocities()
    print( 'cells of the calculations (a, c):', cell_of( 'phonondb' ),
           cell_of( 'mp' ), 'data file', cell['a'], cell['c'] )

def q( text ):
    # A TOML string.
    return json.dumps( text, ensure_ascii = False )

def signed( xs ):
    return ', '.join( f'{100 * x:+.1f}%' for x in xs )

@functools.cache
def all_bands():
    return { k : bands( ph ) for k, ph in calculations().items() }

def qlen( dn ):
    # Length (1/Aa, without 2 pi) of the reduced wave vector 1 along a
    # direction, in the cell of the data file.
    a, c = cell['a'], cell['c']
    return { 'Gamma-M' : 2 / ( np.sqrt( 3 ) * a ), 'Gamma-K' : 2 / a,
             'Gamma-A' : 1 / c }[dn]

def ruf_x( m, dn, x0 ):
    # Where a value of ruf_all() is drawn in the panel of a direction (Gamma
    # values in the first, at x0, zone boundary values at the end), or None.
    if m[0] == 'Gamma':
        return x0 if dn == 'Gamma-M' else None
    if points[m[0]] == dn:
        return directions[dn][1] - x0
    return None

def plot_dispersion():
    # Branches of phonondb and of the Materials Project, with the phonon
    # frequencies of Ruf et al. 2001 (Raman at Gamma, inelastic X-ray
    # scattering) and the sound velocities of Polian et al. 1996 (lines from
    # Gamma).
    plt = plots.plt()
    calc = { PROP : all_bands()['phonondb'], ALT : all_bands()['mp'] }
    sts = dict( zip( calc, compare.styles( list( calc ) ), strict = True ) )
    pv = polian_velocities()
    fig, axs = plt.subplots( 1, 3, figsize = ( 9.0, 4.8 ), sharey = True,
                             layout = 'constrained', gridspec_kw = {
                                 'width_ratios' : [ 0.5, 1 / 3, 0.5 ] } )
    srcs = ( ( 'Raman', 's', 0.004, 'Raman, 10 K (Zhang et al. 1997, in Ruf'
               ' et al. 2001)' ),
             ( 'IXS', 'o', 0.008, 'inelastic X-ray scattering, 300 K, Ruf et'
               ' al. 2001' ) )
    for ax, dn in zip( axs, directions, strict = True ):
        for lbl, b in calc.items():
            st = sts[lbl]
            for k, f in enumerate( b[dn]['branches'] ):
                ax.plot( b[dn]['xi'], MEV_THZ * np.asarray( f ), lw = 0.8,
                         color = st['color'], ls = st.get( 'ls', '-' ),
                         label = lbl if k == 0 and dn == 'Gamma-M' else None )
        for src, mk, x0, text in srcs:
            pts = [ ( ruf_x( m, dn, x0 ), m[2] * MEV_CM ) for m in ruf_all()
                    if m[4] == src and ruf_x( m, dn, x0 ) is not None ]
            if pts:
                ax.plot( *zip( *pts, strict = True ), 'k' + mk, mfc = 'none',
                         ms = 5, ls = 'none', label = compare.measured( text )
                         if dn == 'Gamma-M' else None )
        first = True
        for ( d, _, _ ), ( v, _ ) in zip( sound, pv, strict = True ):
            if d != dn:
                continue
            x = np.array( [ 0, 0.12 ] )
            ax.plot( x, MEV_THZ * 1e-2 * v * x * qlen( dn ), 'k-', lw = 1.2,
                     label = compare.measured(
                         'sound, elastic constants of Polian et al. 1996' )
                     if dn == 'Gamma-M' and first else None )
            first = False
        ax.set_title( dn, fontsize = 9 )
        ax.set_xlim( 0, directions[dn][1] )
        ax.set_xlabel( 'xi [r.l.u.]' )
    fig.legend( frameon = False, fontsize = 7, loc = 'outside lower center',
                ncols = 2 )
    axs[0].set_ylabel( 'Energy [meV]' )
    axs[0].set_ylim( 0, 100 )
    plots.save( fig, 'dispersion.svg' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def rel( x, y, digits = 0 ):
    return f'{100 * ( x / y - 1 ):+.{digits}f}%'

def validation():
    # The validation plots of ncrystal-datalib, for the proposed file (VDOS
    # of phonondb) as the data file, with the Materials Project file as an
    # alternative.
    fp, fm = files()[2][1], files()[3][1]
    s, x = schulz_ueq(), xiong_msd()
    m = { k : msd_at( f, ROOM ) for k, f in ( ( 'p', fp ), ( 'm', fm ) ) }
    S = sedmidubsky()
    Sp, Sm = ( 2 * compare.entropy_file( f, [ 298.15 ] )[0]
               for f in ( fp, fm ) )
    dp, dm = deviations( 'phonondb' ), deviations( 'mp' )
    pv = [ v for v, _ in polian_velocities() ]
    vp, vm = velocities( calculations()['phonondb'] ), velocities(
        calculations()['mp'] )
    dvp = [ a / b - 1 for a, b in zip( vp, pv, strict = True ) ]
    dvm = [ a / b - 1 for a, b in zip( vm, pv, strict = True ) ]
    def lo_devs( d ):
        return { mm[1] : c / mm[2] - 1 for mm, c in zip( ruf(), d['calc'],
                                                         strict = True )
                 if mm[0] == 'Gamma' and 'LO' in mm[1] }
    lo, lom = lo_devs( dp ), lo_devs( dm )
    def lo_text( x ):
        return ', '.join( f'{100 * x[k]:+.1f}%' for k in ( 'E1(LO)',
                                                            'A1(LO)' ) )
    th_p, th_m, th_e = debye_curves( fp ), debye_curves( fm ), debye_polian()
    tk, ck = kremer()
    def over( ff, a, b ):
        # Mean Cv/Cp-1 against Kremer et al. from a to b K.
        sel = ( tk >= a ) & ( tk < b )
        return 100 * float( np.mean( cv_mol( ff, tk[sel] ) / ck[sel] - 1 ) )
    cp_ranges = ( ( 20, 30 ), ( 30, 50 ), ( 50, 100 ), ( 100, 200 ) )
    def over_text( ff ):
        return ', '.join( f'{over( ff, a, b ):+.0f}% at {a} to {b} K'
                          for a, b in cp_ranges )
    fo = files()[1][1]
    Sk = kremer_entropy()
    reason = (
        'VDOS from the phonon calculation of mp-804 by the Materials Project'
        ' (force constants fitted with pheasy, with its Born charges). Against'
        ' the frequencies of Ruf et al.'
        f' 2001 below 50 meV it is {100 * dm["mean_low"]:+.1f}% on average'
        f' (the data file {100 * dp["mean_low"]:+.1f}%), above'
        f' {100 * dm["mean_high"]:+.1f}%'
        f' ({100 * dp["mean_high"]:+.1f}%), and its E1(LO) and A1(LO) modes'
        f' at Gamma {lo_text( lom )} ({lo_text( lo )}). Its sound velocities'
        f' differ from those of the elastic constants of Polian et al. 1996'
        f' by {signed( dvm )} (data file {signed( dvp )}), in the order of'
        ' the phonon dispersion plot (the LA wave along c changes by 12 to'
        ' 14% in both calculations when their Born charges are left out, so'
        ' it does not tell them apart), and its Debye temperature for T -> 0'
        f' is {th_m:.0f} K (data file {th_p:.0f} K, elastic constants'
        f' {th_e:.0f} K). Its harmonic Cv is above the Cp of {KREMER} (read'
        f' off their figure) by {over_text( fm )} (data file'
        f' {over_text( fp )}). Its entropy at 298.15 K is'
        f' {rel( Sm, S, 1 )} from that of Sedmidubsky et al. 2009 (data file'
        f' {rel( Sp, S, 1 )}), its mean squared displacements at {ROOM:g} K'
        f' {m["m"]["Ga"]:.5f} (Ga) and {m["m"]["N"]:.5f} Aa^2 (N).' )
    ent_comment = (
        'Entropy at 298.15 K from the heat capacity of Sedmidubsky et al.'
        ' 2009, measured from 2 to 320 K by relaxation calorimetry on a'
        ' sintered powder sample (accuracy claimed not to exceed 3%),'
        ' integrated by the authors (Table 1 of the publication, no'
        f' uncertainty given): {S} J/(K mol GaN). The data'
        f' file gives {Sp:.2f} J/(K mol GaN) ({rel( Sp, S, 1 )}). The Cp of'
        f' single crystals of {KREMER} (read off their Fig. 4, see the heat'
        ' capacity plot), with Cp/T^3 taken as linear from the value of the'
        ' elastic constants at 0 K to their first point at 20 K, gives'
        f' {Sk:.2f} J/(K mol GaN), {rel( Sk, S, 1 )} from Sedmidubsky et al.:'
        ' the two measurements differ by about their stated accuracy. The'
        f' data file is {rel( Sp, Sk, 1 )} from that value.' )
    t_hi = ( 200, 300 )
    def cp_smooth( t ):
        grid, r = kremer_smooth()
        return 1e-6 * np.interp( t, grid, r ) * t**3
    cp_comment = (
        f'Cp of GaN single crystals (grown at high nitrogen pressure) of'
        f' {KREMER}, measured by relaxation calorimetry (PPMS) from 20 to'
        ' 300 K, read off Fig. 4 of the publication (arXiv version, vector'
        ' graphics) by a script, as no table of the values was found: 597'
        ' points of the main panel. The digitisation is good to 0.1% below'
        ' 100 K and 0.8% at 300 K. No uncertainty is given below 300 K (their'
        ' DSC above it is within 1.5 to 2%), the points scatter by 0.35%'
        ' (rms). The'
        f' harmonic Cv of the data file is above the measured Cp by'
        f' {over_text( fp )}, far beyond the digitisation and the scatter:'
        ' its modes below about 20 meV are too soft, and it does not agree'
        ' with these measurements (a harmonic Cv can not exceed Cp).'
        f' Curves made with OCLIMAX from the 2015 version of phonondb are'
        f' softer: {over_text( fo )}. The maximum of the measured Cp/T^3 is'
        f' at {kremer_smooth()[0][np.argmax( kremer_smooth()[1] )]:.1f} K,'
        f' that of the data file at {tmax_cv_t3( fp ):.1f} K. Its Debye'
        f' temperature for T -> 0 is {th_p:.0f} K, while the elastic'
        f' constants of Polian et al. 1996 give {th_e:.0f} K. Cp - Cv,'
        f' estimated by {KREMER} from the thermal expansion, is '
        + ' and '.join( f'{100 * cp_minus_cv( t ) / cp_smooth( t ):.1f}% at'
                        f' {t} K' for t in t_hi )
        + ', as large as the differences between the curves there, so the'
        ' plot stops at 200 K. The heat capacities of Danilchenko et al. 2006'
        ' (figures only) are left out: at 20 to 50 K they are 27 to 101% above'
        f' those of {KREMER}, and twice the T^3 limit of the elastic'
        ' constants near 10 K.' )
    def msd_comment( el ):
        sv, se = s[el]
        sch = schulz()[el]
        return (
            f'Ueq of {el} from the U11 and U33 of Schulz and Thiemann 1977'
            ' (X-ray diffraction on a single crystal, temperature not stated,'
            f' taken as {ROOM:g} K, Table 2 of the publication, absorption'
            ' corrected (mu = 305 /cm), no correction for thermal diffuse'
            f' scattering): {sv:.5f}({1e5 * se:.0f}) Aa^2, from U11'
            f' {sch["U11"][0]:.4f} and U33 {sch["U33"][0]:.4f} Aa^2 (their'
            ' isotropic refinement, with a higher R value, gives U ='
            f' {sch["U"][0]:.4f} Aa^2). Xiong and'
            ' Moss 1997 (X-ray diffraction on a strained film on sapphire,'
            ' corrected for first-order thermal diffuse scattering,'
            ' extinction neglected, temperature not stated in the publication,'
            f' taken as {ROOM:g} K, Table I of the publication) give'
            f' B11 {xiong[el][0]} and B33 {xiong[el][1]} Aa^2 (B = 8 pi^2 U,'
            ' given to 0.01 Aa^2 without uncertainties), so Beq/(8 pi^2)'
            f' = {x[el]:.5f} Aa^2. At {ROOM:g} K the data file gives'
            f' {m["p"][el]:.5f} Aa^2 ({rel( m["p"][el], sv )} from Schulz and'
            f' Thiemann, {rel( m["p"][el], x[el] )} from Xiong and Moss). In'
            ' the phonon calculation of phonondb the displacements of both'
            ' sites are nearly isotropic (U33/U11 of'
            f' {sites_ratio( "phonondb", el ):.2f}), while U33/U11 is'
            f' {sch["U33"][0] / sch["U11"][0]:.2f} in Schulz and Thiemann and'
            f' {xiong[el][1] / xiong[el][0]:.2f} in Xiong and Moss.' )
    disp_comment = (
        'Phonon frequencies of Ruf et al. 2001: inelastic X-ray scattering on'
        ' a single crystal at 300 K (modes at the zone boundary, and at Gamma'
        ' the two silent B1 modes and A1(LO), the higher B1 and A1(LO)'
        ' extrapolated from small wave vectors), and Raman scattering at 10 K'
        ' at Gamma (Zhang et al.'
        ' 1997, Table I of the publication). Sound velocities from the'
        ' elastic constants of Polian et al. 1996 (Brillouin scattering on a'
        ' single crystal: c11, c33, c44, c66 of 390, 398, 105 and 123 GPa,'
        ' errors of 10 to 20 GPa estimated from the spread of the data).'
        ' The branches of phonondb (the'
        ' calculation of the data file) are'
        f' {100 * dp["mean_low"]:+.1f}% from the measured frequencies below'
        f' 50 meV on average and {100 * dp["mean_high"]:+.1f}% above (rms'
        f' {100 * dp["rms"]:.1f}%), with the LO modes at Gamma'
        f' {signed( lo.values() )} ({", ".join( lo )}). Their sound'
        f' velocities differ by {signed( dvp )} (LA, TA polarised in the'
        ' basal plane and TA polarised along c along Gamma-M, LA and TA'
        ' along Gamma-A). xi is along (xi,0,0), (xi,xi,0) and (0,0,xi) in'
        ' reciprocal lattice units: M at xi = 0.5, K at 1/3, A at 0.5.' )
    msd2 = max( b['max_second_difference'] for k in ( 'phonondb', 'mp' )
                for b in all_bands()[k].values() )
    line_reason = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap (phonopy): the largest second difference along'
        f' a branch is {msd2:.2f} THz, and the curves were checked by eye.' )
    plots_msd = ''.join( f"""\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "schulz1977_gan_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "xiong1997_gan_{el.lower()}"
element = "{el}"

""" for el in elements )
    no_data = ( 'The measured phonon spectra of GaN (inelastic neutron'
                ' scattering on powder) are published in figures only.'
                f' {NIPKO}.'
                ' The neutron-weighted DOS of the data file (broadened by 1.5'
                f' meV) has {nipko_text( fp )}, that of the Materials Project'
                f' {nipko_text( fm )}: both within 1 meV of each other, and up'
                ' to 5 meV below the measured bands, as the frequencies of Ruf'
                ' et al. are.' )
    return f"""\
# Validation of {fn} against the heat
# capacity (read off a figure) and the entropy from calorimetry, the
# displacements of Ga and N from X-ray diffraction, and the phonon
# frequencies from inelastic X-ray, Raman and Brillouin scattering.

[[datafile]]
file = "{fn_mp}"
label = "Materials Project (pheasy)"
reason = {q( reason )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 200

[[plot.data]]
literature = "kremer2005_gan"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( ent_comment )}
xmin = 5
xmax = 400

[[plot.data]]
literature = "sedmidubsky2009_gan_entropy"
divide_by = 2
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-M", "Gamma-K", "Gamma-A"]
direction_vectors = {{ "Gamma-M" = [1, 0, 0], "Gamma-A" = [0, 0, 1] }}
comment = {q( disp_comment )}

[[plot.data]]
literature = "ruf2001_gan_phonons"

[[plot.data]]
literature = "polian1996_gan_sound"

[[plot.data]]
literature = "togo_phonondb_mp804_gan"
line = true
line_reason = {q( line_reason )}
vdos_of_cfg = ""

[[plot.data]]
literature = "materialsproject_mp804_gan_phonons"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_mp}"

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( no_data )}
"""

def sites_ratio( key, el ):
    # U33/U11 of the site of an element in a phonopy calculation.
    u = review.phonopy_results( key )['sites'][el]['uij']
    return u[2] / u[0]

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of Kremer et al.
    # 2005 (read off a figure), Sedmidubsky et al. 2009, Schulz and Thiemann
    # 1977, Xiong and Moss 1997, Ruf et al. 2001 and Polian et al. 1996, the
    # branches of phonondb and of the Materials Project, and the Materials
    # Project data file.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_mp )
    tk, ck = kremer()
    compare.export_literature(
        'kremer2005_gan', ref(
            [ 'R.K.Kremer', 'M.Cardona', 'E.Schmitt', 'J.Blumm',
              'S.K.Estreicher', 'M.Sanati', 'M.Bockowski', 'I.Grzegory',
              'T.Suski', 'A.Jezowski' ], 'Heat capacity of alpha-GaN:'
            ' Isotope effects', 'Physical Review B 72 (2005) 075209', 2005,
            '10.1103/PhysRevB.72.075209' ),
        'Heat capacity Cp of wurtzite GaN single crystals (grown at high'
        ' nitrogen pressure, highly conductive from oxygen donors) per mol of'
        ' GaN, measured by relaxation calorimetry (PPMS) from 20 to 300 K.'
        ' Read off the main panel of Fig. 4 (Cp/T^3, multiplied by T^3) of'
        ' the arXiv version of the publication (arXiv:cond-mat/0503522v1),'
        ' which gives no table. The digitisation is good to 0.1% below 100 K'
        ' and 0.8% at 300 K (0.01 uJ/(K^4 mol) in Cp/T^3), and agrees with'
        ' the inset of the figure (20 to 80 K) within 0.3% (rms). No'
        ' uncertainty is given below 300 K.', 'heat_capacity',
        [ { 'temperatures_K' : tk, 'cp_J_per_K_mol' : [
            float( f'{x:.5g}' ) for x in ck ] } ],
        internal_note = 'Marker centres extracted from the vector graphics'
        ' of the PDF by a script, see input/kremer2005_fig4.csv of the'
        ' GaN_sg186_GalliumNitride material.' )
    S = sedmidubsky()
    compare.export_literature(
        'sedmidubsky2009_gan_entropy', ref(
            [ 'D.Sedmidubsky', 'J.Leitner', 'P.Svoboda', 'Z.Sofer',
              'J.Machacek' ], 'Heat capacity and phonon spectra of AIIIN:'
            ' experiment and calculation', 'Journal of Thermal Analysis and'
            ' Calorimetry 95 (2009) 403-407', 2009, '10.1007/s10973-008-9246-1'
        ), 'Entropy of crystalline GaN at 298.15 K per mol of GaN, Table 1'
        ' of the publication, obtained by the authors by integration of'
        ' their heat capacity measured from 2 to 320 K by relaxation'
        ' calorimetry (PPMS) on a sintered powder sample of 99.99% purity'
        ' (accuracy of the heat capacity claimed not to exceed 3%). No'
        ' uncertainty of the entropy is given.', 'entropy',
        [ { 'temperatures_K' : [ 298.15 ], 's_J_per_K_mol' : [ S ] } ] )
    sref = ref( [ 'H.Schulz', 'K.H.Thiemann' ], 'Crystal structure'
                ' refinement of AlN and GaN', 'Solid State Communications 23'
                ' (1977) 815-819', 1977, '10.1016/0038-1098(77)90959-0' )
    xref = ref( [ 'X.Xiong', 'S.C.Moss' ], 'X-ray studies of defects and'
                ' thermal vibrations in an organometallic vapor phase epitaxy'
                ' grown GaN thin film', 'Journal of Applied Physics 82 (1997)'
                ' 2308-2311', 1997, '10.1063/1.366038' )
    for el, ( v, e ) in schulz_ueq().items():
        compare.export_literature(
            f'schulz1977_gan_{el.lower()}', sref, 'Mean squared displacement'
            f' (Ueq = (2 U11 + U33)/3) of {el} in GaN from the anisotropic'
            ' displacements of Table 2 of the publication (printed times'
            ' 100), refined from X-ray diffraction on a single crystal'
            ' (scattering factors of neutral atoms, absorption corrected,'
            ' isotropic extinction refined, no correction for thermal diffuse'
            ' scattering, R = 0.026), with the esd of U11 and U33 combined.'
            ' The temperature is not stated, taken as room temperature'
            f' ({ROOM:g} K).', 'msd',
            [ { 'temperatures_K' : [ ROOM ], 'msd_AA2' : [ round( v, 5 ) ],
                'msd_err_AA2' : [ round( e, 5 ) ] } ] )
        b11, b33 = xiong[el]
        compare.export_literature(
            f'xiong1997_gan_{el.lower()}', xref, 'Debye-Waller factor Beq ='
            f' (2 B11 + B33)/3 of {el} in GaN from B11 = {b11} and B33 ='
            f' {b33} Aa^2 of Table I of the publication (B = 8 pi^2 U), from'
            ' a least-squares refinement of 42 independent X-ray diffraction'
            ' peaks of a strained 2.5 um GaN film grown on (110) sapphire,'
            ' corrected for first-order thermal diffuse scattering, with'
            ' extinction and multiple scattering neglected. The B values are'
            ' given to 0.01 Aa^2 without uncertainties. The temperature is'
            ' not stated in the publication,'
            f' taken as room temperature ({ROOM:g} K).', 'debye_waller_b',
            [ { 'temperatures_K' : [ ROOM ],
                'b_AA2' : [ round( ueq( b11, b33 ), 4 ) ] } ] )
    series = []
    for p, mode, v, e, src, note in ruf_all():
        dn = 'Gamma' if p == 'Gamma' else points[p]
        xi = 0 if p == 'Gamma' else directions[dn][1]
        s = { 'direction' : dn, 'branch' : mode,
              'temperature_K' : 10.0 if src == 'Raman' else 300.0,
              'xi' : [ round( xi, 4 ) ], 'wavenumber_invcm' : [ v ],
              'wavenumber_err_invcm' : [ e ] }
        if src == 'Raman':
            s['method'] = 'Raman'
        del note
        series.append( s )
    compare.export_literature(
        'ruf2001_gan_phonons', ref(
            [ 'T.Ruf', 'J.Serrano', 'M.Cardona', 'P.Pavone', 'M.Pabst',
              'M.Krisch', 'M.D\'Astuto', 'T.Suski', 'I.Grzegory',
              'M.Leszczynski' ], 'Phonon dispersion curves in wurtzite-'
            'structure GaN determined by inelastic x-ray scattering',
            'Physical Review Letters 86 (2001) 906-909', 2001,
            '10.1103/PhysRevLett.86.906' ),
        'Phonon frequencies of GaN of Table I of the publication: inelastic'
        ' X-ray scattering on a single crystal at 300 K (a = 3.189, c ='
        ' 5.185 Aa) at the zone boundary points M (xi = 0.5 along (xi,0,0)),'
        ' K (xi = 1/3 along (xi,xi,0)) and A (xi = 0.5 along (0,0,xi)), and'
        ' at Gamma the two silent B1 modes and A1(LO) (the higher B1 and'
        ' A1(LO) extrapolated from small wave vectors along c), and Raman'
        ' frequencies at Gamma at 10 K from Zhang et al. (Phys. Rev. B 56'
        ' (1997) 14399), quoted there.'
        ' Branch labels as published.', 'dispersion', series )
    pv = polian_velocities()
    compare.export_literature(
        'polian1996_gan_sound', ref(
            [ 'A.Polian', 'M.Grimsditch', 'I.Grzegory' ], 'Elastic constants'
            ' of gallium nitride', 'Journal of Applied Physics 79 (1996)'
            ' 3343-3344', 1996, '10.1063/1.361236' ),
        'Sound velocities of GaN at room temperature (taken as 293 K) from'
        ' the elastic constants of Table I of the publication (Brillouin'
        ' scattering on a single crystal: c11 = 390(15), c33 = 398(20), c44'
        ' = 105(10) and c66 = 123(10) GPa), as v = sqrt(c/rho) with the'
        f' density used by the authors, {RHO_POLIAN} g/cm^3, along (xi,0,0)'
        ' (Gamma-M) and (0,0,xi) (Gamma-A), one series per wave, with the'
        ' errors of the elastic constants (estimated by the authors from the'
        ' spread of the data).', 'sound_velocity',
        [ { 'temperature_K' : 293.0, 'direction' : dn, 'branch' : b,
            'velocity_m_per_s' : round( float( v ) ),
            'velocity_err_m_per_s' : round( float( e ) ),
            'method' : 'elastic constants' }
          for ( dn, b, _ ), ( v, e ) in zip( sound, pv, strict = True ) ] )
    a, c = cell_of( 'phonondb' )
    compare.export_literature(
        'togo_phonondb_mp804_gan', ref(
            [ 'A.Togo' ], 'First-principles phonon calculations with phonopy'
            ' and phono3py', 'Journal of the Physical Society of Japan 92'
            ' (2023) 012001', 2023, '10.7566/JPSJ.92.012001' ),
        'Phonon branches of GaN calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-804, {phonondb_url}, the same'
        f' calculation as the phonon spectra of {fn}, along (xi,0,0)'
        ' (Gamma-M), (xi,xi,0) (Gamma-K) and (0,0,xi) (Gamma-A) in reciprocal'
        f' lattice units of its relaxed cell (a = {a:.4f}, c = {c:.4f} Aa), xi'
        ' in steps of 0.01, one series per branch, followed through crossings'
        ' by the overlap of the eigenvectors at neighbouring wave vectors.',
        'dispersion', branch_series( 'phonondb' ), terms = 'CC-BY-4.0',
        stated_at = phonondb_url, calculated = True )
    a, c = cell_of( 'mp' )
    compare.export_literature(
        'materialsproject_mp804_gan_phonons', ref(
            [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
              'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
              'K.A.Persson' ], 'Commentary: The Materials Project: A materials'
            ' genome approach to accelerating materials innovation', 'APL'
            ' Materials 1 (2013) 011002', 2013, '10.1063/1.4812323' ),
        'Phonon branches of GaN calculated with phonopy from the force'
        ' constants of the Materials Project for mp-804 (fitted with pheasy),'
        ' with the non-analytic term from its Born charges,'
        f' https://next-gen.materialsproject.org/materials/mp-804, the same'
        f' calculation as the phonon spectra of {fn_mp}, along (xi,0,0)'
        ' (Gamma-M), (xi,xi,0) (Gamma-K) and (0,0,xi) (Gamma-A) in reciprocal'
        f' lattice units of its relaxed cell (a = {a:.4f}, c = {c:.4f} Aa), xi'
        ' in steps of 0.01, one series per branch, followed through crossings'
        ' by the overlap of the eigenvectors at neighbouring wave vectors.',
        'dispersion', branch_series( 'mp' ), terms = 'CC-BY-4.0',
        stated_at = 'https://next-gen.materialsproject.org/about/terms',
        calculated = True )

def branch_series( key ):
    return [ { 'direction' : dn, 'xi' : b['xi'],
               'frequency_THz' : [ round( float( x ), 3 ) + 0.0 for x in br ] }
             for dn, b in all_bands()[key].items() for br in b['branches'] ]

NIPKO = ( 'Nipko et al. 1998 (powder at 8 K) quote bands at about 23 and 39'
          ' meV and at 75 and 86 meV, and a gap from 45 to 65 meV (abstract)' )

@functools.cache
def nipko_bands( f ):
    # Band positions of the neutron-weighted DOS of a data file (broadened
    # by 1.5 meV), to compare with those Nipko et al. 1998 quote for their
    # spectrum (figure only): the largest value in each band (meV), and the
    # gap where the DOS is below 2% of its largest value.
    e = np.arange( 0.0, 100.0, 0.05 )
    nw = compare.neutron_weighted(
        { el : compare.full_vdos( f, el ) for el in fractions }, fractions, e,
        1.5 )
    peaks = []
    for lo, hi in ( ( 15, 31 ), ( 31, 45 ), ( 65, 80 ), ( 80, 95 ) ):
        sel = ( e >= lo ) & ( e < hi )
        peaks.append( float( e[sel][ np.argmax( nw[sel] ) ] ) )
    gap = e[ ( e > 35 ) & ( e < 75 ) & ( nw < 0.02 * nw.max() ) ]
    return peaks, ( float( gap.min() ), float( gap.max() ) )

def nipko_text( f ):
    p, g = nipko_bands( f )
    return ( 'band maxima at ' + ', '.join( f'{x:.1f}' for x in p )
             + f' meV and a gap from {g[0]:.1f} to {g[1]:.1f} meV' )

def nipko_check():
    for lbl, f in vdos_files():
        print( f'{lbl}: neutron-weighted DOS, {nipko_text( f )}' )
    print( NIPKO )

def main():
    plot_structures()
    plot_vdos()
    plot_msd()
    plot_xs()
    plot_dispersion()
    plot_heat_capacity()
    numbers()
    heat_capacity_numbers()
    nipko_check()
    datalib()

if __name__ == '__main__':
    main()
