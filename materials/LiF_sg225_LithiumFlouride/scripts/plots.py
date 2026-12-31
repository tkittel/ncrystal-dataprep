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


# Plots for the README: Bragg cross sections of the structures compared, VDOS
# curves (of the file, of phonondb and of the shell model of Dolling et al.
# 1968), msd against the B of Howard and Khadake 1974 and those recommended
# by Butt et al. 1993, heat capacity and
# entropy against NIST-JANAF, total cross
# sections of the old and new file, and against the transmission measurements
# in EXFOR. Also phonon frequencies at the symmetry points against the
# measured ones, and the files for ncrystal-datalib: validation plots, the
# data of NIST-JANAF, Havens and Rainwater 1946, Dolling et al. 1968,
# Howard and Khadake 1974, Butt et al. 1993 and Lowndes and Martin 1969, the
# branches of the shell model and of phonondb,
# and the two variants.

import csv
import json

import NCrystal as NC
import numpy as np
from produce import a, cell_phonondb, fn, fn_dolling, fn_phonondb
from scipy.optimize import linear_sum_assignment
from shellmodel import model

from ncdataprep import compare, matutils, phonons, plots, review, rocksalt

janaf_table = 'F-021'
elements = ( 'Li', 'F' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/adb93835-7a78-4d2b-9817-'
                 'ed2efcc0bbb4' )

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ),
             ( 'new file, VDOS of phonondb', matutils.subdir( 'output' )
               / fn_phonondb ),
             ( 'new file, VDOS of shell model II', matutils.subdir( 'output' )
               / fn_dolling ) )

# Phonon frequencies (THz) of 7LiF at 298K measured by G. Dolling et al.,
# Phys. Rev. 168 (1968) 970, Table I (with errors), at the points of
# rocksalt.symmetry_points.
measured = { 'Gamma (LO)' : { 'LO' : ( 19.7, 0.25 ), 'TO' : ( 9.15, 0.12 ) },
             'X' : { 'LO' : ( 13.7, 0.20 ), 'LA' : ( 10.5, 0.20 ),
                     'TO' : ( 10.35, 0.20 ), 'TA' : ( 7.70, 0.08 ) },
             'L' : { 'LO' : ( 18.9, 0.30 ), 'LA' : ( 11.60, 0.12 ),
                     'TO' : ( 9.00, 0.15 ), 'TA' : ( 6.20, 0.06 ) } }

def value( text ):
    # A number as printed, with its esd in the last digits in brackets, as
    # (value, esd or None), e.g. '1.011(6)' -> (1.011, 0.006).
    v, _, e = text.partition( '(' )
    if not e:
        return float( v ), None
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), int( e.rstrip( ')' ) ) / 10**d

# B = 8 pi^2 <u^2>:
B2MSD = 1 / ( 8 * np.pi**2 )

def howard():
    # {element: (B, esd)} in Aa^2 of Howard and Khadake 1974 (X-ray, room
    # temperature), with the scattering factors of International Tables,
    # preferred by the authors.
    f = matutils.subdir( 'input' ) / 'howard1974_text.csv'
    with f.open() as fh:
        rows = list( csv.DictReader(
            line for line in fh if not line.startswith( '#' ) ) )
    out = {}
    for r, key in zip( rows, ( 'International Tables 1968',
                               'Cromer and Waber 1965' ), strict = True ):
        assert r['scattering_factors'] == key
        out[key] = { e : value( r[f'B_{e}'] ) for e in elements }
    return out

def howard_best():
    return howard()['International Tables 1968']

def butt():
    # {element: (B, esd)} in Aa^2 recommended at 293K by Butt et al. 1993
    # (Table 1, row LiF, from five sources, Howard and Khadake 1974 one of
    # them).
    f = matutils.subdir( 'input' ) / 'butt1993_table1_lif.csv'
    with f.open() as fh:
        r = { x['quantity'] : ( float( x['value'] ), float( x['esd'] ) )
              for x in csv.DictReader( line for line in fh
                                       if not line.startswith( '#' ) ) }
    return { 'Li' : r['B+ (Li)'], 'F' : r['B- (F)'] }

# R. P. Lowndes and D. H. Martin, Proc. R. Soc. Lond. A 308 (1969) 473
# (input/lowndes1969_lif.csv): eps0, TO frequency (cm^-1, infrared) and
# eps_inf at 2 and 290 K. The LO frequency follows from the
# Lyddane-Sachs-Teller relation, omega_LO = omega_TO sqrt(eps0/eps_inf).
INVCM = 0.0299792458 # THz per cm^-1

def lowndes():
    f = matutils.subdir( 'input' ) / 'lowndes1969_lif.csv'
    with f.open() as fh:
        return { int( r['T_K'] ) : { k : float( v ) for k, v in r.items() }
                 for r in csv.DictReader( line for line in fh
                                          if not line.startswith( '#' ) ) }

def lowndes_modes():
    # {T: (TO, LO)} in THz, LO from the Lyddane-Sachs-Teller relation.
    return { t : ( r['omega_TO_invcm'] * INVCM, r['omega_TO_invcm'] * INVCM
                   * np.sqrt( r['eps0'] / r['eps_inf'] ) )
             for t, r in lowndes().items() }

def gamma_modes():
    # TO and LO frequencies (THz, LO as the limit along [100]) of the shell
    # model and of phonondb, with the masses of natural Li and F (the
    # samples of Lowndes and Martin).
    p = dict( model, m1 = NC.atomDB( 'Li' ).averageMassAMU(),
              m2 = NC.atomDB( 'F' ).averageMassAMU() )
    qs = rocksalt.symmetry_points( model['a'] )
    to = rocksalt.modes( p, qs['Gamma'][None,:] )[0][0][3]
    lo = rocksalt.modes( p, qs['Gamma (LO)'][None,:] )[0][0][5]
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-1138_phonopy_params.yaml.xz' )
    ph.run_qpoints( [ [ 0, 0, 0 ], [ 1e-4, 0, 0 ] ] )
    f = ph.qpoints.frequencies
    return { 'dolling' : ( float( to ), float( lo ) ),
             'phonondb' : ( float( f[0][3] ), float( f[1][5] ) ) }

def lowndes_numbers():
    # Lines on the TO and LO frequencies of the candidates against those of
    # Lowndes and Martin, per temperature, and the top of the curves of the
    # file (no LO-TO splitting) against the LO frequency.
    lw, g = lowndes_modes(), gamma_modes()
    top = compare.full_vdos( files()[1][1], 'Li' )[0][-1] / 4.135667696e-3
    out = {}
    for t, ( to, lo ) in lw.items():
        out[t] = { k : ( v[0] / to - 1, v[1] / lo - 1 ) for k, v in g.items() }
        out[t]['file top'] = top / lo - 1
    return lw, g, top, out

def vdos_files():
    # The VDOS candidates, with the structure of the new file.
    out = matutils.subdir( 'output' )
    return ( ( compare.old( 'phonondb 2018, OCLIMAX (Ramic)' ),
               matutils.subdir( 'results' ) / fn ),
             ( compare.candidate( 'phonondb (PBEsol, NIMS MDR)' ),
               out / fn_phonondb ),
             ( compare.candidate( 'shell model II, Dolling et al. 1968' ),
               out / fn_dolling ) )

def read_curves( key = 'phonondb' ):
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    data = np.loadtxt( f )
    return data[:,0], dict( zip( keys, data[:,1:].T, strict = True ) )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'new file (NBS 1953, a=4.0269)', new, '-' ),
               ( 'old file, COD 9008667 (a=4.0173)', cif( 'cod_9008667.cif' ),
                 '-' ),
               ( 'COD 1010990 (Ott 1926, a=4.028)', cif( 'cod_1010990.cif' ),
                 ':' ),
               ( 'mp-1138 (DFT, a=4.083)', cif( 'mp-1138.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 5.0, 2601 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'LiF at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_vdos( plt ):
    vf = vdos_files()
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    for ax, el in zip( axs, elements, strict = True ):
        for ( lbl, f ), st in zip( vf, compare.styles( [ lb for lb, _
                                                         in vf ] ),
                                   strict = True ):
            E, g = compare.full_vdos( f, el )
            ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        ax.set_ylabel( 'VDOS [1/meV]' )
        ax.set_title( el, loc = 'left' )
        ax.set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].set_xlabel( 'Energy [meV]' )
    axs[1].set_xlim( 0, 90 )
    plots.save( fig, 'vdos.svg' )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 50 )
    sel = T <= 1100
    dev = compare.plot_thermo( vdos_files(), T[sel], cp[sel] / 2, S[sel] / 2,
                               'NIST-JANAF', 1100, name = 'heatcapacity.svg' )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T[sel], dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 1000 ) ) )

def plot_msd():
    sm = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                     .read_text() )['msd']
    i = sm['temperatures'].index( 300 )
    hk, bt = howard_best(), butt()
    review.plot_msd( vdos_files(), elements, [
        ( compare.measured( 'Howard and Khadake 1974 (X-ray, B/(8 pi^2))' ),
          293, { e : hk[e][0] * B2MSD for e in elements } ),
        ( compare.measured( 'Butt et al. 1993, recommended (5 sources)' ),
          293, { e : bt[e][0] * B2MSD for e in elements } ) ],
                     calculated = [
        ( 'shell model II, directly from its modes (300K)', 300,
          { el : sm[el][i] for el in elements } ) ], tmax = 1100 )
    for lbl, f in vdos_files():
        m = msd_at( f, 293 )
        print( f'{lbl}: msd at 293K against ' + ', '.join(
            f'{src} {e} {m[e]:.5f} ({100 * ( m[e] / ( B * B2MSD ) - 1 ):+.1f}%)'
            for src, x in ( ( 'Howard', hk ), ( 'Butt', bt ) )
            for e in elements for B in ( x[e][0], ) ) )

def frequencies():
    # Phonon frequencies at the symmetry points: measured (Table I), shell
    # model II (as recalculated, natural Li) and phonondb (PBEsol cell).
    d = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                    .read_text() )['frequencies_THz']
    for k, v in measured.items():
        print( f'{k}: measured ' + ', '.join(
            f'{b} {f:.2f}({1e2 * e:.0f}) THz = {4.135667696 * f:.1f} meV'
            for b, ( f, e ) in v.items() ) )
        for lbl, fs in d.items():
            print( f'  {lbl}: ' + ', '.join( f'{f:.2f}' for f in fs[k]
                                             if f > 0.01 ) + ' THz' )
    lw, g, top, rel = lowndes_numbers()
    for t, ( to, lo ) in lw.items():
        mev = 4.135667696
        print( f'Lowndes and Martin, {t} K: TO {to:.3f} THz ({to * mev:.2f}'
               f' meV), LO (Lyddane-Sachs-Teller) {lo:.3f} THz'
               f' ({lo * mev:.2f} meV). ' + ', '.join(
                   f'{k} TO {g[k][0]:.3f} ({100 * rel[t][k][0]:+.1f}%) LO'
                   f' {g[k][1]:.3f} ({100 * rel[t][k][1]:+.1f}%)'
                   for k in g ) + f'; top of the curves of {fn}'
               f' {top:.3f} THz ({100 * rel[t]["file top"]:+.1f}%)' )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 8.0, 1600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
        for ( lbl, f ), ls in zip( files()[:2], ( '-', '--' ), strict = True ):
            for ax, cfg in zip( axs, ( '', ';bragg=0' ), strict = True ):
                m = NC.load( f'{f};temp={t}{cfg}' )
                ax.plot( wl, m.scatter.xsect( wl = wl ), ls, color = f'C{i}',
                         lw = 1, label = f'{lbl}, {t}' )
    axs[0].set_title( 'Polycrystal', loc = 'left' )
    axs[1].set_title( 'Without Bragg scattering (single crystal off Bragg '
                      'peaks)', loc = 'left' )
    for ax in axs:
        ax.set_xlabel( 'Neutron wavelength [Aa]' )
        ax.set_ylabel( 'Scattering cross section [barn/atom]' )
        ax.set_xlim( wl[0], wl[-1] )
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def havens():
    # Total cross section per formula unit of LiF from the transmissions of
    # Havens and Rainwater 1946 (EXFOR 11139013, 11139015: LiF powder of
    # 4.85 and 0.862 g/cm2 in 0.418 g/cm2 of Al), with the Al container
    # taken out with the cross section of Al_sg225.ncmat at 293.15K.
    al = NC.load( 'stdlib::Al_sg225.ncmat;temp=293.15K' )
    na = 0.60221408 # Avogadro constant / 1e24 (barn per cm2)
    out = []
    for s, m in ( ( '11139013', 4.85 ), ( '11139015', 0.862 ) ):
        E, T, _ = compare.exfor( s )
        n_al = 0.418 / 26.9815 * na
        n = m / 25.939 * na
        out.append( ( s, m, E, ( -np.log( T ) - n_al * compare.total_xs(
            al, NC.ekin2wl( E ) ) ) / n ) )
    return out

def plot_xs_exfor( plt ):
    E = np.geomspace( 1e-3, 1e3, 800 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.8 ), layout = 'constrained' )
    for ( lbl, f ), ls in zip( files()[:2], ( '--', '-' ), strict = True ):
        m = NC.load( f'{f};temp=293.15K' )
        ax.plot( E, m.scatter.xsect( ekin = E ) + m.absorption.xsect(
            ekin = E ), ls, lw = 1, label = f'{lbl}, 293.15K' )
    for ( s, m, e, xs ), mk in zip( havens(), ( 'o', 's' ), strict = True ):
        ax.plot( e, xs / 2, mk, ms = 3, color = 'k', mfc = 'none',
                 label = ( f'Havens and Rainwater 1946, {m} g/cm2 (from '
                           f'EXFOR {s}, see README)' ) )
    ax.set_xscale( 'log' )
    ax.set_yscale( 'log' )
    ax.set_xlabel( 'Neutron energy [eV]' )
    ax.set_ylabel( 'Total cross section [barn/atom]' )
    ax.set_xlim( E[0], E[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs_exfor.svg' )
    m = NC.load( f'{files()[1][1]};temp=293.15K' )
    for s, _, e, xs in havens():
        model = 2 * compare.total_xs( m, NC.ekin2wl( e ) )
        print( f'Havens {s}: data/model-1 per formula unit at',
               ', '.join( f'{x:.3g} eV {d:+.2f}' for x, d
                          in zip( e, xs / model - 1, strict = True ) ) )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            msd = ', '.join( f'{a.atomData.displayLabel()} {a.msd:.5f}'
                             for a in info.atominfos )
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K'
                   f' [Aa^2]: {msd}' )
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['elements']
    for el in elements:
        for lbl, f in files()[1:]:
            E, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( E * g, E ):.2f} meV' )
        print( f'{el}, phonopy: msd at 293K {ph[el]["msd"]:.5f} Aa^2, mean '
               f'energy {1e3 * ph[el]["mean_energy"]:.2f} meV' )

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

def thermo_numbers():
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE, positive where the measured entropy is lower), per data file
    # (that of the file, phonondb and the shell model), at the temperatures
    # of NIST-JANAF from 100 to 1100K (per mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1100 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 2 ) - 1,
                          ( compare.entropy_file( f, T ) - S / 2 )
                          / ( 3 * compare.R ) ) for _, f in files()[1:] ]

# Directions of the dispersion plot: wave vector at xi=1 (units of 2 pi/a)
# and the largest xi (X and L), and the points of Table I on them.
directions = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }
points = { 'Gamma (LO)' : ( 'Gamma', 0.0 ), 'X' : ( 'Gamma-X', 1.0 ),
           'L' : ( 'Gamma-L', 0.5 ) }

def track( f, v ):
    # Branches through crossings: at each step the order of the modes with
    # the largest overlap of the eigenvectors with those of the step before.
    f, v = np.array( f ), np.array( v )
    for i in range( 1, len( f ) ):
        ov = np.abs( np.conj( v[i-1] ).T @ v[i] )**2
        _, col = linear_sum_assignment( -ov )
        v[i], f[i] = v[i][:,col], f[i][col]
    return f

def bands():
    # Branches (THz) of the shell model and of phonondb, both with the mass
    # of 7Li (the sample of Dolling et al.), along the directions in steps
    # of 0.01 of xi. At xi=0 the limit along the direction (LO split from
    # TO). {key: {direction: {'xi', 'branches', 'max_second_difference'}}}
    ph = phonons.load( matutils.subdir( 'input' )
                       / 'phonondb_mp-1138_phonopy_params.yaml.xz',
                       masses = { 'Li' : model['m1'], 'F' : model['m2'] } )
    ap = 2 * ph.primitive.cell[0][1]
    out = { 'dolling' : {}, 'phonondb' : {} }
    for name, ( h, xmax ) in directions.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        hs = np.outer( np.maximum( xi, 1e-4 ), h )
        f = track( *rocksalt.modes( model, 2 * np.pi / model['a'] * hs ) )
        ph.run_qpoints( hs @ ph.primitive.cell.T / ap,
                        with_eigenvectors = True )
        fp = track( ph.qpoints.frequencies, ph.qpoints.eigenvectors )
        for key, x in ( ( 'dolling', f ), ( 'phonondb', fp ) ):
            out[key][name] = {
                'xi' : xi.tolist(), 'branches' : x.T,
                'max_second_difference' : float( np.abs( np.diff(
                    x, 2, axis = 0 ) ).max() ) }
    return out

def at_points( b ):
    # Frequencies of the branches b at the points of Table I, by kind of
    # mode: transverse modes are the doubly degenerate ones, the lower of a
    # kind acoustic.
    out = {}
    for k, ( dn, x ) in points.items():
        d = b['Gamma-X' if dn == 'Gamma' else dn]
        f = sorted( br[d['xi'].index( x )] for br in d['branches'] )
        f = [ y for y in f if y > 0.05 ]
        single = [ y for y in f if sum( abs( y - z ) < 1e-3 for z in f )
                   == 1 ]
        double = sorted( { round( y, 4 ) for y in f }
                         - { round( y, 4 ) for y in single } )
        if dn == 'Gamma':
            out[k] = { 'LO' : single[0], 'TO' : double[0] }
        else:
            out[k] = { 'LA' : single[0], 'LO' : single[1],
                       'TA' : double[0], 'TO' : double[1] }
    return out

def deviations( b ):
    # Relative differences to Table I: (point, branch, difference).
    calc = at_points( b )
    return [ ( k, br, calc[k][br] / f - 1 ) for k, v in measured.items()
             for br, ( f, _ ) in v.items() ]

def havens_shown():
    # The thin sample of Havens and Rainwater up to 0.5 eV (energies, cross
    # sections per formula unit), and the largest difference between the
    # two samples, relative to the file, above.
    m = NC.load( f'{files()[1][1]};temp=293.15K' )
    ( _, _, e1, x1 ), ( _, _, e2, x2 ) = havens()
    model1 = 2 * compare.total_xs( m, NC.ekin2wl( e1 ) )
    model2 = 2 * compare.total_xs( m, NC.ekin2wl( e2 ) )
    sel = e2 <= 0.5
    return e2[sel], x2[sel], ( x2 / model2 - 1 )[sel], (
        x1 / model1 - 1, ( x2 / model2 - 1 )[~sel], e2[~sel] )

def validation( b ):
    T, ( ( c, s ), ( cpd, spd ), ( csm, ssm ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 500, 1000, 1100 ) }
    ks = ( at[100], at[298.15], at[1000] )
    devs = { k : deviations( b[k] ) for k in b }
    worst = { k : max( d, key = lambda x: abs( x[2] ) )
              for k, d in devs.items() }
    within = { k : sorted( abs( x[2] ) for x in d ) for k, d in devs.items() }
    def worst_txt( k ):
        p, br, d = worst[k]
        return f'{br} at {p.split()[0]} ({100 * d:+.1f}%)'
    smaller = pct( cell_phonondb() / a - 1 )
    i3 = at[298.15]
    spread = max( c[i3], cpd[i3], csm[i3] ) - min( c[i3], cpd[i3], csm[i3] )
    e, _, d, ( d1, d2, _ ) = havens_shown()
    m = NC.load( f'{files()[1][1]};temp=293.15K' )
    absorb = m.absorption.xsect( ekin = 0.0253 ) / ( m.absorption.xsect(
        ekin = 0.0253 ) + m.scatter.xsect( ekin = 0.0253 ) )
    msd = { k : msd_at( f, 293 ) for k, ( _, f ) in zip(
        ( 'f', 'p', 's' ), files()[1:], strict = True ) }
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    rel1 = lambda x, y: f'{100 * ( x / y - 1 ):+.1f}%' # noqa: E731
    lo = { k : max( max( br ) for br in b[k]['Gamma-X']['branches'] )
           for k in b }
    e_file = compare.full_vdos( files()[1][1], 'Li' )[0]
    hk, bt = howard_best(), butt()
    def msd_comment( el ):
        b, eb = hk[el]
        u, eu = b * B2MSD, eb * B2MSD
        bcw = howard()['Cromer and Waber 1965'][el][0]
        ub = bt[el][0] * B2MSD
        return (
            f'Howard and Khadake 1974 (X-ray diffraction on a sphere cut from'
            ' a single crystal, nearly free of extinction, temperature not'
            ' stated, taken as room temperature, 293 K): B of'
            f' {el} {b:.3f}({1e3 * eb:.0f}) Aa^2, with the scattering factors'
            ' of Li+ and F- of International Tables (1968), which fit best'
            f' (those of Cromer and Waber give {bcw:.2f} Aa^2,'
            f' {rel1( bcw, b )}, with a poorer fit), or a mean squared'
            ' displacement B/(8 pi^2) of'
            f' {u:.5f}({1e5 * eu:.0f}) Aa^2. At 293 K {fn} gives'
            f' {msd["f"][el]:.5f} Aa^2 ({rel1( msd["f"][el], u )}), phonondb'
            f' {msd["p"][el]:.5f} Aa^2 ({rel1( msd["p"][el], u )}) and the'
            f' shell model of Dolling et al. {msd["s"][el]:.5f} Aa^2'
            f' ({rel1( msd["s"][el], u )}). No correction for thermal diffuse'
            ' scattering was made, which would raise the B refined. Butt et'
            ' al. 1993 recommend B of'
            f' {el} {bt[el][0]:.2f}({100 * bt[el][1]:.0f}) Aa^2 at 293 K, from'
            ' five studies (this one among them), mixing data with and without'
            ' that correction, or'
            f' {ub:.5f} Aa^2: {fn} {rel1( msd["f"][el], ub )}, phonondb'
            f' {rel1( msd["p"][el], ub )}, the shell model'
            f' {rel1( msd["s"][el], ub )}.' )
    reason_pdb = (
        'VDOS from the later version of the PBEsol phonon calculation of'
        ' phonondb (mp-1138, with Born charges) from which the curves of'
        f' {fn} were made, at its relaxed cell, with a lattice parameter'
        f' {smaller} smaller than measured.'
        ' Its frequencies at the symmetry points measured by Dolling et al.'
        f' 1968 are off by up to {pct( worst["phonondb"][2] )}'
        f' ({worst_txt( "phonondb" )}). The entropy of NIST-JANAF implies'
        ' phonon energies which differ from its own by'
        f' {signed( spd[k] for k in ks[:2] )} at 100 and 298.15 K ({fn}:'
        f' {signed( s[k] for k in ks[:2] )}). Its mean squared displacements'
        f' at 293 K are {rel( msd["p"]["Li"], msd["f"]["Li"] )} (Li) and'
        f' {rel( msd["p"]["F"], msd["f"]["F"] )} (F) from those of {fn}.' )
    reason_sm = (
        'VDOS of the shell model II of Dolling et al. 1968 (Table III of the'
        ' publication), fitted to their phonon dispersion of 7LiF measured by'
        ' inelastic neutron scattering at 298 K, with the masses of natural'
        ' Li and F. It gives the measured frequencies at the symmetry points'
        f' within {pct( within["dolling"][-2] )}, except'
        f' {worst_txt( "dolling" )}, and the top of the LO branch,'
        f' {lo["dolling"]:.2f} THz, which the curves of {fn} lack (they end'
        f' at {1e3 * e_file[-1]:.1f} meV, {e_file[-1] / 4.135667696e-3:.2f}'
        ' THz). The entropy of NIST-JANAF implies phonon energies which'
        f' differ from its own by {signed( ssm[k] for k in ks[:2] )} at 100'
        f' and 298.15 K ({fn}: {signed( s[k] for k in ks[:2] )}). Its mean'
        ' squared displacements at 293 K are'
        f' {rel( msd["s"]["Li"], msd["f"]["Li"] )} (Li) and'
        f' {rel( msd["s"]["F"], msd["f"]["F"] )} (F) from those of {fn}.' )
    cp_comment = (
        'NIST-JANAF table F-021 (an evaluation of calorimetry). The harmonic'
        f' Cv of {fn} is {signed( c[at[t]] for t in ( 100, 200, 298.15 ) )}'
        ' from Cp at 100, 200 and 298.15 K, that of phonondb'
        f' {signed( cpd[at[t]] for t in ( 100, 200, 298.15 ) )} and that of'
        ' the shell model of Dolling et al.'
        f' {signed( csm[at[t]] for t in ( 100, 200, 298.15 ) )}. At 298.15 K'
        f' the three differ by at most {pct( spread )}, less than Cp exceeds'
        ' the harmonic Cv of any (by thermal expansion and anharmonicity), so'
        ' the plot ends at 300 K.' )
    s_comment = (
        'NIST-JANAF table F-021 (melting point 1121.3 K). The entropy implies'
        ' phonon energies which differ from those of'
        f' {fn} by {signed( s[k] for k in ks )} at 100, 298.15 and 1000 K,'
        f' from those of phonondb by {signed( spd[k] for k in ks )} and from'
        ' those of the shell model of Dolling et al. by'
        f' {signed( ssm[k] for k in ks )}, positive where the measured'
        ' entropy is lower.' )
    xs_comment = (
        'Havens and Rainwater 1946 measured the transmission of LiF powder'
        ' (0.862 g/cm^2, in 0.418 g/cm^2 of Al) at room temperature. The'
        ' total cross section per formula unit is derived from the'
        ' transmissions of EXFOR 11139015, with the Al taken out with the'
        ' cross section of Al_sg225.ncmat. From'
        f' {e.min():.3f} to {e.max():.2f} eV it is {pct( -d.min() )} below'
        f' to {pct( d.max() )} above {fn} (median'
        f' {100 * np.median( d ):+.0f}%). Above 0.5 eV the thicker sample of'
        ' the same measurement (EXFOR 11139013) is'
        f' {pct( -d1.max() )} to {pct( -d1.min() )} below {fn} and the'
        f' thinner one up to {pct( d2.max() )} above, so these points are'
        ' not shown. At 0.0253 eV the absorption of 6Li gives'
        f' {pct( absorb )} of the cross section of {fn}, so the data hardly'
        ' test the dynamics.' )
    d_txt = ', and for '.join(
        f'{lbl} {signed( x[2] for x in devs[k] )}' for lbl, k in (
            ( 'phonondb', 'phonondb' ),
            ( 'the shell model', 'dolling' ) ) )
    order = ', '.join( f'{br} at {k.split()[0]}' for k, v in measured.items()
                       for br in v )
    lw, _, top, lrel = lowndes_numbers()
    r290 = lrel[290]
    disp_comment_lowndes = (
        ' The transverse optic frequency at the zone centre measured by'
        ' infrared transmission (Lowndes and Martin 1969) is'
        f' {lw[290][0]:.2f} THz at 290 K and {lw[2][0]:.2f} THz at 2 K, and'
        ' the LO frequency from the Lyddane-Sachs-Teller relation with their'
        f' dielectric constants {lw[290][1]:.2f} and {lw[2][1]:.2f} THz. At'
        f' 290 K the shell model (natural Li) is {pct( r290["dolling"][0] )}'
        f' {"above" if r290["dolling"][0] > 0 else "below"} in TO and'
        f' {pct( r290["dolling"][1] )}'
        f' {"above" if r290["dolling"][1] > 0 else "below"} in LO, phonondb'
        f' {pct( r290["phonondb"][0] )}'
        f' {"above" if r290["phonondb"][0] > 0 else "below"} and'
        f' {pct( r290["phonondb"][1] )}'
        f' {"above" if r290["phonondb"][1] > 0 else "below"}. The curves of'
        f' {fn} have no LO-TO splitting and end at {top:.2f} THz,'
        f' {pct( r290["file top"] )} below that LO frequency.' )
    disp_comment = (
        'Phonon frequencies of 7LiF at 298 K measured by Dolling et al. 1968'
        ' (inelastic neutron scattering on a single crystal), at the'
        ' symmetry points (Table I of the publication: the measured branches'
        ' are given in figures only), against the branches of the shell'
        f' model II of the publication ({fn_dolling}) and of phonondb'
        f' ({fn_phonondb}), both with the mass of 7Li. The differences to the'
        f' measured frequencies ({order}) are for {d_txt}. The phonondb'
        ' calculation is made at its relaxed cell, with a lattice parameter'
        f' {smaller} smaller than measured.' + disp_comment_lowndes )
    msd2 = max( d['max_second_difference'] for x in b.values()
                for d in x.values() )
    line_reason = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap: the largest second difference along a branch'
        f' is {msd2:.2f} THz, and the curves were checked by eye.' )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 5
xmax = 1100

[[plot.data]]
literature = "howard1974_lif_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "butt1993_lif_{el.lower()}"
element = "{el}"

''' for el in elements )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# of NIST-JANAF, a total cross section from transmissions, the measured
# phonon frequencies and displacements.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason_pdb )}
extra = true

[[datafile]]
file = "{fn_dolling}"
label = "shell model II, Dolling et al. 1968"
reason = {q( reason_sm )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = 300

[[plot.data]]
literature = "janaf_f021_lif"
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
literature = "janaf_f021_lif_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "total_xs"
title = "total cross section"
cfg = [""]
comment = {q( xs_comment )}
xmin = 0.01
xmax = 1

[[plot.data]]
literature = "havens1946_lif"
divide_by = 2

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-L"]
comment = {q( disp_comment )}

[[plot.data]]
literature = "dolling1968_lif"

[[plot.data]]
literature = "lowndes1969_lif"

[[plot.data]]
literature = "dolling1968_lif_model"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_dolling}"

[[plot.data]]
literature = "togo_phonondb_mp1138_lif"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_phonondb}"

{plots_msd}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of LiF is shown. The'
                     ' phonon frequencies measured at the symmetry points by'
                     ' Dolling et al. 1968 are in the plot of the phonon'
                     ' dispersion.' )}
'''

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF,
    # Havens and Rainwater 1946 and Dolling et al. 1968, the branches of the
    # shell model and of phonondb, and the data files with their spectra.
    b = bands()
    compare.export_validation( fn, validation( b ) )
    compare.export_datafile( fn_phonondb )
    compare.export_datafile( fn_dolling )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table F-021 (lithium fluoride)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1100 )
    origin = ( ' of crystalline LiF per mol of LiF, from 100 to'
               f' {T[-1]:g} K, from table F-021 of NIST-JANAF (melting point'
               ' 1121.3 K). An evaluation of calorimetry, so shown as'
               ' calculated.' )
    compare.export_literature(
        'janaf_f021_lif', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_f021_lif_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    e, x, _, ( d1, d2, _ ) = havens_shown()
    apart = max( d2.max() - d1.min(), 0.0 )
    compare.export_literature(
        'havens1946_lif', ref(
            [ 'W.W.Havens', 'J.Rainwater' ], 'Slow neutron velocity'
            ' spectrometer studies of boron, cadmium, gold, and lithium',
            'Physical Review 70 (1946) 154', 1946,
            '10.1103/PhysRev.70.154' ),
        'Total cross section of LiF per formula unit (natural Li), derived'
        ' from the transmissions T of LiF powder (0.862 g/cm^2, analytical'
        ' reagent grade, dried at 120 C) in an Al container (0.418 g/cm^2)'
        ' measured with a neutron velocity spectrometer at room temperature'
        ' (taken as 293 K), as digitised from a figure of the publication'
        ' into EXFOR 11139015, as (-ln T - n(Al) sigma(Al)) / n(LiF), with'
        ' sigma(Al) from Al_sg225.ncmat at 293.15 K (NCrystal 4.4.7). Up to'
        ' 0.5 eV only: above, this sample and the thicker one of the same'
        ' measurement (4.85 g/cm^2, EXFOR 11139013) disagree with each'
        f' other, by up to {100 * apart:.0f}% of the cross section of {fn}.',
        'total_xs',
        [ { 'temperature_K' : 293.0, 'energy_eV' : [ float( f'{v:.4g}' )
                                                      for v in e ],
            'xs_barn' : [ round( float( v ), 2 ) for v in x ] } ] )
    dref = ref( [ 'G.Dolling', 'H.G.Smith', 'R.M.Nicklow',
                  'P.R.Vijayaraghavan', 'M.K.Wilkinson' ], 'Lattice'
                ' dynamics of lithium fluoride', 'Physical Review 168 (1968)'
                ' 970-979', 1968, '10.1103/PhysRev.168.970' )
    series = []
    for k, v in measured.items():
        dn, xi = points[k]
        for br, ( f, err ) in v.items():
            s = { 'temperature_K' : 298.0, 'direction' : dn, 'branch' : br,
                  'xi' : [ xi ], 'frequency_THz' : [ f ],
                  'frequency_err_THz' : [ err ] }
            if dn == 'Gamma':
                s['method'] = 'neutron'
            series.append( s )
    compare.export_literature(
        'dolling1968_lif', dref,
        'Phonon frequencies of a single crystal of 7LiF at 298 K measured by'
        ' coherent inelastic neutron scattering (triple-axis spectrometer at'
        ' the HFIR, Oak Ridge), at the symmetry points Gamma (LO and TO), X'
        ' at (1,0,0) and L at (1/2,1/2,1/2) in units of 2 pi/a, Table I of'
        ' the publication, with its uncertainties. The measured branches'
        ' between them are given in figures only. One series per branch'
        ' and point.', 'dispersion', series )
    lr = lowndes()
    compare.export_literature(
        'lowndes1969_lif', ref(
            [ 'R.P.Lowndes', 'D.H.Martin' ], 'Dielectric dispersion and the'
            ' structures of ionic lattices', 'Proceedings of the Royal'
            ' Society of London A 308 (1969) 473-496', 1969,
            '10.1098/rspa.1969.0021' ),
        'Optic frequencies of LiF (natural Li) at the zone centre at 2 and'
        ' 290 K: TO from the minimum of the infrared transmission of thin'
        ' films (Table 3 of the publication, uncertainty about 0.5%), LO'
        ' from the Lyddane-Sachs-Teller relation omega_LO = omega_TO'
        ' sqrt(eps0/eps_inf), with the static dielectric constant eps0 of'
        ' single crystals (Table 2, better than 0.5%) and the high frequency'
        ' one eps_inf from refractive indices (Table 6), uncertainty about'
        ' 0.6%.', 'dispersion', [
            s for t, r in lr.items() for s in (
                { 'temperature_K' : float( t ), 'direction' : 'Gamma',
                  'branch' : 'TO', 'xi' : [ 0.0 ],
                  'wavenumber_invcm' : [ r['omega_TO_invcm'] ],
                  'wavenumber_err_invcm' : [ round(
                      0.005 * r['omega_TO_invcm'], 1 ) ], 'method' : 'IR' },
                { 'temperature_K' : float( t ), 'direction' : 'Gamma',
                  'branch' : 'LO', 'xi' : [ 0.0 ], 'wavenumber_invcm' : [
                      round( r['omega_TO_invcm'] * np.sqrt(
                          r['eps0'] / r['eps_inf'] ), 1 ) ],
                  'wavenumber_err_invcm' : [ round(
                      0.006 * r['omega_TO_invcm'] * np.sqrt(
                          r['eps0'] / r['eps_inf'] ), 1 ) ] } ) ] )
    along = ( ', along (xi,0,0) (Gamma-X) and (xi,xi,xi) (Gamma-L) in units'
              ' of 2 pi/a of the cubic cell, xi in steps of 0.01, one series'
              ' per branch, followed through crossings by the overlap of the'
              ' eigenvectors at neighbouring wave vectors. At xi = 0 the'
              ' limit along the direction (LO split from TO).' )
    def bands_series( x ):
        return [ { 'direction' : dn, 'xi' : d['xi'],
                   'frequency_THz' : [ round( float( y ), 3 ) + 0.0
                                       for y in br ] }
                 for dn, d in x.items() for br in d['branches'] ]
    compare.export_literature(
        'dolling1968_lif_model', dref,
        'Phonon branches of 7LiF calculated from the parameters of the shell'
        ' model II of Table III of the publication (fitted to the measured'
        ' dispersion), at a = 4.0263 Aa, with the masses of 7Li and F (the'
        f' phonon spectra of {fn_dolling} come from the same model with the'
        ' mass of natural Li, which raises the frequencies by at most'
        ' 0.5%)' + along, 'dispersion', bands_series( b['dolling'] ),
        calculated = True )
    hk = howard_best()
    for el in elements:
        compare.export_literature(
            f'howard1974_lif_{el.lower()}', ref(
                [ 'C.J.Howard', 'R.G.Khadake' ], 'An X-ray determination of'
                ' the thermal parameters for LiF', 'Acta Crystallographica A30'
                ' (1974) 296', 1974, '10.1107/S0567739474000623' ),
            f'Isotropic thermal parameter B of {el} in LiF, from X-ray'
            ' diffraction (Mo Ka, 285 reflections) on a sphere of radius 0.14'
            ' mm cut from a single crystal, very nearly free of extinction,'
            ' fitted with the scattering factors of Li+ and F- of'
            ' International Tables (1968), preferred by the authors (value'
            ' in the text and abstract of the publication). The temperature'
            ' is not stated: taken as room temperature (293 K). No correction'
            ' for thermal diffuse scattering.', 'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [ hk[el][0] ],
                'b_err_AA2' : [ hk[el][1] ] } ] )
    bt = butt()
    for el in elements:
        compare.export_literature(
            f'butt1993_lif_{el.lower()}', ref(
                [ 'N.M.Butt', 'J.Bashir', 'M.Nasir Khan' ], 'Compilation of'
                ' temperature factors of cubic compounds', 'Acta'
                ' Crystallographica A49 (1993) 171-174', 1993,
                '10.1107/S0108767392006974' ),
            f'Recommended temperature factor B of {el} in LiF at room'
            ' temperature (293 K), Table 1 of the publication, combined from'
            ' the X-ray and neutron diffraction studies of Witte and Woelfel'
            ' 1958, Merisalo and Inkinen 1966, Zachariasen 1968, Howard and'
            " Khadake 1974 and Martin and O'Connor 1978, with and without"
            ' correction for thermal diffuse scattering.', 'debye_waller_b',
            [ { 'temperatures_K' : [ 293.0 ], 'b_AA2' : [ bt[el][0] ],
                'b_err_AA2' : [ bt[el][1] ] } ] )
    uuid = phonondb_url.rsplit( '/', 1 )[1]
    compare.export_literature(
        'togo_phonondb_mp1138_lif', ref(
            [ 'A.Togo' ], 'First-principles phonon calculations with phonopy'
            ' and phono3py', 'Journal of the Physical Society of Japan 92'
            ' (2023) 012001', 2023, '10.7566/JPSJ.92.012001' ),
        'Phonon branches of 7LiF calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-1138, {phonondb_url}, with the mass'
        f' of 7Li (the phonon spectra of {fn_phonondb} come from the same'
        ' calculation with the mass of natural Li), at its relaxed cell'
        f' (a = {cell_phonondb():.4f} Aa)' + along, 'dispersion',
        bands_series( b['phonondb'] ), terms = 'CC-BY-4.0',
        stated_at = f'https://mdr.nims.go.jp/datasets/{uuid}',
        calculated = True )

def main():
    plt = plots.plt()
    plot_structures( plt )
    plot_vdos( plt )
    plot_thermo()
    plot_msd()
    frequencies()
    plot_xs( plt )
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
