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

# Plots for the README: Bragg cross sections of the structures compared (also
# without uij), Pb-O distances, VDOS curves (of the file, of phonondb and of
# the Materials Project), heat capacity and entropy against NIST-JANAF and
# from 54 to 296 K against King (1958), msd
# against the measured displacements, and total cross sections of the files
# of NCrystal 4.4.6 and results/. Also a check of the uij orientation with
# independent structure factors, and the files for ncrystal-datalib:
# validation plots, the data of NIST-JANAF, King and Hill 1985 and the
# phonondb variant.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fn_phonondb

from ncdataprep import compare, matutils, plots

name = 'beta-PbO'
mpid = 20878
janaf_table = 'O-006'
elements = ( 'Pb', 'O' )
fractions = { 'Pb' : 1 / 2, 'O' : 1 / 2 }
hall = 269
old_label = 'Kay 1961'
cifs = ( ( 'COD 9007710 (Hill 1985, neutron)', 'cod_9007710.cif' ),
         ( 'COD 2311040 (Kay 1961, neutron)', 'cod_2311040.cif' ),
         ( 'COD 2310433 (Leciejewicz 1961, neutron)', 'cod_2310433.cif' ),
         ( 'mp-20878 (relaxed)', 'mp-20878.cif' ) )
ref_index = 3
bonds = ( ( 'Pb', 'O', 4 ), )
measured = ( ( 'Hill 1985 (Ueq)', 293, { 'Pb' : 0.01355, 'O' : 0.01444 } ), )
# Calorie of King (1958) in J, and the temperature ranges (K) of the
# comparisons with his measured Cp.
CAL = 4.1840
king_ranges = ( ( 50, 75 ), ( 75, 100 ), ( 100, 150 ), ( 150, 200 ),
                ( 200, 300 ) )

def king_rows( f ):
    # Rows (dicts) of a CSV file of King (1958) in input/.
    import csv
    return list( csv.DictReader(
        line for line in ( matutils.subdir( 'input' ) / f ).read_text()
        .splitlines() if not line.startswith( '#' ) ) )

def king():
    # T (K) and Cp (J/(K mol atoms)) measured by King (1958, Table I), per
    # mol of PbO divided by 2.
    r = king_rows( 'king1958_table1_yellow.csv' )
    return ( np.array( [ float( x['T_K'] ) for x in r ] ),
             np.array( [ CAL * float( x['Cp_cal_per_K_mol'] ) for x in r ] )
             / 2 )

def king_entropy():
    # Entropies of King (1958, Table II) in J/(K mol atoms): {quantity:
    # (value, uncertainty or None)}.
    return { x['quantity'] : ( CAL * float( x['value'] ) / 2,
                               CAL * float( x['err'] ) / 2 if x['err']
                               else None )
             for x in king_rows( 'king1958_table2_yellow.csv' ) }

def files():
    return ( ( compare.old( 'Kay 1961, phonondb 2018 + OCLIMAX' ),
               matutils.subdir( 'input' ) / fn ),
             ( compare.proposed( 'Hill 1985, phonondb 2018 + OCLIMAX' ),
               matutils.subdir( 'results' ) / fn ),
             ( compare.candidate( 'Hill 1985, VDOS of phonondb mp-20878' ),
               matutils.subdir( 'output' ) / fn_phonondb ) )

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
    # The data file without uij (isotropic displacements).
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = produce.composer( '', with_uij = False )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    # (label, loaded material, line style) of the data file, the file of
    # NCrystal 4.4.6 and the CIF files, all with the dynamics of the data
    # file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    out = [ ( 'data file (Hill 1985)', new, '-' ),
            ( 'data file without uij', without_uij(), '-.' ),
            ( f'NCrystal 4.4.6 ({old_label})',
              load( inp / fn, ';comp=bragg' ), '-' ) ]
    for lbl, f in cifs:
        out.append( ( lbl, plots.bragg_from_cif( inp / f, new.info ),
                      '--' if f.startswith( 'mp-' ) else ':' ) )
    return out

def print_distances( structs ):
    for lbl, m, _ in structs:
        i = m.info
        si = i.structure_info
        txt = ', '.join(
            f'{a}-{b} {d.min():.3f}-{d.max():.3f} (mean {d.mean():.4f})'
            for a, b, n in bonds for d in [ compare.neighbours( i, a, b,
                                                                 n ) ] )
        print( f'{lbl}: a={si["a"]:.5g} b={si["b"]:.5g} c={si["c"]:.5g} '
               f'beta={si["beta"]:.5g} V={si["volume"]:.2f}Aa^3, density '
               f'{i.density:.4f}, {txt} Aa' )

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 7.0, 651 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    ref = structs[ref_index][1].scatter.xsect( wl = wl )
    for i, ( lbl, m, ls ) in enumerate( structs ):
        xs = m.scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, ls, lw = 1, color = f'C{i}', label = lbl )
        if i != ref_index:
            axs[1].plot( wl, xs - ref, ls, lw = 1, color = f'C{i}' )
            print( f'Bragg cross section of {lbl}: mean |difference| to '
                   f'{structs[ref_index][0]} '
                   f'{np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-7Aa)' )
    a, b = ( m.scatter.xsect( wl = wl ) for _, m, _ in structs[:2] )
    print( 'Bragg cross section without uij: mean |difference| to the data '
           f'file {np.abs( b - a ).mean() / a.mean():.2%} (0.5-7Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( f'{name} at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference [barn/atom]' )
    axs[1].set_title( f'Difference to {structs[ref_index][0]}', loc = 'left',
                      fontsize = 8 )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'structures.svg' )

def check_uij():
    # Structure factors of the data file against an independent sum over the
    # listed sites and uij (operations of spglib), also with the
    # off-diagonal uij of all O negated (to show that the check is
    # sensitive to them).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, p, u ) for el, *p, u in produce.site_list() ]
    flip = [ ( el, p, u[:3] + [ -x for x in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ),
                     ( 'off-diagonal uij of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, hall, dcutoff = 0.8 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.8Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves()
    f = matutils.subdir( 'results' ) / fn
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.0 * n ), sharex = True,
                             layout = 'constrained' )
    tot_file, tot_ph = 0.0, 0.0
    for ax, e in zip( axs, elements, strict = False ):
        Ef, gf = compare.full_vdos( f, e )
        ax.plot( 1e3 * Ef, gf / 1e3, lw = 1,
                 label = 'file (phonondb 2018 and OCLIMAX, Ramic)' )
        ax.plot( 1e3 * E, ph[e] / 1e3, lw = 1, label = 'phonondb mp-20878'
                 ' (PBEsol, NIMS version)' )
        tot_file = tot_file + fractions[e] * np.interp( E, Ef, gf,
                                                        right = 0.0 )
        tot_ph = tot_ph + fractions[e] * ph[e]
        ax.set_title( e, loc = 'left' )
    Em, gm, _ = compare.mp_phonon_dos( mpid )
    axs[-1].plot( 1e3 * E, tot_file / 1e3, lw = 1, label = 'file' )
    axs[-1].plot( 1e3 * E, tot_ph / 1e3, lw = 1, label = 'phonondb' )
    axs[-1].plot( 1e3 * Em, gm / 1e3, lw = 1, label = (
        f'Materials Project (mp-{mpid}, own relaxed cell)' ) )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.legend( frameon = False, fontsize = 7 )
        ax.set_ylim( 0, None )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 1.05e3 * E[ tot_ph > 1e-3 * tot_ph.max() ].max() )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 5, 1000, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in files()[1:] }
    ph = phonondb()['elements']
    fig, axs = plt.subplots( 1, len( elements ), figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), ls in zip( msd.items(), ( '-', ':' ), strict = True ):
            ax.plot( T, [ v[e] for v in m ], ls, lw = 1, label = lbl )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'ks', ms = 4,
                 label = 'phonondb (phonopy)' )
        for ( lbl, t, u ), mk in zip( measured, 'odv^', strict = False ):
            if e in u:
                ax.plot( [ t ], [ u[e] ], mk, ms = 5, mfc = 'none',
                         color = 'C3', label = lbl )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Total cross sections of the files of NCrystal 4.4.6 and results/, at
    # 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 771 )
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
        s = compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'  S at 298.15K {s:.3f} J/(K mol atoms)' )
    Em, gm, _ = compare.mp_phonon_dos( mpid )
    print( f'mp-{mpid} (total): mean energy '
           f'{1e3 * np.trapezoid( Em * gm, Em ):.2f} meV, S at 298.15K '
           f'{compare.entropy( Em, gm, 298.15 ):.3f} J/(K mol atoms)' )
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
                                             for v in s['axes'] )
               + ', from per-axis VDOS ' + ' '.join(
                   f'{v["U_from_vdos"]:.5f}' for v in s['axes'] ) )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 100 )
    sel = T <= 1000
    dev = compare.plot_thermo( files()[1:], T[sel], cp[sel] / 2, S[sel] / 2,
                               'NIST-JANAF (yellow PbO)', 1000 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T[sel], dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 800 ) ) )

def king_numbers():
    # Against King (1958), per data file of files()[1:]: Cv/Cp-1 at his
    # measured points, its mean over each of king_ranges (lo <= T < hi),
    # S(298.15) - S(51) and S(298.15) (J/(K mol atoms)), and the Debye
    # temperature at 0 K (as NCrystal extends the curves, E^2 below their
    # grid, from Cv/T^3 at 1 K).
    T, cp = king()
    masks = compare.in_ranges( T, king_ranges )
    out = {}
    for lbl, f in files()[1:]:
        d = compare.cv_file( f, T ) / cp - 1
        s51, s298 = compare.entropy_file( f, [ 51.0, 298.15 ] )
        out[lbl] = { 'rows' : d,
                     'ranges' : [ float( d[k].mean() ) for k in masks ],
                     'ds' : float( s298 - s51 ), 's298' : float( s298 ),
                     'theta0' : float( compare.debye_from_t3(
                         compare.cv_file( f, [ 1.0 ] )[0] ) ) }
    return out

def plot_king( plt ):
    # Cv of the curves against the Cp measured by King (1958), and Cv/Cp-1
    # at his points.
    T, cp = king()
    Tc = np.linspace( 5, 310, 120 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    dyn = files()[1:]
    for ( lbl, f ), st in zip( dyn, compare.styles( [ x for x, _ in dyn ] ),
                               strict = True ):
        axs[0].plot( Tc, compare.cv_file( f, Tc ), label = f'Cv, {lbl}',
                     **st )
        axs[1].plot( T, 100 * ( compare.cv_file( f, T ) / cp - 1 ),
                     marker = 'o', ms = 2.5, **st )
    axs[0].plot( T, cp, 'ko', ms = 3, label = 'Cp, ' + compare.measured(
        'King 1958' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[0].set_ylim( 0, None )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 310 )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'king.svg' )
    se = king_entropy()
    print( f'King: S(298.15)-S(51) {se["S298.15 - S51 (meas.)"][0]:.3f},'
           f' S(298.15) {se["S298.15"][0]:.3f}({se["S298.15"][1]:.3f})'
           ' J/(K mol atoms)' )
    for lbl, d in king_numbers().items():
        print( f'{lbl}: theta0 {d["theta0"]:.1f} K, mean Cv/Cp-1 ' + ', '.join(
            f'{lo}-{hi}K {100 * x:+.1f}%' for ( lo, hi ), x in zip(
                king_ranges, d['ranges'], strict = True ) )
               + f', S(298.15)-S(51) {d["ds"]:.3f}'
               f' ({d["ds"] / se["S298.15 - S51 (meas.)"][0] - 1:+.1%}),'
               f' S(298.15) {d["s298"]:.3f}'
               f' ({d["s298"] / se["S298.15"][0] - 1:+.1%})' )
        print( '  points: ' + ' '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, d['rows'],
                                                       strict = True ) ) )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def cif_uij( name ):
    # Anisotropic displacements of the sites of a CIF file in input/:
    # {label: [U11, U22, U33, U12, U13, U23]} (Aa^2), without uncertainties.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    i = lines.index( '_atom_site_aniso_label' )
    cols = []
    while lines[i].startswith( '_' ):
        cols.append( lines[i].removeprefix( '_atom_site_aniso_' ) )
        i += 1
    out = {}
    while i < len( lines ) and lines[i].strip() and lines[i] != 'loop_':
        v = dict( zip( cols, lines[i].split(), strict = True ) )
        out[v['label']] = [ float( v[f'U_{c}'].split( '(' )[0] )
                            for c in ( '11', '22', '33', '12', '13', '23' ) ]
        i += 1
    return out

def tensor( u ):
    return np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                       [ u[4], u[5], u[2] ] ] )

def file_uij( f, el, t ):
    # The uij of the site of element el as NCrystal makes them at
    # temperature t: the shape of the file scaled to the msd of the element
    # (Ueq = msd, orthorhombic cell).
    u = next( s[4] for s in produce.site_list() if s[0] == el )
    return np.asarray( u ) * msd_at( f, t )[el] / ( sum( u[:3] ) / 3 )

def hill():
    # (uij, Ueq) per element of Hill 1985 (COD 9007710), the tensors
    # checked to be positive definite.
    out = {}
    for el, u in cif_uij( 'cod_9007710.cif' ).items():
        assert np.linalg.eigvalsh( tensor( u ) ).min() > 0
        out[el] = ( u, sum( u[:3] ) / 3 )
    return out

def thermo_numbers():
    # Cv/Cp-1 and the relative change of the phonon energies implied by the
    # entropy (compare.softening_file, positive where the measured entropy is
    # lower), per data file, at the temperatures of NIST-JANAF (per mol of
    # atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 2 ) - 1,
                          compare.softening_file( f, T, S / 2 ) )
                        for _, f in files()[1:] ]

def validation():
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    kn = list( king_numbers().values() )
    ke = king_entropy()
    sk, dk = ke['S298.15'][0], ke['S298.15 - S51 (meas.)'][0]
    S298j = float( compare.janaf( janaf_table, tmin = 298.15,
                                  tmax = 298.15 )[2][0] ) / 2
    sj = f'{100 * ( S298j / sk - 1 ):+.1f}%'
    def kr( i ):
        return ', '.join( f'{100 * x + 0:+.1f}%'
                          for x in kn[i]['ranges'][:3] )
    def kd( i ):
        return f'{100 * ( kn[i]["ds"] / dk - 1 ) + 0:+.1f}%'
    def kt( i ):
        return f'{100 * ( kn[i]["s298"] / sk - 1 ) + 0:+.1f}%'
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 500, 1000 ) }
    f, fpd = ( f for _, f in files()[1:] )
    h = hill()
    m, mpd = msd_at( f, 293 ), msd_at( fpd, 293 )
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    lo, hi = min( at[100], at[200] ), at[298.15]
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-20878, with Born charges) from which the curves of'
        f' {fn} were made. Its mean squared displacements at 293 K,'
        f' {mpd["Pb"]:.4f} (Pb) and {mpd["O"]:.4f} Aa^2 (O), are'
        f' {rel( mpd["Pb"], h["Pb"][1] )} and {rel( mpd["O"], h["O"][1] )}'
        ' from the Ueq measured by Hill 1985'
        f' ({fn}: {rel( m["Pb"], h["Pb"][1] )} and'
        f' {rel( m["O"], h["O"][1] )}). Its heat capacity and entropy are'
        f' within {pct( max( abs( c - cpd ).max(), abs( s - spd ).max() ) )}'
        f' of those of {fn} from 100 to {T[-1]:g} K.' )
    cp_comment = (
        'NIST-JANAF table O-006 (yellow PbO, an evaluation of calorimetry).'
        f' The harmonic Cv of {fn} is {100 * c[at[100]]:+.1f}%,'
        f' {100 * c[at[200]]:+.1f}% and {100 * c[at[298.15]]:+.1f}% from Cp'
        f' at 100, 200 and 298.15 K, that of phonondb'
        f' {100 * cpd[at[100]]:+.1f}%, {100 * cpd[at[200]]:+.1f}% and'
        f' {100 * cpd[at[298.15]]:+.1f}%. The two differ by at most'
        f' {pct( abs( c[lo:hi + 1] - cpd[lo:hi + 1] ).max() )} there, less'
        ' than Cp exceeds the harmonic Cv at 298.15 K (by thermal expansion'
        ' and anharmonicity), so the plot ends at 300 K. King 1958 measured'
        ' Cp by adiabatic calorimetry from 54 to 296 K (29 points). On'
        ' average from 54 to 75, 75 to 100 and 100 to 150 K the harmonic Cv'
        f' of {fn} is {kr( 0 )} from his Cp, that of phonondb {kr( 1 )}: both'
        ' have slightly too many low energy modes, as Cp - Cv is small below'
        ' 100 K.' )
    s_comment = (
        'NIST-JANAF table O-006 (yellow PbO, stable above 762 K, metastable'
        ' below). The entropy implies phonon energies'
        f' {pct( s[at[100]] )} above those of {fn} at 100 K and'
        f' {pct( s[at[298.15]] )} at 298.15 K (phonondb'
        f' {pct( spd[at[100]] )} and {pct( spd[at[298.15]] )}), and'
        f' {pct( s[at[1000]] )} below at 1000 K, as the phonons soften with'
        ' thermal expansion. King 1958 gives'
        f' {2 * ke["S298.15"][0]:.1f}({20 * ke["S298.15"][1]:.0f}) J/(K mol'
        ' PbO) at 298.15 K, of which'
        f' {2 * ke["S298.15 - S51 (meas.)"][0]:.2f} from his measurements'
        ' from 51 K and the rest from a Debye plus Einstein function fitted'
        f' to them. From 51 to 298.15 K the harmonic entropy of {fn} is'
        f' {kd( 0 )} from his, that of phonondb {kd( 1 )}, but at 298.15 K'
        f' they are {kt( 0 )} and {kt( 1 )} from his total: the difference'
        ' lies below 51 K, where his extrapolation is not measured.'
        f' NIST-JANAF is {sj} from him at 298.15 K.' )
    msd_comment = { el : (
        f'Ueq of {el} from the anisotropic displacements of Hill 1985'
        ' (Rietveld refinement of neutron powder diffraction at room'
        ' temperature, taken as 293 K, uncertainties not in the CIF):'
        f' {h[el][1]:.4f} Aa^2. {fn} gives {m[el]:.4f} Aa^2 at 293 K'
        f' ({rel( m[el], h[el][1] )}), phonondb {mpd[el]:.4f} Aa^2'
        f' ({rel( mpd[el], h[el][1] )}).' ) for el in elements }
    def uij_comment( el ):
        u, uf = h[el][0], file_uij( f, el, 293 )
        an = lambda x: matutils.anisotropy( # noqa: E731
            np.linalg.eigvalsh( tensor( x ) ) )
        return ( f'Hill 1985 (neutron powder, room temperature, taken as 293'
                 ' K, uncertainties not in the CIF). The curves have the'
                 f' shape of the uij of {el} in {fn}, scaled to the mean'
                 ' squared displacement of its phonon spectrum. At 293 K they'
                 ' give U11, U22, U33 and U12 of ' + ', '.join(
                     f'{x:.4f}' for x in uf[:4] ) + ' Aa^2, measured '
                 + ', '.join( f'{x:.4f}' for x in u[:4] ) + ' Aa^2 (U13 = U23'
                 ' = 0 by symmetry). The anisotropy (largest minus smallest'
                 ' principal value, over their mean) is'
                 f' {an( uf ):.2f} in the curves and {an( u ):.2f} measured.' )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment[el] )}
xmin = 5
xmax = 1100

[[plot.data]]
literature = "hill1985_pbo_{el.lower()}"
element = "{el}"

''' for el in elements )
    max_reason = ( 'A curve and a measured value for each of the four'
                   ' components that are not zero by symmetry.' )
    plots_uij = ''.join( f'''\
[[plot]]
kind = "uij"
title = "anisotropic displacements of {el}"
cfg = [""]
comment = {q( uij_comment( el ) )}
xmin = 5
xmax = 1100
max_shown = 8
max_shown_reason = {q( max_reason )}

[[plot.data]]
literature = "hill1985_pbo_uij_{el.lower()}"

''' for el in elements )
    return f'''\
# Validation of {fn} against the heat capacity and
# entropy of NIST-JANAF and the displacements of Pb and O from neutron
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
literature = "janaf_o006_pbo"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "king1958_pbo_yellow"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1100

[[plot.data]]
literature = "janaf_o006_pbo_entropy"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "king1958_pbo_yellow_entropy"
divide_by = 2
gamma = [0, 0]

{plots_msd}{plots_uij}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of beta-PbO was found."
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and of Hill 1985, and the data file with the phonon spectra of
    # phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    jref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
             ' Thermochemical Tables, Fourth Edition, table O-006 (lead'
             ' oxide, yellow)', 'publication' : 'Journal of Physical and'
             ' Chemical Reference Data, Monograph 9 (1998)', 'year' : 1998,
             'doi' : '10.18434/T42S31' }
    T, cp, S = compare.janaf( janaf_table, tmin = 100 )
    origin = ( ' of yellow PbO (massicot, beta-PbO) per mol of PbO, from 100'
               f' to {T[-1]:g} K, from table O-006 of NIST-JANAF (the phase'
               ' is stable above 762 K and metastable below). An evaluation'
               ' of calorimetry, so shown as calculated.' )
    compare.export_literature(
        'janaf_o006_pbo', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_o006_pbo_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    T, cp = king()
    kref = { 'authors' : [ 'E.G.King' ], 'title' : 'Low temperature heat'
             ' capacities and entropies at 298.15 K of lead sesquioxide and'
             ' red and yellow lead monoxide', 'publication' : 'Journal of the'
             ' American Chemical Society 80 (1958) 2400-2401', 'year' : 1958,
             'doi' : '10.1021/ja01543a014' }
    compare.export_literature(
        'king1958_pbo_yellow', kref,
        'Heat capacity Cp of yellow PbO (massicot, beta-PbO) per mol of PbO,'
        ' all 29 points measured by adiabatic calorimetry from 54.13 to'
        ' 296.11 K (Table I of the publication, in defined calories of 4.1840'
        ' J, converted). Sample of 487.04 g made from lead carbonate,'
        ' quenched from 725 C. No uncertainty of Cp is printed.',
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : ( 2 * cp ).round( 4 )
                             .tolist() } ] )
    ke = king_entropy()['S298.15']
    compare.export_literature(
        'king1958_pbo_yellow_entropy', kref,
        'Entropy of yellow PbO (massicot, beta-PbO) per mol of PbO at 298.15'
        ' K, 16.1(2) cal/(K mol) (Table II of the publication, defined'
        ' calories of 4.1840 J, converted): 13.33 cal/(K mol) from the'
        ' measurements from 51 K, 2.78 from a Debye plus Einstein function'
        ' fitted to them, extrapolated below 51 K.', 'entropy',
        [ { 'temperatures_K' : [ 298.15 ],
            's_J_per_K_mol' : [ round( 2 * ke[0], 2 ) ],
            's_err_J_per_K_mol' : [ round( 2 * ke[1], 2 ) ] } ] )
    href = { 'authors' : [ 'R.J.Hill' ], 'title' : 'Refinement of the'
             ' structure of orthorhombic PbO (massicot) by Rietveld analysis'
             ' of neutron powder diffraction data', 'publication' : 'Acta'
             ' Crystallographica C41 (1985) 1281-1284', 'year' : 1985,
             'doi' : '10.1107/S0108270185007454' }
    how = ( ' from the Rietveld refinement of neutron powder diffraction on'
            ' synthetic PbO at room temperature (taken as 293 K), as given in'
            ' COD entry 9007710 (without uncertainties).' )
    # (the positions of the data file, in [0,1))
    pos = { s[0] : [ round( x % 1, 4 ) for x in s[1:4] ]
            for s in produce.site_list() }
    for el, ( u, ueq ) in hill().items():
        e = el.lower()
        compare.export_literature(
            f'hill1985_pbo_{e}', href, 'Mean squared displacement (Ueq, the'
            f' mean of U11, U22 and U33) of {el} in beta-PbO' + how,
            'msd', [ { 'temperatures_K' : [ 293.0 ],
                       'msd_AA2' : [ round( ueq, 5 ) ] } ] )
        compare.export_literature(
            f'hill1985_pbo_uij_{e}', href, 'Anisotropic displacements U11,'
            f' U22, U33 and U12 of {el} in beta-PbO (U13 = U23 = 0 by'
            ' symmetry), in the setting Pbcm of the publication,' + how,
            'uij', [ { 'site' : el, 'position' : pos[el],
                       'component' : c, 'temperatures_K' : [ 293.0 ],
                       'uij_AA2' : [ x ] }
                     for c, x in zip( ( 'U11', 'U22', 'U33', 'U12' ), u,
                                      strict = False ) ] )

def main():
    plt = plots.plt()
    structs = structures()
    print_distances( structs )
    plot_structures( plt, structs )
    check_uij()
    plot_vdos( plt )
    plot_thermo()
    plot_king( plt )
    plot_msd( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
