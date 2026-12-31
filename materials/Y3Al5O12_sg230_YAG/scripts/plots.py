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
# with and without uij, VDOS curves (of the file and of phonondb), msd
# against the measured displacements, and total cross sections of the old
# and new file. Also a check of the uij orientation with independent
# structure factors, and the files for ncrystal-datalib: validation plots,
# the displacements of Dobrzycki et al. 2004 and the phonondb variant.

import json

import NCrystal as NC
import numpy as np
import produce
from phonons import a
from produce import fn, fn_phonondb, site_list

from ncdataprep import compare, matutils, plots

elements = ( 'Y', 'Al', 'O' )
fractions = { 'Y' : 3 / 20, 'Al' : 5 / 20, 'O' : 12 / 20 }
# Ueq (Aa^2) at 293K of Dobrzycki et al. 2004 (COD 4312142, 4312143), per
# element (Al: 2 on 16a, 3 on 24d):
measured = { 'COD 4312142' : { 'Y' : 0.00365, 'Al' : ( 2 * 0.0030 + 3 * 0.0011 )
                               / 5, 'O' : 0.0036 },
             'COD 4312143' : { 'Y' : 0.00514, 'Al' : ( 2 * 0.0042 + 3 * 0.0023 )
                               / 5, 'O' : 0.0048 } }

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

def without_uij():
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = NC.NCMATComposer()
    c.set_cellsg_cubic( a, spacegroup = 230 )
    c.set_atomsites( site_list( with_uij = False ) )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    structs = [ ( 'new file', new, '-' ),
                ( 'old file', load( inp / fn, ';comp=bragg' ), '--' ),
                ( 'COD 2003066 (Nakatsuka et al. 1999)',
                  cif( 'cod_2003066.cif' ), ':' ),
                ( 'COD 4312142 (Dobrzycki et al. 2004, a=11.990)',
                  cif( 'cod_4312142.cif' ), '--' ),
                ( 'COD 4312143 (Dobrzycki et al. 2004, a=12.0003)',
                  cif( 'cod_4312143.cif' ), '--' ),
                ( 'COD 1529037 (Yoder and Keith 1950)',
                  cif( 'cod_1529037.cif' ), '-.' ),
                ( 'mp-3050 (DFT)', cif( 'mp-3050.cif' ), '--' ) ]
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
                   f'2003066 {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'Y3Al5O12 at 293.15 K, structures compared '
                      '(dynamics of the new file)' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to COD 2003066 [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )

def plot_uij( plt ):
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    wl = np.linspace( 0.5, 7.0, 2601 )
    ref = new.scatter.xsect( wl = wl )
    xs = without_uij().scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 4.6 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'new file (uij of phonondb)' )
    axs[0].plot( wl, xs, lw = 1, label = 'no uij (isotropic)' )
    axs[1].plot( wl, xs - ref, lw = 1, color = 'C1' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'Y3Al5O12 at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )
    print( 'Bragg cross section without uij: mean |difference| to the new '
           f'file {np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # listed sites and uij (operations of Ia-3d of spglib, hall number 530),
    # also with the off-diagonal uij of O negated (to show that the check is
    # sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, ( x, y, z ), u ) for el, x, y, z, u in site_list() ]
    flip = [ ( el, p, u[:3] + [ -v for v in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 530, dcutoff = 0.8 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.8Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    n = len( elements )
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.2 * n ), sharex = True,
                             layout = 'constrained' )
    for ax, e in zip( axs, elements, strict = True ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1,
                 label = 'file (phonondb 2018 and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[e] / 1e3, lw = 1, label = 'phonondb (PBEsol, '
                 'retrieved 2026-12-13)' )
        ax.set_title( e, loc = 'left' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 115 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 10, 1500, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in files()[1:] }
    ph = phonondb()['elements']
    fig, axs = plt.subplots( 1, 3, figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), ls in zip( msd.items(), ( '-', ':' ), strict = True ):
            ax.plot( T, [ v[e] for v in m ], ls, lw = 1, label = lbl )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'ks', ms = 4,
                 label = 'phonondb (phonopy)' )
        for ( lbl, d ), mk in zip( measured.items(), ( 'C2o', 'C3^' ),
                                   strict = True ):
            ax.plot( [ 293 ], [ d[e] ], mk, ms = 4, label = f'{lbl} (Ueq)' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1500 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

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

# The two refinements of pure YAG of Dobrzycki et al. 2004 (X-ray, single
# crystals at 293K), by CIF file, with the IDs of their data sets.
refinements = { 'cod_4312142.cif' : 'dobrzycki2004_yag_cod4312142',
                'cod_4312143.cif' : 'dobrzycki2004_yag_cod4312143' }
# The sites of the CIF files (labels) and of the data file (index in
# produce.site_list), and the components of their uij which symmetry leaves
# independent.
cif_sites = { 'Y1' : ( 0, ( 'U11', 'U22', 'U23' ) ),
              'Al1' : ( 1, ( 'U11', 'U12' ) ),
              'Al2' : ( 2, ( 'U11', 'U22' ) ),
              'O1' : ( 3, ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' ) ) }
components = ( 'U11', 'U22', 'U33', 'U12', 'U13', 'U23' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def num( text ):
    # Value and uncertainty (None if not given) of a CIF number, e.g.
    # 0.0031(2).
    v, _, e = text.partition( '(' )
    if not e:
        return float( v ), None
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), float( f'{e.rstrip( ")" )}e-{d}' )

def cif_loop( name, first ):
    # The rows of the loop of a CIF file in input/ which starts with the
    # field first, as dicts of texts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    i = lines.index( first )
    prefix = first.rsplit( '_', 1 )[0] + '_'
    cols = []
    while lines[i].startswith( '_' ):
        cols.append( lines[i].removeprefix( prefix ) )
        i += 1
    rows = []
    while i < len( lines ) and lines[i].strip() and lines[i] != 'loop_':
        rows.append( dict( zip( cols, lines[i].split(), strict = True ) ) )
        i += 1
    return rows

def refinement( name ):
    # {label: (position, Ueq text, {component: text})} of a CIF file.
    pos = { r['label'] : ( [ num( r[f'fract_{c}'] )[0] for c in 'xyz' ],
                           r['U_iso_or_equiv'] )
            for r in cif_loop( name, '_atom_site_label' ) }
    return { r['label'] : ( *pos[r['label']],
                            { c : r[f'U_{c[1:]}'] for c in components } )
             for r in cif_loop( name, '_atom_site_aniso_label' ) }

def tensor( u ):
    return np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                       [ u[4], u[5], u[2] ] ] )

def image( p0, p ):
    # The position of the orbit of p0 (data file, Ia-3d, hall number 530)
    # nearest to p, in [0,1), and the rotation which takes p0 there.
    import spglib
    sym = spglib.get_symmetry_from_database( 530 )
    best = min( ( ( ( R @ p0 + t ) % 1, R ) for R, t in zip(
        sym['rotations'], sym['translations'], strict = True ) ),
        key = lambda x: np.linalg.norm( ( x[0] - p + 0.5 ) % 1 - 0.5 ) )
    return [ round( float( x ), 4 ) % 1 for x in best[0] ], best[1]

def data_sites():
    # For each site of the CIF files: (element, position in the data file
    # nearest that of the CIF files, uij shape of the data file there).
    sl = produce.site_list()
    p = refinement( 'cod_4312143.cif' )
    out = {}
    for lbl, ( i, _ ) in cif_sites.items():
        el, *p0, u = sl[i]
        pos, R = image( np.asarray( p0 ), np.asarray( p[lbl][0] ) )
        U = R @ tensor( u ) @ R.T
        out[lbl] = ( el, pos, [ U[0, 0], U[1, 1], U[2, 2], U[0, 1],
                                U[0, 2], U[1, 2] ] )
    return out

def file_uij( f, el, u, t = 293.0 ):
    # The uij (by component) NCrystal makes from the shape u at temperature
    # t: scaled to the msd of the element (Ueq = msd, cubic cell).
    m = msd_at( f, t )[el]
    return dict( zip( components, np.asarray( u ) * m / ( sum( u[:3] ) / 3 ),
                      strict = True ) )

def zero_point():
    # The lowest msd of Al (at 1K) of the data files.
    return min( msd_at( f, 1 )['Al'] for _, f in files()[1:] )

def al_ueq( r ):
    # Ueq of Al averaged over its sites by multiplicity (16a 2, 24d 3), with
    # its uncertainty, or None if the value of a site is below the
    # zero-point motion.
    ( u1, e1 ), ( u2, e2 ) = ( num( r[lbl][1] ) for lbl in ( 'Al1', 'Al2' ) )
    if min( u1, u2 ) < zero_point():
        return None
    return ( 2 * u1 + 3 * u2 ) / 5, np.hypot( 2 * e1, 3 * e2 ) / 5

def ueqs():
    # {element: {CIF file: (Ueq, uncertainty)}}, without unphysical ones.
    out = { el : {} for el in elements }
    for name in refinements:
        r = refinement( name )
        out['Y'][name] = num( r['Y1'][1] )
        out['O'][name] = num( r['O1'][1] )
        if al_ueq( r ):
            out['Al'][name] = al_ueq( r )
    return out

def cod( name ):
    return 'COD ' + name.removeprefix( 'cod_' ).removesuffix( '.cif' )

def rel( x, y ):
    # x against y, as a signed percentage.
    v = round( 100 * ( x / y - 1 ) )
    return f'{v:+d}%' if v else '0%'

def validation():
    f, fpd = ( f for _, f in files()[1:] )
    m, mpd = msd_at( f, 293 ), msd_at( fpd, 293 )
    ue = ueqs()
    r1, r2 = ( refinement( n ) for n in refinements )
    al1 = r1['Al2'][1]
    spread = [ num( r2[lbl][1] )[0] / num( r1[lbl][1] )[0] - 1
               for lbl in ( 'Y1', 'Al1', 'O1' ) ]
    def meas( el ):
        # (the values as printed in the CIF files, Al as averaged)
        lbl = { 'Y' : 'Y1', 'O' : 'O1' }.get( el )
        return ' and '.join(
            f'{cod( n )} ' + ( refinement( n )[lbl][1] if lbl else
                                f'{u:.5f}({round( 1e5 * e )})' )
            for n, ( u, e ) in ue[el].items() )
    def vs( mm, el ):
        return ' and '.join( rel( mm[el], u ) for u, _ in ue[el].values() )
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-3050, no Born charges) from which the curves of'
        f' {fn} were made. Its mean squared displacements at 293 K are '
        + ', '.join( f'{mpd[el]:.5f} ({el})' for el in elements )
        + ' Aa^2, against ' + ', '.join( f'{m[el]:.5f}' for el in elements )
        + f' of {fn}. Against the Ueq of the refinements of Dobrzycki et al.'
        ' 2004 (COD 4312142 and 4312143) they are ' + ', '.join(
            f'{vs( mpd, el )} ({el})' for el in elements )
        + f', those of {fn} ' + ', '.join(
            f'{vs( m, el )} ({el})' for el in elements )
        + '. Al of COD 4312142 is left out (below the zero-point motion).' )
    intro = ( 'Ueq from the anisotropic displacements of two X-ray'
              ' refinements of single crystals of pure YAG at 293 K'
              ' (Dobrzycki et al. 2004), whose Ueq differ by'
              f' {100 * min( spread ):.0f} to {100 * max( spread ):.0f}%'
              ' (Y, Al on 16a and O)' )
    msd_comment = {
        'Y' : f'{intro}: {meas( "Y" )} Aa^2 for Y.',
        'Al' : ( f'{intro}. The Ueq of Al are averaged over its sites by'
                 f' multiplicity (16a 2, 24d 3): {meas( "Al" )} Aa^2. COD'
                 f' 4312142 is left out, as its Ueq of Al on 24d, {al1}'
                 ' Aa^2, is below the zero-point motion of Al in the phonon'
                 f' spectra ({zero_point():.4f} Aa^2).' ),
        'O' : f'{intro}: {meas( "O" )} Aa^2 for O.' }
    for el in elements:
        msd_comment[el] += (
            f' {fn} gives {m[el]:.5f} Aa^2 at 293 K ({vs( m, el )}),'
            f' phonondb {mpd[el]:.5f} ({vs( mpd, el )}).' )
    sites = data_sites()
    where = { 'Al1' : ' on 16a', 'Al2' : ' on 24d' }
    def uij_text( lbls, comps = None ):
        # The uij of the curves and of the refinements at 293 K.
        cur, mes = [], { n : [] for n in refinements }
        for lbl in lbls:
            el, _, u = sites[lbl]
            fu = file_uij( f, el, u )
            cs = comps or cif_sites[lbl][1]
            at = where.get( lbl, '' )
            cur.append( ', '.join( f'{c} {fu[c]:.4f}' for c in cs )
                        + ' Aa^2' + at )
            for n in refinements:
                if not ( n == 'cod_4312142.cif' and lbl == 'Al2' ):
                    mes[n].append( ', '.join( refinement( n )[lbl][2][c]
                                              for c in cs ) + at )
        return ( 'At 293 K the curves give ' + '; '.join( cur ) + '. '
                 + '. '.join( f'{cod( n )} has ' + '; '.join( v )
                              for n, v in mes.items() if v ) + '.' )
    shape = ( 'The curves have the shape of the uij of the site in'
              f' {fn}, scaled to the mean squared displacement of its phonon'
              ' spectrum.' )
    xray = ( 'X-ray refinements of single crystals of pure YAG at 293 K'
             ' (Dobrzycki et al. 2004).' )
    o_at = ( 'The values are at the position ('
             + ', '.join( f'{x:g}' for x in sites['O1'][1] ) + ') of O, the'
             ' one nearest to that of the refinements.' )
    uij_plots = [
        ( 'Y', 'uij_y', f'{xray} {shape} By symmetry U33 = U22 and U12 ='
          f' U13 = 0. {uij_text( [ "Y1" ] )}', 9 ),
        ( 'Al', 'uij_al', f'{xray} {shape} By symmetry U22 = U33 = U11 and'
          ' U13 = U23 = U12 on 16a (0, 0, 0), and U33 = U22 and no'
          ' off-diagonal components on 24d (3/8, 0, 1/4). Al on 24d of COD'
          ' 4312142 is left out (below the zero-point motion).'
          f' {uij_text( [ "Al1", "Al2" ] )}', 10 ),
        ( 'O, diagonal', 'uij_o', f'{xray} {shape} {o_at}'
          f' {uij_text( [ "O1" ], components[:3] )}', 9 ),
        ( 'O, off-diagonal', 'uij_o_offdiag', f'{xray} {shape} {o_at}'
          f' {uij_text( [ "O1" ], components[3:] )}', 9 ) ]
    def data( suffix, extra = '' ):
        return ''.join( f'[[plot.data]]\nliterature = "{i}_{suffix}"\n'
                        f'{extra}\n' for n, i in refinements.items()
                        if suffix != 'al' or n in ue['Al'] )
    out = f'''\
# Validation of {fn} against the displacements (msd and
# uij) of Y, Al and O from X-ray diffraction on single crystals.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason )}
extra = true

'''
    for el in elements:
        element = f'element = "{el}"\n'
        out += f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment[el] )}
xmin = 5
xmax = 1000

{data( el.lower(), element )}'''
    max_reason = 'A curve for each component and a series for each refinement.'
    for title, suffix, comment, n in uij_plots:
        out += f'''\
[[plot]]
kind = "uij"
title = "anisotropic displacements of {title}"
cfg = [""]
comment = {q( comment )}
xmin = 5
xmax = 1000
max_shown = {n}
max_shown_reason = {q( max_reason )}

{data( suffix )}'''
    return out + '''\
[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of YAG was found."
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the displacements of
    # Dobrzycki et al. 2004 and the data file with the phonon spectra of
    # phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    ref = { 'authors' : [ 'L.Dobrzycki', 'E.Bulska', 'D.A.Pawlak',
                          'Z.Frukacz', 'K.Woźniak' ], 'title' : 'Structure'
            ' of YAG crystals doped/substituted with erbium and ytterbium',
            'publication' : 'Inorganic Chemistry 43 (2004) 7656-7664',
            'year' : 2004, 'doi' : '10.1021/ic049920z' }
    ue = ueqs()
    sites = data_sites()
    for name, ident in refinements.items():
        how = ( ' in pure Y3Al5O12 at 293 K, from X-ray diffraction (Mo Ka)'
                ' on a single crystal, refined with a correction for'
                f' extinction, as given in COD entry'
                f' {cod( name ).removeprefix( "COD " )}.' )
        for el in elements:
            if name not in ue[el]:
                continue
            u, e = ue[el][name]
            what = { 'Y' : 'Y', 'O' : 'O',
                     'Al' : 'Al, averaged over its sites 16a and 24d by'
                     ' multiplicity (2 and 3)' }[el]
            compare.export_literature(
                f'{ident}_{el.lower()}', ref, 'Mean squared displacement'
                f' (Ueq) of {what}' + how, 'msd',
                [ { 'temperatures_K' : [ 293.0 ],
                    'msd_AA2' : [ round( u, 6 ) ],
                    'msd_err_AA2' : [ round( e, 6 ) ] } ] )
        r = refinement( name )
        def series( lbls, comps = None, r = r ):
            out = []
            for lbl in lbls:
                el, pos, _ = sites[lbl]
                for c in comps or cif_sites[lbl][1]:
                    v, e = num( r[lbl][2][c] )
                    out.append( { 'site' : el, 'position' : pos,
                                  'component' : c,
                                  'temperatures_K' : [ 293.0 ],
                                  'uij_AA2' : [ v ],
                                  **( { 'uij_err_AA2' : [ e ] } if e
                                      else {} ) } )
            return out
        al = [ 'Al1' ] + ( [ 'Al2' ] if name in ue['Al'] else [] )
        for suffix, what, s in (
                ( 'uij_y', 'U11, U22 (= U33) and U23 of Y',
                  series( [ 'Y1' ] ) ),
                ( 'uij_al', 'U11 and U12 of Al on 16a' + (
                    ', and U11 and U22 of Al on 24d' if len( al ) > 1 else
                    f' (those of Al on 24d, Ueq {r["Al2"][1]} Aa^2, are'
                    ' below the zero-point motion and left out)' ),
                  series( al ) ),
                ( 'uij_o', 'U11, U22 and U33 of O',
                  series( [ 'O1' ], components[:3] ) ),
                ( 'uij_o_offdiag', 'U12, U13 and U23 of O',
                  series( [ 'O1' ], components[3:] ) ) ):
            compare.export_literature(
                f'{ident}_{suffix}', ref, f'Anisotropic displacements {what}'
                + how + ' The position is that of the site in'
                f' {fn} nearest to that of the refinement.', 'uij', s )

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
    check_uij()
    plot_vdos( plt )
    plot_msd( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
