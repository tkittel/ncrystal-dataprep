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
# without uij), Zr-O distances, VDOS curves (of the file, of phonondb and of
# the Materials Project), heat capacity and entropy against NIST-JANAF, msd
# against the measured displacements, and total cross sections of the file of
# NCrystal 4.4.6 and the proposed file. Also a check of the uij orientation
# with independent structure factors, and the files for ncrystal-datalib:
# validation plots, the heat capacity and entropy of NIST-JANAF, the
# displacements of Howard et al. 1988 and the phonondb variant.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fn_phonondb

from ncdataprep import compare, matutils, plots

name = 'ZrO2'
mpid = 2858
janaf_table = 'O-052'
elements = ( 'Zr', 'O' )
fractions = { 'Zr' : 1 / 3, 'O' : 2 / 3 }
hall = 81
old_label = 'Whittle et al. 2006'
cifs = ( ( 'COD 9016714 (Howard et al. 1988, neutron)', 'cod_9016714.cif' ),
         ( 'COD 1528984 (Whittle et al. 2006)', 'cod_1528984.cif' ),
         ( 'COD 2300296 (Suzuki-Muresan et al. 2010)', 'cod_2300296.cif' ),
         ( 'mp-2858 (relaxed)', 'mp-2858.cif' ) )
# COD 9007485 (Smith and Newkirk 1965) is left out: NCrystal refuses its uij
# of Zr, which are not positive definite.
ref_index = 3
bonds = ( ( 'Zr', 'O', 7 ), )
# Uiso of Howard et al. (O: mean of O1 and O2).
measured = ( ( 'Howard et al. 1988', 295, { 'Zr' : 0.00418, 'O' : 0.00640 } ),
             )

def files():
    return ( ( compare.old( 'Whittle et al. 2006' ),
               matutils.subdir( 'input' ) / fn ),
             ( compare.proposed( 'Howard et al. 1988' ),
               matutils.subdir( 'results' ) / fn ),
             ( compare.candidate( 'VDOS of phonondb mp-2858 (PBEsol)' ),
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
    # The proposed file without uij (isotropic displacements).
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = produce.composer( '', with_uij = False )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    # (label, loaded material, line style) of the proposed file, that of
    # NCrystal 4.4.6 and the CIF files, all with the dynamics of the
    # proposed file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    out = [ ( 'proposed file', new, '-' ),
            ( 'proposed file without uij', without_uij(), '-.' ),
            ( f'NCrystal 4.4.6, {old_label}',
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
    print( 'Bragg cross section without uij: mean |difference| to the new '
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
    # Structure factors of the proposed file against an independent sum over
    # the listed sites and uij (operations of spglib), also with the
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
        ax.plot( 1e3 * E, ph[e] / 1e3, lw = 1, label = 'phonondb mp-2858 '
                 '(PBEsol, version of NIMS MDR)' )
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
    # Total cross sections of the file of NCrystal 4.4.6 and the proposed
    # file, at 293.15 and 77 K.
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
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1400 )
    sel = T <= 1000
    dev = compare.plot_thermo( files()[1:], T[sel], cp[sel] / 3, S[sel] / 3,
                               'NIST-JANAF', 1000 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T[sel], dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 800 ) ) )

# Files for ncrystal-datalib (the validation page of the data file).

janaf_ref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
              ' Thermochemical Tables, Fourth Edition, table O-052 (zirconium'
              ' oxide)', 'publication' : 'Journal of Physical and Chemical'
              ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
              'doi' : '10.18434/T42S31' }
howard_ref = { 'authors' : [ 'C.J.Howard', 'R.J.Hill', 'B.E.Reichert' ],
               'title' : 'Structures of the ZrO2 polymorphs at room'
               ' temperature by high-resolution neutron powder diffraction',
               'publication' : 'Acta Crystallographica B44 (1988) 116-120',
               'year' : 1988, 'doi' : '10.1107/S0108768187010279' }
janaf_id = f'janaf_{janaf_table.lower().replace( "-", "" )}_{name.lower()}'

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x:+.1f}%'

def rel( x, y ):
    return f'{100 * ( x / y - 1 ):+.0f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def listed( v ):
    return ' and '.join( [ ', '.join( v[:-1] ), v[-1] ] if v[:-1] else v )

def at( T, r, temps, fmt = spct ):
    # Values of r at the temperatures temps (of T), as percentages.
    return listed( [ fmt( r[list( T ).index( t )] ) for t in temps ] )

def cp_end( T, r ):
    # Where heat capacity plots end: the first temperature of the data from
    # 298.15 K on, from which on Cp exceeds the harmonic Cv of both data files
    # by more than they differ, and at least 300 K.
    ok = np.minimum( -r[0], -r[1] ) > np.abs( r[0] - r[1] )
    for i in np.flatnonzero( np.asarray( T ) >= 298.15 ):
        if ok[i:].all():
            return max( 300.0, T[i] )
    raise SystemExit( 'Cp does not exceed Cv by more than the candidates'
                      ' differ' )

def implied( s, s0 ):
    # How the phonon energies implied by the entropy s0 compare with those
    # of a harmonic entropy s (both per mol of atoms).
    d = ( s - s0 ) / ( 3 * compare.R )
    return f'{pct( d )} {"above" if d > 0 else "below"}'

def validation():
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1400 )
    T = list( T )
    cand = files()[1:]
    r = [ compare.cv_file( f, T ) / ( cp / 3 ) - 1 for _, f in cand ]
    s = [ compare.entropy_file( f, T ) for _, f in cand ]
    tend = cp_end( T, r )
    temps = ( 100, 200, 298.15, 400, 500 )
    cp_comment = (
        f'NIST-JANAF (table {janaf_table}), an evaluation of calorimetry.'
        f' The harmonic Cv of {fn} is {at( T, r[0], temps )} from Cp at 100,'
        f' 200, 298.15, 400 and 500 K, that of phonondb'
        f' {at( T, r[1], temps )}. From {tend:g} K on, Cp exceeds the'
        ' harmonic Cv of both by more than they differ (by thermal expansion'
        ' and anharmonicity), so the plot ends there.' )
    ts = ( 100, 298.15, 1000, 1400 )
    s0 = { t : S[T.index( t )] / 3 for t in ts }
    sat = { t : [ si[T.index( t )] for si in s ] for t in ts }
    rs = [ [ sat[t][k] / s0[t] - 1 for t in ts ] for k in range( 2 ) ]
    s_comment = (
        f'NIST-JANAF (table {janaf_table}), an evaluation of calorimetry,'
        ' for the monoclinic phase up to its transition at 1478 K. The'
        f' harmonic entropy of {fn} is {listed( [ spct( x ) for x in rs[0] ] )}'
        ' from it at 100, 298.15, 1000 and 1400 K, that of phonondb'
        f' {listed( [ spct( x ) for x in rs[1] ] )}. The entropy implies'
        f' phonon energies {implied( sat[298.15][0], s0[298.15] )} those of'
        f' {fn} and {implied( sat[298.15][1], s0[298.15] )} those of'
        ' phonondb at 298.15 K, and'
        f' {implied( sat[1000][0], s0[1000] )} and'
        f' {implied( sat[1000][1], s0[1000] )} them at 1000 K.' )
    msd = [ compare_msd( f ) for _, f in cand ]
    msd_comments = {}
    for e in elements:
        u = measured[0][2][e]
        what = ( f'Uiso of {e}' if e == 'Zr' else
                 'Mean Uiso of the two O sites (both of multiplicity 4)' )
        msd_comments[e] = (
            f'{what} refined by Howard et al. 1988 (neutron powder'
            f' diffraction at room temperature, taken as 295 K): {u:.5f}'
            f' Aa^2. {fn} gives {msd[0][e]:.5f} Aa^2 at 295 K'
            f' ({rel( msd[0][e], u )}), phonondb {msd[1][e]:.5f}'
            f' ({rel( msd[1][e], u )}).' )
    i = T.index( 298.15 )
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        f' phonondb (mp-{mpid}, with Born charges) from which the curves of'
        f' {fn} were made. Its harmonic entropy at 298.15 K is'
        f' {spct( s[1][i] / ( S[i] / 3 ) - 1 )} from NIST-JANAF ({fn}:'
        f' {spct( s[0][i] / ( S[i] / 3 ) - 1 )}), and its mean squared'
        f' displacements at 295 K are {msd[1]["Zr"]:.5f} (Zr) and'
        f' {msd[1]["O"]:.5f} Aa^2 (O), against {msd[0]["Zr"]:.5f} and'
        f' {msd[0]["O"]:.5f} Aa^2 of {fn} and the Uiso of Howard et al.'
        f' 1988, {measured[0][2]["Zr"]:.5f} and {measured[0][2]["O"]:.5f}'
        ' Aa^2.' )
    no_vdos = ( f'No measured phonon spectrum of {name} is among the data'
                ' used.' )
    lo = name.lower()
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comments[e] )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "howard1988_{lo}_{e.lower()}"
element = "{e}"

''' for e in elements )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# of NIST-JANAF and the displacements from neutron powder diffraction.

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
xmin = 50
xmax = {tend:g}

[[plot.data]]
literature = "{janaf_id}"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 50
xmax = 1400

[[plot.data]]
literature = "{janaf_id}_entropy"
divide_by = 3
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( no_vdos )}
'''

def compare_msd( f ):
    return msd_at( f, measured[0][1] )

def export_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1400 )
    behind = ( f' of table {janaf_table} of NIST-JANAF, for the monoclinic'
               ' phase (transition at 1478 K). An evaluation of calorimetry,'
               ' so shown as calculated.' )
    compare.export_literature(
        janaf_id, janaf_ref, f'Heat capacity of {name} per mol of {name},'
        ' from 100 to 1400 K,' + behind, 'heat_capacity',
        [ { 'temperatures_K' : T.tolist(), 'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        f'{janaf_id}_entropy', janaf_ref, f'Entropy of {name} per mol of'
        f' {name}, from 100 to 1400 K,' + behind, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )

def export_howard():
    _, t, u = measured[0]
    for e in elements:
        what = ( f'Uiso of {e}' if e == 'Zr' else 'Mean of the Uiso of the'
                 ' two O sites (O1 0.00697, O2 0.00583 Aa^2, both of'
                 ' multiplicity 4)' )
        compare.export_literature(
            f'howard1988_{name.lower()}_{e.lower()}', howard_ref,
            f'{what} in monoclinic {name}, from Rietveld refinement of'
            ' high-resolution neutron powder diffraction at room temperature'
            f' (taken as {t} K), as given in Crystallography Open Database'
            ' entry 9016714, which has no uncertainties.', 'msd',
            [ { 'temperatures_K' : [ float( t ) ],
                'msd_AA2' : [ u[e] ] } ] )

def datalib():
    # Files for ncrystal-datalib: validation plots, the heat capacity and
    # entropy of NIST-JANAF, the displacements of Howard et al. 1988, and
    # the data file with the phonon spectra of phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    export_thermo()
    export_howard()

def main():
    plt = plots.plt()
    structs = structures()
    print_distances( structs )
    plot_structures( plt, structs )
    check_uij()
    plot_vdos( plt )
    plot_thermo()
    plot_msd( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
