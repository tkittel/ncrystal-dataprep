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
# with and without uij, VDOS curves (old file, phonondb, Materials Project
# unscaled and scaled), entropy and heat capacity against NIST-JANAF and
# from 15 to 300 K against Hu and Johnston (1951), msd against the measured
# displacements, and total cross sections of the old and proposed file.
# Also a check of the uij orientation with independent structure factors,
# the elastic constants of the calculations against the measured ones, and
# the files for ncrystal-datalib: validation plots, the data of NIST-JANAF,
# Hu and Johnston and Kirfel and Eichhorn 1990, and the variant with the
# unscaled curves. All for the proposed data file
# (output/), as final: results/ has the VDOS curves of NCrystal 4.4.6.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import a, fn, fn_unscaled, fractions, hu, hu_ranges, uij_cu

from ncdataprep import compare, matutils, phonons, plots

janaf_table = 'Cu-019'
elements = ( 'Cu', 'O' )
# Kirfel and Eichhorn 1990 (COD 9007497), room temperature: Ueq (Aa^2).
kirfel_ueq = { 'Cu' : 0.0190, 'O' : 0.0188 }
# Hallberg and Hanson 1970, elastic constants (GPa) as quoted in Table I of
# Gupta et al. 2014.
hallberg = { 'C11' : 121, 'C12' : 105, 'C44' : 10.9 }

def files():
    out = matutils.subdir( 'output' )
    return ( ( compare.old( 'phonondb 2018 + OCLIMAX' ),
               matutils.subdir( 'input' ) / fn ),
             ( compare.proposed( 'Materials Project mp-361, scaled below 40'
                                 ' meV' ), out / fn ),
             ( compare.candidate( 'Materials Project mp-361, not scaled' ),
               out / fn_unscaled ) )

def proposed_file():
    # The proposed data file (results/ has the same structure and uij with
    # the VDOS curves of NCrystal 4.4.6).
    return matutils.subdir( 'output' ) / fn

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( key ):
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def phonopy_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def variant( uij ):
    # The data file with other uij of Cu (None: isotropic).
    new = NC.createInfo( str( proposed_file() ) )
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = '224:1' )
    c.set_atomsites( [ ( 'Cu', .25, .25, .25, *( [ uij ] if uij else [] ) ),
                       ( 'O', 0, 0, 0 ) ] )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( proposed_file(), ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    structs = [ ( 'data file', new, '-' ),
                ( 'data file without uij', variant( None ), '-.' ),
                ( 'data file with the uij of Kirfel and Eichhorn', variant(
                    [ .019, .019, .019, -.00084, -.00084, -.00084 ] ), ':' ),
                ( 'old file (same structure, other VDOS)',
                  load( inp / fn, ';comp=bragg' ), '--' ),
                ( 'COD 9005769 (Hafner and Nagel 1983)',
                  cif( 'cod_9005769.cif' ), ':' ),
                ( 'COD 1000063 (Neuburger 1930)', cif( 'cod_1000063.cif' ),
                  ':' ),
                ( 'mp-361 (DFT)', cif( 'mp-361.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 6.5, 2401 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = new.scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to the '
                   f'data file {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   f' (0.5-6.5Aa), a={m.info.structure_info["a"]:.4f}' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'Cu2O at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to data file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def check_uij():
    # Structure factors of the data file against an independent sum over the
    # sites and uij (operations of Pn-3m origin choice 1, spglib hall
    # number 521), also with the off-diagonal uij of Cu negated.
    f = proposed_file()
    u = uij_cu()
    for lbl, uu in ( ( 'as listed', u ),
                     ( 'off-diagonal uij of Cu negated',
                       u[:3] + [ -x for x in u[3:] ] ) ):
        s = [ ( 'Cu', ( .25, .25, .25 ), uu ),
              ( 'O', ( 0, 0, 0 ), [ 1, 1, 1, 0, 0, 0 ] ) ]
        dev, n = compare.check_uij( f, s, 521, dcutoff = 0.5 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.5Aa)' )

def plot_vdos( plt ):
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), ls in zip( files(), ( 'k-', 'C0-', 'C1--' ),
                               strict = True ):
        tot = 0.0
        Eg = np.linspace( 0, 0.1, 2001 )
        for ax, e in zip( axs, elements, strict = False ):
            E, g = compare.full_vdos( f, e )
            ax.plot( 1e3 * E, g / 1e3, ls, lw = 1 if ls != 'k-' else 0.8,
                     label = lbl )
            tot = tot + fractions[e] * np.interp( Eg, E, g, right = 0.0 )
        axs[-1].plot( 1e3 * Eg, tot / 1e3, ls, lw = 1, label = lbl )
    E, g = read_curves( 'phonondb' )
    for ax, e in zip( axs, elements, strict = False ):
        ax.plot( 1e3 * E, g[e] / 1e3, 'C2:', lw = 1,
                 label = 'phonondb (PBEsol, NIMS)' )
        ax.set_title( e, loc = 'left' )
    axs[-1].plot( 1e3 * E, sum( fractions[e] * g[e] for e in elements )
                  / 1e3, 'C2:', lw = 1, label = 'phonondb' )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 105 )
    plots.save( fig, 'vdos.svg' )

def entropy_file( f, T ):
    cur = { e : compare.full_vdos( f, e ) for e in elements }
    return np.array( [ 3 * sum( fractions[e] * compare.entropy( *cur[e], t )
                                for e in elements ) for t in T ] )

def plot_thermo( plt ):
    # Entropy per mol of Cu2O of the files and of phonondb against
    # NIST-JANAF, and the energy scale each would need at each temperature.
    T, _, S = compare.janaf( janaf_table, tmin = 100, tmax = 1500 )
    E, g = read_curves( 'phonondb' )
    ss = { lbl : entropy_file( f, T ) for lbl, f in files() }
    ss['phonondb (NIMS)'] = np.array( [
        3 * sum( fractions[e] * compare.entropy( E, g[e], t )
                 for e in elements ) for t in T ] )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    for lbl, s in ss.items():
        axs[0].plot( T, s, lw = 1, label = lbl )
        d = ( s - S ) / ( 9 * compare.R )
        axs[1].plot( T, 100 * d, 'o-', ms = 3, lw = 1, label = lbl )
        print( f'{lbl}: S-S(JANAF) [J/(K mol)] and implied change of the '
               'phonon energies at ' + ', '.join(
                   f'{t:g}K {x - y:+.2f} ({100 * z:+.1f}%)'
                   for t, x, y, z in zip( T, s, S, d, strict = True )
                   if t in ( 100, 200, 298.15, 500, 1000 ) ) )
    axs[0].plot( T, S, 'ko', ms = 3, label = 'NIST-JANAF (Cu-019)' )
    axs[0].set_ylabel( 'Entropy [J/(K mol Cu2O)]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 1500 )
    plots.save( fig, 'entropy.svg' )

def hu_numbers():
    # Against Hu and Johnston, per data file of files(): Cv/Cp-1 at their
    # measured points, its mean over each of hu_ranges, S(298.15) (J/(K mol
    # atoms)) and the Debye temperature at 0 K (as NCrystal extends the
    # curves, E^2 below their grid, from Cv/T^3 at 1 K).
    T, cp = hu()
    masks = compare.in_ranges( T, hu_ranges )
    out = {}
    for lbl, f in files():
        d = compare.cv_file( f, T ) / cp - 1
        out[lbl] = { 'rows' : d,
                     'ranges' : [ float( d[k].mean() ) for k in masks ],
                     's298' : float( compare.entropy_file( f, [ 298.15 ] )[0] ),
                     'theta0' : float( compare.debye_from_t3(
                         compare.cv_file( f, [ 1.0 ] )[0] ) ) }
    return out

def plot_hu( plt ):
    # Cv of the curves against the Cp measured by Hu and Johnston (1951),
    # Cv/Cp-1 at their points, and the Debye temperatures of both.
    T, cp = hu()
    Tc = np.linspace( 2, 310, 160 )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( files(), compare.styles(
            [ x for x, _ in files() ] ), strict = True ):
        cv = compare.cv_file( f, Tc )
        axs[0].plot( Tc, cv, label = f'Cv, {lbl}', **st )
        axs[1].plot( T, 100 * ( compare.cv_file( f, T ) / cp - 1 ),
                     marker = 'o', ms = 2.5, **st )
        axs[2].plot( Tc, compare.debye_from_cv( Tc, cv ), **st )
    meas = compare.measured( 'Hu and Johnston 1951' )
    axs[0].plot( T, cp, 'ko', ms = 3, label = f'Cp, {meas}' )
    axs[2].plot( T, compare.debye_from_cv( T, cp ), 'ko', ms = 3 )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_ylim( 0, None )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[2].set_ylabel( 'Debye temperature [K]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 310 )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'hu.svg' )
    Ts, _, Ss = produce.hu_smoothed()
    s298 = float( Ss[ list( Ts ).index( 298.16 ) ] )
    print( f'Hu and Johnston: S(298.16) {s298:.3f} J/(K mol atoms) ='
           f' {3 * s298:.2f} J/(K mol Cu2O), Debye temperatures of the'
           ' points: ' + ' '.join( f'{t:g}K {x:.0f}' for t, x in zip(
               T, compare.debye_from_cv( T, cp ), strict = True )
               if t < 40 or t > 290 ) )
    J = compare.janaf( janaf_table, tmin = 100, tmax = 300 )
    for t in ( 100, 200, 298.15 ):
        i = list( J[0] ).index( t )
        j = int( np.argmin( abs( Ts - t ) ) )
        print( f'  NIST-JANAF / Hu - 1 at {t:g}K: Cp'
               f' {J[1][i] / ( 3 * produce.hu_smoothed()[1][j] ) - 1:+.2%},'
               f' S {J[2][i] / ( 3 * Ss[j] ) - 1:+.2%}' )
    for lbl, d in hu_numbers().items():
        print( f'{lbl}: theta0 {d["theta0"]:.1f} K, mean Cv/Cp-1 ' + ', '.join(
            f'{lo}-{hi}K {100 * x:+.1f}%' for ( lo, hi ), x in zip(
                hu_ranges, d['ranges'], strict = True ) )
               + f', S(298.15) {d["s298"]:.3f} ({d["s298"] / s298 - 1:+.1%})' )
        print( '  points: ' + ' '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, d['rows'],
                                                       strict = True )
            if t < 60 ) )

def plot_cv():
    _, dev = compare.plot_cv( files(), janaf_table, 1500, natoms = 3 )
    for lbl, x in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 298.15, 300, 400, 500K:',
               ' '.join( f'{v:+.3f}' for v in x[:6] ) )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 1500, 60 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ( lbl, f ), ls in zip( files(), ( '--', '-', ':' ), strict = True ):
        m = [ msd_at( f, t ) for t in T ]
        for ax, e in zip( axs, elements, strict = True ):
            ax.plot( T, [ v[e] for v in m ], ls, lw = 1, label = lbl )
        m = msd_at( f, 293.15 )
        print( f'{lbl}: msd at 293.15K ' + ', '.join(
            f'{e} {m[e]:.4f} ({m[e] / kirfel_ueq[e]:.2f} x Kirfel)'
            for e in elements ) )
    ph = phonopy_results()
    for ax, e in zip( axs, elements, strict = True ):
        for key, mk in ( ( 'phonondb', 'ks' ), ( 'mp', 'k^' ) ):
            ax.plot( [ 293 ], [ ph[key]['elements'][e]['msd'] ], mk, ms = 4,
                     label = f'{key} (phonopy)' )
        ax.plot( [ 293 ], [ kirfel_ueq[e] ], 'ro', ms = 4,
                 label = 'Ueq, Kirfel and Eichhorn 1990' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1500 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Total cross sections of the old and proposed file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1540 )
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

def tensor( u ):
    return np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                       [ u[4], u[5], u[2] ] ] )

def kirfel():
    # {element: uij} of Kirfel and Eichhorn 1990 (COD 9007497), the tensors
    # checked to be positive definite and their Ueq against kirfel_ueq.
    lines = ( matutils.subdir( 'input' ) / 'cod_9007497.cif'
              ).read_text().splitlines()
    i = lines.index( '_atom_site_aniso_label' )
    cols = []
    while lines[i].startswith( '_' ):
        cols.append( lines[i].removeprefix( '_atom_site_aniso_' ) )
        i += 1
    out = {}
    while i < len( lines ) and lines[i].strip() and lines[i] != 'loop_':
        v = dict( zip( cols, lines[i].split(), strict = True ) )
        u = [ float( v[f'U_{c}'] ) for c in ( '11', '22', '33', '12', '13',
                                               '23' ) ]
        assert np.linalg.eigvalsh( tensor( u ) ).min() > 0
        assert abs( sum( u[:3] ) / 3 - kirfel_ueq[v['label']] ) < 1e-6
        out[v['label']] = u
        i += 1
    return out

def thermo_numbers():
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE, positive where the measured entropy is lower), per data file,
    # at the temperatures of NIST-JANAF (per mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1500 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 3 ) - 1,
                          ( compare.entropy_file( f, T ) - S / 3 )
                          / ( 3 * compare.R ) )
                        for _, f in files()[1:] ]

def validation():
    T, ( ( c, s ), ( cu, su ) ) = thermo_numbers()
    hn = list( hu_numbers().values() )
    def hr( i ):
        return ', '.join( spct( x ) for x in hn[i]['ranges'][:4] )
    Ts, _, Ss = produce.hu_smoothed()
    sj = float( compare.janaf( janaf_table, tmin = 298.15, tmax = 298.15 )[2][0]
                ) / ( 3 * float( Ss[ list( Ts ).index( 298.16 ) ] ) )
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 500, 1000,
                                       1500 ) }
    # The heat capacity plot ends where Cp exceeds the harmonic Cv of both
    # data files by more than they differ.
    xmax = next( t for t, x, y in zip( T, c, cu, strict = True )
                 if min( -x, -y ) > abs( x - y ) )
    f, fu = ( f for _, f in files()[1:] )
    m, mu = msd_at( f, 293 ), msd_at( fu, 293 )
    k = kirfel()
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    ce = elastic( phonons.load_mp( matutils.subdir( 'input' )
                                   / 'mp-361_force_constants.json.xz' ) )
    reason = (
        'VDOS curves of the force constants of the Materials Project'
        f' (mp-361) from which those of {fn} were made, without the'
        ' scaling of the energies below 40 meV. Its mean squared'
        f' displacements at 293 K, {mu["Cu"]:.4f} (Cu) and {mu["O"]:.4f}'
        f' Aa^2 (O), are {rel( mu["Cu"], kirfel_ueq["Cu"] )} and'
        f' {rel( mu["O"], kirfel_ueq["O"] )} from the Ueq measured by Kirfel'
        f' and Eichhorn 1990 ({fn}: {rel( m["Cu"], kirfel_ueq["Cu"] )} and'
        f' {rel( m["O"], kirfel_ueq["O"] )}), and the entropy of NIST-JANAF'
        f' implies phonon energies {pct( su[at[298.15]] )} above its own at'
        ' 298.15 K. The elastic constant C44 of the force constants,'
        f' {ce["C44"]:.1f} GPa, is far below the {hallberg["C44"]:g} GPa'
        ' measured by Hallberg and Hanson 1970: the transverse acoustic'
        ' modes are too soft.' )
    cp_comment = (
        'NIST-JANAF table Cu-019 (Cu2O, an evaluation of calorimetry). The'
        f' harmonic Cv of {fn} is {spct( c[at[100]] )},'
        f' {spct( c[at[200]] )} and {spct( c[at[298.15]] )} from Cp at 100,'
        ' 200 and 298.15 K, that of the unscaled Materials Project curves'
        f' {spct( cu[at[100]] )}, {spct( cu[at[200]] )} and'
        f' {spct( cu[at[298.15]] )}. From {xmax:g} K Cp exceeds the'
        ' harmonic Cv of both by more than they differ (by thermal'
        f' expansion and anharmonicity), so the plot ends at {xmax:g} K.'
        ' Hu and Johnston 1951 measured Cp by adiabatic calorimetry from 15'
        ' to 300 K (59 points, not used in the scaling). On average from 14'
        ' to 20, 20 to 30, 30 to 50 and 50 to 100 K the harmonic Cv of'
        f' {fn} is {hr( 1 )} from their Cp, that of the unscaled curves'
        f' {hr( 2 )} and that of NCrystal 4.4.6 {hr( 0 )}. Cp - Cv is small'
        ' below 100 K (it goes as the square of the expansion coefficient,'
        ' whatever its sign), so the unscaled and old curves have far too'
        ' many low energy modes, while the scaled ones are within 5% (from'
        ' 8% below at 14.7 K to 5% above at 26 to 31 K). The entropy of Hu'
        ' and Johnston at 298.16 K, 93.9(3) J/(K mol Cu2O), is'
        f' {pct( 1 / sj - 1 )} above NIST-JANAF, against which the curves'
        ' were scaled.' )
    s_comment = (
        f'NIST-JANAF table Cu-019 (Cu2O). The phonon energies of {fn} below'
        ' 40 meV are scaled so that its entropy matches NIST-JANAF at 298.15'
        ' K. The entropy then implies phonon energies'
        f' {spct( s[at[100]] )}, {spct( s[at[500]] )} and'
        f' {spct( s[at[1000]] )} from those of {fn} at 100, 500 and 1000 K,'
        f' and {spct( su[at[100]] )}, {spct( su[at[298.15]] )} and'
        f' {spct( su[at[500]] )} from those of the unscaled Materials'
        ' Project curves at 100, 298.15 and 500 K.' )
    def msd_comment( el ):
        return (
            f'Ueq of {el} from the anisotropic displacements of Kirfel and'
            ' Eichhorn 1990 (synchrotron X-ray diffraction on a single'
            ' crystal at room temperature, taken as 293 K, uncertainties not'
            f' in the CIF): {kirfel_ueq[el]:.4f} Aa^2. {fn} gives'
            f' {m[el]:.4f} Aa^2 at 293 K ({rel( m[el], kirfel_ueq[el] )}),'
            f' the unscaled Materials Project curves {mu[el]:.4f} Aa^2'
            f' ({rel( mu[el], kirfel_ueq[el] )}).' )
    u = k['Cu']
    uf = np.asarray( produce.uij_cu() ) * m['Cu'] / produce.uij_cu()[0]
    ax = lambda x: ( x[0] + 2 * x[3], x[0] - x[3] ) # noqa: E731
    an = lambda x: matutils.anisotropy( # noqa: E731
        np.linalg.eigvalsh( tensor( x ) ) )
    uij_comment = (
        'Kirfel and Eichhorn 1990 (synchrotron X-ray diffraction on a'
        ' single crystal at room temperature, taken as 293 K, uncertainties'
        ' not in the CIF). The curves have the shape of the uij of Cu in'
        f' {fn}, scaled to the mean squared displacement of its phonon'
        f' spectrum. At 293 K they give U11 and U12 of {uf[0]:.4f} and'
        f' {uf[3]:.4f} Aa^2, measured {u[0]:.4f} and {u[3]:.4f} Aa^2'
        ' (U22 = U33 = U11, U13 = U23 = U12 by symmetry): displacements'
        f' of {ax( uf )[0]:.4f} Aa^2 along the O-Cu-O axis [111] and'
        f' {ax( uf )[1]:.4f} Aa^2 across, measured {ax( u )[0]:.4f} and'
        f' {ax( u )[1]:.4f} Aa^2. The anisotropy (largest minus smallest'
        f' principal value, over their mean) is {an( uf ):.2f} in the curves'
        f' and {an( u ):.2f} measured.' )
    vdos_comment = (
        'The measured elastic constants of Cu2O (Hallberg and Hanson 1970,'
        ' as quoted by Gupta et al. 2014) are C11, C12 and C44 of'
        f' {hallberg["C11"]:g}, {hallberg["C12"]:g} and'
        f' {hallberg["C44"]:g} GPa, those of the force constants of the'
        f' Materials Project {ce["C11"]:.0f}, {ce["C12"]:.0f} and'
        f' {ce["C44"]:.1f} GPa (from the acoustic slopes): with C44'
        ' too small, the transverse acoustic modes are too soft, and the'
        f' energies of {fn} below 40 meV are scaled up.' )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 1500

[[plot.data]]
literature = "kirfel1990_cu2o_{el.lower()}"
element = "{el}"

''' for el in elements )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# of NIST-JANAF and the displacements of Cu and O from synchrotron X-ray
# diffraction on a single crystal.

[[datafile]]
file = "{fn_unscaled}"
label = "Materials Project, not scaled"
reason = {q( reason )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 10
xmax = {xmax:g}

[[plot.data]]
literature = "janaf_cu019_cu2o"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "hu1951_cu2o"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1500

[[plot.data]]
literature = "janaf_cu019_cu2o_entropy"
divide_by = 3
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "uij"
title = "anisotropic displacements of Cu"
cfg = [""]
comment = {q( uij_comment )}
xmin = 5
xmax = 1500

[[plot.data]]
literature = "kirfel1990_cu2o_uij_cu"

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
comment = {q( vdos_comment )}
no_data_reason = {q( 'The measured phonon spectra of Cu2O (Gupta et al. 2014,'
                     ' Saunders et al. 2022, inelastic neutron scattering)'
                     ' are given only as figures, and are not among the'
                     ' data used.' )}
'''

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and Kirfel and Eichhorn 1990, and the data file with the unscaled
    # curves of the Materials Project.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_unscaled )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table Cu-019 (copper oxide, Cu2O)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1500 )
    origin = ( ' of crystalline Cu2O per mol of Cu2O, from 100 to 1500 K,'
               ' from table Cu-019 of NIST-JANAF (melting point 1517 K). An'
               ' evaluation of calorimetry, so shown as calculated.' )
    compare.export_literature(
        'janaf_cu019_cu2o', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_cu019_cu2o_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    T, cp = hu()
    compare.export_literature(
        'hu1951_cu2o', ref( [ 'J.-H.Hu', 'H.L.Johnston' ], 'Low temperature'
                            ' heat capacities of inorganic solids. IX. Heat'
                            ' capacity and thermodynamic properties of'
                            ' cuprous oxide from 14 to 300 K', 'Journal of'
                            ' the American Chemical Society 73 (1951)'
                            ' 4550-4551', 1951, '10.1021/ja01154a017' ),
        'Heat capacity Cp of Cu2O per mol of Cu2O, all 59 points measured by'
        ' adiabatic calorimetry from 14.72 to 299.64 K (Table I of the'
        ' publication, in calories, converted with the defined calorie of'
        ' 4.1840 J, as the publication does not state it). Sample of 112.282'
        ' g of powder, 99.80% Cu2O. No uncertainty of Cp is printed.',
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : ( 3 * cp ).round( 4 )
                             .tolist() } ] )
    kref = ref( [ 'A.Kirfel', 'K.Eichhorn' ], 'Accurate structure analysis'
                ' with synchrotron radiation. The electron density in Al2O3'
                ' and Cu2O', 'Acta Crystallographica A46 (1990) 271-284',
                1990, '10.1107/S0108767389012596' )
    how = ( ' from the refinement of synchrotron X-ray diffraction on a'
            ' single crystal at room temperature (taken as 293 K), as given'
            ' in COD entry 9007497 (without uncertainties).' )
    for el, u in kirfel().items():
        compare.export_literature(
            f'kirfel1990_cu2o_{el.lower()}', kref, 'Mean squared'
            f' displacement (Ueq, the mean of U11, U22 and U33) of {el} in'
            ' Cu2O' + how, 'msd', [ { 'temperatures_K' : [ 293.0 ],
                                      'msd_AA2' : [ round( sum( u[:3] ) / 3,
                                                           5 ) ] } ] )
    u = kirfel()['Cu']
    compare.export_literature(
        'kirfel1990_cu2o_uij_cu', kref, 'Anisotropic displacements U11 and'
        ' U12 of Cu in Cu2O (U22 = U33 = U11 and U13 = U23 = U12 by'
        ' symmetry), in the setting Pn-3m (origin choice 1) of the'
        ' publication,' + how, 'uij',
        [ { 'site' : 'Cu', 'position' : [ 0.25, 0.25, 0.25 ],
            'component' : n, 'temperatures_K' : [ 293.0 ],
            'uij_AA2' : [ x ] } for n, x in ( ( 'U11', u[0] ),
                                               ( 'U12', u[3] ) ) ] )

def summary():
    for lbl, f in files():
        info = NC.createInfo( f'{f};temp=293.15K' )
        print( f'{lbl}: density {info.density:.4f} g/cm3' )
        for e in elements:
            E, g = compare.full_vdos( f, e )
            print( f'  {e}: mean energy {1e3 * np.trapezoid( E * g, E ):.2f}'
                   ' meV' )
    for key, d in phonopy_results().items():
        print( f'{key}: a={d["a"]:.4f}Aa, mesh {d["mesh"]}, '
               f'{d["n_imaginary"]} imaginary frequencies' )
        for e, v in d['elements'].items():
            print( f'  {e}: msd at 293K {v["msd"]:.5f} Aa^2, mean energy '
                   f'{1e3 * v["mean_energy"]:.2f} meV' )
        for lbl, s in d['sites'].items():
            an = matutils.anisotropy( [ v['U'] for v in s['axes'] ] )
            print( f'  {lbl}: uij {[ round( x, 5 ) for x in s["uij"] ]}, '
                   f'anisotropy {an:.3f}' )
    u = [ .019 - .00084 * 2, .019 + .00084 ]
    print( f'Kirfel and Eichhorn, Cu: msd along [111] {u[0]:.4f}, '
           f'perpendicular {u[1]:.4f}, anisotropy '
           f'{matutils.anisotropy( [ u[0], u[1], u[1] ] ):.3f}' )

def taper_check():
    # Scale factor and msd at 293K with other energies of the taper of
    # phonons.warp in produce (the default 20 to 40 meV).
    e = ( produce.e1, produce.e2 )
    for produce.e1, produce.e2 in ( ( .015, .030 ), e, ( .025, .050 ) ):
        s = produce.scale()
        m = produce.msd( produce.with_curves( produce.composer( '' ), s ) )
        print( f'taper {1e3 * produce.e1:g}-{1e3 * produce.e2:g} meV: scale '
               f'{s:.3f}, msd at 293K Cu {m["Cu"]:.4f}, O {m["O"]:.4f}' )
    produce.e1, produce.e2 = e

def elastic( ph ):
    # Elastic constants (GPa) of a cubic calculation from the acoustic slopes
    # at q=0.002/Aa along [100] and [110] (the three modes of smallest
    # |frequency|, classified by the direction of the mass-weighted mean
    # displacement). C' is (C11-C12)/2, C44 from both directions.
    cell, m = ph.primitive.cell, ph.primitive.masses
    rho = m.sum() * 1.66053907e-27 / ( abs( np.linalg.det( cell ) ) * 1e-30 )
    h = np.sqrt( .5 )
    dirs = ( ( ( 1, 0, 0 ), ( ( 'C44', ( 0, 1, 0 ) ), ( 'C44', ( 0, 0, 1 ) ),
                              ( 'C11', ( 1, 0, 0 ) ) ) ),
             ( ( h, h, 0 ), ( ( "C'", ( h, -h, 0 ) ),
                              ( 'C44 [110]', ( 0, 0, 1 ) ),
                              ( 'CL [110]', ( h, h, 0 ) ) ) ) )
    out = {}
    for d, pols in dirs:
        ph.run_qpoints( [ cell @ ( 0.002 * np.asarray( d ) ) ],
                        with_eigenvectors = True )
        f, ev = ph.qpoints.frequencies[0], ph.qpoints.eigenvectors[0]
        for b in np.argsort( np.abs( f ) )[:3]:
            u = ( np.sqrt( m )[:, None] * ev[:, b].reshape( -1, 3 ) ).sum( 0 )
            k = max( pols, key = lambda p: abs( np.dot( u, p[1] ) ) )[0]
            out[k] = rho * ( f[b] * 1e12 / ( 0.002 * 1e10 ) )**2 / 1e9
    out['C12'] = out['C11'] - 2 * out["C'"]
    return out

def elastic_check():
    inp = matutils.subdir( 'input' )
    print( 'Hallberg and Hanson 1970 (Gupta et al. 2014, Table I): '
           + ', '.join( f'{k} {v} GPa' for k, v in hallberg.items() ) )
    for lbl, ph in ( ( 'phonondb', phonons.load(
            inp / 'phonondb_mp-361_phonopy_params.yaml.xz' ) ),
                     ( 'Materials Project', phonons.load_mp(
            inp / 'mp-361_force_constants.json.xz' ) ) ):
        c = elastic( ph )
        print( f'{lbl}: ' + ', '.join( f'{k} {v:.1f} GPa'
                                       for k, v in sorted( c.items() ) ) )

def main():
    plt = plots.plt()
    plot_structures( plt )
    check_uij()
    plot_vdos( plt )
    plot_thermo( plt )
    plot_cv()
    plot_hu( plt )
    plot_msd( plt )
    plot_xs( plt )
    datalib()
    summary()
    taper_check()
    elastic_check()

if __name__ == '__main__':
    main()
