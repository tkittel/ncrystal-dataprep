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
# the file with the VDOS curves of phonondb. Also a check of the
# calculations against the elastic constants measured by Kress et al.
# (1980), and the files for ncrystal-datalib: validation plots, the data of
# NIST-JANAF, Kawada et al. 1986 and Kress et al. 1980, the branches of
# phonondb and the phonondb variant.

import json

import NCrystal as NC
import numpy as np
from phonons import element
from produce import fn, fn_phonondb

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

# u11 and u33 (Aa^2, with uncertainties at 20C, none given at 400C) of
# Table 1 of Kawada et al. (1986), and the multiplicities of the sites:
kawada = { 293 : { 'N' : ( 0.008, 0.001, 0.009, 0.001 ),
                   'Li1' : ( 0.005, 0.004, 0.007, 0.004 ),
                   'Li2' : ( 0.010, 0.004, 0.019, 0.006 ) },
           673 : { 'N' : ( 0.027, None, 0.037, None ),
                   'Li1' : ( 0.024, None, 0.036, None ),
                   'Li2' : ( 0.036, None, 0.047, None ) } }
multiplicity = { 'N' : 1, 'Li1' : 1, 'Li2' : 2 }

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
             ( 'VDOS of phonondb', out / fn_phonondb ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    out = matutils.subdir( 'output' )
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( ALT1, out / fn_phonondb ) )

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

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    dev = compare.plot_thermo( dyn(), T, cp / 4, S / 4, 'NIST-JANAF',
                               1000 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 1000 ) ) )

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

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def signed( xs ):
    # Relative differences as percentages with signs, in a list in words.
    t = [ f'{round( 100 * x, 1 ) + 0.0:+.1f}%' for x in xs ]
    return ', '.join( t[:-1] ) + ' and ' + t[-1]

def kawada_ueq():
    # {T: {element: (Ueq, uncertainty or None)}}: Ueq = (2 u11 + u33)/3 of
    # each site (U22 = U11, U12 = U11/2), averaged over the sites of the
    # element by multiplicity, with the uncertainties of u11 (counted
    # twice, as U22 is the same parameter) and u33 added in quadrature.
    out = {}
    for t, sites_t in kawada.items():
        out[t] = {}
        for el in elements:
            lbls = [ k for k in sites_t if element( k ) == el ]
            n = sum( multiplicity[k] for k in lbls )
            u = sum( multiplicity[k] * ( 2 * sites_t[k][0]
                                         + sites_t[k][2] ) / 3
                     for k in lbls ) / n
            e = None
            if sites_t[lbls[0]][1] is not None:
                e = np.sqrt( sum( ( multiplicity[k] * np.hypot(
                    2 * sites_t[k][1], sites_t[k][3] ) / 3 )**2
                                  for k in lbls ) ) / n
            out[t][el] = ( u, e )
    return out

def thermo_numbers():
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE, positive where the measured entropy is lower), per data file,
    # at the temperatures of NIST-JANAF from 100 to 1000K (per mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 4 ) - 1,
                          ( compare.entropy_file( f, T ) - S / 4 )
                          / ( 3 * compare.R ) ) for _, f in files()[1:] ]

# Directions of the dispersion plot: name, reduced wave vector at xi=1 (in
# reciprocal lattice units) and the largest xi (the zone boundary).
directions = { 'Gamma-M' : ( ( 1, 0, 0 ), 0.5 ),
               'Gamma-A' : ( ( 0, 0, 1 ), 0.5 ) }
# The sound velocities from the elastic constants of Kress et al.:
# direction, label of the branch and elastic constant.
sound = ( ( 'Gamma-M', 'LA', 'c11' ),
          ( 'Gamma-M', 'TA, polarised in the basal plane', 'c66' ),
          ( 'Gamma-M', 'TA, polarised along c', 'c44' ),
          ( 'Gamma-A', 'LA', 'c33' ),
          ( 'Gamma-A', 'TA', 'c44' ) )
# The keys of these waves in velocities():
sound_keys = ( 'c11', 'c66', 'c44 (a*)', 'c33', 'c44' )

def velocities( ph ):
    # Sound velocities (m/s) of the calculation, from the acoustic slopes at
    # q=0.002/Aa as in elastic(), with the same keys.
    cell = ph.primitive.cell
    m = ph.primitive.masses
    out = {}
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
            out[key[pol]] = f[b] * 1e12 / ( 0.002 * 1e10 )
    return out

def measured_velocities():
    # Sound velocities (m/s) from the elastic constants of Kress et al.,
    # with the density of 7Li3N (their sample) of the cell of the data file.
    info = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    m7 = NC.atomDB( 'Li7' ).averageMassAMU()
    mass = 3 * m7 + NC.atomDB( 'N' ).averageMassAMU()
    rho = mass * 1.66053906660e-27 / ( info.structure_info['volume']
                                       * 1e-30 ) # kg/m^3
    return rho, { k : np.sqrt( kress[k] * 1e9 / rho )
                  for k in ( 'c11', 'c33', 'c44', 'c66' ) }

def bands( ph ):
    # Branches (THz) along directions in steps of 0.01 of xi, followed
    # through crossings by the eigenvector overlap of neighbouring wave
    # vectors (phonopy's band connection), with the largest second
    # difference of a branch. Imaginary frequencies are negative.
    out = {}
    for name, ( h, xmax ) in directions.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        ph.run_band_structure( [ np.outer( xi, h ) ],
                               is_band_connection = True )
        f = np.array( ph.band_structure.frequencies[0] )
        out[name] = { 'xi' : xi.tolist(), 'branches' : f.T,
                      'max_second_difference' : float( np.abs( np.diff(
                          f, 2, axis = 0 ) ).max() ) }
    return out

def validation( ph_bands, v_pdb ):
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 500, 1000 ) }
    f, fpd = ( f for _, f in files()[1:] )
    kw = kawada_ueq()
    m = { t : msd_at( f, t ) for t in kw }
    mpd = { t : msd_at( fpd, t ) for t in kw }
    d = phonopy_results( 'phonondb' )
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    dli = rel( mpd[293]['Li'], kw[293]['Li'][0] )
    upto = at[298.15] + 1
    ks = ( at[100], at[298.15], at[500] )
    _, v = measured_velocities()
    dv = [ v_pdb[k] / v[c_] - 1 for ( _, _, c_ ), k
           in zip( sound, sound_keys, strict = True ) ]
    lowest = min( min( b.min() for b in x['branches'] )
                  for x in ph_bands.values() )
    reason = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-2251, with Born charges) from which the curves of'
        f' {fn} were made. It has {d["n_imaginary"]} unstable (imaginary)'
        ' frequencies on the mesh, left out, down to'
        f' {d["min_frequency_THz"]:.2f} THz (the silent B2g mode, stable in'
        ' the measured phonons of Kress et al. 1980). Its mean squared'
        f' displacements at 293 K are {mpd[293]["Li"]:.4f} (Li) and'
        f' {mpd[293]["N"]:.4f} Aa^2 (N), {dli}'
        f' and {rel( mpd[293]["N"], kw[293]["N"][0] )} from the Ueq of Kawada'
        f' et al. 1986 ({fn}: {rel( m[293]["Li"], kw[293]["Li"][0] )} and'
        f' {rel( m[293]["N"], kw[293]["N"][0] )}). The entropy of NIST-JANAF'
        ' implies phonon energies which differ from its own by'
        f' {signed( spd[k] for k in ks )} at 100, 298.15 and 500 K ({fn}:'
        f' {signed( s[k] for k in ks )}).' )
    cp_comment = (
        'NIST-JANAF table Li-034 (an evaluation of calorimetry). The harmonic'
        f' Cv of {fn} is {100 * c[at[100]]:+.1f}%, {100 * c[at[200]]:+.1f}%'
        f' and {100 * c[at[298.15]]:+.1f}% from Cp at 100, 200 and 298.15 K,'
        f' that of phonondb {100 * cpd[at[100]]:+.1f}%,'
        f' {100 * cpd[at[200]]:+.1f}% and {100 * cpd[at[298.15]]:+.1f}%. The'
        f' two differ by at most {pct( abs( c[:upto] - cpd[:upto] ).max() )}'
        ' there. Above room temperature Cp rises far above the harmonic Cv'
        f' (by {-100 * c[at[1000]]:.0f}% of Cp at 1000 K), with thermal'
        ' expansion,'
        ' anharmonicity and the mobility of Li in this fast ion conductor, so'
        ' the plot ends at 300 K.' )
    s_comment = (
        'NIST-JANAF table Li-034. The entropy implies phonon energies which'
        f' differ from those of {fn} by {signed( s[k] for k in ks )} at 100,'
        f' 298.15 and 500 K (phonondb {signed( spd[k] for k in ks )}),'
        ' positive where the measured entropy is lower, and by'
        f' {signed( ( s[at[1000]], spd[at[1000]] ) )} at 1000 K.' )
    def msd_comment( el ):
        ( u, e ), ( u4, _ ) = kw[293][el], kw[673][el]
        sites_txt = ( ', averaged over the two sites by multiplicity'
                      if el == 'Li' else '' )
        text = ( f'Ueq of {el} (from U11 and U33{sites_txt}) of Kawada et'
                 ' al. 1986 (neutron time of flight diffraction on a single'
                 ' crystal, Table 1 of the publication) at 20 C and 400 C:'
                 f' {u:.4f}({1e4 * e:.0f}) and {u4:.4f} Aa^2 (no'
                 ' uncertainties given at 400 C). At 293 K'
                 f' {fn} gives {m[293][el]:.4f} Aa^2'
                 f' ({rel( m[293][el], u )}), phonondb {mpd[293][el]:.4f} Aa^2'
                 f' ({rel( mpd[293][el], u )}), at 673 K {m[673][el]:.4f}'
                 f' ({rel( m[673][el], u4 )}) and {mpd[673][el]:.4f} Aa^2'
                 f' ({rel( mpd[673][el], u4 )}).' )
        if el == 'Li':
            text += ( ' In both calculations most of the msd of'
                      ' the Li at 1/3,2/3,0 along c comes from the unstable'
                      ' B2g branch near Gamma, which is stable in the'
                      ' measured phonons (see the phonon dispersion).' )
        return text
    disp_comment = (
        'Sound velocities from the elastic constants of Kress et al. 1980'
        ' (Table II, from the slopes of the acoustic branches measured by'
        ' inelastic neutron scattering on a single crystal of 7Li3N at room'
        ' temperature: c11, c33, c44 and c66 of'
        f' {kress["c11"]}, {kress["c33"]}, {kress["c44"]} and'
        f' {kress["c66"]} GPa), against the branches of the phonondb'
        f' calculation of {fn_phonondb}. Its sound velocities differ by'
        f' {signed( dv )} (LA, TA polarised in the basal plane and TA'
        ' polarised along c along Gamma-M, LA and TA along Gamma-A). Its'
        ' lowest branch is imaginary (drawn negative, down to'
        f' {abs( lowest ):.2f} THz) near Gamma: the silent B2g mode, in which'
        ' only the Li at 1/3,2/3,0 move, along c. Kress et al. find all'
        ' branches real, and their model has this one above the acoustic'
        ' branches (the measured branches are given in figures only). The'
        f' curves of {fn} come from an earlier version of the same'
        ' calculation, whose force constants are not available. xi is along'
        ' (xi,0,0) and (0,0,xi) in reciprocal lattice units.' )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "kawada1986_li3n_{el.lower()}"
element = "{el}"

''' for el in elements )
    msd2 = max( x['max_second_difference'] for x in ph_bands.values() )
    line_reason = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap (phonopy): the largest second difference along'
        f' a branch is {msd2:.2f} THz, and the curves were checked by eye.' )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# of NIST-JANAF, the displacements of Li and N from neutron diffraction on a
# single crystal, and the sound velocities of the measured acoustic phonons.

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
literature = "janaf_li034_li3n"
divide_by = 4
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1000

[[plot.data]]
literature = "janaf_li034_li3n_entropy"
divide_by = 4
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-M", "Gamma-A"]
direction_vectors = {{ "Gamma-M" = [1, 0, 0], "Gamma-A" = [0, 0, 1] }}
comment = {q( disp_comment )}

[[plot.data]]
literature = "kress1980_li3n_sound"

[[plot.data]]
literature = "togo_phonondb_mp2251_li3n"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_phonondb}"

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum of Li3N is shown."
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF,
    # Kawada et al. 1986 and Kress et al. 1980, the branches of phonondb and
    # the data file with its phonon spectra.
    ph = calculations()[0][1]
    ph_bands = bands( ph )
    compare.export_validation( fn, validation( ph_bands, velocities( ph ) ) )
    compare.export_datafile( fn_phonondb )
    def ref( authors, title, publication, year, doi ):
        return { 'authors' : authors, 'title' : title,
                 'publication' : publication, 'year' : year, 'doi' : doi }
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table Li-034 (lithium nitride)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1000 )
    origin = ( ' of crystalline Li3N per mol of Li3N, from 100 to'
               f' {T[-1]:g} K, from table Li-034 of NIST-JANAF. An evaluation'
               ' of calorimetry, so shown as calculated.' )
    compare.export_literature(
        'janaf_li034_li3n', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_li034_li3n_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    kref = ref( [ 'I.Kawada', 'M.Isobe', 'F.Okamura', 'T.Ishii', 'K.Ohsumi',
                  'H.Iwasaki', 'Y.Ishii', 'Y.Sakamoto' ],
                'Time-of-flight neutron diffraction study of Li3N at high'
                ' temperature', 'Mineralogical Journal 13 (1986) 28-37',
                1986, '10.2465/minerj.13.28' )
    kw = kawada_ueq()
    for el in elements:
        sites_txt = ( ' of the sites Li1 (1b) and Li2 (2c), averaged by'
                      ' multiplicity' if el == 'Li' else '' )
        u, e = kw[293][el]
        u4, _ = kw[673][el]
        compare.export_literature(
            f'kawada1986_li3n_{el.lower()}', kref, 'Mean squared'
            f' displacement (Ueq = (2 U11 + U33)/3){sites_txt} of {el} in'
            ' Li3N from the anisotropic displacements of Table 1 of the'
            ' publication, refined from neutron time of flight diffraction'
            ' (KENS) on a single crystal at 20 C and 400 C (293 and 673 K),'
            ' with the uncertainties of U11 and U33 at 20 C added in'
            ' quadrature (none are given at 400 C).', 'msd',
            [ { 'temperatures_K' : [ 293.0 ], 'msd_AA2' : [ round( u, 5 ) ],
                'msd_err_AA2' : [ round( e, 5 ) ] },
              { 'temperatures_K' : [ 673.0 ],
                'msd_AA2' : [ round( u4, 5 ) ] } ] )
    rho, v = measured_velocities()
    rref = ref( [ 'W.Kress', 'H.Grimm', 'W.Press', 'J.Lefebvre' ],
                'Lattice vibrations in lithium nitride, Li3N', 'Physical'
                ' Review B 22 (1980) 4620-4625', 1980,
                '10.1103/PhysRevB.22.4620' )
    compare.export_literature(
        'kress1980_li3n_sound', rref,
        'Sound velocities of Li3N at room temperature (taken as 293 K) from'
        ' the elastic constants of Table II of the publication (c11 = 114,'
        ' c33 = 118, c44 = 17 and c66 = 38 GPa), which come from the slopes'
        ' of the acoustic branches measured by coherent inelastic neutron'
        ' scattering on a single crystal of 7Li3N, as v = sqrt(c/rho) with'
        f' the density of 7Li3N, {rho / 1e3:.4f} g/cm^3 (a = 3.652, c = 3.866'
        ' Aa), along (xi,0,0) (Gamma-M, the same in all directions of the'
        ' basal plane) and (0,0,xi) (Gamma-A), one series per wave.',
        'sound_velocity', [ { 'temperature_K' : 293.0, 'direction' : dn,
                              'branch' : b,
                              'velocity_m_per_s' : round( float( v[c_] ) ),
                              'method' : 'elastic constants' }
                            for dn, b, c_ in sound ] )
    compare.export_literature(
        'togo_phonondb_mp2251_li3n', ref(
            [ 'A.Togo' ], 'First-principles phonon calculations with phonopy'
            ' and phono3py', 'Journal of the Physical Society of Japan 92'
            ' (2023) 012001', 2023, '10.7566/JPSJ.92.012001' ),
        'Phonon branches of Li3N calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-{mpid},'
        f' https://mdr.nims.go.jp/datasets/{uuid}, the same calculation as'
        f' the phonon spectra of {fn_phonondb}, along (xi,0,0) (Gamma-M) and'
        ' (0,0,xi) (Gamma-A) in reciprocal lattice units of its relaxed cell'
        ' (a = 3.6039, c = 3.8428 Aa), xi in steps of 0.01, one series per'
        ' branch, followed through crossings by the overlap of the'
        ' eigenvectors at neighbouring wave vectors. Imaginary frequencies'
        ' (unstable modes) are given as negative.', 'dispersion',
        [ { 'direction' : dn, 'xi' : b['xi'],
            'frequency_THz' : [ round( float( x ), 3 ) + 0.0 for x in br ] }
          for dn, b in ph_bands.items() for br in b['branches'] ],
        terms = 'CC-BY-4.0', stated_at = f'https://mdr.nims.go.jp/datasets/'
        f'{uuid}', calculated = True )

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
    datalib()
    summary()

if __name__ == '__main__':
    main()
