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
# without uij), Ti-O distances, VDOS curves (of the file, of phonondb, of
# the Materials Project and the proposed ones), heat capacity and entropy
# against NIST-JANAF, msd against the measured displacements, and total
# cross sections of the old, new and proposed file, neutron-weighted DOS
# against the measured ones of Lan et al. 2015. Also a check of the uij
# orientation with independent structure factors, and the validation data
# for ncrystal-datalib. The curves of the molecular dynamics (scripts/mlip.py)
# are compared too, and the harmonic phonons of the potentials with phonondb.

import NCrystal as NC
import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils, plots

name = 'Rutile'
mpid = 2657
uuid = '52c93f4e-c19d-4dec-8d63-616f19207388'
janaf_table = 'O-043'
elements = ( 'Ti', 'O' )
hall = 419
cifs = ( ( 'COD 9004141 (Meagher 1979, X-ray)', 'cod_9004141.cif' ),
         ( 'COD 9015662 (Howard 1991, neutron, uij fixed)',
           'cod_9015662.cif' ),
         ( 'COD 9001681 (Swope 1995, X-ray)', 'cod_9001681.cif' ),
         ( 'COD 9007531 (Baur 1971, X-ray)', 'cod_9007531.cif' ),
         ( 'COD 1534781 (Seki 1984, high temperature)', 'cod_1534781.cif' ),
         ( 'mp-2657 (relaxed)', 'mp-2657.cif' ) )
ref_index = 3
bonds = ( ( 'Ti', 'O', 6 ), )
# Ueq (Aa^2) of the CIF files (Howard 1991 with the columns of its uij in
# the right order, see UPSTREAM_ERRORS.md):
measured = ( ( 'Meagher 1979 (Ueq)', 298, { 'Ti' : 0.00532, 'O' : 0.0076 } ),
             ( 'Howard 1991 (Ueq)', 295, { 'Ti' : 0.00607, 'O' : 0.00463 } ),
             ( 'Swope 1995 (Ueq)', 300, { 'Ti' : 0.0062, 'O' : 0.0052 } ) )

# Labels of the VDOS curves (see compare.old).
OLD = compare.old( 'phonondb 2018 + OCLIMAX' )
NEW = compare.proposed( 'phonondb, TA modes scaled x1.5' )
ALT1 = compare.candidate( 'phonondb (PBEsol, current), unscaled' )
ALT2 = compare.candidate( 'Materials Project (mp-2657, PBE)' )
MD = compare.candidate( 'MD at 300K (MACE-MP-0b3), effective harmonic' )
MDV = compare.candidate( 'MD at 300K (MACE-MP-0b3), velocity autocorrelation' )

def files():
    out = matutils.subdir( 'output' )
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'delivered file (old VDOS)', matutils.subdir( 'results' ) / fn ),
             ( 'proposed (phonondb, TA scaled)', out / fn ),
             ( 'phonondb not scaled', out / fn.replace(
                 '.ncmat', '_unscaled.ncmat' ) ),
             ( 'MD at 300K', out / fn.replace( '.ncmat', '_md300K.ncmat' ) ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    out = matutils.subdir( 'output' )
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( NEW, out / fn ),
             ( ALT1,
               out / fn.replace( '.ncmat', '_unscaled.ncmat' ) ),
             ( MD, out / fn.replace( '.ncmat', '_md300K.ncmat' ) ) )

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( key ):
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def without_uij():
    # The new file without uij (isotropic displacements).
    new = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    c = produce.composer( '', with_uij = False )
    c.transfer_dyninfo_objects( new, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def cif( f ):
    # A CIF file, as text. The uij columns of COD 9015662 are in the order
    # 11 12 13 22 23 33, but labelled 11 22 33 12 13 23 (see
    # UPSTREAM_ERRORS.md): relabelled.
    t = ( matutils.subdir( 'input' ) / f ).read_text()
    if f == 'cod_9015662.cif':
        old = '\n'.join( f'_atom_site_aniso_U_{ij}'
                         for ij in ( 11, 22, 33, 12, 13, 23 ) )
        assert old in t
        t = t.replace( old, '\n'.join( f'_atom_site_aniso_U_{ij}' for ij
                                       in ( 11, 12, 13, 22, 23, 33 ) ) )
    return t

def structures():
    # (label, loaded material, line style) of the new and old file and of
    # the CIF files, all with the dynamics of the new file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    out = [ ( 'new file', new, '-' ),
            ( 'new file without uij', without_uij(), '-.' ),
            ( 'old file (Meagher 1979)', load( inp / fn, ';comp=bragg' ),
              '-' ) ]
    for lbl, f in cifs:
        out.append( ( lbl, plots.bragg_from_cif( cif( f ), new.info ),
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
        print( f'{lbl}: a={si["a"]:.5g} c={si["c"]:.5g} V='
               f'{si["volume"]:.3f}Aa^3, density {i.density:.4f}, {txt} Aa' )

def plot_structures( plt, structs ):
    wl = np.linspace( 0.5, 6.0, 551 )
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
                   f'{np.abs( xs - ref ).mean() / ref.mean():.2%} (0.5-6Aa)' )
    a, b = ( m.scatter.xsect( wl = wl ) for _, m, _ in structs[:2] )
    print( 'Bragg cross section without uij: mean |difference| to the new '
           f'file {np.abs( b - a ).mean() / a.mean():.2%} (0.5-6Aa)' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( f'{name} at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference [barn/atom]' )
    axs[1].set_title( f'Difference to {structs[ref_index][0]}', loc = 'left',
                      fontsize = 8 )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def check_uij():
    # Structure factors of the new file against an independent sum over the
    # listed sites and uij (operations of spglib), also with U12 of O
    # negated (to show that the check is sensitive to it).
    f = matutils.subdir( 'results' ) / fn
    s = [ ( el, p, u ) for el, *p, u in produce.site_list() ]
    flip = [ ( el, p, u[:3] + [ -x for x in u[3:] ] if el == 'O' else u )
             for el, p, u in s ]
    for lbl, ss in ( ( 'as listed', s ), ( 'U12 of O negated', flip ) ):
        dev, n = compare.check_uij( f, ss, hall, dcutoff = 0.5 )
        print( f'uij check, {lbl}: max deviation of F^2 {dev:.1e} ({n} hkl,'
               ' d>0.5Aa)' )

def plot_vdos( plt ):
    E, ph = read_curves( 'phonondb' )
    Em, mp = read_curves( 'mp' )
    Et, td = read_curves( 'mlip_tdep300K' )
    Ev, va = read_curves( 'mlip_md300K' )
    old = matutils.subdir( 'input' ) / fn
    prop = files()[2][1]
    fr = produce.fractions
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.0 * n ), sharex = True,
                             layout = 'constrained' )
    tot = {}
    for ax, e in zip( axs, elements, strict = False ):
        curves = (
                ( OLD,
                  compare.full_vdos( old, e ) ),
                ( ALT1, ( E, ph[e] ) ),
                ( NEW,
                  compare.full_vdos( prop, e ) ),
                ( ALT2,
                  ( Em, mp[e] ) ),
                ( MD, ( Et, td[e] ) ),
                ( MDV, ( Ev, va[e] ) ) )
        for ( lbl, ( x, g ) ), st in zip( curves, compare.styles(
                [ lb for lb, _ in curves ] ), strict = True ):
            ax.plot( 1e3 * x, g / 1e3, label = lbl, **st )
            tot[lbl] = tot.get( lbl, 0.0 ) + fr[e] * np.interp(
                E, x, g, right = 0.0 )
        ax.set_title( e, loc = 'left' )
    for ( lbl, g ), st in zip( tot.items(), compare.styles( tot ),
                               strict = True ):
        axs[-1].plot( 1e3 * E, g / 1e3, label = lbl, **st )
    axs[-1].set_title( 'Total', loc = 'left' )
    for ax in axs:
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 110 )
    plots.save( fig, 'vdos.svg' )

def mlip_results():
    return produce.json.loads( ( matutils.subdir( 'output' )
                                 / 'mlip.json' ).read_text() )

def plot_mlip( plt ):
    # Harmonic VDOS of the potentials (at the measured cell) against
    # phonondb, and their lowest energies at the zone boundary.
    d = mlip_results()
    E, ph = read_curves( 'phonondb' )
    curves = [ ( ALT1, E, ph ) ]
    for k, m in d['models'].items():
        curves.append( ( compare.candidate( f'{m["name"]}, harmonic' ),
                         *read_curves( f'mlip_harmonic_{k}' ) ) )
    fig, axs = plt.subplots( len( elements ), 1, figsize = ( 6.4, 4.4 ),
                             sharex = True, layout = 'constrained' )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, x, g ), st in zip( curves, compare.styles(
                [ c[0] for c in curves ] ), strict = True ):
            ax.plot( 1e3 * x, g[e] / 1e3, label = lbl, **st )
        ax.set_title( e, loc = 'left' )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[-1].set_xlabel( 'Energy [meV]' )
    axs[-1].set_xlim( 0, 110 )
    plots.save( fig, 'mlip_harmonic.svg' )
    zb = produce.phonopy_results()['zone_boundary_meV']
    print( 'Lowest energies at the zone boundary [meV]: phonondb '
           + ', '.join( f'{k} {v[0]:g}' for k, v in zb.items() ) )
    for k, r in ( *d['harmonic'].items(), ( 'MD 300K', d['md_300K'] ) ):
        print( f'  {k}: ' + ', '.join(
            f'{p} {v[0]:g} ({v[0] / zb[p][0] - 1:+.0%})'
            for p, v in r['zone_boundary_meV'].items() )
               + f'; {r["n_imaginary"]} imaginary (lowest '
               f'{r["min_frequency_THz"]:.2f} THz), msd at 293K ' + ', '.join(
                   f'{e} {v["msd"]:.4f}' for e, v in r['elements'].items() )
               + ', mean energy ' + ', '.join(
                   f'{e} {1e3 * v["mean_energy"]:.1f}'
                   for e, v in r['elements'].items() ) + ' meV' )
    m = d['md_300K']['md']
    print( f'MD: {m["atoms"]} atoms, {m["production_ps"]:g} ps, mean T '
           f'{m["mean_temperature"]:.1f}K, drift of the conserved energy '
           f'{m["conserved_energy_drift_meV_per_atom_per_ps"]:.2g} '
           'meV/atom/ps, classical msd ' + ', '.join(
               f'{e} {v:.4f}' for e, v in m['classical_msd'].items() )
           + f', force residual of the fit '
           f'{m["fit_relative_rms_force_residual"]:.2f}' )
    for lbl, s in d['md_300K']['sites'].items():
        print( f'MD (effective harmonic), {lbl}: uij '
               f'{[ round( x, 5 ) for x in s["uij"] ]}, msd per axis '
               + ' '.join( f'{v["U"]:.5f} {v["name"]}' for v in s['axes'] ) )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 5, 1000, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in dyn() }
    ph = produce.phonopy_results()['elements']
    fig, axs = plt.subplots( 1, len( elements ), figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), st in zip( msd.items(), compare.styles( msd ),
                                   strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl, **st )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'x', color = 'k', ms = 5,
                 label = 'phonopy msd from phonondb force constants' )
        for ( lbl, t, u ), mk in zip( measured, 'odv^', strict = False ):
            ax.plot( [ t ], [ u[e] ], mk, ms = 5, mfc = 'none',
                     color = 'k',
                     label = compare.measured( lbl ) )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Total cross sections of the old, new and proposed file, at 293.15 and
    # 77 K.
    wl = np.linspace( 0.3, 8.0, 386 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:3], ( '--', '-', ':' ),
                                   strict = True ):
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
    for key in ( 'phonondb', 'mp' ):
        d = produce.phonopy_results() if key == 'phonondb' else \
            produce.json.loads( ( matutils.subdir( 'output' )
                                  / 'phonons.json' ).read_text() )['mp']
        print( f'{key}: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
               f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz)' )
        for e, v in d['elements'].items():
            print( f'{key} (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
                   f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )
    d = produce.phonopy_results()
    for lbl, s in d['sites'].items():
        print( f'phonondb, {lbl}: uij {[ round( x, 5 ) for x in s["uij"] ]}, '
               'anisotropy '
               f'{matutils.anisotropy( [ v["U"] for v in s["axes"] ] ):.3f}'
               ', msd per axis ' + ' '.join(
                   f'{v["U"]:.5f} {v["name"]}' for v in s['axes'] ) )
    zb = d['zone_boundary_meV']
    print( 'phonondb, lowest energies at the zone boundary [meV]: '
           + ', '.join( f'{k} {v[0]:g}' for k, v in zb.items() ) )
    s = produce.ta_scale()
    e2 = produce.taper( s )
    f = lambda x: float( np.interp( x, ( 0, produce.e1, e2 ),  # noqa: E731
                                    ( 0, s * produce.e1, e2 ) ) )
    print( f'TA scale {s} (measured/phonondb: ' + ', '.join(
        f'{k} {v / zb[k][0]:.3f}' for k, v in produce.ta_measured.items() )
           + f'), taper to {1e3 * e2:.1f} meV; mapped TA energies: '
           + ', '.join( f'{k} {1e3 * f( 1e-3 * v[0] ):.2f}'
                        for k, v in zb.items() ) )
    gamma_modes( f )

# Lowest optical modes at Gamma (THz), measured at 300K by inelastic neutron
# scattering (Traylor et al. 1971, Table V; Eu: the TO mode).
traylor_gamma = { 'B1u' : 3.389, 'B1g' : 4.246, 'A2u' : 5.177, 'Eu' : 5.661 }

def gamma_modes( mapped ):
    # The lowest optical modes at Gamma of phonondb (TO, no LO-TO splitting
    # at q=0) against Traylor et al., also as mapped by the proposed curves.
    from ncdataprep import phonons
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-2657_phonopy_params.yaml.xz' )
    ph.run_irreps( [ 0, 0, 0 ] )
    ir = ph.irreps
    seen = set()
    for b, lbl in zip( ir.band_indices, ir._ir_labels, strict = True ):
        if lbl not in traylor_gamma or lbl in seen:
            continue
        seen.add( lbl )
        e = 1e3 * phonons.THZ2EV * float( ir.frequencies[b[0]] )
        m = 1e3 * phonons.THZ2EV * traylor_gamma[lbl]
        em = 1e3 * mapped( 1e-3 * e )
        print( f'Gamma {lbl}: phonondb {e:.2f} meV, mapped {em:.2f} meV, '
               f'measured {m:.2f} meV' )

def export_vdos():
    E, ph = read_curves( 'phonondb' )
    compare.export_vdos( fn, [ {
        'label' : 'phonondb (PBEsol)', 'element' : e,
        'origin' : ( f'phonondb of A. Togo (PBEsol, CC BY 4.0), entry '
                     f'mp-{mpid}, https://mdr.nims.go.jp/datasets/{uuid}, '
                     'partial DOS with phonopy in ncrystal-dataprep '
                     f'(materials/{fn.removesuffix( ".ncmat" )})' ),
        'energy_eV' : E, 'density' : ph[e] } for e in elements ] )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 100 )
    sel = T <= 1500
    dev = compare.plot_thermo( dyn(), T[sel], cp[sel] / 3, S[sel] / 3,
                               'NIST-JANAF', 1500 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T[sel], dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 1000, 1500 ) ) )

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    compare.export_janaf( janaf_table, natoms = 3, formula = 'TiO2' )
    export_vdos()

def plot_ins( plt ):
    # Neutron-weighted DOS of the curves against those measured at 300K by
    # Lan et al. 2015 (digitised), all with area 1 in the range shown;
    # calculated ones broadened by an assumed resolution (2.5 meV FWHM at
    # Ei=75meV, 1.0 meV at Ei=30meV).
    E1, ph = read_curves( 'phonondb' )
    Em, mp = read_curves( 'mp' )
    inp, out = matutils.subdir( 'input' ), matutils.subdir( 'output' )
    cs = ( ( OLD, { e : compare.full_vdos( inp / fn, e ) for e in elements } ),
           ( NEW, { e : compare.full_vdos( out / fn, e ) for e in elements } ),
           ( ALT1, { e : ( E1, ph[e] ) for e in elements } ),
           ( ALT2, { e : ( Em, mp[e] ) for e in elements } ),
           *( ( lb, { e : ( E, g[e] ) for e in elements } ) for lb, ( E, g )
              in ( ( MD, read_curves( 'mlip_tdep300K' ) ),
                   ( MDV, read_curves( 'mlip_md300K' ) ) ) ) )
    sts = compare.styles( [ lb for lb, _ in cs ] )
    Eg = np.arange( 0.0, 70.0, 0.05 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 7.0 ),
                             layout = 'constrained' )
    def area1( en, y, hi ):
        s = en <= hi
        return y / np.trapezoid( y[s], en[s] )
    def first_peak( en, y ):
        # Energy of the maximum between 6 and 20 meV (the TA band).
        s = ( en >= 6.0 ) & ( en <= 20.0 )
        return en[s][np.argmax( y[s] )]
    for ax, f, hi, fwhm, what in (
            ( axs[0], 'lan2015_fig2a_300K.txt', 65.0, 2.5, 'Ei=75meV' ),
            ( axs[1], 'lan2015_fig3a_300K.txt', 26.0, 1.0, 'Ei=30meV' ) ):
        Ed, yd = np.loadtxt( inp / f ).T
        yd = area1( Ed, yd, hi )
        s = Ed <= hi
        print( f'Neutron-weighted DOS, {what} (0-{hi:g} meV): measured first '
               f'peak at {first_peak( Ed, yd ):.1f} meV' )
        for ( lbl, c ), st in zip( cs, sts, strict = True ):
            y = area1( Eg, compare.neutron_weighted(
                c, produce.fractions, Eg, fwhm ), hi )
            ax.plot( Eg, y, label = lbl, **st )
            dif = np.trapezoid( np.abs( np.interp( Ed[s], Eg, y ) - yd[s] ),
                                Ed[s] )
            print( f'  {lbl}: first peak {first_peak( Eg, y ):.1f} meV, area '
                   f'of |difference| {dif:.2f}' )
        if hi > 30:
            Ea, ya = np.loadtxt( inp / 'lan2015_fig2b_300K_aimd.txt' ).T
            ax.plot( Ea, area1( Ea, ya, hi ), ':', color = 'C5', lw = 1,
                     label = compare.candidate(
                         'Lan 2015, AIMD (LDA) at 300K' ) )
        ax.plot( Ed, yd, 'k', lw = 1.6, label = compare.measured(
            f'Lan 2015, 300K, {what} (digitised)' ) )
        ax.set_xlim( 0, hi )
        ax.set_ylim( 0, 1.25 * max( ln.get_ydata()[ln.get_xdata() <= hi]
                                    .max() for ln in ax.get_lines() ) )
        ax.set_ylabel( 'Neutron-weighted DOS' )
        ax.set_title( f'Calculated curves broadened by {fwhm} meV FWHM',
                      loc = 'left', fontsize = 9 )
        ax.legend( frameon = False, fontsize = 6.5 )
    axs[1].set_xlabel( 'Energy [meV]' )
    plots.save( fig, 'ins.svg' )

def main():
    plt = plots.plt()
    structs = structures()
    print_distances( structs )
    plot_structures( plt, structs )
    check_uij()
    plot_vdos( plt )
    plot_thermo()
    plot_msd( plt )
    plot_ins( plt )
    plot_mlip( plt )
    plot_xs( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
