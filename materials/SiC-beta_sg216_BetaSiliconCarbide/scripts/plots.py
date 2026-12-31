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
# VDOS curves (of the file, of phonondb and of the Materials Project), heat
# capacity and entropy against NIST-JANAF, heat capacity against the
# calorimetry of Kelley 1941 (SiC of unstated polytype, alpha according to
# NIST-JANAF), the dispersion of phonondb against the phonons measured by
# Serrano et al. 2002 (inelastic X-ray scattering at 300K), and total cross
# sections of the old and new file. Also the
# files for ncrystal-datalib: validation plots, the data of NIST-JANAF and
# the phonondb variant.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, phonons, plots

fn = 'SiC-beta_sg216_BetaSiliconCarbide.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
janaf_table = 'C-101'
elements = ( 'Si', 'C' )
CAL = 4.184 # J per defined calorie (4.1833 international joules)
KELLEY = 'Kelley 1941'
kelley_ranges = ( ( 54, 70 ), ( 70, 100 ), ( 100, 150 ), ( 150, 200 ),
                  ( 200, 295 ) )
kelley_at = ( 54.3, 75.2, 104.6, 155.4, 205.4, 294.6 )
OLD = compare.old( 'Ramic (phonondb 2015, OCLIMAX)' )
PDB = compare.candidate( 'phonondb mp-8062 (PBEsol)' )

def read_table( name ):
    # The rows of a CSV file of input/ (after the comments and the line of
    # column names), as lists of strings.
    lines = [ x for x in ( matutils.subdir( 'input' ) / name )
              .read_text().splitlines() if x and not x.startswith( '#' ) ]
    return [ x.split( ',' ) for x in lines[1:] ]

def kelley():
    # T (K) and Cp (J/(K mol SiC)) of Table I of Kelley 1941, and S(298.16
    # K) with its uncertainty, from Table II.
    T, cp = np.array( read_table( 'kelley1941_sic.csv' ), dtype = float ).T
    s, ds = read_table( 'kelley1941_table2.csv' )[-1][1:]
    return T, CAL * cp, CAL * float( s ), CAL * float( ds )

def kelley_numbers():
    # Per label (file of NCrystal 4.4.6 and phonondb variant): Cv/Cp-1 at
    # all rows of Kelley 1941, the mean per range of kelley_ranges,
    # S(298.15 K)/S(Kelley)-1, the Debye temperature at 0 K and from Cv at
    # the first row. Also the measured Debye temperature from Cp at the
    # first row, and the points per range.
    T, cp, s0, _ = kelley()
    m = compare.in_ranges( T, kelley_ranges, closed = True )
    out = {}
    for lbl, ( _, f ) in zip( ( OLD, PDB ), files()[1:], strict = True ):
        cv = compare.cv_file( f, T )
        r = cv / ( cp / 2 ) - 1
        out[lbl] = { 'T' : T, 'r' : r,
                     'ranges' : [ np.mean( r[k] ) for k in m ],
                     's' : 2 * compare.entropy_file( f, [ 298.15 ] )[0] / s0
                     - 1,
                     'theta0' : compare.debye_from_t3(
                         compare.cv_file( f, [ 1.0 ] )[0] ),
                     'theta' : compare.debye_from_cv( T[:1], cv[:1] )[0] }
    return out, compare.debye_from_cv( T[:1], cp[:1] / 2 )[0], [
        int( k.sum() ) for k in m ]

def janaf_alpha_beta():
    # Cp and S of NIST-JANAF for alpha (C-100) and beta SiC (C-101) at 100,
    # 200 and 298.15 K, per mol of SiC, and the Cp of Kelley 1941
    # interpolated there (None at 298.15 K, beyond the last row).
    T, cp, _, _ = kelley()
    out = []
    for t in ( 100, 200, 298.15 ):
        row = [ t ]
        for tab in ( 'C-100', 'C-101' ):
            _, cj, sj = compare.janaf( tab, tmin = t, tmax = t )
            row += [ float( cj[0] ), float( sj[0] ) ]
        row.append( float( np.interp( t, T, cp ) ) if t <= T[-1] else None )
        out.append( row )
    return out

def plot_kelley( plt ):
    # Cv of the curves against the Cp of Kelley 1941 (per mol of atoms,
    # below 120 K), and Cv/Cp-1 at all measured points, with the Cp of
    # NIST-JANAF for beta SiC (C-101) against that of alpha SiC (C-100).
    T, cp, _, _ = kelley()
    Tc = np.linspace( 5, 120, 200 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 6.0 ),
                             layout = 'constrained' )
    d, _, _ = kelley_numbers()
    labels = [ OLD, PDB ]
    for ( lbl, st ), ( _, f ) in zip( zip( labels, compare.styles( labels ),
                                           strict = True ), files()[1:],
                                      strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = f'Cv, {lbl}',
                     **st )
        axs[1].plot( T, 100 * d[lbl]['r'], marker = 'o', ms = 2.5,
                     label = lbl, **st )
    meas = compare.measured( f'{KELLEY} (adiabatic calorimetry, alpha SiC'
                             ' according to NIST-JANAF)' )
    lo = T <= 120
    axs[0].plot( T[lo], cp[lo] / 2, 'o', ms = 3, label = f'Cp, {meas}',
                 **compare.style( meas ) )
    rows = janaf_alpha_beta()
    axs[1].plot( [ r[0] for r in rows ],
                 [ 100 * ( r[3] / r[1] - 1 ) for r in rows ], 'k^--', ms = 4,
                 lw = 0.8, label = 'Cp of beta SiC (NIST-JANAF C-101) against'
                 ' alpha SiC (C-100)' )
    axs[0].set_xlim( 0, 120 )
    axs[0].set_ylim( 0, None )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_xlim( 50, 300 )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    for ax in axs:
        ax.set_xlabel( 'Temperature [K]' )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'kelley.svg' )

def print_kelley():
    # Tables for the README.
    d, th, n = kelley_numbers()
    T = d[OLD]['T']
    i = [ list( T ).index( t ) for t in kelley_at ]
    print( f'| T [K] | {OLD} | {PDB} |' )
    for j, t in zip( i, kelley_at, strict = True ):
        print( f'| {t:g} | ' + ' | '.join( f'{100 * d[k]["r"][j]:+.1f}%'
                                         for k in ( OLD, PDB ) ) + ' |' )
    print( f'| Range [K] | points | {OLD} | {PDB} |' )
    for j, ( t1, t2 ) in enumerate( kelley_ranges ):
        print( f'| {t1}-{t2} | {n[j]} | ' + ' | '.join(
            f'{100 * d[k]["ranges"][j]:+.1f}%' for k in ( OLD, PDB ) ) + ' |' )
    _, _, s0, ds = kelley()
    print( f'{KELLEY}: S(298.16 K) {s0:.2f}({100 * ds:.0f}) J/(K mol SiC),'
           f' Debye temperature from Cp at 54.3 K {th:.0f} K' )
    for k in ( OLD, PDB ):
        print( f'{k}: S(298.15 K) {100 * d[k]["s"]:+.1f}%, Debye temperature'
               f' from Cv at 54.3 K {d[k]["theta"]:.0f} K, at 0 K'
               f' {d[k]["theta0"]:.0f} K' )
    for t, ca, sa, cb, sb, ck in janaf_alpha_beta():
        print( f'{t:g} K: NIST-JANAF Cp alpha {ca:.3f}, beta {cb:.3f}'
               f' ({100 * ( cb / ca - 1 ):+.1f}%), S alpha {sa:.3f}, beta'
               f' {sb:.3f}' + ( f', {KELLEY} {ck:.3f}'
                                f' ({100 * ( ck / ca - 1 ):+.1f}% from alpha)'
                                if ck else '' ) )

# Serrano et al. 2002, Table I (in input/): phonons at high symmetry points
# (q in units of 2pi/a). At K the measured values are interpolated (footnote
# d). The branches of phonondb at each point are sorted by energy, which
# gives the order of the modes of the table (TA, LA, TO, LO).
CM = 0.12398419843 # meV per cm^-1
ixs_points = { 'Gamma' : ( 1e-4, 0, 0 ), 'X' : ( 1, 0, 0 ),
               'L' : ( 0.5, 0.5, 0.5 ), 'K' : ( 0.75, 0.75, 0 ) }
ixs_modes = dict.fromkeys( ( 'Gamma', 'X', 'L' ),
                          ( 'TA', 'TA', 'LA', 'TO', 'TO', 'LO' ) )
ixs_modes['K'] = ( 'TA1', 'TA2', 'LA', 'TO1', 'TO2', 'LO' )

def serrano():
    # Rows of Table I with an IXS value: (point, mode, IXS, error) in cm^-1.
    return [ ( r[0], r[1], float( r[2] ), float( r[3] ) )
             for r in read_table( 'serrano2002_tableI.csv' ) if r[2] ]

def phonondb_phonopy():
    return phonons.load( matutils.subdir( 'input' )
                         / 'phonondb_mp-8062_phonopy_params.yaml.xz' )

def phonondb_freqs( ph, q ):
    # Frequencies (cm^-1, sorted) of phonondb at q (cartesian, units 2pi/a of
    # its own cell), with the non-analytical correction (Born charges).
    P = ph.primitive.cell
    a = np.linalg.norm( P[0] ) * 2**0.5
    ph.run_qpoints( [ P @ np.asarray( x, dtype = float ) / a for x in q ] )
    return np.sort( ph.qpoints.frequencies * 33.35641, axis = 1 )

def ixs_check():
    # phonondb against the IXS frequencies of Serrano et al. at Gamma, X, L
    # and K: printed as a table in markdown, with the acoustic peak of the
    # VDOS of the file and of phonondb (total of both elements).
    ph = phonondb_phonopy()
    f = dict( zip( ixs_points, phonondb_freqs( ph, ixs_points.values() ),
                   strict = True ) )
    print( '| point | mode | IXS [cm^-1] | phonondb [cm^-1] |'
           ' phonondb/IXS-1 |' )
    print( '| --- | --- | --- | --- | --- |' )
    rel = {}
    for p, m, v, e in serrano():
        c = f[p][ixs_modes[p].index( m )]
        rel.setdefault( 'TA' if 'TA' in m else 'other', [] ).append(
            c / v - 1 )
        print( f'| {p} | {m} | {v:g}({e:g}) | {c:.1f} |'
               f' {100 * ( c / v - 1 ):+.1f}% |' )
    for k, v in rel.items():
        r = np.array( v )
        print( f'phonondb/IXS-1, {k} modes: mean {100 * r.mean():+.1f}%, rms'
               f' {100 * np.sqrt( ( r**2 ).mean() ):.1f}%' )
    Es = np.linspace( 0.03, 0.055, 251 )
    for lbl, fl in files()[1:]:
        tot = sum( np.interp( Es, *compare.full_vdos( fl, el ) )
                   for el in elements )
        print( f'{lbl}: acoustic peak of the VDOS (both elements) at'
               f' {1e3 * Es[np.argmax( tot )]:.1f} meV' )
    print( 'IXS, lowest TA:', ', '.join(
        f'{p} {v * CM:.1f} meV' for p, m, v, _ in serrano()
        if m in ( 'TA', 'TA1' ) ) )

def plot_dispersion( plt ):
    # Branches of phonondb along Gamma-X, Gamma-K-X, Gamma-L, sorted by
    # energy, against the IXS points of Serrano et al. (at K interpolated).
    ph = phonondb_phonopy()
    paths = ( ( 'Gamma-X', ( 0, 0, 0 ), ( 1, 0, 0 ), { 'X' : 1.0 } ),
              ( 'Gamma-K-X', ( 0, 0, 0 ), ( 1, 1, 0 ), { 'K' : 0.75,
                                                         'X' : 1.0 } ),
              ( 'Gamma-L', ( 0, 0, 0 ), ( 0.5, 0.5, 0.5 ), { 'L' : 1.0 } ) )
    rows = serrano()
    fig, axs = plt.subplots( 1, 3, figsize = ( 7.2, 4.0 ), sharey = True,
                             layout = 'constrained', width_ratios = (
                                 1.0, 1.41, 0.87 ) )
    for ax, ( name, q0, q1, at ) in zip( axs, paths, strict = True ):
        s = np.linspace( 1e-3, 1, 151 )
        q = np.array( q0 ) + s[:, None] * ( np.array( q1 ) - np.array( q0 ) )
        ax.plot( s, phonondb_freqs( ph, q ), color = 'C0', lw = 1,
                 ls = '--' )
        for p, x in at.items():
            v = [ ( r[2], r[3] ) for r in rows if r[0] == p ]
            y, e = np.array( v ).T
            ax.errorbar( [ x ] * len( y ), y, e, fmt = 'o', ms = 3,
                         mfc = 'none', color = 'k', lw = 0.6 )
        g = [ ( r[2], r[3] ) for r in rows if r[0] == 'Gamma' ]
        ax.errorbar( [ 0 ] * len( g ), *np.array( g ).T, fmt = 'o', ms = 3,
                     mfc = 'none', color = 'k', lw = 0.6 )
        ax.set_title( name, loc = 'left', fontsize = 9 )
        ax.set_xlim( 0, 1 )
        ax.set_xticks( [ 0, *at.values() ], [ 'Gamma', *at ] )
    axs[0].set_ylabel( 'Frequency [cm^-1]' )
    axs[0].set_ylim( 0, 1000 )
    axs[0].plot( [], [], color = 'C0', lw = 1, ls = '--', label = PDB )
    axs[0].errorbar( [], [], [], fmt = 'o', ms = 3, mfc = 'none', color = 'k',
                     label = compare.measured( 'Serrano et al. 2002, IXS at'
                                               ' 300 K (K interpolated)' ) )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn_phonondb ) )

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
    curves = [ ( 'new file (Sultan et al. 2022, 25C, a=4.3596)', new, '-' ),
               ( 'old file, COD 1010995 (Braekken 1930, a=4.348)',
                 cif( 'cod_1010995.cif' ), '-' ),
               ( 'COD 1011031 (Burdick and Owen 1918, a=4.358)',
                 cif( 'cod_1011031.cif' ), ':' ),
               ( 'COD 9008856 (Wyckoff 1963, a=4.348)',
                 cif( 'cod_9008856.cif' ), '--' ),
               ( 'mp-8062 (DFT, a=4.354)', cif( 'mp-8062.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 5.5, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'beta-SiC at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.set_ylim( 0, 1.4 * ax.get_ylim()[1] )
    ax.legend( frameon = False, fontsize = 7, loc = 'upper left' )
    plots.save( fig, 'structures.svg' )
    for lbl, f in files()[:2]:
        h = next( NC.createInfo( str( f ) ).hklObjects() )
        print( f'{lbl}: first Bragg edge ({h.h[0]}{h.k[0]}{h.l[0]}) at '
               f'{2 * h.d:.4f} Aa' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    Em, gm, am = compare.mp_phonon_dos( 8062 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        Ef, gf = compare.full_vdos( f, el )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1, label = 'file (phonondb 2015 '
                 'and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[el] / 1e3, lw = 1, label = 'phonondb (PBEsol, '
                 'NIMS, retrieved 2026-12-13)' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    axs[1].plot( 1e3 * Em, gm / 1e3, ':', color = 'k', lw = 1,
                 label = f'Materials Project mp-8062 (total, a={am:.3f})' )
    for i, v in enumerate( r[2] for r in serrano()
                           if r[1] in ( 'TA', 'TA1' ) ):
        for ax in axs:
            ax.axvline( v * CM, color = 'k', lw = 0.6, ls = ':',
                        label = 'TA at X, K, L, Serrano et al. 2002 (IXS)'
                        if i == 0 else None )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 8, loc = 'upper left' )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 125 )
    plots.save( fig, 'vdos.svg' )

def plot_cv():
    _, dev = compare.plot_cv( files()[1:], janaf_table, 1500, natoms = 2,
                              tmax = 1500 )
    for lbl, d in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 298.15, 500K:',
               ' '.join( f'{x:+.3f}' for x in d[[0, 1, 2, 5]] ) )

def entropy_file( f, T ):
    # Harmonic entropy per mol of atoms of a data file at temperatures T.
    info = NC.createInfo( str( f ) )
    curves = [ ( d.fraction, compare.full_vdos( f, d.atomData.displayLabel() ) )
               for d in info.dyninfos ]
    return np.array( [ sum( w * compare.entropy( E, g, t )
                            for w, ( E, g ) in curves ) for t in T ] )

def entropy_check():
    # Mean change of the phonon energies implied by the entropy of JANAF.
    T, _, S = compare.janaf( janaf_table, tmax = 1500 )
    sel = T >= 200
    T, S = T[sel], S[sel] / 2
    for lbl, f in files()[1:]:
        d = ( entropy_file( f, T ) - S ) / ( 3 * compare.R )
        print( f'{lbl}: phonon energies from the JANAF entropy:',
               ' '.join( f'{t:g}K {100 * x:+.1f}%' for t, x
                         in zip( T, d, strict = True ) if t in ( 200, 298.15,
                                                                 500, 1000,
                                                                 1500 ) ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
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
        ax.set_ylim( 0, 1.3 * ax.get_ylim()[1] )
        ax.legend( frameon = False, fontsize = 7, ncols = 2,
                   loc = 'upper left' )
    plots.save( fig, 'xs.svg' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def msd_at( f, t = 293.0 ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { a.atomData.displayLabel() : a.msd for a in info.atominfos }

def thermo_numbers():
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE, positive where the measured entropy is lower), per data file,
    # at the temperatures of NIST-JANAF from 100 to 1500K (per mol of
    # atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1500 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 2 ) - 1,
                          ( compare.entropy_file( f, T ) - S / 2 )
                          / ( 3 * compare.R ) ) for _, f in files()[1:] ]

def validation():
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 500, 600, 1000,
                                       1500 ) }
    above = [ t for t, x, y in zip( T, c, cpd, strict = True )
              if x > 0 and y > 0 ]
    i6 = at[600]
    f, fpd = ( f for _, f in files()[1:] )
    d, _, _ = kelley_numbers()
    kr, kp = d[OLD]['ranges'], d[PDB]['ranges']
    m, mpd = msd_at( f ), msd_at( fpd )
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-8062, with Born charges) from which the curves of'
        f' {fn} were made. Its harmonic heat capacity is'
        f' {pct( cpd[at[100]] )} above the Cp of NIST-JANAF at 100 K and'
        f' {pct( cpd[at[200]] )} at 200 K ({fn}: {pct( c[at[100]] )} and'
        f' {pct( c[at[200]] )}), and its mean squared displacements at 293 K'
        f' are {mpd["Si"]:.5f} (Si) and {mpd["C"]:.5f} Aa^2 (C), against'
        f' {m["Si"]:.5f} and {m["C"]:.5f} Aa^2.' )
    cp_comment = (
        'NIST-JANAF table C-101 (an evaluation, with Cp from calorimetry'
        ' from 54 to 296 K and from enthalpy measurements above 389 K). The'
        f' harmonic Cv of {fn} is {pct( c[at[100]] )} above Cp at 100 K,'
        f' {pct( c[at[200]] )} at 200 K and {pct( c[at[298.15]] )} at'
        ' 298.15 K, that of phonondb'
        f' {pct( cpd[at[100]] )}, {pct( cpd[at[200]] )} and'
        f' {pct( cpd[at[298.15]] )}. Cv cannot exceed Cp, so up to'
        f' {max( above ):g} K the excess is a lower bound of the error of'
        ' the phonon spectra, which have too much weight at low energies.'
        ' At higher temperatures Cp exceeds Cv by thermal expansion and'
        ' anharmonicity, while the two differ by less than'
        f' {pct( abs( c - cpd )[i6:].max() )} from 600 to 1500 K, so the plot'
        ' ends at 600 K. The calorimetry of Kelley 1941 (54 to 295 K, SiC of'
        ' unstated polytype, taken for alpha SiC by NIST-JANAF) is not shown:'
        f' against it the excess of {fn} is {pct( kr[0] )} from 54 to 70 K'
        f' and {pct( kr[1] )} from 70 to 100 K, that of phonondb'
        f' {pct( kp[0] )} and {pct( kp[1] )}. The phonons measured by'
        ' inelastic X-ray scattering at 300 K (Serrano et al. 2002) confirm'
        ' it: the transverse acoustic phonons of phonondb at X, K and L are'
        ' 3.9 to 5.8% below them (other modes 1.0% below on average), and'
        f' the acoustic peak of the spectra of {fn} lies 1.1% below that of'
        ' phonondb.' )
    s_comment = (
        'NIST-JANAF table C-101 (calorimetry from 54 to 296 K, enthalpy'
        ' measurements above). The entropy implies phonon energies'
        f' {pct( s[at[200]] )} above those of {fn} at 200 K and'
        f' {pct( s[at[500]] )} at 500 K (phonondb {pct( spd[at[200]] )} and'
        f' {pct( spd[at[500]] )}), and {pct( s[at[1500]] )} below at'
        f' 1500 K (phonondb {pct( spd[at[1500]] )}), as the phonons soften'
        ' with thermal expansion.' )
    return f'''\
# Validation of {fn} against the heat capacity
# and entropy of NIST-JANAF.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 600

[[plot.data]]
literature = "janaf_c101_sic"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1500

[[plot.data]]
literature = "janaf_c101_sic_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of 3C-SiC was found: its'
                     ' phonon frequencies at the high symmetry points were'
                     ' measured by inelastic X-ray scattering (Serrano et al.'
                     ' 2002, compared in the comment of the heat capacity'
                     ' plot). A dispersion plot needs force constants, which'
                     f' {fn} lacks.' )}
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and the data file with the phonon spectra of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    ref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
            ' Thermochemical Tables, Fourth Edition, table C-101 (silicon'
            ' carbide, beta)', 'publication' : 'Journal of Physical and'
            ' Chemical Reference Data, Monograph 9 (1998)', 'year' : 1998,
            'doi' : '10.18434/T42S31' }
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1500 )
    origin = ( ' of beta-SiC (3C) per mol of SiC, from 100 to 1500 K, from'
               ' table C-101 of NIST-JANAF, based on calorimetry from 54 to'
               ' 296 K (Humphrey et al. 1952) and enthalpy measurements from'
               ' 389 K. An evaluation, so shown as calculated.' )
    compare.export_literature(
        'janaf_c101_sic', ref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_c101_sic_entropy', ref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )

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
    Em, gm, _ = compare.mp_phonon_dos( 8062 )
    print( f'mp-8062 (total): mean energy '
           f'{1e3 * np.trapezoid( Em * gm, Em ):.2f} meV' )
    for el in elements:
        for lbl, f in files()[1:]:
            E, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( E * g, E ):.2f} meV' )
        print( f'{el}, phonopy: msd at 293K {ph[el]["msd"]:.5f} Aa^2, mean '
               f'energy {1e3 * ph[el]["mean_energy"]:.2f} meV' )
    for lbl, f in files()[1:]:
        E = [ compare.full_vdos( f, el ) for el in elements ]
        m = np.mean( [ np.trapezoid( e * g, e ) for e, g in E ] )
        print( f'{lbl}: mean energy of both elements {1e3 * m:.2f} meV' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_cv()
    entropy_check()
    plot_kelley( plt )
    print_kelley()
    ixs_check()
    plot_dispersion( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
