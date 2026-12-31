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
# without uij), Si-O and Mg-O distances, VDOS curves (of the file, of
# phonondb and of the Materials Project), heat capacity and entropy against
# NIST-JANAF, msd against the measured displacements, and total cross
# sections of the old and new file. Also a check of the uij orientation
# with independent structure factors, and the files for ncrystal-datalib:
# validation plots, the data of NIST-JANAF and of two refinements, and the
# phonondb variant.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fn_phonondb

from ncdataprep import compare, matutils, plots

name = 'Mg2SiO4'
mpid = 2895
uuid = '0995462c-07bb-441d-8ce3-833074139ad0'
janaf_table = 'Mg-028'
elements = ( 'Mg', 'Si', 'O' )
fractions = { 'Mg' : 2 / 7, 'Si' : 1 / 7, 'O' : 4 / 7 }
hall = 292
old_label = 'Yamazaki and Toraya 1999'
cifs = ( ( 'COD 9016385 (Fujino et al. 1981)', 'cod_9016385.cif' ),
         ( 'COD 9015658 (Yamazaki and Toraya 1999)', 'cod_9015658.cif' ),
         ( 'COD 9013093 (Takeuchi 1984)', 'cod_9013093.cif' ),
         ( 'mp-2895 (relaxed)', 'mp-2895.cif' ) )
# COD 9007377 (Kirfel et al. 2005) is left out: NCrystal refuses its uij of
# O3, which are not positive definite.
ref_index = 3
bonds = ( ( 'Si', 'O', 4 ), ( 'Mg', 'O', 6 ) )
# Single crystal X-ray refinements with displacements, and their
# temperatures (K): Fujino et al. 1981 (room temperature, not stated in the
# CIF file, taken as 293K) and Takeuchi et al. 1984 (298K).
refinements = { 'cod_9016385.cif' : 293.0, 'cod_9013093.cif' : 298.15 }
# Multiplicities of the sites (Pbnm, as in the CIF files):
multiplicity = { 'Mg1' : 4, 'Mg2' : 4, 'Si' : 4, 'O1' : 4, 'O2' : 4,
                 'O3' : 8 }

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

def site_ueq( name ):
    # {site: Ueq (Aa^2)} of a CIF file: from the anisotropic displacements
    # (trace/3, orthorhombic cell, the tensors checked to be positive
    # definite) where given, else as given.
    aniso = { r['label'] : [ float( r[f'U_{c}'] ) for c in
                             ( '11', '22', '33', '12', '13', '23' ) ]
              for r in cif_loop( name, '_atom_site_aniso_label' ) } \
        if '_atom_site_aniso_label' in ( matutils.subdir( 'input' )
                                         / name ).read_text() else {}
    out = {}
    for r in cif_loop( name, '_atom_site_label' ):
        u = aniso.get( r['label'] )
        if u:
            t = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                            [ u[4], u[5], u[2] ] ] )
            assert np.linalg.eigvalsh( t ).min() > 0
            out[r['label']] = sum( u[:3] ) / 3
        else:
            out[r['label']] = float( r['U_iso_or_equiv'] )
    return out

def element_ueq( name ):
    # {element: Ueq (Aa^2)} of a CIF file, averaged over the sites of the
    # element by multiplicity.
    u = site_ueq( name )
    out = {}
    for e in elements:
        lbls = [ lbl for lbl in u if lbl.rstrip( '123' ) == e ]
        out[e] = ( sum( multiplicity[lbl] * u[lbl] for lbl in lbls )
                   / sum( multiplicity[lbl] for lbl in lbls ) )
    return out

measured = ( ( 'Fujino et al. 1981', 293,
               element_ueq( 'cod_9016385.cif' ) ),
             ( 'Takeuchi et al. 1984', 298,
               element_ueq( 'cod_9013093.cif' ) ) )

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
    # The new file without uij (isotropic displacements).
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = produce.composer( '', with_uij = False )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    # (label, loaded material, line style) of the new and old file and of
    # the CIF files, all with the dynamics of the new file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    out = [ ( 'new file', new, '-' ),
            ( 'new file without uij', without_uij(), '-.' ),
            ( f'old file, {old_label}', load( inp / fn, ';comp=bragg' ),
              '-' ) ]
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
    # Structure factors of the new file against an independent sum over the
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
        ax.plot( 1e3 * E, ph[e] / 1e3, lw = 1, label = 'phonondb (PBEsol, '
                 'NIMS MDR)' )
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
    # Total cross sections of the old and new file, at 293.15 and 77 K.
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
        # Debye temperature at 0 K, against 768(15) K from the Cp measured
        # from 6.3 to 13.8 K (Robie et al. 1982, p. 470).
        th0 = compare.debye_from_t3( compare.cv_file( f, [ 1.0 ] )[0] )
        print( f'  S at 298.15K {s:.3f} J/(K mol atoms), Debye temperature at'
               f' 0 K {th0:.0f} K' )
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
    dev = compare.plot_thermo( files()[1:], T[sel], cp[sel] / 7, S[sel] / 7,
                               'NIST-JANAF', 1000 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T[sel], dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 800 ) ) )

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

def thermo_numbers():
    # Temperatures of NIST-JANAF (from 100 K), and Cv/Cp-1 and the change of
    # the phonon energies implied by the entropy (dlnE, positive where the
    # measured entropy is lower) of the data file and of the phonondb
    # variant there (per mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100 )
    return T, [ ( compare.cv_file( f, T ) / ( cp / 7 ) - 1,
                  ( compare.entropy_file( f, T ) - S / 7 )
                  / ( 3 * compare.R ) ) for _, f in files()[1:] ]

def crossing( T, d ):
    # The temperature where d first changes from positive to negative,
    # interpolated linearly.
    i = int( np.argmax( d < 0 ) )
    return T[i - 1] + ( T[i] - T[i - 1] ) * d[i - 1] / ( d[i - 1] - d[i] )

def validation():
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    at = { t : int( np.argmin( abs( T - t ) ) )
           for t in ( 100, 200, 298.15, 600, 1000, 2000 ) }
    f, fpd = ( f for _, f in files()[1:] )
    m, mpd = msd_at( f, 293 ), msd_at( fpd, 293 )
    t0, t1 = crossing( T, c ), crossing( T, cpd )
    sel = ( T >= 600 ) & ( T <= 1000 )
    ue = { lbl : u for lbl, _, u in measured }
    fuj, tak = ue['Fujino et al. 1981'], ue['Takeuchi et al. 1984']
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-2895, with Born charges) from which the curves of'
        f' {fn} were made. The entropy of NIST-JANAF at 298.15 K implies'
        f' phonon energies {pct( spd[at[298.15]] )} above its own, and'
        f' {pct( s[at[298.15]] )} above those of {fn}. Its harmonic heat'
        f' capacity is {pct( cpd[at[100]] )} above Cp at 100 K'
        f' ({fn}: {pct( c[at[100]] )}). Its mean squared displacements at'
        ' 293 K are ' + ', '.join( f'{mpd[e]:.5f} ({e})' for e in elements )
        + ' Aa^2, ' + ', '.join( rel( mpd[e], fuj[e] ) for e in elements )
        + ' from the Ueq of Fujino et al. 1981 (' + fn + ': ' + ', '.join(
            rel( m[e], fuj[e] ) for e in elements ) + ').' )
    cp_comment = (
        'NIST-JANAF table Mg-028 (an evaluation of calorimetry). The harmonic'
        f' Cv of {fn} is {pct( c[at[100]] )}, {pct( c[at[200]] )} and'
        f' {pct( c[at[298.15]] )} above Cp at 100, 200 and 298.15 K, that of'
        f' phonondb {pct( cpd[at[100]] )}, {pct( cpd[at[200]] )} and'
        f' {pct( cpd[at[298.15]] )}. The harmonic Cv should stay below Cp,'
        ' so both are too soft at 100 and 200 K. Cv falls below Cp above'
        f' {t0:.0f} K ({fn}) and {t1:.0f} K (phonondb), as Cp exceeds the'
        ' harmonic Cv by thermal expansion and anharmonicity, and the two'
        f' differ by at most {pct( abs( c[sel] - cpd[sel] ).max() )} from'
        ' 600 to 1000 K, so the plot ends at 600 K.' )
    s_comment = (
        'NIST-JANAF table Mg-028. The entropy implies phonon energies'
        f' {pct( s[at[298.15]] )} above those of {fn} at 298.15 K and'
        f' {pct( spd[at[298.15]] )} above those of phonondb, and'
        f' {pct( s[at[2000]] )} and {pct( spd[at[2000]] )} below them at'
        ' 2000 K, as the phonons soften with thermal expansion.' )
    def ueq_text( e ):
        return ( f'Fujino et al. 1981 {fuj[e]:.5f} and Takeuchi et al. 1984'
                 f' {tak[e]:.5f} Aa^2' )
    avg = { 'Mg' : ', averaged over its sites by multiplicity (4a and 4c)',
            'Si' : '', 'O' : ', averaged over its sites by multiplicity'
            ' (4c, 4c and 8d)' }
    msd_comment = { e : (
        f'Ueq of {e}{avg[e]}, from two X-ray refinements of single crystals'
        ' of forsterite: Fujino et al. 1981 (COD 9016385, synthetic, room'
        ' temperature, taken as 293 K) and Takeuchi et al. 1984 (COD 9013093,'
        f' 298 K, from the anisotropic displacements): {ueq_text( e )}. {fn}'
        f' gives {m[e]:.5f} Aa^2 at 293 K ({rel( m[e], fuj[e] )} and'
        f' {rel( m[e], tak[e] )}), phonondb {mpd[e]:.5f} Aa^2'
        f' ({rel( mpd[e], fuj[e] )} and {rel( mpd[e], tak[e] )}).' )
        for e in elements }
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comment[e] )}
xmin = 5
xmax = 2000

[[plot.data]]
literature = "fujino1981_mg2sio4_{e.lower()}"
element = "{e}"

[[plot.data]]
literature = "takeuchi1984_mg2sio4_{e.lower()}"
element = "{e}"

''' for e in elements )
    return f'''\
# Validation of {fn} against the heat capacity
# and entropy of NIST-JANAF and the displacements of Mg, Si and O from two
# X-ray refinements of single crystals.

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
literature = "janaf_mg028_mg2sio4"
divide_by = 7
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 2100

[[plot.data]]
literature = "janaf_mg028_mg2sio4_entropy"
divide_by = 7
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of forsterite was found."
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and of two refinements, and the data file with the phonon spectra of
    # phonondb.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_phonondb )
    jref = { 'authors' : [ 'M.W.Chase' ], 'title' : 'NIST-JANAF'
             ' Thermochemical Tables, Fourth Edition, table Mg-028 (magnesium'
             ' silicate)', 'publication' : 'Journal of Physical and Chemical'
             ' Reference Data, Monograph 9 (1998)', 'year' : 1998,
             'doi' : '10.18434/T42S31' }
    T, cp, S = compare.janaf( janaf_table, tmin = 100 )
    origin = ( ' of crystalline Mg2SiO4 (forsterite) per mol of Mg2SiO4,'
               f' from 100 to {T[-1]:g} K (below the melting point), from'
               ' table Mg-028 of NIST-JANAF. An evaluation of calorimetry, so'
               ' shown as calculated.' )
    compare.export_literature(
        'janaf_mg028_mg2sio4', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_mg028_mg2sio4_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    refs = {
        'cod_9016385.cif' : ( 'fujino1981_mg2sio4', {
            'authors' : [ 'K.Fujino', 'S.Sasaki', 'Y.Takeuchi',
                          'R.Sadanaga' ], 'title' : 'X-ray determination of'
            ' electron distributions in forsterite, fayalite and tephroite',
            'publication' : 'Acta Crystallographica B37 (1981) 513-518',
            'year' : 1981, 'doi' : '10.1107/S0567740881003506' },
            ' from X-ray diffraction on a single crystal of synthetic'
            ' forsterite at room temperature (not stated in the CIF file,'
            ' taken as 293 K), the Ueq of the sites as given in COD entry'
            ' 9016385 (without uncertainties).' ),
        'cod_9013093.cif' : ( 'takeuchi1984_mg2sio4', {
            'authors' : [ 'Y.Takeuchi', 'T.Yamanaka', 'N.Haga',
                          'M.Hirano' ], 'title' : 'High-temperature'
            ' crystallography of olivines and spinels', 'publication' :
            'in: Materials Science of the Earth\'s Interior, ed. I.'
            ' Sunagawa (Terra Scientific, Tokyo, 1984) 191-231', 'year' :
            1984, 'url' : 'https://www.crystallography.net/cod/9013093.html' },
            ' from X-ray diffraction on a single crystal of forsterite at 298'
            ' K, the trace over 3 of the anisotropic displacements of the'
            ' sites as given in COD entry 9013093 (without uncertainties).' ) }
    what = { 'Mg' : 'Mg, averaged over its sites 4a and 4c by multiplicity',
             'Si' : 'Si', 'O' : 'O, averaged over its sites 4c, 4c and 8d by'
             ' multiplicity' }
    for name, ( ident, r, how ) in refs.items():
        u = element_ueq( name )
        for e in elements:
            compare.export_literature(
                f'{ident}_{e.lower()}', r, 'Mean squared displacement (Ueq)'
                f' of {what[e]}, in Mg2SiO4' + how, 'msd',
                [ { 'temperatures_K' : [ refinements[name] ],
                    'msd_AA2' : [ round( u[e], 6 ) ] } ] )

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
