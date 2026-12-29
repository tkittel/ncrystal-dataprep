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
# with and without uij (also with the measured uij of Wright et al. 1988),
# VDOS curves (of the file, of phonondb and of the Materials Project), msd
# against the measured displacements (100K and ambient), heat capacity
# against NIST-JANAF, and total cross sections of the old and new file.
# Also a check of the uij orientation with independent structure factors,
# and the files for ncrystal-datalib: validation plots, the data of
# NIST-JANAF and of Wright et al. 1988 and the phonondb variant.

import json

import NCrystal as NC
import numpy as np
from phonons import cell
from produce import fn, fn_phonondb, site_list

from ncdataprep import compare, matutils, plots

mpid = 15951
janaf_table = 'Be-019'
elements = ( 'Be', 'F' )
fractions = { 'Be' : 1 / 3, 'F' : 2 / 3 }
# Ueq (Aa^2) of Ghalsasi and Ghalsasi 2011 (single crystal X-ray, 100K) and
# of Table I of Wright et al. 1988 (neutron powder, ambient temperature
# taken as 293K, computed from the uij below):
measured = ( ( 'COD 4324085 (Ghalsasi 2011, X-ray)', 100,
               { 'Be' : 0.0173, 'F' : 0.0263 } ),
             ( 'Wright 1988 (neutron, ambient)', 293,
               { 'Be' : 0.0121, 'F' : 0.0224 } ) )
# uij (Aa^2) of Table I of Wright et al. 1988, in P3_221 with Be at (x,0,0),
# moved to the setting of the file (z to 1/3-z, which negates U13 and U23).
# Be: U12=U22/2, U13=U23/2 (the table swaps these labels). F: the printed
# U13 and U23 (+0.0058, +0.0088) have the wrong sign (the O of SiO2 in the
# same table, phonondb and COD 4324085 all give the opposite), so they are
# used as printed here. Both F variants are compared.
wright = { 'Be' : [ 0.0153, 0.0121, 0.0079, 0.0121 / 2, 0.0007 / 2, 0.0007 ],
           'F' : [ 0.0328, 0.0256, 0.0159, 0.0199, 0.0058, 0.0088 ] }
wright_cell = ( 4.7329, 5.1788 )
OLD = compare.old( 'phonondb 2018 + OCLIMAX (kept)' )
ALT = compare.candidate( 'phonondb (PBEsol, current)' )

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

def with_uij( uij = None ):
    # The new file with other uij ({element: uij}, or none: isotropic).
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = 152 )
    c.set_atomsites( [ ( el, *p, *( [ uij[el] ] if uij else [] ) )
                       for el, *p in site_list( with_uij = False ) ] )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def cart( u, a, c ):
    # Cartesian uij (CIF convention u) of the hexagonal cell a, c.
    A = np.array( [ [ a, -a / 2, 0 ], [ 0, a * 3**0.5 / 2, 0 ], [ 0, 0, c ] ] )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    return A @ N @ U @ N @ A.T

def compare_wright():
    # Ueq, principal msd and the angles between the principal axes of the
    # uij of Wright et al. and of the file (phonondb).
    ph = { el : u for el, *_, u in site_list() }
    for el in elements:
        w = np.linalg.eigh( cart( wright[el], *wright_cell ) )
        p = np.linalg.eigh( cart( ph[el], cell['a'], cell['c'] ) )
        ang = [ np.degrees( np.arccos( min( 1.0, abs( w[1][:, i]
                                                      @ p[1][:, i] ) ) ) )
                for i in range( 3 ) ]
        print( f'{el}: Ueq Wright {w[0].mean():.4f} Aa^2, principal msd '
               f'{" ".join( f"{x:.4f}" for x in w[0] )} (anisotropy '
               f'{matutils.anisotropy( w[0] ):.2f}), file '
               f'{" ".join( f"{x:.4f}" for x in p[0] )} (anisotropy '
               f'{matutils.anisotropy( p[0] ):.2f}), axes '
               f'{" ".join( f"{x:.0f}" for x in ang )} degrees apart' )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    structs = [ ( 'new file', new, '-' ),
                ( 'old file', load( inp / fn, ';comp=bragg' ), '--' ),
                ( 'COD 4324085 (Ghalsasi and Ghalsasi 2011, 100K)',
                  cif( 'cod_4324085.cif' ), ':' ),
                ( 'COD 1537223 (Lacks and Gordon 1993, calculated)',
                  cif( 'cod_1537223.cif' ), '-.' ),
                ( 'mp-15951 (DFT)', cif( 'mp-15951.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 2601 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[2][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i != 2:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to COD '
                   f'4324085 {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'BeF2 at 293.15 K, structures compared '
                      '(dynamics of the new file)' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to COD 4324085 [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )

def plot_uij( plt ):
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    flip = { 'Be' : wright['Be'], 'F' : wright['F'][:4]
             + [ -x for x in wright['F'][4:] ] }
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'new file (uij of phonondb)' )
    for i, ( lbl, u ) in enumerate( (
            ( 'no uij (isotropic)', None ),
            ( 'uij of Wright 1988 (F U13, U23 sign corrected)', wright ),
            ( 'uij of Wright 1988 (F U13, U23 as printed)', flip ) ) ):
        xs = with_uij( u ).scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, lw = 1, color = f'C{i + 1}', label = lbl )
        axs[1].plot( wl, xs - ref, lw = 1, color = f'C{i + 1}' )
        print( f'Bragg cross section with {lbl}: mean |difference| to the '
               f'new file {np.abs( xs - ref ).mean() / ref.mean():.2%}'
               ' (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'BeF2 at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # listed sites and uij (operations of P3_121 of spglib, hall number 441),
    # also with the off-diagonal uij of F negated (to show that the check is
    # sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, tuple( p[:3] ), p[3] ) for el, *p in site_list() ]
    flip = [ ( el, p, u[:3] + [ -v for v in u[3:] ] if el == 'F' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of F negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 441, dcutoff = 0.6 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.6Aa)' )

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
                 'current version)' )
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
    axs[-1].set_xlim( 0, 130 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 800, 80 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f
            in zip( ( OLD, ALT ), [ f for _, f in files()[1:] ],
                    strict = True ) }
    ph = phonondb()['elements']
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), st in zip( msd.items(), compare.styles( msd ),
                                   strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl, **st )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'x', color = 'C0', ms = 5,
                 label = 'phonondb (phonopy)' )
        for ( lbl, t, d ), mk in zip( measured, 'os', strict = True ):
            ax.plot( [ t ], [ d[e] ], mk, color = 'k', mfc = 'none', ms = 5,
                     label = compare.measured( f'{lbl}, Ueq' ) )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 800 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_cv():
    _, dev = compare.plot_cv( files()[1:], janaf_table, 500, natoms = 3,
                                tmax = 499 )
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

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def bragg_wright():
    # Mean |difference| of the Bragg cross sections (0.5-7Aa, 293.15K) with
    # the uij of Wright et al. 1988 from those of the data file, with the
    # signs of U13 and U23 of F reversed and as printed.
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    flip = { 'Be' : wright['Be'], 'F' : wright['F'][:4]
             + [ -x for x in wright['F'][4:] ] }
    return [ np.abs( with_uij( u ).scatter.xsect( wl = wl ) - ref ).mean()
             / ref.mean() for u in ( wright, flip ) ]

def signed( xs ):
    # Relative differences as percentages with signs, in a list in words.
    t = [ f'{round( 100 * x, 1 ) + 0.0:+.1f}%' for x in xs ]
    return ', '.join( t[:-1] ) + ' and ' + t[-1]

def ueq( u, a, c ):
    # Ueq (a third of the trace of the cartesian tensor) of uij u.
    return float( np.trace( cart( u, a, c ) ) / 3 )

def file_uij( f, el, t ):
    # The uij of the site of element el at its listed position, as NCrystal
    # makes them at temperature t: the shape of the file scaled to the msd
    # of the element.
    u = next( p[3] for e, *p in site_list() if e == el )
    return np.asarray( u ) * msd_at( f, t )[el] / ueq( u, cell['a'],
                                                       cell['c'] )

def thermo_numbers():
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE, positive where the measured entropy is lower), per data file,
    # at the temperatures of NIST-JANAF from 100K up to the transition at
    # 500K (per mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 499 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 3 ) - 1,
                          ( compare.entropy_file( f, T ) - S / 3 )
                          / ( 3 * compare.R ) ) for _, f in files()[1:] ]

# The components of the uij of Wright et al. 1988 shown: for Be (site
# symmetry 2, along a) U12 = U22/2 and U13 = U23/2, for F U13 and U23 are
# left out (their printed signs are wrong, see wright).
wright_shown = { 'Be' : ( 'U11', 'U22', 'U33', 'U23' ),
                 'F' : ( 'U11', 'U22', 'U33', 'U12' ) }
components = ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' )

def validation():
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 400 ) }
    f, fpd = ( f for _, f in files()[1:] )
    m, mpd = msd_at( f, 293 ), msd_at( fpd, 293 )
    w = { el : ueq( wright[el], *wright_cell ) for el in elements }
    x100 = { el : measured[0][2][el] / msd_at( f, 100 )[el]
             for el in elements }
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    sign = lambda x: 'above' if x > 0 else 'below' # noqa: E731
    upto = at[298.15] + 1
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-15951, with Born charges) from which the curves of'
        f' {fn} were made. Its mean squared displacements at 293 K,'
        f' {mpd["Be"]:.4f} (Be) and {mpd["F"]:.4f} Aa^2 (F), are'
        f' {rel( mpd["Be"], w["Be"] )} and {rel( mpd["F"], w["F"] )} from the'
        ' Ueq measured by neutron diffraction (Wright et al. 1988,'
        f' {fn}: {rel( m["Be"], w["Be"] )} and {rel( m["F"], w["F"] )}). The'
        ' entropy of NIST-JANAF at 298.15 K implies phonon energies'
        f' {pct( spd[at[298.15]] )} {sign( spd[at[298.15]] )} its own ({fn}:'
        f' {pct( s[at[298.15]] )} {sign( s[at[298.15]] )}).' )
    cp_comment = (
        'NIST-JANAF table Be-019 (an evaluation, with Cp up to 300 K from the'
        ' adiabatic calorimetry of Taylor and Gardner from 8 to 300 K on'
        f' quartz-type crystals). The harmonic Cv of {fn} is'
        f' {100 * c[at[100]]:+.1f}%, {100 * c[at[200]]:+.1f}% and'
        f' {100 * c[at[298.15]]:+.1f}% from Cp at 100, 200 and 298.15 K, that'
        f' of phonondb {100 * cpd[at[100]]:+.1f}%, {100 * cpd[at[200]]:+.1f}%'
        f' and {100 * cpd[at[298.15]]:+.1f}%. The two differ by at most'
        f' {pct( abs( c[:upto] - cpd[:upto] ).max() )} there, less than Cp'
        ' exceeds the harmonic Cv at 298.15 K (by thermal expansion and'
        ' anharmonicity), so the plot ends at 300 K.' )
    ks = ( at[100], at[298.15], at[400] )
    s_comment = (
        'NIST-JANAF table Be-019, up to the transition to the high-quartz'
        ' form at 500 K. The entropy implies phonon energies which differ'
        f' from those of {fn} by {signed( s[k] for k in ks )} at 100, 298.15'
        f' and 400 K (phonondb {signed( spd[k] for k in ks )}), positive'
        ' where the measured entropy is lower.' )
    msd_comment = { el : (
        f'Ueq of {el} from the anisotropic displacements of Wright et al.'
        ' 1988 (Rietveld refinement of neutron powder diffraction at ambient'
        f' temperature, taken as 293 K): {w[el]:.4f} Aa^2. {fn} gives'
        f' {m[el]:.4f} Aa^2 at 293 K ({rel( m[el], w[el] )}), phonondb'
        f' {mpd[el]:.4f} Aa^2 ({rel( mpd[el], w[el] )}). Not shown: the Ueq'
        ' of the single crystal X-ray refinement at 100 K of Ghalsasi and'
        f' Ghalsasi 2011 (COD 4324085), {measured[0][2][el]:.4f} Aa^2,'
        f' {x100[el]:.1f} times the msd of {fn} at 100 K and above the'
        ' neutron value at ambient temperature, so not thermal'
        ' displacements.' ) for el in elements }
    def uij_comment( el ):
        idx = [ components.index( k ) for k in wright_shown[el] ]
        uf = file_uij( f, el, 293 )
        an = lambda x: matutils.anisotropy( # noqa: E731
            np.linalg.eigvalsh( cart( x, cell['a'], cell['c'] ) ) )
        names = ', '.join( wright_shown[el][:-1] ) + ' and ' \
            + wright_shown[el][-1]
        text = ( 'Wright et al. 1988 (neutron powder, ambient temperature,'
                 ' taken as 293 K), moved to the setting of the data file.'
                 f' The curves have the shape of the uij of {el} in {fn},'
                 ' scaled to the mean squared displacement of its phonon'
                 f' spectrum. At 293 K they give {names} of ' + ', '.join(
                     f'{uf[i]:.4f}' for i in idx ) + ' Aa^2, measured '
                 + ', '.join( f'{wright[el][i]:.4f}' for i in idx )
                 + ' Aa^2' )
        if el == 'Be':
            text += ' (U12 = U22/2 and U13 = U23/2 by symmetry)'
        else:
            text += ( '. The printed U13 and U23 are left out: their signs'
                      ' are opposite to those of the O of SiO2 in the same'
                      ' table and of the X-ray refinement at 100 K. With the'
                      ' signs reversed they are'
                      f' {wright[el][4]:.4f} and {wright[el][5]:.4f} Aa^2,'
                      f' against {uf[4]:.4f} and {uf[5]:.4f} Aa^2 of the'
                      ' curves' )
        return ( text + '. The anisotropy (largest minus smallest principal'
                 ' value, over their mean) is'
                 f' {an( uf ):.2f} in the curves and {an( wright[el] ):.2f}'
                 ' measured' + ( ' (with the signs of U13 and U23 reversed).'
                                 if el == 'F' else '.' ) )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment[el] )}
xmin = 5
xmax = 500

[[plot.data]]
literature = "wright1988_bef2_{el.lower()}"
element = "{el}"

''' for el in elements )
    max_reason = ( 'A curve and a measured value for each of the four'
                   ' components shown.' )
    plots_uij = ''.join( f'''\
[[plot]]
kind = "uij"
title = "anisotropic displacements of {el}"
cfg = [""]
comment = {q( uij_comment( el ) )}
xmin = 5
xmax = 500
max_shown = 8
max_shown_reason = {q( max_reason )}

[[plot.data]]
literature = "wright1988_bef2_uij_{el.lower()}"

''' for el in elements )
    return f'''\
# Validation of {fn} against the heat capacity and
# entropy of NIST-JANAF and the displacements of Be and F from neutron
# diffraction on a powder.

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
literature = "janaf_be019_bef2"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 500

[[plot.data]]
literature = "janaf_be019_bef2_entropy"
divide_by = 3
gamma = [0, 0]

{plots_msd}{plots_uij}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of crystalline BeF2 was found."
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and of Wright et al. 1988, and the data file with the phonon spectra
    # of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    jref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
             ' Thermochemical Tables, Fourth Edition, table Be-019'
             ' (beryllium fluoride)', 'publication' : 'Journal of Physical'
             ' and Chemical Reference Data, Monograph 9 (1998)', 'year' : 1998,
             'doi' : '10.18434/T42S31' }
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 499 )
    origin = ( ' of crystalline BeF2 (alpha-quartz type) per mol of BeF2,'
               f' from 100 to {T[-1]:g} K, from table Be-019 of NIST-JANAF'
               ' (up to the transition to the high-quartz form at 500 K). Up'
               ' to 300 K the table follows the adiabatic calorimetry of'
               ' Taylor and Gardner (8 to 300 K). An evaluation, so shown as'
               ' calculated.' )
    compare.export_literature(
        'janaf_be019_bef2', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_be019_bef2_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    wref = { 'authors' : [ 'A.F.Wright', 'A.N.Fitch', 'A.C.Wright' ],
             'title' : 'The preparation and structure of the alpha- and'
             ' beta-quartz polymorphs of beryllium fluoride', 'publication' :
             'Journal of Solid State Chemistry 73 (1988) 298-304',
             'year' : 1988, 'doi' : '10.1016/0022-4596(88)90113-2' }
    how = ( ' from the Rietveld refinement of neutron powder diffraction'
            ' (D1A, ILL) on alpha-BeF2 devitrified from glass, at ambient'
            ' temperature (taken as 293 K), Table I of the publication'
            ' (without its uncertainties).' )
    pos = { el : [ round( x % 1, 5 ) for x in p[:3] ]
            for el, *p in site_list( with_uij = False ) }
    bw = bragg_wright()
    for el in elements:
        e = el.lower()
        compare.export_literature(
            f'wright1988_bef2_{e}', wref, 'Mean squared displacement (Ueq,'
            ' a third of the trace of the cartesian tensor) of'
            f' {el} in alpha-BeF2' + how, 'msd',
            [ { 'temperatures_K' : [ 293.0 ],
                'msd_AA2' : [ round( ueq( wright[el], *wright_cell ),
                                     5 ) ] } ] )
        if el == 'Be':
            note = ( ' The publication gives the setting P3_221: the values'
                     ' are moved to P3_121 of the data file (z to 1/3 - z,'
                     ' which reverses the sign of U23). U12 = U22/2 and U13'
                     ' = U23/2 by symmetry (the table prints them under each'
                     " other's labels)." )
        else:
            note = ( ' The publication gives the setting P3_221: the values'
                     ' are moved to P3_121 of the data file (z to 1/3 - z).'
                     ' U13 and U23 are left out: the signs printed are'
                     ' opposite to those of the O of SiO2 in the same table,'
                     ' of the X-ray refinement of Ghalsasi and Ghalsasi 2011'
                     ' (COD 4324085) and of DFT phonons, and with them the'
                     ' Bragg cross sections differ by'
                     f' {pct( bw[1] )} on average from those of the uij of'
                     f' the data file, against {pct( bw[0] )} with their'
                     ' signs reversed.' )
        compare.export_literature(
            f'wright1988_bef2_uij_{e}', wref, 'Anisotropic displacements'
            f' {", ".join( wright_shown[el] )} of {el} in alpha-BeF2' + how
            + note, 'uij', [ { 'site' : el, 'position' : pos[el],
                               'component' : k, 'temperatures_K' : [ 293.0 ],
                               'uij_AA2' : [ wright[el][components.index(
                                   k )] ] }
                             for k in wright_shown[el] ] )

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
    for lbl, s in d['sites'].items():
        print( f'phonondb, {lbl}: uij anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join( f'{v["U"]:.5f}'
                                             for v in s['axes'] ) )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_uij( plt )
    compare_wright()
    check_uij()
    plot_vdos( plt )
    plot_msd( plt )
    plot_cv()
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
