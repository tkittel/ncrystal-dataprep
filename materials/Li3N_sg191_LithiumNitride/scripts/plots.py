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
# Li-N distances, VDOS curves (of the file, of phonondb and of the Materials
# Project), heat capacity and entropy against NIST-JANAF, msd against the
# measured displacements, and total cross sections of the new file and of
# the file with the VDOS curves of phonondb. Also the validation data for
# ncrystal-datalib, and a check of the calculations against the elastic
# constants measured by Kress et al. (1980).

import json

import NCrystal as NC
import numpy as np
from produce import fn

from ncdataprep import compare, matutils, phonons, plots

name = 'Li3N'
mpid = 2251
uuid = '68608b7d-8a12-4b8f-9d83-93de275e7c2e'
janaf_table = 'Li-034'
elements = ( 'Li', 'N' )
fractions = { 'Li' : 3 / 4, 'N' : 1 / 4 }
cifs = ( ( 'COD 1544904 (Kawada 1986, 20C, U33 fixed)', 'cod_1544904.cif' ),
         ( 'COD 4002499 (Gregory 2002)', 'cod_4002499.cif' ),
         ( 'COD 4311893 (Cabana 2004)', 'cod_4311893.cif' ),
         ( 'mp-2251 (relaxed)', 'mp-2251.cif' ) )
ref_index = 2
bonds = ( ( 'Li', 'N', 2 ), )
# Ueq (Aa^2) from Table 1 of Kawada et al. (1986), Li: mean over the sites:
measured = ( ( 'Kawada 1986 (Ueq)', 293, { 'Li' : 0.0106, 'N' : 0.0083 } ),
             ( 'Kawada 1986 (Ueq)', 673, { 'Li' : 0.0358, 'N' : 0.0303 } ) )

# Elastic constants (GPa) from the slopes of the measured acoustic branches,
# Kress et al. (1980), Table II (10^12 dyn/cm^2 = 100 GPa):
kress = { 'c11' : 114, 'c33' : 118, 'c44' : 17, 'c66' : 38 }

# Labels of the VDOS curves (see compare.old).
OLD = compare.old( 'phonondb 2018 + OCLIMAX' )
ALT1 = compare.candidate( 'phonondb (PBEsol, current), unstable' )
ALT2 = compare.candidate( 'Materials Project (mp-2251, PBE)' )

def files():
    out = matutils.subdir( 'output' )
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'delivered file (old VDOS)', matutils.subdir( 'results' ) / fn ),
             ( 'VDOS of phonondb', out / fn ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    out = matutils.subdir( 'output' )
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( ALT1, out / fn ) )

def phonopy_results( key ):
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )[key]

def load( f, cfg = '' ):
    return NC.load( f'{f};temp=293.15K{cfg}' )

def read_curves( key ):
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def cif( f ):
    # A CIF file, as text. U33 of N and Li1 in COD 1544904 are ten times
    # too small, and so their Biso (see UPSTREAM_ERRORS.md): set to those of
    # the paper.
    t = ( matutils.subdir( 'input' ) / f ).read_text()
    if f == 'cod_1544904.cif':
        for a, b in ( ( 'N 0.00800 0.00800 0.00090',
                        'N 0.00800 0.00800 0.00900' ),
                      ( 'Li1 0.00500 0.00500 0.00070',
                        'Li1 0.00500 0.00500 0.00700' ),
                      ( 'Biso 0.444790', 'Biso 0.657974' ),
                      ( 'Biso 0.281613', 'Biso 0.447422' ) ):
            assert a in t
            t = t.replace( a, b )
    return t

def structures():
    # (label, loaded material, line style) of the new and old file and of
    # the CIF files, all with the dynamics of the new file.
    inp = matutils.subdir( 'input' )
    new = load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    out = [ ( 'new file', new, '-' ),
            ( 'old file (Kawada 1986)', load( inp / fn, ';comp=bragg' ),
              '-.' ) ]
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
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].set_title( f'{name} at 293.15 K, structures compared' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_ylabel( 'Difference [barn/atom]' )
    axs[1].set_title( f'Difference to {structs[ref_index][0]}', loc = 'left',
                      fontsize = 8 )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( wl[0], wl[-1] )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    E, ph = read_curves( 'phonondb' )
    Em, mp = read_curves( 'mp' )
    old = matutils.subdir( 'input' ) / fn
    fr = fractions
    n = len( elements ) + 1
    fig, axs = plt.subplots( n, 1, figsize = ( 6.4, 2.0 * n ), sharex = True,
                             layout = 'constrained' )
    tot = {}
    for ax, e in zip( axs, elements, strict = False ):
        curves = (
                ( OLD,
                  compare.full_vdos( old, e ) ),
                ( ALT1, ( E, ph[e] ) ),
                ( ALT2,
                  ( Em, mp[e] ) ) )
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
    axs[-1].set_xlim( 0, 100 )
    plots.save( fig, 'vdos.svg' )

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_msd( plt ):
    T = np.linspace( 5, 1000, 60 )
    msd = { lbl : [ msd_at( f, t ) for t in T ] for lbl, f in dyn() }
    ph = phonopy_results( 'phonondb' )['elements']
    fig, axs = plt.subplots( 1, len( elements ), figsize = ( 6.4, 3.0 ),
                             layout = 'constrained', sharey = True )
    for ax, e in zip( axs, elements, strict = True ):
        for ( lbl, m ), st in zip( msd.items(), compare.styles( msd ),
                                   strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl, **st )
        ax.plot( [ 293 ], [ ph[e]['msd'] ], 'x', color = 'k', ms = 5,
                 label = 'phonopy msd from phonondb force constants' )
        ax.plot( [ t for _, t, _ in measured ],
                 [ u[e] for _, _, u in measured ], 'o', ms = 5, mfc = 'none',
                 color = 'k',
                 label = compare.measured( measured[0][0] ) )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, T[-1] )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def plot_xs( plt ):
    # Total cross sections of the new file and of that with the VDOS curves
    # of phonondb, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 386 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[1:], ( '-', ':' ),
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
        d = phonopy_results( key )
        print( f'{key}: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
               f'frequencies (lowest {d["min_frequency_THz"]:.3f} THz)' )
        for e, v in d['elements'].items():
            print( f'{key} (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2, '
                   f'mean energy {1e3 * v["mean_energy"]:.2f} meV' )
        for lbl, s in d['sites'].items():
            print( f'{key}, {lbl}: uij {[ round( x, 5 ) for x in s["uij"] ]}'
                   ', msd per axis ' + ' '.join(
                       f'{v["U"]:.5f} {v["name"]}' for v in s['axes'] ) )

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
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    dev = compare.plot_thermo( dyn(), T, cp / 4, S / 4, 'NIST-JANAF',
                               1000 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 1000 ) ) )

def export():
    # Validation data for ncrystal-datalib (proposals/ of this repository).
    compare.export_janaf( janaf_table, natoms = 4, formula = 'Li3N',
                          tmax = 1000 )
    export_vdos()

def calculations():
    inp = matutils.subdir( 'input' )
    return ( ( 'phonondb', phonons.load(
        inp / 'phonondb_mp-2251_phonopy_params.yaml.xz' ) ),
             ( 'Materials Project', phonons.load_mp(
                 inp / 'mp-2251_force_constants.json.xz' ) ) )

def elastic( ph ):
    # Elastic constants (GPa) from the acoustic slopes at q=0.002/Aa along c
    # and along a* (the three modes of smallest |frequency|, classified by
    # the polarisation of the mass-weighted mean displacement).
    cell = ph.primitive.cell
    m = ph.primitive.masses
    rho = m.sum() * 1.66053907e-27 / ( abs( np.linalg.det( cell ) ) * 1e-30 )
    out = {}
    # Keys by direction of propagation (cartesian) and of polarisation:
    # (c44 from both, which must agree):
    keys = { 2 : ( 'c44', 'c44', 'c33' ), 0 : ( 'c11', 'c66', 'c44 (a*)' ) }
    for d, key in keys.items():
        k = np.zeros( 3 )
        k[d] = 0.002
        ph.run_qpoints( [ cell @ k ], with_eigenvectors = True )
        f = ph.qpoints.frequencies[0]
        ev = ph.qpoints.eigenvectors[0]
        for b in np.argsort( np.abs( f ) )[:3]:
            pol = np.abs( ( np.sqrt( m )[:, None] * ev[:, b].reshape( -1, 3 )
                            ).sum( axis = 0 ) ).argmax()
            out[key[pol]] = rho * ( f[b] * 1e12 / ( 0.002 * 1e10 ) )**2 / 1e9
    return out

def kress_check():
    # The calculations against Kress et al. (1980): elastic constants, the
    # unstable mode at Gamma (the silent B2g mode, Li at 1/3,2/3,0 along c,
    # real in the measurements) and its share of the msd along c of that Li
    # at 293K (from modes below 4 THz, mesh of phonons.py).
    print( 'Kress et al. 1980, measured: ' + ', '.join(
        f'{k} {v} GPa' for k, v in kress.items() ) )
    for lbl, ph in calculations():
        c = elastic( ph )
        print( f'{lbl}: ' + ', '.join( f'{k} {v:.1f} GPa'
                                       for k, v in sorted( c.items() ) ) )
        ph.run_qpoints( [ [ 0, 0, 0 ] ], with_eigenvectors = True )
        f, ev = ph.qpoints.frequencies[0], ph.qpoints.eigenvectors[0]
        w = np.abs( ev[:, 0].reshape( -1, 3 ) )**2
        print( f'  lowest mode at Gamma {f[0]:.2f} THz, weights (x,y,z) per '
               f'atom {np.round( w, 2 ).tolist()} '
               f'({" ".join( ph.primitive.symbols )})' )
        mesh = phonons.mesh_numbers( ph )
        q = np.stack( np.meshgrid( *[ np.arange( n ) / n for n in mesh ],
                                   indexing = 'ij' ), -1 ).reshape( -1, 3 )
        ph.run_qpoints( q, with_eigenvectors = True )
        f, ev = ph.qpoints.frequencies, ph.qpoints.eigenvectors
        E = np.where( f > 0.05, f, 1.0 ) * phonons.THZ2EV
        kT = phonons._kB * 293.0
        u = np.where( f > 0.05, phonons._hbar2_2amu / ph.masses[1]
                      * np.abs( ev[:, 5, :] )**2 / E
                      / np.tanh( E / ( 2 * kT ) ), 0.0 ) / len( q )
        print( f'  Li at 1/3,2/3,0: U33 {u.sum():.4f} Aa^2, of which '
               f'{u[f < 4.0].sum():.4f} from modes below 4 THz; imaginary '
               f'modes {( f < -0.05 ).mean():.2%} (lowest branch '
               f'{( f[:, 0] < -0.05 ).mean():.1%})' )

def main():
    plt = plots.plt()
    kress_check()
    structs = structures()
    print_distances( structs )
    plot_structures( plt, structs )
    plot_vdos( plt )
    plot_thermo()
    plot_msd( plt )
    plot_xs( plt )
    export()
    summary()

if __name__ == '__main__':
    main()
