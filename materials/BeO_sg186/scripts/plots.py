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





# Plots for the README: Bragg cross sections of the structures and of the
# uij compared, VDOS curves, heat capacity and entropy against NIST-JANAF,
# msd against the X-ray refinements of Hazen and Finger (1986), the phonon
# branches against the optical frequencies and the sound velocities of the
# elastic constants, and total cross sections against Fermi et al. (1947).
# Printed: the checks behind the README (structures, uij, element data
# against EXFOR, zone centre, Cp - Cv). Also the files for ncrystal-datalib.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import elements, fn, fn_mp, fn_pdb, fractions

from ncdataprep import compare, matutils, plots, review

OLD = compare.old( 'ENDF/B-VIII.0 (NCSU), kept in the proposed file' )
PDB = compare.candidate( 'phonondb mp-2542 (PBEsol)' )
MP = compare.candidate( 'Materials Project mp-2542 (pheasy)' )
HALL = 480   # spglib, P6_3mc
directions = ( 'Gamma-M', 'Gamma-A' )
# Wave vectors at xi=1 (reciprocal lattice units) of the directions.
dir_vectors = { 'Gamma-M' : [ 1, 0, 0 ], 'Gamma-A' : [ 0, 0, 1 ] }
# Sound velocities (as in phonons.py): propagation, polarisation, direction
# of the dispersion plot, elastic constant (rho v^2). In the basal plane
# they do not depend on the direction (hexagonal symmetry).
SOUND = ( ( '[001]', '[001]', 'Gamma-A', 'C33' ),
          ( '[001]', '[100]', 'Gamma-A', 'C44' ),
          ( '[100]', '[100]', 'Gamma-M', 'C11' ),
          ( '[100]', '[010]', 'Gamma-M', 'C66' ),
          ( '[100]', '[001]', 'Gamma-M', 'C44' ) )
# Optical modes at Gamma: label in ostheller1968_text.csv, representation
# of phonopy, and which frequency (TO from the irreps, LO along a or c).
OPTICAL = ( ( 'E2 low', 'E2', 0 ), ( 'E2 high', 'E2', 1 ),
            ( 'E1 TO', 'E1', 0 ), ( 'E1 LO', 'lo', 'a' ),
            ( 'A1 LO', 'lo', 'c' ) )
EV_PER_THZ = 4.135667696e-3
MEV_PER_INVCM = 0.1239841984
NA = 6.02214076e23
HAZEN_HT = ( ( 543.0, 'cod_9015790.cif' ), ( 763.0, 'cod_9015050.cif' ),
             ( 963.0, 'cod_9016112.cif' ), ( 1073.0, 'cod_9014809.cif' ),
             ( 1183.0, 'cod_9014057.cif' ) )
HAZEN_RT = ( ( 'crystal 1', 'cod_9014120.cif' ),
             ( 'crystal 2', 'cod_9014858.cif' ),
             ( 'crystal 3', 'cod_9014411.cif' ) )
CVT = ( 100, 200, 298.15 )

def inp( f ):
    return matutils.subdir( 'input' ) / f

def out( f ):
    return matutils.subdir( 'output' ) / f

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OLD, matutils.subdir( 'results' ) / fn ),
             ( PDB, out( fn_pdb ) ), ( MP, out( fn_mp ) ) )

def rows( f ):
    import csv
    return list( csv.DictReader(
        line for line in inp( f ).read_text().splitlines()
        if not line.startswith( '#' ) ) )

def cif_cell( f ):
    import NCrystal.cifutils as ncc
    cs = ncc.CIFLoader( inp( f ).read_text(), quiet = True ).cellsg
    return { k : cs[k] for k in ( 'a', 'b', 'c', 'alpha', 'beta', 'gamma' ) }

def cif_uij( f ):
    # {element: (uij as printed, uij symmetrised for the site 3m)} of a CIF
    # file of Hazen and Finger (U12 = U11/2 is broken in several of them).
    lines = inp( f ).read_text().splitlines()
    i = lines.index( '_atom_site_aniso_U_23' ) + 1
    cell = cif_cell( f )
    res = {}
    while i < len( lines ) and len( p := lines[i].split() ) == 7:
        u = [ float( v ) for v in p[1:] ]
        pos = { s[0] : s[1:] for s in produce.site_list }[p[0]]
        res[p[0]] = ( u, review.symmetrised_uij( u, pos, cell, HALL ) )
        i += 1
    return res

def ueq( f ):
    # {element: Ueq} (Aa^2) of the symmetrised uij of a CIF file.
    cell = cif_cell( f )
    c = [ cell[k] for k in ( 'a', 'b', 'c', 'alpha', 'beta', 'gamma' ) ]
    return { el : review.ueq( c, v[1] ) for el, v in cif_uij( f ).items() }

def hazen_ht():
    return [ ( t, ueq( f ) ) for t, f in HAZEN_HT ]

def hazen_rt():
    return [ ( lbl, ueq( f ) ) for lbl, f in HAZEN_RT ]

def elastic():
    # Elastic constants of Bentle (1966, abstract), GPa, with C66.
    C = { r['Cij'] : 100.0 * float( r['value_1e12_dyn_per_cm2'] )
          for r in rows( 'bentle1966_abstract.csv' ) }
    C['C66'] = ( C['C11'] - C['C12'] ) / 2
    return C

def density():
    return NC.createInfo( str( matutils.subdir( 'results' ) / fn ) ).density

def sound_meas():
    # [(propagation, polarisation, direction, v (km/s))] from the elastic
    # constants of Bentle and the density of the data file.
    C, rho = elastic(), density()
    return [ ( d, p, dn, float( np.sqrt( C[k] / rho ) ) )
             for d, p, dn, k in SOUND ]

def optical():
    # {mode: (method, energy meV, error meV or None)} from the text of
    # Ostheller et al. (neutron intercept and the optical values of Loh).
    res = {}
    for r in rows( 'ostheller1968_text.csv' ):
        f = 1.0 if r['unit'] == 'meV' else MEV_PER_INVCM
        e = float( r['error'] ) * f if r['error'] else None
        res.setdefault( r['mode'], [] ).append(
            ( r['method'], float( r['value'] ) * f, e ) )
    return res

def calc_optical( key ):
    # {mode: energy (meV)} of the optical modes of a calculation, or None
    # where there is no LO frequency (no Born charges).
    g = review.phonopy_results( key )['gamma']
    out_ = {}
    for mode, rep, i in OPTICAL:
        if rep == 'lo':
            v = g['lo'][i]
            out_[mode] = 1e3 * EV_PER_THZ * v[-1] if v else None
        else:
            f = sorted( x for lbl, x in g['modes'] if lbl == rep )
            out_[mode] = 1e3 * EV_PER_THZ * f[i]
    return out_

def structures():
    # Bragg cross sections of the data file and the CIF files.
    o = review.load( out( fn ), ';comp=bragg' )
    s = [ ( 'proposed file (same data lines as NCrystal 4.4.6)', o, '-' ) ]
    for lbl, f in ( ( 'COD 9014120 (Hazen and Finger 1986, crystal 1)',
                      'cod_9014120.cif' ),
                    ( 'COD 9014858 (Hazen and Finger 1986, crystal 2)',
                      'cod_9014858.cif' ),
                    ( 'COD 9014411 (Hazen and Finger 1986, crystal 3)',
                      'cod_9014411.cif' ),
                    ( 'COD 1010943 (Aminoff 1925)', 'cod_1010943.cif' ),
                    ( 'COD 1010526 (Zachariasen 1925)', 'cod_1010526.cif' ),
                    ( 'mp-2542 (Materials Project, relaxed)',
                      'mp-2542.cif' ) ):
        s.append( ( lbl, plots.bragg_from_cif(
            inp( f ), o.info, cfg = 'temp=293.15K' ),
                    '--' if lbl.startswith( 'mp-' ) else ':' ) )
    review.print_distances( s, ( ( 'Be', 'O', 4 ), ) )
    review.plot_structures( s, 0, 'BeO', wl = np.linspace( 0.5, 7.0, 651 ) )

def with_uij( uij ):
    # The data file with uij ({element: uij}, None: isotropic), Bragg only
    # at 293.15K.
    c = NC.NCMATComposer( matutils.subdir( 'results' ) / fn )
    c.set_atomsites( [ ( *s, *( [ uij[s[0]] ] if uij else [] ) )
                       for s in produce.site_list ] )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def pdb_uij():
    return { el : s['uij'] for el, s in
             review.phonopy_results()['sites'].items() }

def plot_uij():
    # Bragg cross sections at 293.15K with the uij shapes of phonondb and of
    # the refinements of Hazen and Finger, against those without uij.
    plt = plots.plt()
    wl = np.linspace( 0.5, 7.0, 651 )
    ref = with_uij( None ).scatter.xsect( wl = wl )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( wl, ref, lw = 1, label = 'no uij (data file)' )
    srcs = [ ( 'uij of phonondb (293K)', pdb_uij() ) ] + [
        ( f'uij of {lbl} (Hazen and Finger, 293K)',
          { el : v[1] for el, v in cif_uij( f ).items() } )
        for lbl, f in HAZEN_RT ]
    for i, ( lbl, u ) in enumerate( srcs ):
        xs = with_uij( u ).scatter.xsect( wl = wl )
        axs[0].plot( wl, xs, lw = 1, color = f'C{i+1}', label = lbl )
        axs[1].plot( wl, xs - ref, lw = 1, color = f'C{i+1}' )
        print( f'Bragg, {lbl}: anisotropy ' + ', '.join(
            f'{el} {matutils.anisotropy( eig3( u[el] ) ):.3f}'
            for el in elements ) + ', max |difference| to no uij '
               f'{np.abs( xs - ref ).max():.4f} barn/atom, rms '
               f'{np.sqrt( np.mean( ( xs - ref )**2 ) ) / ref.mean():.2%}' )
    axs[0].set_ylabel( 'Bragg cross section [barn/atom]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[0].set_title( 'BeO at 293.15 K, uij shapes compared (VDOS of the'
                      ' data file)', fontsize = 9 )
    axs[1].set_ylabel( 'Difference [barn/atom]' )
    axs[1].set_xlabel( 'Neutron wavelength [Aa]' )
    axs[1].set_xlim( 0.5, 7.0 )
    plots.save( fig, 'uij.svg' )

def eig3( u ):
    # Principal values (msd along the cartesian principal axes, Aa^2) of
    # uij (CIF convention) in the cell of the data file.
    cell = produce.cell
    A = review._lattice( cell )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    return np.linalg.eigvalsh( A @ N @ U @ N @ A.T )

def plot_vdos():
    review.plot_vdos( [ ( lbl, { e : compare.full_vdos( f, e )
                                 for e in elements } )
                        for lbl, f in dyn() ], fractions, 0.16 )

def janaf( tmax = 2300 ):
    return compare.janaf( 'Be-044', tmin = 100, tmax = tmax )

def plot_thermo():
    # Heat capacity and phonon energies from the entropy against NIST-JANAF
    # (per mol of atoms), and the deviations at 100, 200 and 298.15K.
    dev = review.plot_thermo( dyn(), 'Be-044', 2, 2300, CVT, tmin = 100 )
    T, cp, S = janaf()
    for lbl, f in dyn():
        c = 2 * compare.cv_file( f, CVT )
        s = 2 * compare.entropy_file( f, [ 298.15 ] )[0]
        print( f'{lbl}: Cv ' + ', '.join(
            f'{t:g}K {x:.3f} ({x / cp[t == T][0] - 1:+.1%})'
            for t, x in zip( CVT, c, strict = True ) ) + f'; S(298.15K) '
               f'{s:.2f} ({s / S[T == 298.15][0] - 1:+.1%}) J/(K mol BeO)' )
    return dev

def expansion():
    # Mean linear expansion coefficients (1/K) along a and c from the cells
    # of Hazen and Finger at room temperature (293K) and 543K.
    c0, c1 = cif_cell( 'cod_9014120.cif' ), cif_cell( 'cod_9015790.cif' )
    return tuple( ( c1[k] / c0[k] - 1 ) / ( 543 - 293 ) for k in ( 'a', 'c' ) )

def bulk_modulus():
    # Reuss bulk modulus (GPa) of the elastic constants of Bentle.
    C = elastic()
    M = np.zeros( ( 6, 6 ) )
    M[0, 0] = M[1, 1] = C['C11']
    M[0, 1] = M[1, 0] = C['C12']
    M[0, 2] = M[2, 0] = M[1, 2] = M[2, 1] = C['C13']
    M[2, 2] = C['C33']
    M[3, 3] = M[4, 4] = C['C44']
    M[5, 5] = C['C66']
    S = np.linalg.inv( M )
    return 1.0 / S[:3, :3].sum()

def cp_minus_cv( T = 298.15 ):
    # Cp - Cv (J/(K mol BeO)) = T V beta^2 K, with the mean expansion from
    # 293 to 543K (larger than at 298K, so an upper bound) and the Reuss
    # bulk modulus of the elastic constants.
    aa, ac = expansion()
    beta = 2 * aa + ac
    info = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    V = info.structure_info['volume'] * 1e-30 * NA / 2
    return T * V * beta**2 * bulk_modulus() * 1e9, aa, ac

CAL = 4.184
# Temperatures of the deviations from the calorimetry of Furukawa and
# Reilly (their Table 2, smoothed, printed to 0.001 cal/(K mol): below 40 K
# few digits, and adjusted to their extrapolation).
CVT_LOW = ( 20, 30, 40, 50, 60, 80, 100 )

def furukawa():
    # T (K), Cp and S (J/(K mol BeO)) of Table 2 of Furukawa and Reilly from
    # 15 K (below: extrapolated).
    r = [ x for x in rows( 'furukawa1968_table2.csv' )
          if float( x['T_K'] ) >= 15 ]
    return tuple( np.array( [ float( x[k] ) * ( 1 if k == 'T_K' else CAL )
                              for x in r ] )
                  for k in ( 'T_K', 'Cp_cal_per_K_mol', 'S_cal_per_K_mol' ) )

def cv_dev_low( f ):
    # {T: Cv/Cp - 1} of a data file against Furukawa and Reilly.
    T, cp, _ = furukawa()
    c = 2 * compare.cv_file( f, CVT_LOW )
    return { t : float( x / cp[t == T][0] - 1 )
             for t, x in zip( CVT_LOW, c, strict = True ) }

def plot_lowt():
    # Heat capacity of the candidates from 15 to 373 K against the smoothed
    # values of Furukawa and Reilly (Table 2), and the deviations.
    plt = plots.plt()
    T, cp, _ = furukawa()
    Tc = np.linspace( 10, 375, 200 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        axs[0].plot( Tc, 2 * compare.cv_file( f, Tc ), label = f'Cv, {lbl}',
                     **st )
        sel = T >= 20
        axs[1].plot( T[sel], 2 * compare.cv_file( f, T[sel] ) / cp[sel] - 1,
                     marker = 'o', ms = 2.5, label = lbl, **st )
    axs[0].plot( T, cp, 'ko', ms = 2.5, mfc = 'none',
                 label = compare.measured(
                     'Cp, Furukawa and Reilly 1968 (smoothed)' ) )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylim( 5e-3, 40 )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol BeO)]' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Cv / Cp - 1' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 375 )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'lowt.svg' )
    Tj, cpj, _ = janaf()
    print( 'Furukawa and Reilly / NIST-JANAF - 1: ' + ', '.join(
        f'{t:g}K {cp[t == T][0] / cpj[t == Tj][0] - 1:+.2%}'
        for t in CVT ) )
    for lbl, f in dyn():
        print( f'{lbl}: Cv / Cp(Furukawa and Reilly) - 1: ' + ', '.join(
            f'{t:g}K {v:+.1%}' for t, v in cv_dev_low( f ).items() ) )

def downs():
    # [(label, {element: (Ueq, error)})] at room temperature from Downs,
    # Ross and Gibbs 1985: their Table 1 (neutron and gamma-ray GSF-HO
    # refinements, Ueq = (2 U11 + U33) / 3), and from their Table 3 the
    # earlier neutron refinements (U = B / (8 pi^2)).
    res = []
    t1 = { r['refinement'] : r for r in rows( 'downs1985_table1.csv' ) }
    for key, lbl in ( ( 'GSF-HO', 'gamma-ray' ), ( 'Neutron', 'neutron' ) ):
        r = t1[key]
        res.append( ( lbl, { el : (
            ( 2 * float( r[f'U11_{el}'] ) + float( r[f'U33_{el}'] ) ) / 3,
            np.hypot( 2 * float( r[f'U11_{el}_err'] ),
                      float( r[f'U33_{el}_err'] ) ) / 3 )
                                     for el in elements } ) )
    b = 8 * np.pi**2
    res.extend( ( f'{r["study"]} {r["year"]}, {r["method"]}', {
        el : ( float( r[f'B_{el}'] ) / b, float( r[f'B_{el}_err'] ) / b )
        for el in elements } ) for r in rows( 'downs1985_table3.csv' )
                if r['method'].endswith( 'neutron' ) )
    return res

def ostheller():
    # Phonons measured by Ostheller et al. (Table I): [(branch, direction,
    # xi (r.l.u. along the directions of the plots, M and A at 0.5), q
    # (1/Aa), energy (meV))]. q of LA(Delta1) [0001] is q/qmax x 0.7177 (the
    # printed column uses 1.3446, the value along [01-10], while the
    # report plots the points at q/qmax x 0.7177).
    res = []
    for r in rows( 'ostheller1968_table1.csv' ):
        dn = 'Gamma-M' if r['direction'] == '[01-10]' else 'Gamma-A'
        z = float( r['q_over_qmax'] )
        qv = float( r['q_abs_invA'] )
        if r['type'].startswith( 'LA' ) and dn == 'Gamma-A':
            qv = z * 0.7177
        res.append( ( r['type'], dn, z / 2, qv, float( r['dE_meV'] ) ) )
    return res

def ost_branches():
    # {(branch, direction): (xi, q, E)} of ostheller().
    res = {}
    for b, dn, xi, qv, e in ostheller():
        res.setdefault( ( b, dn ), [] ).append( ( xi, qv, e ) )
    return { k : tuple( np.array( v ).T ) for k, v in res.items() }

def branch_devs( key ):
    # {(branch, direction): (mean, largest) of E(calc)/E(measured) - 1} for
    # the calculated branch closest (rms) to each measured branch.
    bands = review.phonopy_results( key )['bands']
    res = {}
    for ( b, dn ), ( xi, _, e ) in ost_branches().items():
        best = None
        for fr in bands[dn]['branches']:
            c = 1e3 * EV_PER_THZ * np.interp( xi, bands[dn]['xi'], fr )
            d = c / e - 1
            if best is None or np.sqrt( np.mean( d**2 ) ) < best[0]:
                best = ( np.sqrt( np.mean( d**2 ) ), float( np.mean( d ) ),
                         float( d[np.argmax( abs( d ) )] ) )
        res[( b, dn )] = best[1:]
    return res

def ost_slopes():
    # E/q (meV Aa) at the smallest measured q of the acoustic branches, and
    # hbar v of the sound waves of the elastic constants (same direction,
    # longitudinal or transverse polarised along c or in the plane).
    hv = { ( d, p ) : 6.582119569e-13 * 1e13 * v
           for d, p, _, v in sound_meas() }
    pairs = { ( 'TA(Σ1)', 'Gamma-M' ) : ( '[100]', '[001]' ),
              ( 'LA(Σ1)', 'Gamma-M' ) : ( '[100]', '[100]' ),
              ( 'TA(Δ5)', 'Gamma-A' ) : ( '[001]', '[100]' ),
              ( 'LA(Δ1)', 'Gamma-A' ) : ( '[001]', '[001]' ) }
    br = ost_branches()
    return { k : ( float( br[k][2][0] / br[k][1][0] ), hv[s] )
             for k, s in pairs.items() }

def print_ostheller():
    for k, ( s, h ) in ost_slopes().items():
        print( f'Ostheller {k}: E/q at the first point {s:.1f} meV Aa,'
               f' hbar v (elastic constants) {h:.1f} ({s / h - 1:+.1%})' )
    br = ost_branches()
    b, q0, e0 = br[( 'LA(Δ1)', 'Gamma-A' )][0][0], 0.4034, \
        br[( 'LA(Δ1)', 'Gamma-A' )][2][0]
    print( f'LA(Delta1) [0001] with the printed |q| ({q0}): E/q'
           f' {e0 / q0:.1f} meV Aa at xi {b:g}' )
    for key in ( 'phonondb', 'mp' ):
        for k, ( mean, mx ) in branch_devs( key ).items():
            print( f'{key} {k[0]} {k[1]}: mean {mean:+.1%}, largest'
                   f' {mx:+.1%}' )

def plot_msd():
    # msd of the candidates against the Ueq of Hazen and Finger (room
    # temperature, three crystals, and from 543 to 1183K).
    plt = plots.plt()
    T = np.linspace( 5, 1300, 60 )
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 3.8 ),
                             layout = 'constrained' )
    msd = [ [ review.msd_at( f, t ) for t in T ] for _, f in dyn() ]
    ht = hazen_ht()
    for k, ( ax, e ) in enumerate( zip( axs, elements, strict = True ) ):
        last = k == 1
        for ( lbl, _ ), m, st in zip( dyn(), msd, compare.styles(
                [ lb for lb, _ in dyn() ] ), strict = True ):
            ax.plot( T, [ v[e] for v in m ], label = lbl if last else None,
                     **st )
        for ( lbl, u ), mk in zip( hazen_rt(), 'dv^', strict = True ):
            ax.plot( [ 293 ], [ u[e] ], mk, ms = 5, mfc = 'none', color = 'k',
                     label = compare.measured(
                         f'Hazen and Finger 1986, X-ray, {lbl}' )
                     if last else None )
        for ( lbl, u ), mk, x in zip( downs(), 'sDPX', ( 300, 300, 310, 290 ),
                                      strict = True ):
            ax.errorbar( [ x ], [ u[e][0] ], yerr = [ u[e][1] ], fmt = mk,
                         ms = 5, mfc = 'none', color = 'C7', lw = 0.8,
                         label = compare.measured(
                             f'Downs et al. 1985, {lbl}' if ' ' not in lbl
                             else lbl )
                         if last else None )
        ax.plot( [ t for t, _ in ht ], [ u[e] for _, u in ht ], 'ko', ms = 4,
                 label = compare.measured( 'Hazen and Finger 1986, X-ray,'
                                           ' 543-1183K' ) if last else None )
        ax.set_title( e, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 1300 )
        ax.set_ylim( 0, None )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )
    for t, u in ht:
        print( f'Hazen and Finger {t:g}K: ' + ', '.join(
            f'{e} {u[e]:.5f} ' + ' '.join(
                f'{review.msd_at( f, t )[e] / u[e] - 1:+.1%}'
                for _, f in dyn() ) for e in elements )
               + ' (candidates / data - 1)' )
    for lbl, u in hazen_rt():
        print( f'Hazen and Finger 293K {lbl}: ' + ', '.join(
            f'{e} {u[e]:.5f} ' + ' '.join(
                f'{review.msd_at( f, 293 )[e] / u[e] - 1:+.1%}'
                for _, f in dyn() ) for e in elements ) )
    for lbl, u in downs():
        print( f'{lbl} 293K: ' + ', '.join(
            f'{e} {u[e][0]:.5f}({1e5 * u[e][1]:.0f}) ' + ' '.join(
                f'{review.msd_at( f, 293 )[e] / u[e][0] - 1:+.1%}'
                for _, f in dyn() ) for e in elements ) )
    for e in elements:
        s = slopes( e )
        print( f'{e}: dmsd/dT 543-1183K, Hazen and Finger {1e6 * s[0]:.2f}e-6'
               ' Aa^2/K (fit), candidates ' + ', '.join(
                   f'{1e6 * x:.2f}e-6' for x in s[1:] ) )

def slopes( e ):
    # Slope (Aa^2/K) of a straight line fitted to the Ueq of Hazen and
    # Finger from 543 to 1183K, and the same for the curves of the
    # candidates at those temperatures.
    ht = hazen_ht()
    T = np.array( [ t for t, _ in ht ] )
    res = [ np.polyfit( T, [ u[e] for _, u in ht ], 1 )[0] ]
    for _, f in dyn():
        res.append( np.polyfit( T, [ review.msd_at( f, t )[e] for t in T ],
                                1 )[0] )
    return [ float( x ) for x in res ]

def fermi():
    # Energies (eV) and total cross sections (barn per atom, from per BeO)
    # of Fermi et al. 1947 (EXFOR 11248002, velocity selector, and
    # 11248003, crystal spectrometer).
    res = {}
    for s in ( '11248002', '11248003' ):
        E, x, _ = compare.exfor( s )
        res[s] = ( E, x / 2 )
    return res

def xs_at( f, E, t = 293.15 ):
    m = NC.load( f'{f};temp={t}K' )
    return compare.total_xs( m, NC.ekin2wl( np.asarray( E ) ) )

def xs_ranges():
    # Mean ratio of the cross sections of the candidates to the data of
    # Fermi et al., below and above the Bragg cut-off (about 2.8meV, the
    # 100 reflection at 4.67Aa) and above 30meV.
    res = {}
    for lbl, f in dyn():
        r = {}
        for s, ( E, x ) in fermi().items():
            c = xs_at( f, E )
            for key, sel in ( ( 'below', E < 0.0026 ),
                              ( 'bragg', ( E > 0.003 ) & ( E < 0.03 ) ),
                              ( 'above', E >= 0.03 ) ):
                if sel.any():
                    r[f'{s}_{key}'] = ( float( np.mean( c[sel] / x[sel] ) )
                                        - 1, int( sel.sum() ) )
        res[lbl] = r
    return res

def plot_xs():
    # Total cross sections of the candidates at 293.15K against Fermi et al.
    plt = plots.plt()
    E = np.geomspace( 1e-3, 1.0, 600 )
    fig, ax = plt.subplots( figsize = ( 6.4, 4.0 ), layout = 'constrained' )
    for ( lbl, f ), st in zip( dyn(), compare.styles(
            [ lb for lb, _ in dyn() ] ), strict = True ):
        ax.plot( E, xs_at( f, E ), label = lbl, **st )
    for ( s, ( Ed, x ) ), mk in zip( fermi().items(), 'os', strict = True ):
        ax.plot( Ed, x, mk, ms = 3.5, mfc = 'none', color = 'k',
                 label = compare.measured( f'Fermi et al. 1947, EXFOR {s}' ) )
    ax.set_xscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Total cross section [barn/atom]' )
    ax.set_ylim( 0, 7 )
    ax.legend( frameon = False, fontsize = 7 )
    ax.set_title( 'BeO powder at 293.15 K', fontsize = 9 )
    plots.save( fig, 'xs.svg' )
    for lbl, r in xs_ranges().items():
        print( f'{lbl}: total xs / Fermi - 1: ' + ', '.join(
            f'{k} {v:+.1%} ({n} points)' for k, ( v, n ) in r.items() ) )

def zone_centre():
    # Optical frequencies and sound velocities against the calculations.
    meas = optical()
    for key in ( 'phonondb', 'mp' ):
        c = calc_optical( key )
        print( f'{key} at Gamma (meV): ' + ', '.join(
            f'{m} {v:.1f}' if v else f'{m} none' for m, v in c.items() ) )
        for m, vals in meas.items():
            for method, e, de in vals:
                if c[m]:
                    print( f'  {m} {method} {e:.1f}'
                           + ( f'({de:.1f})' if de else '' )
                           + f' meV: {key} {c[m] / e - 1:+.1%}' )
    print( 'phonondb at Gamma (THz): ' + str(
        review.phonopy_results()['gamma'] ) )
    for key in ( 'phonondb', 'mp' ):
        calc = { ( d, p ) : v for d, p, v
                 in review.phonopy_results( key )['sound'] }
        for d, p, _, v in sound_meas():
            print( f'sound {d} pol. {p}: elastic constants {v:.3f} km/s, '
                   f'{key} {calc[( d, p )]:.3f} '
                   f'({calc[( d, p )] / v - 1:+.1%})' )
    C, rho = elastic(), density()
    print( f'density {rho:.4f} g/cm3, elastic constants (GPa) {C}, Reuss '
           f'bulk modulus {bulk_modulus():.1f} GPa' )
    d, aa, ac = cp_minus_cv()
    print( f'Cp - Cv at 298.15K at most {d:.3f} J/(K mol BeO) (alpha_a '
           f'{aa:.2e}, alpha_c {ac:.2e} 1/K, 293-543K)' )

def plot_dispersion():
    # Branches of phonondb and of the Materials Project, with the phonons
    # measured by neutron scattering, the optical frequencies at Gamma and
    # the sound velocities of the elastic constants (lines from Gamma).
    plt = plots.plt()
    calc = { PDB : review.phonopy_results()['bands'],
             MP : review.phonopy_results( 'mp' )['bands'] }
    sts = dict( zip( calc, compare.styles( list( calc ) ), strict = True ) )
    meas = optical()
    sv = sound_meas()
    a, c = produce.cell['a'], produce.cell['c']
    qlen = { 'Gamma-M' : 2 / ( np.sqrt( 3 ) * a ), 'Gamma-A' : 1 / c }
    fig, axs = plt.subplots( 1, 2, figsize = ( 8.0, 4.4 ), sharey = True,
                             layout = 'constrained' )
    for ax, dn in zip( axs, directions, strict = True ):
        for lbl, b in calc.items():
            st = sts[lbl]
            for i, f in enumerate( b[dn]['branches'] ):
                ax.plot( b[dn]['xi'], 1e3 * EV_PER_THZ * np.asarray( f ),
                         lw = 0.8, color = st['color'],
                         ls = st.get( 'ls', '-' ),
                         label = lbl if i == 0 else None )
        e = [ v for vals in meas.values() for m, v, _ in vals
              if m == 'optical' ]
        ax.plot( [ 0.004 ] * len( e ), e, 'ks', mfc = 'none', ms = 5,
                 label = compare.measured( 'infrared and Raman, Loh 1968' ) )
        first = True
        for ( _, d ), ( xi, _, e ) in ost_branches().items():
            if d == dn:
                ax.plot( xi, e, 'ko', ms = 3.5, mfc = 'none',
                         label = compare.measured(
                             'neutron, Ostheller et al. 1968' )
                         if first else None )
                first = False
        for i, ( _, _, _, v ) in enumerate( x for x in sv if x[2] == dn ):
            x = np.array( [ 0, 0.12 ] )
            ax.plot( x, 4.135667696 * v * x * qlen[dn] * 10,
                     'k-', lw = 1.2, label = compare.measured(
                         'sound, Bentle 1966' ) if i == 0 else None )
        ax.set_title( dn, fontsize = 9 )
        ax.set_xlim( 0, 0.5 )
        ax.set_xlabel( 'xi [r.l.u.]' )
    axs[0].legend( frameon = False, fontsize = 6, loc = 'lower right' )
    axs[0].set_ylabel( 'Energy [meV]' )
    axs[0].set_ylim( 0, 145 )
    plots.save( fig, 'dispersion.svg' )

def element_data():
    # Free atom cross sections of NCrystal (scattering + 1/v absorption)
    # against EXFOR above 1 eV: sintered Be metal (Harvey et al. 1982) and
    # O2 gas (Melkonian 1949, per O atom as given).
    def free( el, E ):
        a = NC.atomDB( el )
        return a.freeScatteringXS() + a.captureXS() * np.sqrt( 0.0253 / E )
    for s, el in ( ( '13733002', 'Be' ), ( '11150005', 'O' ) ):
        E, x, _ = compare.exfor( s )
        sel = E >= 1.0
        r = x[sel] / free( el, E[sel] ) - 1
        print( f'EXFOR {s} ({el}), {sel.sum()} points {E[sel].min():g} to'
               f' {E[sel].max():g} eV: data / NCrystal free - 1 mean'
               f' {r.mean():+.2%}, range {r.min():+.1%} to {r.max():+.1%};'
               f' NCrystal free {free( el, 5.0 ):.4f} b at 5 eV' )
    for el in elements:
        a = NC.atomDB( el )
        print( f'{el}: {a}' )

def summary():
    review.summary( [ ( lbl, f ) for lbl, f in dyn() ], elements )
    review.phonopy_summary( ( 'phonondb', 'mp' ) )
    for key in ( 'phonondb', 'mp' ):
        d = review.phonopy_results( key )
        print( f'{key} cell', d['cell'], 'positions', d['positions'],
               'setting', d['setting'] )
    for lbl, f in dyn():
        m = review.msd_at( f, 20 )
        print( f'{lbl}: msd at 20K ' + ', '.join( f'{e} {m[e]:.5f}'
                                                   for e in elements ) )

KB = 8.617333262e-5   # eV/K

def furukawa_text():
    return { ( r['quantity'], r['note'] ) : float( r['value'] )
             for r in rows( 'furukawa1968_text.csv' ) }

def debye_elastic():
    # Debye temperature (K) at 0 K of the elastic constants of Bentle and
    # the density of the data file: mean of 1/v^3 of the three waves over
    # all directions (Christoffel equation, Gauss-Legendre in cos(theta)).
    C, rho = elastic(), 1e3 * density()
    M = np.zeros( ( 6, 6 ) )
    M[0, 0] = M[1, 1] = C['C11']
    M[0, 1] = M[1, 0] = C['C12']
    M[0, 2] = M[2, 0] = M[1, 2] = M[2, 1] = C['C13']
    M[2, 2] = C['C33']
    M[3, 3] = M[4, 4] = C['C44']
    M[5, 5] = C['C66']
    voigt = { ( 0, 0 ) : 0, ( 1, 1 ) : 1, ( 2, 2 ) : 2, ( 1, 2 ) : 3,
              ( 2, 1 ) : 3, ( 0, 2 ) : 4, ( 2, 0 ) : 4, ( 0, 1 ) : 5,
              ( 1, 0 ) : 5 }
    ct, wt = np.polynomial.legendre.leggauss( 40 )
    nphi = 72
    s = 0.0
    for c, w in zip( ct, wt, strict = True ):
        for ph in np.linspace( 0, 2 * np.pi, nphi, endpoint = False ):
            st = np.sqrt( 1 - c * c )
            n = np.array( [ st * np.cos( ph ), st * np.sin( ph ), c ] )
            G = np.array( [ [ sum( M[voigt[( i, j )], voigt[( k, m )]]
                                   * n[j] * n[m] for j in range( 3 )
                                   for m in range( 3 ) )
                              for k in range( 3 ) ] for i in range( 3 ) ] )
            v = np.sqrt( 1e9 * np.linalg.eigvalsh( G ) / rho )
            s += w * np.sum( v**-3.0 ) * 2 * np.pi / nphi
    vm = ( s / ( 4 * np.pi ) / 3 )**( -1 / 3 )
    info = NC.createInfo( str( matutils.subdir( 'results' ) / fn ) )
    vat = info.structure_info['volume'] * 1e-30 / 4
    return ( 6.62607015e-34 / 1.380649e-23 * ( 3 / ( 4 * np.pi * vat ) )
             **( 1 / 3 ) * vm ), vm

THETA_T = ( 20, 30, 40 )

def theta_eff( cv, T ):
    # Debye temperature (K) whose heat capacity per atom at T (K) is cv
    # (J/(K mol atoms)).
    from scipy.optimize import brentq
    R = 8.314462618
    def debye( th ):
        x = np.linspace( 1e-6, th / T, 4000 )
        return 9 * R * ( T / th )**3 * np.trapezoid(
            x**4 * np.exp( x ) / np.expm1( x )**2, x )
    return brentq( lambda th : debye( th ) - cv, 100, 5000 )

def theta_file( f, T = 30 ):
    return theta_eff( compare.cv_file( f, [ T ] )[0], T )

def theta_meas( T = 30 ):
    Tf, cp, _ = furukawa()
    return theta_eff( cp[Tf == T][0] / 2, T )

def print_debye():
    th, vm = debye_elastic()
    ft = furukawa_text()
    print( f'Debye temperature at 0 K: elastic constants {th:.0f} K (mean'
           f' sound velocity {vm:.0f} m/s), Furukawa and Reilly'
           f' {ft[( "debye_temperature_0K", "extrapolation of this study" )]:g}'
           ' K' )
    for lbl, f in dyn():
        info = NC.createInfo( str( f ) )
        E = np.arange( 1, 31 ) * 1e-3
        g = sum( d.fraction * np.interp( E, *compare.full_vdos(
            f, d.atomData.displayLabel() ) ) for d in info.dyninfos )
        r = g / ( 3 * E**2 / ( KB * th )**3 )
        print( f'{lbl}: VDOS / Debye law ({th:.0f} K) at 1 to 30 meV: '
               + ' '.join( f'{x:.2f}' for x in r ) )
    for T in THETA_T:
        print( f'Debye temperature from the heat capacity at {T} K:'
               f' Furukawa and Reilly {theta_meas( T ):.0f} K, ' + ', '.join(
                   f'{lbl} {theta_file( f, T ):.0f} K' for lbl, f in dyn() ) )

# Numbers for the comments of the validation plots and the summary, for
# the data file ('file'), phonondb ('pdb') and the Materials Project
# ('mp').
def nums():
    T, cp, S = janaf()
    keys = ( ( 'file', matutils.subdir( 'results' ) / fn ),
             ( 'pdb', out( fn_pdb ) ), ( 'mp', out( fn_mp ) ) )
    res = {}
    for ( key, f ), ( lbl, _ ) in zip( keys, dyn(), strict = True ):
        c = 2 * compare.cv_file( f, CVT )
        res[key] = {
            'cv' : { t : float( x / cp[t == T][0] - 1 )
                     for t, x in zip( CVT, c, strict = True ) },
            's298' : float( 2 * compare.entropy_file( f, [ 298.15 ] )[0]
                            / S[T == 298.15][0] - 1 ),
            'm293' : review.msd_at( f, 293 ),
            'debye' : theta_file( f ),
            'low' : cv_dev_low( f ),
            'xs' : xs_ranges()[lbl],
            'downs' : { e : review.msd_at( f, 293 )[e] / downs()[0][1][e][0]
                        - 1 for e in elements },
            'ht' : { e : [ review.msd_at( f, t )[e] / u[e] - 1
                           for t, u in hazen_ht() ] for e in elements },
            'slope' : { e : slopes( e )[1 + [ k for k, _ in keys ].index(
                key )] for e in elements } }
    return res

def pct( x, d = 0 ):
    return f'{100 * x:+.{d}f}%'

def q( text ):
    return json.dumps( text, ensure_ascii = False )

def sv_devs( key ):
    # Sound velocities of a calculation over those of the elastic
    # constants - 1: {(propagation, polarisation): deviation}.
    calc = { ( d, p ) : v for d, p, v in review.phonopy_results( key )[
        'sound'] }
    return { ( d, p ) : calc[( d, p )] / v - 1 for d, p, _, v in sound_meas() }

def opt_devs( key ):
    # Optical frequencies of a calculation over the measured ones - 1.
    c = calc_optical( key )
    return { ( m, method ) : c[m] / e - 1 for m, vals in optical().items()
             for method, e, _ in vals if c[m] }

def validation():
    n = nums()
    f, p, mp = n['file'], n['pdb'], n['mp']
    th_el, _ = debye_elastic()
    dcv, _, _ = cp_minus_cv()
    T, cp, _ = janaf()
    svm = sv_devs( 'mp' )
    op, om = opt_devs( 'phonondb' ), opt_devs( 'mp' )
    sl = { e : slopes( e )[0] for e in elements }
    def m( key, el ):
        return n[key]['m293'][el]
    bp, bm = branch_devs( 'phonondb' ), branch_devs( 'mp' )
    la = ( 'LA(Δ1)', 'Gamma-A' )
    def brange( bd ):
        v = [ x[0] for k, x in bd.items() if k != la ]
        return f'{pct( max( v ) )} to {pct( min( v ) )}'
    def low( d, temps ):
        return ', '.join( pct( d['low'][t] if t in d['low'] else d['cv'][t],
                               1 ) for t in temps )
    osl = ost_slopes()
    thm = theta_meas()
    dw = downs()
    reason_pdb = (
        'VDOS from the PBEsol phonon calculation of phonondb (mp-2542, with'
        ' Born charges). Its zone-centre optical frequencies are within'
        f' {100 * max( abs( v ) for v in op.values() ):.0f}% of the measured'
        ' ones, but its branches are on average'
        f' {brange( bp )} from the phonons measured by neutron scattering'
        ' along [01-10] and [0001] (the longitudinal acoustic branch along'
        f' [0001]: {pct( bp[la][0] )}). Its harmonic heat capacity is'
        f' {low( p, ( 20, 50, 100, 200 ) )} from the measured one at 20, 50,'
        f' 100 and 200 K (the file: {low( f, ( 20, 50, 100, 200 ) )}), and'
        f' its entropy at 298.15 K {pct( p["s298"], 1 )}. Its mean squared'
        f' displacements at 293 K are {m( "pdb", "Be" ):.5f} (Be) and'
        f' {m( "pdb", "O" ):.5f} Å² (O), against {m( "file", "Be" ):.5f} and'
        f' {m( "file", "O" ):.5f} Å² for the file. Its total cross sections'
        ' are those of the file within 0.1%.' )
    reason_mp = (
        'VDOS from the force constants and Born charges of the Materials'
        ' Project (mp-2542, pheasy). Its zone-centre optical frequencies are'
        f' within {100 * max( abs( v ) for v in om.values() ):.0f}% of the'
        f' measured ones, but its branches are'
        f' on average {brange( bm )} from the phonons measured by neutron'
        ' scattering (the longitudinal acoustic branch along [0001]:'
        f' {pct( bm[la][0] )}), and its longitudinal sound velocity along'
        f' [001] is {pct( svm[( "[001]", "[001]" )], 0 )} from that of the'
        ' elastic constants. Its harmonic heat capacity is'
        f' {low( mp, ( 20, 50, 100, 200 ) )} from the measured one at 20, 50,'
        f' 100 and 200 K, and its entropy at 298.15 K {pct( mp["s298"], 1 )}.'
        f' Its mean squared displacements at 293 K are {m( "mp", "Be" ):.5f}'
        f' (Be) and {m( "mp", "O" ):.5f} Å² (O).' )
    cp_comment = (
        'Smoothed values of the adiabatic calorimetry of Furukawa and Reilly'
        ' 1968 on sintered BeO from 15 to 373 K (their Table 2, measured from'
        ' 15.6 K, stated uncertainty 0.1% above 100 K and up to 5 to 10% at'
        ' 15 K), and NIST-JANAF table Be-044 (an evaluation which follows'
        ' them below 300 K, shown as calculated). The harmonic Cv of the file'
        f' is {low( f, ( 20, 30, 50 ) )} from the measured Cp at 20, 30 and'
        f' 50 K, {pct( f["low"][80], 1 )} at 80 K,'
        f' {pct( f["cv"][100], 1 )} at 100 K, {pct( f["cv"][200], 1 )} at'
        f' 200 K and {pct( f["cv"][298.15], 1 )} at 298.15 K, where Cp - Cv'
        f' is at most {dcv:.2f} J/(K mol)'
        f' ({100 * dcv / cp[T == 298.15][0]:.1f}%, from the thermal expansion'
        ' of Hazen and Finger and the elastic constants of Bentle). The'
        f' measured heat capacity at 30 K is that of a Debye temperature of'
        f' {thm:.0f} K, that of the file of {f["debye"]:.0f} K (elastic'
        f' constants of Bentle: {th_el:.0f} K at 0 K). phonondb (extra'
        f' curve): {low( p, ( 20, 50, 100, 298.15 ) )} at 20, 50, 100 and'
        f' 298.15 K, Debye temperature at 30 K {p["debye"]:.0f} K.' )
    s_comment = (
        'Entropy from the calorimetry of Furukawa and Reilly 1968 (their'
        ' Table 2, up to 373 K, with their extrapolation below 15 K), and'
        ' NIST-JANAF table Be-044, which follows it (S(298.15 K) = 13.77(21)'
        ' J/(K mol)). The harmonic entropy of the file at 298.15 K is'
        f' {pct( f["s298"], 1 )} from it, that of phonondb'
        f' {pct( p["s298"], 1 )} and that of the Materials Project'
        f' {pct( mp["s298"], 1 )}. Anharmonic softening can raise the'
        ' measured entropy above a harmonic one, never lower it.' )
    def msd_comment( el ):
        ht = n['file']['ht'][el]
        rt = [ u[el] for _, u in hazen_rt() ]
        ug, un = dw[0][1][el], dw[1][1][el]
        return (
            'Gamma-ray diffraction (103 keV) on a single crystal at room'
            ' temperature (Downs, Ross and Gibbs 1985, refinement of the high'
            f' order data GSF-HO, Ueq = (2 U11 + U33)/3): {ug[0]:.5f}'
            f'({1e5 * ug[1]:.0f}) Å², where the file gives'
            f' {m( "file", el ):.5f} Å² at 293 K'
            f' ({pct( n["file"]["downs"][el], 1 )}), phonondb'
            f' {m( "pdb", el ):.5f} and the Materials Project'
            f' {m( "mp", el ):.5f} Å². Their neutron refinement of the same'
            f' crystal (extra, strong extinction) gives {un[0]:.5f} Å², and'
            ' two earlier neutron refinements as given by them are extra too.'
            ' X-ray diffraction on single crystals of synthetic BeO (Hazen and'
            ' Finger 1986, as given in COD, uij symmetrised for the site 3m):'
            ' one crystal from 543 to 1183 K, and three crystals at room'
            ' temperature (extra), which scatter by'
            f' {pct( max( rt ) / min( rt ) - 1 )} among themselves. From 543'
            f' to 1183 K the curve of the file is {pct( min( ht ) )} to'
            f' {pct( max( ht ) )} from the measured values, and its slope'
            f' {pct( n["file"]["slope"][el] / sl[el] - 1 )} from that of a'
            f' straight line through them ({1e6 * sl[el]:.2f}e-6 Å²/K).' )
    disp_comment = (
        'Phonons measured by inelastic neutron scattering on a single'
        ' crystal at room temperature (Ostheller, Schmunk and Kearney 1968,'
        ' Table I of the report: transverse and longitudinal acoustic'
        ' branches and the low optical branch along [01-10], transverse'
        ' acoustic, transverse optical and longitudinal acoustic branches'
        ' along [0001]). The wave vectors of the longitudinal acoustic'
        ' branch along [0001] are q/qmax x 0.7177 1/Å, as plotted in the'
        ' report (its table gives q/qmax x 1.3446 1/Å, the value along'
        ' [01-10]). At the zone centre: the infrared and Raman frequencies'
        ' of Loh (1968) as quoted in that report. Lines from the zone'
        ' centre: sound velocities of the elastic constants of Bentle (1966,'
        ' pulse echo, as given in the abstract) and the density of the file,'
        f' {density():.3f} g/cm³. At their first points the measured'
        ' acoustic branches are within'
        f' {100 * max( abs( s / h - 1 ) for s, h in osl.values() ):.1f}% of'
        ' the slopes of the elastic constants. phonondb (PBEsol, with Born'
        ' charges) gives the optical frequencies at the zone centre within'
        f' {100 * max( abs( v ) for v in op.values() ):.0f}%, but its'
        f' branches are on average {brange( bp )} from the measured ones'
        f' (the longitudinal acoustic branch along [0001]: {pct( bp[la][0] )}).'
        ' The phonon spectra of the file come from another calculation,'
        ' whose branches are not available.' )
    xs = f['xs']
    xs_comment = (
        'Transmission of microcrystalline BeO powder at room temperature'
        ' (Fermi, Sturm and Sachs 1947), with a mechanical velocity selector'
        ' and with a crystal spectrometer. Above 30 meV the file is'
        f' {pct( xs["11248002_above"][0], 1 )} and'
        f' {pct( xs["11248003_above"][0], 1 )} from the two data sets. Below'
        ' 30 meV the measured edges are broadened by the resolution, and'
        ' below the Bragg cut-off at 3.7 meV the measured 1.2 to 1.7 b/atom'
        ' are far above the calculated 0.25 b/atom (inelastic scattering and'
        ' absorption), perhaps from small-angle scattering by the fine'
        ' powder. phonondb and the Materials Project give the same cross'
        ' sections within 0.1%.' )
    line_reason = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap: the largest second difference along a branch'
        ' is {:.2f} THz, and the curves were checked by eye.' )
    d2 = { k : max( review.phonopy_results( k )['bands'][dn][
        'max_second_difference'] for dn in directions )
           for k in ( 'phonondb', 'mp' ) }
    vectors = ', '.join( f'"{d}" = {v}' for d, v in dir_vectors.items() )
    no_vdos = ( 'No measured phonon spectrum of BeO was found in open'
                ' sources. The phonons measured by neutron scattering, the'
                ' zone-centre frequencies and the sound velocities are in the'
                ' plot of the phonon dispersion.' )
    msd_plots = ''.join( f'''
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 1300

[[plot.data]]
literature = "hazen1986_beo_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "downs1985_beo_{el.lower()}_gamma"
element = "{el}"

[[plot.data]]
literature = "hazen1986_beo_{el.lower()}_rt"
element = "{el}"
extra = true

[[plot.data]]
literature = "downs1985_beo_{el.lower()}_neutron"
element = "{el}"
extra = true

[[plot.data]]
literature = "downs1985_beo_{el.lower()}_earlier"
element = "{el}"
extra = true
''' for el in elements )
    return f'''\
# Validation of {fn} against the heat capacity and entropy from
# calorimetry, the displacements from diffraction, the phonons measured by
# neutron scattering, the zone-centre frequencies and sound velocities, and
# total cross sections.

[[datafile]]
file = "{fn_pdb}"
label = "phonondb (PBEsol)"
reason = {q( reason_pdb )}
extra = true

[[datafile]]
file = "{fn_mp}"
label = "Materials Project (pheasy)"
reason = {q( reason_mp )}
extra = true

[[plot]]
kind = "total_xs"
title = "powder at room temperature"
cfg = [""]
comment = {q( xs_comment )}
xmin = 1e-3
xmax = 1

[[plot.data]]
exfor = "11248002"
divide_by = 2

[[plot.data]]
exfor = "11248003"
divide_by = 2

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 10
xmax = 2300

[[plot.data]]
literature = "furukawa1968_beo"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "janaf_be044_beo"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 10
xmax = 2300

[[plot.data]]
literature = "furukawa1968_beo_entropy"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "janaf_be044_beo_entropy"
divide_by = 2
gamma = [0, 0]
{msd_plots}
[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = {q( no_vdos )}

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-M", "Gamma-A"]
direction_vectors = {{ {vectors} }}
comment = {q( disp_comment )}

[[plot.data]]
literature = "ostheller1968_beo_branches"

[[plot.data]]
literature = "ostheller1968_beo_gamma"

[[plot.data]]
literature = "bentle1966_beo_sound"

[[plot.data]]
literature = "togo_phonondb_mp2542_beo"
line = true
line_reason = {q( line_reason.format( d2['phonondb'] ) )}
vdos_of_datafile = "{fn_pdb}"

[[plot.data]]
literature = "materialsproject_mp2542_beo"
line = true
line_reason = {q( line_reason.format( d2['mp'] ) )}
vdos_of_datafile = "{fn_mp}"
extra = true
'''

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

JANAF = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
             ' Edition, table Be-044 (beryllium oxide, alpha)', 'Journal of'
             ' Physical and Chemical Reference Data, Monograph 9 (1998)',
             1998, '10.18434/T42S31' )
HAZEN = ref( [ 'R.M.Hazen', 'L.W.Finger' ], 'High-pressure and'
             ' high-temperature crystal chemistry of beryllium oxide',
             'Journal of Applied Physics 59 (1986) 3728-3733', 1986,
             '10.1063/1.336756' )
OSTHELLER = ref( [ 'G.L.Ostheller', 'R.E.Schmunk', 'R.J.Kearney' ], 'Phonon'
                 ' dispersion relation of beryllium oxide', 'Report IN-1129,'
                 ' Idaho Nuclear Corporation (1968)', 1968,
                 '10.2172/4508063' )
BENTLE = ref( [ 'G.G.Bentle' ], 'Elastic constants of single-crystal BeO at'
              ' room temperature', 'Journal of the American Ceramic Society'
              ' 49 (1966) 125-128', 1966,
              '10.1111/j.1151-2916.1966.tb15389.x' )
PHONONDB_REF = ref( [ 'A.Togo' ], 'First-principles phonon calculations with'
                    ' phonopy and phono3py', 'Journal of the Physical Society'
                    ' of Japan 92 (2023) 012001', 2023,
                    '10.7566/JPSJ.92.012001' )
MP_REF = {
    'authors' : [ 'A.Jain', 'S.P.Ong', 'G.Hautier', 'W.Chen', 'W.D.Richards',
                  'S.Dacek', 'S.Cholia', 'D.Gunter', 'D.Skinner', 'G.Ceder',
                  'K.A.Persson' ],
    'title' : 'Commentary: The Materials Project: A materials genome approach'
    ' to accelerating materials innovation',
    'publication' : 'APL Materials 1 (2013) 011002', 'year' : 2013,
    'doi' : '10.1063/1.4812323' }

def export_bands( key, ident, reference, origin, stated_at ):
    bands = review.phonopy_results( key )['bands']
    series = [ { 'direction' : dn, 'xi' : b['xi'],
                 'frequency_THz' : [ x + 0.0 for x in fr ] }
               for dn, b in bands.items() for fr in b['branches'] ]
    compare.export_literature(
        ident, reference, origin + ', along (xi,0,0) (Gamma-M) and (0,0,xi)'
        ' (Gamma-A), xi in reciprocal lattice units of the hexagonal cell in'
        ' steps of 0.01, one series per branch, followed through crossings'
        ' by the overlap of the eigenvectors at neighbouring wave vectors.',
        'dispersion', series, terms = 'CC-BY-4.0', stated_at = stated_at,
        calculated = True )

def export_hazen():
    for el in elements:
        ht = hazen_ht()
        compare.export_literature(
            f'hazen1986_beo_{el.lower()}', HAZEN,
            f'Mean squared displacement (Ueq) of {el} in BeO from 543 to 1183'
            ' K, from the anisotropic displacements of X-ray diffraction on a'
            ' single crystal of synthetic BeO in a heater, as given in COD'
            ' 9015790, 9015050, 9016112, 9014809 and 9014057, with U12 set'
            ' to U11/2 as the site symmetry 3m requires (several entries'
            ' break it by up to 0.0004 Aa^2).', 'msd',
            [ { 'temperatures_K' : [ t for t, _ in ht ],
                'msd_AA2' : [ round( u[el], 6 ) for _, u in ht ] } ] )
        compare.export_literature(
            f'hazen1986_beo_{el.lower()}_rt', HAZEN,
            f'Mean squared displacement (Ueq) of {el} in BeO at room'
            ' temperature (taken as 293 K), from the anisotropic displacements'
            ' of X-ray diffraction on three single crystals of synthetic BeO'
            ' (crystals 1 and 2 in air, crystal 3 in its mount), as given in'
            ' COD 9014120, 9014858 and 9014411, with U12 set to U11/2 as the'
            ' site symmetry 3m requires. One series per crystal.', 'msd',
            [ { 'temperatures_K' : [ 293.0 ],
                'msd_AA2' : [ round( u[el], 6 ) ] }
              for _, u in hazen_rt() ] )

FURUKAWA = ref( [ 'G.T.Furukawa', 'M.L.Reilly' ], 'Heat capacity and'
                ' thermodynamic properties of beryllium oxide, BeO, from 15'
                ' to 370 K', 'NBS Report 9905 (1968) 28-47', 1968,
                '10.6028/nbs.rpt.9905' )
DOWNS = ref( [ 'J.W.Downs', 'F.K.Ross', 'G.V.Gibbs' ], 'The effects of'
             ' extinction on the refined structural parameters of'
             ' crystalline BeO: a neutron and gamma-ray diffraction study',
             'Acta Crystallographica B41 (1985) 425-431', 1985,
             '10.1107/S0108768185002403' )

def export_furukawa():
    T, cp, S = furukawa()
    for ident, qn, k, v, what in (
            ( 'furukawa1968_beo', 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( 'furukawa1968_beo_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
        compare.export_literature(
            ident, FURUKAWA, f'{what} of BeO per mol of BeO from 15 to 373.15'
            ' K, from adiabatic calorimetry on sintered BeO (77.354 g,'
            ' crystallites of about 3e-6 m) from 15.6 to 370 K: the smoothed'
            ' values of Table 2 of the report (cal = 4.184 J), whose values'
            ' below 40 K were adjusted to an extrapolation below 15 K, and'
            ' whose entropy includes it. Stated uncertainty of the heat'
            ' capacity 0.1% above 100 K and up to 5 to 10% at 15 K. Values'
            ' printed to 0.001 cal/(K mol).', qn,
            [ { 'temperatures_K' : T.tolist(),
                k : [ round( x, 4 ) for x in v ] } ] )

def export_downs():
    dw = downs()
    for el in elements:
        for suffix, sel, what in (
                ( 'gamma', dw[:1], 'gamma-ray diffraction (103 keV) on a'
                  ' single crystal of BeO at room temperature (taken as 293'
                  ' K), refinement of the high order data (sin(theta)/lambda'
                  ' 0.85 to 1.16 1/Aa) with the model GSF-HO, from U11 and'
                  ' U33 of Table 1, Ueq = (2 U11 + U33)/3, with the esds' ),
                ( 'neutron', dw[1:2], 'neutron diffraction on the same'
                  ' single crystal at room temperature (taken as 293 K),'
                  ' strongly affected by extinction (goodness of fit 3.9),'
                  ' from U11 and U33 of Table 1, Ueq = (2 U11 + U33)/3, with'
                  ' the esds' ),
                ( 'earlier', dw[2:], 'earlier neutron refinements as given'
                  ' in Table 3 of the publication: Pryor and Sabine 1964'
                  ' (powder) and Sabine and Hogg 1969 (single crystal), U = B'
                  ' / (8 pi^2) with the esds, temperature not given (taken as'
                  ' 293 K). One series per refinement' ) ):
            compare.export_literature(
                f'downs1985_beo_{el.lower()}_{suffix}', DOWNS,
                f'Mean squared displacement (Ueq) of {el} in BeO from {what}.',
                'msd', [ { 'temperatures_K' : [ 293.0 ],
                           'msd_AA2' : [ round( u[el][0], 6 ) ],
                           'msd_err_AA2' : [ round( u[el][1], 6 ) ] }
                         for _, u in sel ] )

def export_ostheller():
    series = [ { 'temperature_K' : 293.0, 'direction' : dn, 'branch' : b,
                 'xi' : [ round( x, 4 ) for x in xi ],
                 'energy_meV' : e.tolist() }
               for ( b, dn ), ( xi, _, e ) in ost_branches().items() ]
    compare.export_literature(
        'ostheller1968_beo_branches', OSTHELLER,
        'Phonons of BeO measured by inelastic neutron scattering (triple'
        ' axis spectrometer) on a single crystal at room temperature (taken'
        ' as 293 K), from Table I of the report: energy transfer against'
        ' q/qmax along [01-10] (Gamma-M) and [0001] (Gamma-A), here xi ='
        ' (q/qmax)/2 in reciprocal lattice units of the hexagonal cell, M'
        ' and A at 0.5. Branch labels as published. The |q| column of the'
        ' table for LA(Delta1) [0001] is q/qmax x 1.3446 1/Aa, the value'
        ' along [01-10], while the report plots these points at q/qmax x'
        ' 0.7177 1/Aa (its Figure 4), which is taken here. No uncertainties'
        ' of the energies are given (the peak widths are not, as the report'
        ' says). One series per branch.', 'dispersion', series )

def export_janaf():
    T, cp, S = janaf()
    for ident, qn, k, v, what in (
            ( 'janaf_be044_beo', 'heat_capacity', 'cp_J_per_K_mol', cp,
              'Heat capacity' ),
            ( 'janaf_be044_beo_entropy', 'entropy', 's_J_per_K_mol', S,
              'Entropy' ) ):
        compare.export_literature(
            ident, JANAF, f'{what} of crystalline alpha-BeO per mol of BeO,'
            ' from 100 to 2300 K, from table Be-044 of NIST-JANAF. An'
            ' evaluation of calorimetry (below 300 K the measurements of'
            ' Furukawa and Reilly 1968), so shown as calculated.', qn,
            [ { 'temperatures_K' : T.tolist(), k : v.tolist() } ],
            calculated = True )

def datalib():
    # Files for ncrystal-datalib, for the proposed data file (the data lines
    # of NCrystal 4.4.6 with a new header), with phonondb and the Materials
    # Project as extra data files.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_pdb )
    compare.export_datafile( fn_mp )
    export_janaf()
    export_furukawa()
    export_hazen()
    export_downs()
    export_ostheller()
    modes = { 'E2 low' : 'E2', 'E2 high' : 'E2', 'E1 TO' : 'E1 (TO)',
              'E1 LO' : 'E1 (LO)', 'A1 LO' : 'A1 (LO)' }
    series = []
    for mode, vals in optical().items():
        for method, e, de in vals:
            if method == 'neutron':
                continue
            s = { 'temperature_K' : 293.0, 'direction' : 'Gamma',
                  'branch' : modes[mode], 'xi' : [ 0.0 ],
                  'energy_meV' : [ round( e, 2 ) ] }
            if de:
                s['energy_err_meV'] = [ round( de, 2 ) ]
            if mode.startswith( 'E2' ):
                s['method'] = 'Raman'
            series.append( s )
    compare.export_literature(
        'ostheller1968_beo_gamma', OSTHELLER,
        'Energies of the optical phonons of BeO at the zone centre at room'
        ' temperature (taken as 293 K): the infrared and Raman frequencies'
        ' of E. Loh, Physical Review 166 (1968) 673, as quoted in the text of'
        ' the report (340, 684(9.5), 725, 1095 and 1085 1/cm for E2, E2,'
        ' E1 transverse, E1 longitudinal and A1 longitudinal, converted to'
        ' meV). One series per mode.', 'dispersion', series )
    rho = density()
    compare.export_literature(
        'bentle1966_beo_sound', BENTLE,
        'Sound velocities of BeO at room temperature (taken as 293 K), from'
        ' the elastic constants measured by ultrasonic pulse echo on single'
        ' crystals, as given in the abstract of the publication (C11 = 470,'
        ' C12 = 168, C13 = 119, C33 = 494, C44 = 153 GPa, C66 = (C11-C12)/2),'
        f' v = sqrt(C/rho) with the X-ray density {rho:.3f} g/cm3, along'
        ' [001] (Gamma-A: C33, C44) and in the basal plane, where they do not'
        ' depend on the direction (Gamma-M: C11, C66, C44), one series per'
        ' wave, with the polarisation of the transverse waves (TA) in its'
        ' label.', 'sound_velocity', [ {
            'temperature_K' : 293.0, 'direction' : dn,
            'branch' : 'LA' if p == d else f'TA {p}',
            'velocity_m_per_s' : round( 1e3 * v ), 'method' : 'ultrasound' }
                                       for d, p, dn, v in sound_meas() ] )
    uuid = produce.phonondb_uuid
    export_bands(
        'phonondb', 'togo_phonondb_mp2542_beo', PHONONDB_REF,
        'Phonon branches of BeO calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        ' from Born charges), entry mp-2542,'
        f' https://mdr.nims.go.jp/datasets/{uuid}, the same calculation as'
        f' the phonon spectra of {fn_pdb}',
        f'https://mdr.nims.go.jp/datasets/{uuid}' )
    export_bands(
        'mp', 'materialsproject_mp2542_beo', MP_REF,
        'Phonon branches of BeO calculated with phonopy from the force'
        ' constants of the Materials Project (pheasy, with the non-analytic'
        ' term from its Born charges), entry'
        ' mp-2542, https://www.materialsproject.org/materials/mp-2542, the'
        f' same calculation as the phonon spectra of {fn_mp}',
        'https://next-gen.materialsproject.org/about/terms' )

def main():
    structures()
    plot_uij()
    plot_vdos()
    plot_thermo()
    plot_lowt()
    plot_msd()
    plot_xs()
    zone_centre()
    print_debye()
    plot_dispersion()
    print_ostheller()
    element_data()
    summary()
    datalib()

if __name__ == '__main__':
    main()
