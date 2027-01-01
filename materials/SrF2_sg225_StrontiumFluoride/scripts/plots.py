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
# VDOS curves (of the file, of phonondb and of the Materials Project), msd
# against the displacements measured by Forsyth et al. (1989) and Cooper
# and Rouse (1971), heat capacity against NIST-JANAF and below 40 K against
# Collocott and Collins (1983), and total cross sections of the file. Also
# the files for ncrystal-datalib: validation plots, the data of NIST-JANAF,
# of Collocott and Collins, of Forsyth et al. and of Cooper and Rouse, and
# the phonondb variant.

import csv
import json

import NCrystal as NC
import numpy as np
from produce import a, cell_phonondb, fn, fn_phonondb

from ncdataprep import compare, matutils, plots

mpid = 981
janaf_table = 'F-102'
elements = ( 'Sr', 'F' )
fractions = { 'Sr' : 1 / 3, 'F' : 2 / 3 }

def value( text ):
    # A number as printed, with its esd in the last digits in brackets, as
    # (value, esd or None), e.g. '0.539(30)' -> (0.539, 0.030).
    v, _, e = text.partition( '(' )
    if not e:
        return float( v ), None
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), int( e.rstrip( ')' ) ) / 10**d

def forsyth():
    # B of Sr (refined, with esd) and of F (fixed in the refinement at the
    # value of an earlier SXD refinement) at room temperature, from Table 1
    # of Forsyth et al. (1989), refinement N, as (B, esd or None) in Aa^2.
    f = matutils.subdir( 'input' ) / 'forsyth1989_table1.csv'
    with f.open() as fh:
        rows = { r['refinement'] : r for r in csv.DictReader(
            line for line in fh if not line.startswith( '#' ) ) }
    return { e : value( rows['N'][f'B_{e}'] ) for e in elements }

# B = 8 pi^2 <u^2>:
B2MSD = 1 / ( 8 * np.pi**2 )

def rows( f ):
    # Rows (dicts) of a CSV file of input/ (comments left out).
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def cooper():
    # {element: (B, sd)} (Aa^2) of Cooper and Rouse (1971, Table 12, SrF2)
    # at room temperature (taken as 293 K).
    r = { x['quantity'] : x for x in rows( 'cooper1971_table12_srf2.csv' ) }
    return { e : ( float( r[k]['value'] ), float( r[k]['sd'] ) )
             for e, k in ( ( 'Sr', 'B_M' ), ( 'F', 'B_F' ) ) }

def collocott():
    # T (K) and Cp (J/(K mol atoms)) of the smoothed values of Collocott and
    # Collins (1983, Table 1), per mol of SrF2 divided by 3.
    r = rows( 'collocott1983_table1_srf2.csv' )
    return ( np.array( [ float( x['T_K'] ) for x in r ] ),
             np.array( [ float( x['Cp_J_per_K_mol'] ) for x in r ] ) / 3 )

def collocott_poly( T ):
    # Cp (J/(K mol atoms)) of the polynomial of Table 2 of Collocott and
    # Collins (1983), per mol of SrF2 divided by 3.
    a = [ float( x['a_n'] ) for x in rows( 'collocott1983_table2_srf2.csv' ) ]
    return sum( c * ( np.asarray( T ) / 10 )**( 2 * n + 3 )
                for n, c in enumerate( a ) ) / 3

def collocott_debye():
    # Debye temperatures at 0 K (K) of Collocott and Collins (1983):
    # {quantity: (value, uncertainty or None)}.
    return { x['quantity'] : ( float( x['theta_K'] ), float( x['err_K'] )
                               if x['err_K'] else None )
             for x in rows( 'collocott1983_debye_srf2.csv' ) }

# Labels of the VDOS curves (see compare.old), and the temperature ranges
# (K) of the comparisons with Collocott and Collins.
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic)' )
PHDB = compare.candidate( 'phonondb mp-981 (PBEsol, NIMS version)' )
ranges = ( ( 2, 5 ), ( 5, 10 ), ( 10, 20 ), ( 20, 30 ), ( 30, 40 ) )

def dyn():
    # (label, file) of the VDOS curves compared with measurements.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ),
             ( PHDB, matutils.subdir( 'output' ) / fn_phonondb ) )

def theta0( f ):
    # Debye temperature at 0 K of the VDOS curves of a data file (as
    # NCrystal extends them, E^2 below their grid), from Cv/T^3 at 1 K.
    return float( compare.debye_from_t3( compare.cv_file( f, [ 1.0 ] )[0] ) )

def lowtemp_numbers():
    # Against Collocott and Collins, per data file of dyn(): Cv/Cp-1 at the
    # rows of Table 1, its mean over each of ranges (rows lo <= T <= hi),
    # S/S-1 against the entropy of the rows at 10, 20 and 40 K, and theta0.
    T, cp = collocott()
    sm = compare.entropy_of_cp( T, cp )
    masks = compare.in_ranges( T, ranges, closed = True )
    out = {}
    for lbl, f in dyn():
        d = compare.cv_file( f, T ) / cp - 1
        out[lbl] = { 'rows' : d, 'ranges' : [ d[k].mean() for k in masks ],
                     's' : { t : compare.entropy_file( f, [ t ] )[0] / sm( t )
                             - 1 for t in ( 10, 20, 40 ) },
                     'theta0' : theta0( f ) }
    return out

def plot_lowtemp( plt ):
    # Cv of the curves against the Cp of Collocott and Collins, Cv/Cp-1 at
    # the rows of their Table 1 (band: their inaccuracy of 0.5%), and the
    # Debye temperatures of both (with the measured one at 0 K).
    T, cp = collocott()
    th = collocott_debye()
    Tc = np.linspace( 1, 45, 120 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ), sharex = True,
                             layout = 'constrained' )
    labels = [ lbl for lbl, _ in dyn() ]
    for ( lbl, f ), st in zip( dyn(), compare.styles( labels ),
                               strict = True ):
        cv = compare.cv_file( f, Tc )
        axs[0].plot( Tc, cv, label = f'Cv, {lbl}', **st )
        axs[1].plot( T, 100 * ( compare.cv_file( f, T ) / cp - 1 ),
                     marker = 'o', ms = 2.5, **st )
        axs[2].plot( Tc, compare.debye_from_cv( Tc, cv ), **st )
    meas = compare.measured( 'Collocott and Collins 1983 (smoothed)' )
    axs[0].plot( T, cp, 'ko', ms = 3, label = f'Cp, {meas}' )
    axs[1].fill_between( [ 1, 45 ], [ -0.5, -0.5 ], [ 0.5, 0.5 ],
                         color = '0.85', label = 'inaccuracy of Collocott and'
                         ' Collins (0.5%)' )
    axs[2].plot( T, compare.debye_from_cv( T, cp ), 'ko', ms = 3 )
    t0, e0 = th['calorimetric']
    axs[2].errorbar( [ 1 ], [ t0 ], [ e0 ], fmt = 'ks', ms = 4, label =
                     compare.measured( 'Collocott and Collins 1983, T^3 term'
                                       ' at 0 K' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_ylim( 0, None )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[2].set_ylabel( 'Debye temperature [K]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 45 )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'collocott.svg' )
    print( 'Collocott and Collins, Table 1 against the polynomial of Table'
           ' 2: ' + ', '.join(
               f'{t:g}K {100 * ( c / collocott_poly( t ) - 1 ):+.2f}%'
               for t, c in zip( T, cp, strict = True )
               if abs( c / collocott_poly( t ) - 1 ) > 0.003 )
           + ' (others within 0.3%). Debye temperatures of the rows: '
           + ' '.join( f'{t:g}K {x:.0f}' for t, x in zip(
               T, compare.debye_from_cv( T, cp ), strict = True ) ) )
    print( f'Debye temperature at 0K: measured {t0}({e0}) K, elastic'
           f' {th["elastic"][0]} K, from the T^3 term of Table 2'
           f' {compare.debye_from_t3( collocott_poly( 1.0 ) ):.1f} K' )
    for lbl, d in lowtemp_numbers().items():
        print( f'{lbl}: theta0 {d["theta0"]:.1f} K, mean Cv/Cp-1 ' + ', '.join(
            f'{lo}-{hi}K {100 * x:+.1f}%' for ( lo, hi ), x in zip(
                ranges, d['ranges'], strict = True ) ) + ', S/S-1 '
               + ', '.join( f'{t}K {100 * x:+.1f}%'
                            for t, x in d['s'].items() ) )
        print( '  rows: ' + ' '.join( f'{t:g}K {100 * x:+.1f}%' for t, x in
                                      zip( T, d['rows'], strict = True ) ) )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn_phonondb ) )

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

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    curves = [ ( 'new file (a=5.7996)', new, '-' ),
               ( 'COD 9009043 (Wyckoff 1963)', cif( 'cod_9009043.cif' ),
                 ':' ),
               ( 'COD 9016413 (strontiofluorite, a=5.713)',
                 cif( 'cod_9016413.cif' ), '--' ),
               ( 'mp-981 (DFT, a=5.7986)', cif( 'mp-981.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        xs = m.scatter.xsect( wl = wl )
        ax.plot( wl, xs, ls, lw = 1, label = lbl )
        print( f'Bragg cross section of {lbl}: mean |difference| to the new '
               f'file {np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)' )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'SrF2 at 293.15 K, structures compared' )
    ax.set_xlim( 0.5, 7.0 )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    tot_file, tot_ph = 0.0, 0.0
    for ax, e in zip( axs, elements, strict = False ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1,
                 label = 'file (phonondb 2018 and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[e] / 1e3, lw = 1, label = 'phonondb (PBEsol, '
                 'NIMS, retrieved 2026-12-13)' )
        tot_file = tot_file + fractions[e] * np.interp( E, Ef, gf,
                                                        right = 0.0 )
        tot_ph = tot_ph + fractions[e] * ph[e]
        ax.set_title( e, loc = 'left' )
    Em, gm, am = compare.mp_phonon_dos( mpid )
    axs[-1].plot( 1e3 * E, tot_file / 1e3, lw = 1, label = 'file' )
    axs[-1].plot( 1e3 * E, tot_ph / 1e3, lw = 1, label = 'phonondb' )
    axs[-1].plot( 1e3 * Em, gm / 1e3, lw = 1, label = (
        f'Materials Project (mp-{mpid}, pheasy, a={am:.4f}Aa)' ) )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 60 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 600, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in files()[1:] }
    ph = phonondb()['elements']
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), ls in zip( msd.items(), ( '-', ':' ), strict = True ):
            ax.plot( T, [ v[e] for v in m ], ls, lw = 1, label = lbl )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'ks', ms = 4,
                 label = 'phonondb (phonopy)' )
        b, eb = forsyth()[e]
        if eb is None:
            ax.plot( [ 293 ], [ b * B2MSD ], 'o', color = 'k', mfc = 'none',
                     ms = 5, label = 'Forsyth et al. 1989, fixed there at'
                     ' the value of an earlier refinement' )
        else:
            ax.errorbar( [ 293 ], [ b * B2MSD ], yerr = [ eb * B2MSD ],
                         fmt = 'o', color = 'k', ms = 5, label =
                         compare.measured( 'Forsyth et al. 1989 (neutron)' ) )
        bc, ec = cooper()[e]
        ax.errorbar( [ 293 ], [ bc * B2MSD ], yerr = [ ec * B2MSD ],
                     fmt = 'D', color = 'k', ms = 4, mfc = 'none', label =
                     compare.measured( 'Cooper and Rouse 1971 (neutron)' ) )
        print( f'{e} at 293 K: Cooper and Rouse {bc * B2MSD:.5f}'
               f'({1e5 * ec * B2MSD:.0f}) Aa^2, ' + ', '.join(
                   f'{lbl} {v[e]:.5f} ({v[e] / ( bc * B2MSD ) - 1:+.1%})'
                   for lbl, v in ( ( lb, msd_at( f, 293 ) )
                                   for lb, f in files()[1:] ) ) )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
        ax.legend( frameon = False, fontsize = 6 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    plots.save( fig, 'msd.svg' )

def plot_cv():
    _, dev = compare.plot_cv( files()[1:], janaf_table, 1750, natoms = 3 )
    for lbl, d in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 298.15K:',
               ' '.join( f'{x:+.3f}' for x in d[:3] ) )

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
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x + 0:+.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def thermo_numbers():
    # Cv/Cp-1 and the relative change of the phonon energies implied by the
    # entropy (compare.softening_file, negative where the measured entropy is
    # higher), per data file, at the temperatures of NIST-JANAF from 100 to
    # 1000K (per mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 3 ) - 1,
                          compare.softening_file( f, T, S / 3 ) )
                        for _, f in files()[1:] ]

def validation():
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 1000 ) }
    m, mpd = ( msd_at( f, 293 ) for _, f in files()[1:] )
    upto = at[298.15] + 1
    Tf, cpf, _ = compare.janaf( janaf_table, tmin = 1000, tmax = 1421 )
    sign = lambda x: 'above' if x > 0 else 'below' # noqa: E731
    def both( x, y ):
        # Two changes of the phonon energies, with their directions.
        if sign( x ) == sign( y ):
            return f'{pct( x )} and {pct( y )} {sign( y )}'
        return f'{pct( x )} {sign( x )} and {pct( y )} {sign( y )}'
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.1f}%' # noqa: E731
    fo = forsyth()
    ( bsr, esr ), ( bf, _ ) = fo['Sr'], fo['F']
    usr, uesr, uf = bsr * B2MSD, esr * B2MSD, bf * B2MSD
    bc = cooper()
    usr2, uesr2 = ( x * B2MSD for x in bc['Sr'] )
    uf2, uef2 = ( x * B2MSD for x in bc['F'] )
    inside = [ abs( x["Sr"] - usr ) < uesr for x in ( m, mpd ) ]
    within = { ( True, True ) : 'both within', ( False, False ) : 'both'
               ' outside' }.get( tuple( inside ), 'only'
                                 f' {"phonondb" if inside[1] else fn} within' )
    msd_comment = (
        'Forsyth et al. 1989 (time of flight neutron diffraction on a single'
        ' crystal of SrF2 at room temperature, taken as 293 K, Table 1 of the'
        f' publication): B of Sr {bsr:.3f}({1e3 * esr:.0f}) Aa^2, or a mean'
        f' squared displacement B/(8 pi^2) of {usr:.5f}({1e5 * uesr:.0f})'
        f' Aa^2. At 293 K {fn} gives {m["Sr"]:.5f} Aa^2'
        f' ({rel( m["Sr"], usr )}), phonondb {mpd["Sr"]:.5f} Aa^2'
        f' ({rel( mpd["Sr"], usr )}), {within} the uncertainty of'
        f' {100 * uesr / usr:.1f}%. The B of Sr was refined from only 16'
        ' reflections (hhl with h+k+l odd, which test the anharmonicity of F),'
        ' with that of F fixed at 0.732 Aa^2, taken from an earlier refinement'
        ' of a full data set of the same instrument which is not published:'
        f' that value ({uf:.5f} Aa^2) is not shown. {fn} gives'
        f' {m["F"]:.5f} Aa^2 ({rel( m["F"], uf )}), phonondb {mpd["F"]:.5f}'
        f' Aa^2 ({rel( mpd["F"], uf )}). Cooper and Rouse 1971 (neutron'
        ' diffraction on single crystals at room temperature, refined with'
        f' anharmonic terms, Table 12) give B of Sr {bc["Sr"][0]:.3f}'
        f'({1e3 * bc["Sr"][1]:.0f}) Aa^2, {usr2:.5f}({1e5 * uesr2:.0f}) Aa^2:'
        f' {fn} is {rel( m["Sr"], usr2 )} from it, phonondb'
        f' {rel( mpd["Sr"], usr2 )}, and the two measurements differ by'
        f' {rel( usr2, usr )}, within their uncertainties.' )
    msd_f_comment = (
        'Cooper and Rouse 1971 (neutron diffraction on a sphere and a'
        ' cylinder of SrF2 at room temperature, taken as 293 K, refined with'
        ' anharmonic temperature factors, Table 12 of the publication): B of'
        f' F {bc["F"][0]:.3f}({1e3 * bc["F"][1]:.0f}) Aa^2, a mean squared'
        f' displacement of {uf2:.5f}({1e5 * uef2:.0f}) Aa^2. At 293 K {fn}'
        f' gives {m["F"]:.5f} Aa^2 ({rel( m["F"], uf2 )}), phonondb'
        f' {mpd["F"]:.5f} Aa^2 ({rel( mpd["F"], uf2 )}). The harmonic part of'
        ' the refined temperature factor still holds the thermal expansion'
        ' of the lattice, which the harmonic curves lack. The B of F fixed'
        f' by Forsyth et al. 1989 ({bf:.3f} Aa^2) is 13% lower.' )
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-981, with Born charges) from which the curves of'
        f' {fn} were made, at a lattice parameter'
        f' {pct( cell_phonondb() / a - 1 )} below the measured one. Its mean'
        f' squared displacements at 293 K are {mpd["Sr"]:.5f} (Sr) and'
        f' {mpd["F"]:.5f} Aa^2 (F), {rel( mpd["Sr"], m["Sr"] )} and'
        f' {rel( mpd["F"], m["F"] )} from those of {fn}. The entropy of'
        ' NIST-JANAF at 298.15 K implies phonon'
        f' energies {pct( spd[at[298.15]] )} {sign( spd[at[298.15]] )} its'
        f' own ({fn}: {pct( s[at[298.15]] )} {sign( s[at[298.15]] )}).' )
    cp_comment = (
        'NIST-JANAF table F-102 (an evaluation, with Cp up to 300 K from the'
        ' adiabatic calorimetry of Smith et al. from 11 to 300 K). The'
        f' harmonic Cv of {fn} is {100 * c[at[100]]:+.1f}%,'
        f' {100 * c[at[200]]:+.1f}% and {100 * c[at[298.15]]:+.1f}% from Cp'
        ' at 100, 200 and 298.15 K, that of phonondb'
        f' {100 * cpd[at[100]]:+.1f}%, {100 * cpd[at[200]]:+.1f}% and'
        f' {100 * cpd[at[298.15]]:+.1f}%. The two differ by at most'
        f' {pct( abs( c[:upto] - cpd[:upto] ).max() )} there, less than Cp'
        ' exceeds the harmonic Cv at 298.15 K (by thermal expansion and'
        ' anharmonicity), so the plot ends at 300 K.' )
    s_comment = (
        'NIST-JANAF table F-102. The entropy implies phonon energies'
        f' {both( s[at[100]], s[at[298.15]] )} those of {fn} at 100 and'
        f' 298.15 K (phonondb: {both( spd[at[100]], spd[at[298.15]] )}),'
        f' and {pct( s[at[1000]] )} {sign( s[at[1000]] )} at 1000 K, as the'
        ' phonons soften with thermal expansion. Above 1000 K Cp rises'
        f' towards the superionic transition ({cpf[-1]:.0f} J/(K mol) of SrF2'
        f' at {Tf[-1]:g} K), as the F ions become mobile, which a phonon'
        ' spectrum does not describe: the plot ends at 1000 K.' )
    lt = lowtemp_numbers()
    th = collocott_debye()
    def rng( lbl ):
        return ', '.join( spct( x ) for x in lt[lbl]['ranges'] )
    lt_comment = (
        'Collocott and Collins 1983 (adiabatic heat pulse calorimetry of'
        ' single crystals from 1.7 to 40 K, smoothed values of their Table 1,'
        ' overall inaccuracy below 0.5%). Their Debye temperature at 0 K is'
        f' {th["calorimetric"][0]:.1f}({th["calorimetric"][1]:.1f}) K, that of'
        f' the phonon spectra of {fn} {lt[OLD]["theta0"]:.0f} K (as NCrystal'
        ' extends them below their first point, as E^2), of phonondb'
        f' {lt[PHDB]["theta0"]:.0f} K. On average from 2 to 5, 5 to 10, 10 to'
        ' 20, 20 to 30 and 30 to 40 K the harmonic Cv of'
        f' {fn} is {rng( OLD )} from Cp, that of phonondb {rng( PHDB )}: both'
        ' have too many low energy modes, as a harmonic Cv can not exceed'
        ' Cp, and Cp - Cv is negligible below 40 K.' )
    return f'''\
# Validation of {fn} against the heat capacity and
# entropy of NIST-JANAF, the heat capacity measured below 40 K, and the
# displacements of Sr and F measured by neutron diffraction on single
# crystals.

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
xmax = 300

[[plot.data]]
literature = "janaf_f102_srf2"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "heat_capacity"
title = "heat capacity below 40 K"
cfg = [""]
comment = {q( lt_comment )}
xmin = 2
xmax = 40

[[plot.data]]
literature = "collocott1983_srf2"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "janaf_f102_srf2_entropy"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements of Sr"
cfg = [""]
comment = {q( msd_comment )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "forsyth1989_srf2_sr"
element = "Sr"

[[plot.data]]
literature = "cooper1971_srf2_sr"
element = "Sr"

[[plot]]
kind = "msd"
title = "displacements of F"
cfg = [""]
comment = {q( msd_f_comment )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "cooper1971_srf2_f"
element = "F"

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of SrF2 is shown. The'
                     ' phonon dispersion measured by Elcombe 1972 (inelastic'
                     ' neutron scattering) is not among the data used.' )}
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and the data file with the phonon spectra of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    ref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
            ' Thermochemical Tables, Fourth Edition, table F-102 (strontium'
            ' fluoride)', 'publication' : 'Journal of Physical and Chemical'
            ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
            'doi' : '10.18434/T42S31' }
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    origin = ( ' of crystalline SrF2 (fluorite structure) per mol of SrF2,'
               f' from 100 to {T[-1]:g} K, from table F-102 of NIST-JANAF.'
               ' Up to 300 K the table follows the adiabatic calorimetry of'
               ' Smith et al. (11 to 300 K). Above 1000 K Cp rises towards'
               ' the superionic transition (1421 to 1484 K). An evaluation,'
               ' so shown as calculated.' )
    compare.export_literature(
        'janaf_f102_srf2', ref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_f102_srf2_entropy', ref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    export_forsyth()
    export_cooper()
    T, cp = collocott()
    compare.export_literature(
        'collocott1983_srf2', {
            'authors' : [ 'S.J.Collocott', 'J.G.Collins' ], 'title' :
            'Low-temperature heat capacity of alkaline-earth fluorides: SrF2,'
            ' BaF2', 'publication' : 'Journal of Physics C: Solid State'
            ' Physics 16 (1983) 6179-6184', 'year' : 1983,
            'doi' : '10.1088/0022-3719/16/32/010' },
        'Heat capacity Cp of SrF2 per mol of SrF2, smoothed values at rounded'
        ' temperatures from 2 to 40 K (Table 1 of the publication), from a'
        ' seven-term polynomial fitted to measurements from 1.7 to 40 K'
        ' (adiabatic heat pulse calorimetry of optical quality single'
        ' crystals, rms deviation 0.53% from the polynomial, overall'
        ' inaccuracy less than 0.5%). The measured points are only shown in'
        ' figures.', 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(),
            'cp_J_per_K_mol' : ( 3 * cp ).round( 6 ).tolist() } ] )

def export_cooper():
    ref = { 'authors' : [ 'M.J.Cooper', 'K.D.Rouse' ], 'title' : 'A neutron'
            ' diffraction study of SrF2 and CaF2', 'publication' : 'Acta'
            ' Crystallographica A27 (1971) 622-628', 'year' : 1971,
            'doi' : '10.1107/S0567739471001360' }
    for e, ( b, err ) in cooper().items():
        compare.export_literature(
            f'cooper1971_srf2_{e.lower()}', ref,
            f'Debye-Waller factor B of {e} in SrF2 (Table 12 of the'
            ' publication), from neutron diffraction on single crystals (a'
            ' sphere and a cylinder) at room temperature (taken as 293 K),'
            ' refined with anharmonic temperature factors (B = 8 pi^2 kB T /'
            ' alpha, the harmonic part), with its standard deviation.',
            'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                                  'b_AA2' : [ b ], 'b_err_AA2' : [ err ] } ] )

def export_forsyth():
    b, e = forsyth()['Sr']
    compare.export_literature(
        'forsyth1989_srf2_sr', {
            'authors' : [ 'J.B.Forsyth', 'C.C.Wilson', 'T.M.Sabine' ],
            'title' : 'A time-of-flight neutron diffraction study of'
            ' anharmonic thermal vibrations in SrF2, at the spallation neutron'
            ' source ISIS', 'publication' : 'Acta Crystallographica A45 (1989)'
            ' 244-247', 'year' : 1989, 'doi' : '10.1107/S0108767388011353' },
        'Isotropic temperature factor B of Sr in SrF2 (Table 1 of the'
        ' publication, harmonic refinement N), from time of flight neutron'
        ' diffraction (SXD, ISIS) on a single crystal at room temperature'
        ' (taken as 293 K), 16 reflections hhl with h+k+l odd, corrected for'
        ' extinction. The B of F was fixed in that refinement (at the value of'
        ' an earlier, unpublished refinement) and is not given here.',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [ b ],
                              'b_err_AA2' : [ e ] } ] )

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

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_msd( plt )
    plot_cv()
    plot_lowtemp( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
