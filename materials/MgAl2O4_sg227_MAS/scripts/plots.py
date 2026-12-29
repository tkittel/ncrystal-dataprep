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
# with and without uij, VDOS curves (of the file, of phonondb and of the
# Materials Project), msd against the measured displacements, heat capacity
# against NIST-JANAF, and total cross sections of the old and new file.
# Also a check of the uij orientation with independent structure factors,
# and the files for ncrystal-datalib: validation plots, the data of
# NIST-JANAF and of two refinements, and the phonondb variant.

import json

import NCrystal as NC
import numpy as np
from phonons import a
from produce import fn, fn_phonondb, site_list

from ncdataprep import compare, matutils, plots

mpid = 3536
uuid = '3ea18722-a4c2-4189-a560-cef0d58f4d0f'
janaf_table = 'Al-089'
elements = ( 'Mg', 'Al', 'O' )
fractions = { 'Mg' : 1 / 7, 'Al' : 2 / 7, 'O' : 4 / 7 }
# CIF files with the Uiso of the tetrahedral (mostly Mg), octahedral (mostly
# Al) and O sites of Carbonin et al. 2002 (X-ray, single crystal, 298K,
# inversion 0.24) and Peterson et al. 1991 (neutron, powder, 293K, inversion
# 0.32), and their temperatures (K):
refinements = { 'cod_9007115.cif' : 298.15, 'cod_9001364.cif' : 293.0 }

def cif_uiso( name ):
    # {element: Uiso (Aa^2)} of a CIF file in input/: of the tetrahedral site
    # (8a) for Mg, of the octahedral site (16d) for Al, and of O, checked to
    # be the same for both elements on a site of mixed occupancy.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    i = lines.index( '_atom_site_label' )
    cols = []
    while lines[i].startswith( '_' ):
        cols.append( lines[i].removeprefix( '_atom_site_' ) )
        i += 1
    rows = []
    while i < len( lines ) and lines[i].strip() and lines[i] != 'loop_':
        rows.append( dict( zip( cols, lines[i].split(), strict = True ) ) )
        i += 1
    def site( x ):
        u = { r['U_iso_or_equiv'] for r in rows if r['fract_x'] == x }
        assert len( u ) == 1
        return float( u.pop() )
    o = [ float( r['U_iso_or_equiv'] ) for r in rows if r['label'] == 'O' ]
    return { 'Mg' : site( '0.12500' ), 'Al' : site( '0.50000' ),
             'O' : o[0] }

measured = { 'COD ' + n.removeprefix( 'cod_' ).removesuffix( '.cif' ) :
             cif_uiso( n ) for n in refinements }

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
    c.set_cellsg_cubic( a, spacegroup = '227:1' )
    c.set_atomsites( site_list( with_uij = False ) )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, new.info ) # noqa: E731
    structs = [ ( 'new file', new, '-' ),
                ( 'old file', load( inp / fn, ';comp=bragg' ), '--' ),
                ( 'COD 9005767 (Ishii et al. 1982)',
                  cif( 'cod_9005767.cif' ), ':' ),
                ( 'COD 9007115 (Carbonin et al. 2002, 298K)',
                  cif( 'cod_9007115.cif' ), '--' ),
                ( 'COD 9001364 (Peterson et al. 1991, 293K)',
                  cif( 'cod_9001364.cif' ), '--' ),
                ( 'COD 5000120 (Yamanaka 1983, a=8.2065)',
                  cif( 'cod_5000120.cif' ), '-.' ),
                ( 'mp-3536 (DFT)', cif( 'mp-3536.cif' ), '--' ) ]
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
                   f'9005767 {np.abs( xs - ref ).mean() / ref.mean():.2%}'
                   ' (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( 'MgAl2O4 at 293.15 K, structures compared '
                      '(dynamics of the new file)' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference to COD 9005767 [barn/atom]' )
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
    axs[0].set_title( 'MgAl2O4 at 293.15 K, uij compared' )
    axs[1].set_ylabel( 'Difference to new file [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )
    print( 'Bragg cross section without uij: mean |difference| to the new '
           f'file {np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # listed sites and uij (operations of Fd-3m, origin choice 1, of spglib,
    # hall number 525), also with the off-diagonal uij of O negated (to show
    # that the check is sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, tuple( p[:3] ), p[3] if len( p ) > 3 else [ 1, 1, 1, 0, 0, 0 ] )
          for el, *p in site_list() ]
    flip = [ ( el, p, u[:3] + [ -v for v in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, 525, dcutoff = 0.6 )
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
    axs[-1].set_xlim( 0, 110 )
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
            ax.plot( [ 293 ], [ d[e] ], mk, ms = 4, label = f'{lbl} (Uiso)' )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1500 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_cv():
    _, dev = compare.plot_cv( files()[1:], janaf_table, 2408, natoms = 7 )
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

def rel( x, y ):
    # x against y, as a signed percentage.
    v = round( 100 * ( x / y - 1 ) )
    return f'{v:+d}%' if v else '0%'

def cv_numbers():
    # Temperatures of NIST-JANAF (from 100 K) and Cv/Cp-1 of the data file
    # and of the phonondb variant there (per mol of atoms).
    T, cp, _ = compare.janaf( janaf_table, tmin = 100 )
    return T, [ compare.cv_file( f, T ) / ( cp / 7 ) - 1
                for _, f in files()[1:] ]

def crossing( T, d ):
    # The temperature where Cv/Cp-1 (d) first changes from positive to
    # negative, interpolated linearly.
    i = int( np.argmax( d < 0 ) )
    return T[i - 1] + ( T[i] - T[i - 1] ) * d[i - 1] / ( d[i - 1] - d[i] )

def validation():
    T, ( c, cpd ) = cv_numbers()
    at = { t : int( np.argmin( abs( T - t ) ) ) for t in ( 100, 200, 298.15,
                                                          500 ) }
    f, fpd = ( f for _, f in files()[1:] )
    m, mpd = msd_at( f, 293 ), msd_at( fpd, 293 )
    t0 = crossing( T, c )
    sel = ( t0 < T ) & ( T <= 1000 )
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-3536, without Born charges) from which the curves of'
        f' {fn} were made. Its harmonic heat capacity is'
        f' {pct( cpd[at[100]] )} above the Cp of NIST-JANAF at 100 K and'
        f' {pct( cpd[at[298.15]] )} at 298.15 K ({fn}: {pct( c[at[100]] )}'
        f' and {pct( c[at[298.15]] )}). Its mean squared displacements at'
        ' 293 K are ' + ', '.join( f'{mpd[e]:.5f} ({e})' for e in elements )
        + ' Aa^2, ' + ', '.join( rel( mpd[e], m[e] ) for e in elements )
        + f' from those of {fn}.' )
    cp_comment = (
        'NIST-JANAF table Al-089 (an evaluation of calorimetry). The harmonic'
        f' Cv of {fn} is {pct( c[at[100]] )}, {pct( c[at[200]] )} and'
        f' {pct( c[at[298.15]] )} above Cp at 100, 200 and 298.15 K, that of'
        f' phonondb {pct( cpd[at[100]] )}, {pct( cpd[at[200]] )} and'
        f' {pct( cpd[at[298.15]] )}: both are a little too soft there, as'
        f' the harmonic Cv should stay below Cp. Above {t0:.0f} K Cv falls'
        ' below Cp, which exceeds the harmonic Cv by thermal expansion and'
        ' anharmonicity, and the two differ by at most'
        f' {pct( abs( c[sel] - cpd[sel] ).max() )} up to 1000 K, so the plot'
        ' ends at 500 K. No entropy is shown: that of NIST-JANAF includes'
        ' 8.075 J/(K mol) at 0 K (cation disorder), which phonon spectra do'
        ' not have.' )
    def meas( e ):
        return ' and '.join( f'{n} {d[e]:.4f}' for n, d in measured.items() )
    site = { 'Mg' : 'tetrahedral site (8a)', 'Al' : 'octahedral site (16d)',
             'O' : 'O site' }
    msd_comment = { e : (
        f'Uiso of the {site[e]} in two refinements of spinels with some Mg'
        ' and Al exchanged (inversion 0.24 and 0.32), so with mixed'
        ' occupancy of the cation sites: Carbonin et al. 2002 (COD 9007115,'
        ' X-ray, single crystal, 298 K) and Peterson et al. 1991 (COD'
        ' 9001364, neutron time-of-flight, powder, 293 K), uncertainties not'
        f' in the CIF files: {meas( e )} Aa^2. {fn} gives {m[e]:.4f} Aa^2 at'
        f' 293 K (' + ' and '.join( rel( m[e], d[e] )
                                    for d in measured.values() )
        + f'), phonondb {mpd[e]:.4f} Aa^2 (' + ' and '.join(
            rel( mpd[e], d[e] ) for d in measured.values() ) + ').' )
        for e in elements }
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comment[e] )}
xmin = 5
xmax = 1500

[[plot.data]]
literature = "carbonin2002_mgal2o4_{e.lower()}"
element = "{e}"

[[plot.data]]
literature = "peterson1991_mgal2o4_{e.lower()}"
element = "{e}"

''' for e in elements )
    return f'''\
# Validation of {fn} against the heat capacity of
# NIST-JANAF and the displacements of two refinements of inverted spinels.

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
xmax = 500

[[plot.data]]
literature = "janaf_al089_mgal2o4"
divide_by = 7
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of MgAl2O4 was found."
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and of two refinements, and the data file with the phonon spectra of
    # phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    jref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
             ' Thermochemical Tables, Fourth Edition, table Al-089 (magnesium'
             ' aluminum oxide)', 'publication' : 'Journal of Physical and'
             ' Chemical Reference Data, Monograph 9 (1998)', 'year' : 1998,
             'doi' : '10.18434/T42S31' }
    T, cp, _ = compare.janaf( janaf_table, tmin = 100 )
    sel = T <= 1000
    compare.export_literature(
        'janaf_al089_mgal2o4', jref, 'Heat capacity Cp of crystalline'
        f' MgAl2O4 per mol of MgAl2O4, from 100 to {T[sel][-1]:g} K, from'
        ' table Al-089 of NIST-JANAF. An evaluation of calorimetry, so shown'
        ' as calculated.', 'heat_capacity',
        [ { 'temperatures_K' : T[sel].tolist(),
            'cp_J_per_K_mol' : cp[sel].tolist() } ], calculated = True )
    refs = {
        'cod_9007115.cif' : ( 'carbonin2002_mgal2o4', {
            'authors' : [ 'S.Carbonin', 'F.Martignago', 'G.Menegazzo',
                          'A.Dal Negro' ], 'title' : 'X-ray single-crystal'
            ' study of spinels: in situ heating', 'publication' : 'Physics'
            ' and Chemistry of Minerals 29 (2002) 503-514', 'year' : 2002,
            'doi' : '10.1007/s00269-002-0262-6' },
            ' from X-ray diffraction on a single crystal of synthetic spinel'
            ' at 298 K (the first step of a heating run), with inversion 0.24'
            ' (occupancy of the tetrahedral site Mg 0.757, Al 0.243), as'
            ' given in COD entry 9007115 (without uncertainties).' ),
        'cod_9001364.cif' : ( 'peterson1991_mgal2o4', {
            'authors' : [ 'R.C.Peterson', 'G.A.Lager', 'R.L.Hitterman' ],
            'title' : 'A time-of-flight neutron powder diffraction study of'
            ' MgAl2O4 at temperatures up to 1273 K', 'publication' :
            'American Mineralogist 76 (1991) 1455-1458', 'year' : 1991,
            'url' : 'http://www.minsocam.org/ammin/AM76/AM76_1455.pdf' },
            ' from the Rietveld refinement of time-of-flight neutron powder'
            ' diffraction on spinel (sample W) at 293 K, with inversion 0.32'
            ' (occupancy of the tetrahedral site Mg 0.68, Al 0.32), as given'
            ' in COD entry 9001364 (without uncertainties).' ) }
    what = { 'Mg' : 'the tetrahedral site (8a, mostly Mg)',
             'Al' : 'the octahedral site (16d, mostly Al)', 'O' : 'O' }
    for name, ( ident, r, how ) in refs.items():
        u = cif_uiso( name )
        for e in elements:
            compare.export_literature(
                f'{ident}_{e.lower()}', r, 'Mean squared displacement'
                f' (Uiso) of {what[e]} in MgAl2O4' + how, 'msd',
                [ { 'temperatures_K' : [ refinements[name] ],
                    'msd_AA2' : [ u[e] ] } ] )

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
    plot_cv()
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
