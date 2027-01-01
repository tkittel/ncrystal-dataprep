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
# curves (of the file, of phonondb, of phonondb with its lowest energies
# scaled and of the shell model VI of Cowley et al. 1963), msd against
# measured displacements (Krishna et al. 1998, Kemerink et al. 1986), heat
# capacity and Debye temperatures against Berg and Morrison 1957, heat
# capacity and entropy against NIST-JANAF, and total cross sections of the
# files. Also phonon frequencies against those measured by Woods et al. 1963,
# Bragg intensities, the cross sections of I and Na against EXFOR, and the
# files for ncrystal-datalib: validation plots, the measured data, the
# branches of phonondb and of the shell model, and the candidates.

import csv
import functools
import json

import NCrystal as NC
import numpy as np
import produce
from produce import cell_phonondb, fn, fn_phonondb, fn_scaled, phonondb_url
from scipy.optimize import linear_sum_assignment

from ncdataprep import compare, matutils, phonons, plots, review

janaf_table = 'I-015'
elements = ( 'Na', 'I' )
CAL = 4.184
# 129I Moessbauer gamma ray: 27.77keV (Kemerink et al. 1986), k = E/(hbar c).
K_GAMMA = 27.77 / 1.973269804 # 1/Aa
B2MSD = 1 / ( 8 * np.pi**2 )
THZ_MEV = 4.135667696
KB = 8.617333262e-5
# Debye temperature of the fit of Kemerink et al. 1986 to f(T) of NaI (K).
THETA_KEMERINK = 114.0

def rows( name ):
    f = matutils.subdir( 'input' ) / name
    return list( csv.DictReader( line for line in f.read_text().splitlines()
                                 if not line.startswith( '#' ) ) )

def value( text ):
    # A number as printed, with its esd in the last digits in brackets, as
    # (value, esd or None), e.g. '2.63(20)' -> (2.63, 0.20).
    v, _, e = text.partition( '(' )
    if not e:
        return float( v ), None
    d = len( v.split( '.' )[1] ) if '.' in v else 0
    return float( v ), int( e.rstrip( ')' ) ) / 10**d

def krishna():
    # {element: (B, esd)} (Aa^2) of Geeta Krishna et al. 1998, at 295K.
    return { r['element'] : value( r['B'] )
             for r in rows( 'krishna1998_text.csv' ) }

def claytor():
    # {quantity: (value, esd or None)} of Claytor and Marshall 1960.
    return { r['quantity'] : ( float( r['value'] ),
                               float( r['esd'] ) if r['esd'] else None )
             for r in rows( 'claytor1960_text.csv' ) }

def manley():
    # Temperatures (K) and energies (meV) of the LA mode at L of Manley et
    # al. 2009 (uncertainty 0.2meV).
    r = rows( 'manley2009_text.csv' )
    return ( np.array( [ float( x['T'] ) for x in r ] ),
             np.array( [ float( x['E_LA_L'] ) for x in r ] ) )

def berg():
    # Temperatures (K), Cp and Cp - Cv (J/(K mol NaI)) of Berg and Morrison
    # 1957, Table 2 (Cp - Cv 0 where not given, below 20K).
    r = rows( 'berg1957_table2.csv' )
    return ( np.array( [ float( x['T'] ) for x in r ] ),
             CAL * np.array( [ float( x['Cp_NaI'].strip( '()' ) )
                               for x in r ] ),
             CAL * np.array( [ float( x['CpmCv_NaI'] or 0 ) for x in r ] ) )

def berg_limits( T ):
    # Limits of error of Berg and Morrison 1957 (p. 474): 2% at 3K, 0.5% from
    # 10 to 20K, 0.2% above 20K, interpolated in between.
    return np.interp( T, [ 3, 10, 20, 25 ], [ 0.02, 0.005, 0.005, 0.002 ] )

def kemerink():
    # Temperatures (K), recoilless fractions f of 129I in NaI and their
    # uncertainties relative to the value at 4.2K, Kemerink et al. 1986,
    # Table 4.
    r = rows( 'kemerink1986_table4.csv' )
    return ( np.array( [ float( x['T'] ) for x in r ] ),
             *map( np.array, zip( *[ value( x['f'] ) for x in r ],
                                  strict = True ) ) )

def kemerink_msd():
    # Temperatures, msd <x^2> = -ln(f)/k^2 (Aa^2) and their uncertainties:
    # those of the table (relative to 4.2K) added in quadrature to the
    # relative uncertainty of f at 4.2K, in full up to the Debye temperature
    # of their fit (114K, Table 3) and half of it above (caption of their
    # Fig. 9: "the full 4.2K relative uncertainty at low T and about half
    # the 4.2K value at high T").
    T, f, e = kemerink()
    r0 = e[0] / f[0]
    r0t = np.where( T <= THETA_KEMERINK, r0, r0 / 2 )
    rel = np.sqrt( ( e / f )**2 + np.where( T[0] < T, r0t**2, 0.0 ) )
    return T, -np.log( f ) / K_GAMMA**2, rel / K_GAMMA**2

def woods():
    # Phonon frequencies (THz) of NaI at about 100K measured by Woods et al.
    # 1963 (Table I): {point: {branch: (frequency, esd)}}.
    out = {}
    for x in rows( 'woods1963_table1.csv' ):
        out.setdefault( x['point'], {} )[x['branch']] = value(
            x['frequency'] )
    return out

def files():
    out = matutils.subdir( 'output' )
    return ( ( f'NCrystal {matutils.release_version()}',
               matutils.subdir( 'results' ) / fn ),
             ( 'phonondb', out / fn_phonondb ),
             ( 'phonondb, scaled', out / fn_scaled ),
             ( 'shell model VI', out / produce.fn_cowley ) )

def scaling():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )['scaled']

def scaled_desc():
    s = scaling()
    return ( f'phonondb, energies below {1e3 * s["e1"]:.0f} meV'
             f' x{s["s"]:.3f}' )

def vdos_files():
    # The VDOS candidates (labels for the plots of the README).
    f = files()
    return ( ( compare.old( 'phonondb 2018, OCLIMAX (Ramic)' ), f[0][1] ),
             ( compare.candidate( 'phonondb mp-23268 (PBEsol, with LO-TO)' ),
               f[1][1] ),
             ( compare.proposed( scaled_desc() ), f[2][1] ),
             ( compare.candidate( 'shell model VI, Cowley et al. 1963' ),
               f[3][1] ) )

def shell():
    # The shell model VI of Cowley et al. 1963 (output/shellmodel.json).
    return json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                       .read_text() )['models']['VI']

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def plot_structures():
    # Bragg cross sections of the file, of COD 9008681 and of mp-23268, all
    # with the dynamics of the file.
    inp = matutils.subdir( 'input' )
    m = review.load( matutils.subdir( 'results' ) / fn, ';comp=bragg' )
    structs = [ ( f'{fn} (a=6.4728)', m, '-' ),
                ( 'COD 9008681 (Wyckoff 1963)', plots.bragg_from_cif(
                    inp / 'cod_9008681.cif', m.info ), ':' ),
                ( 'mp-23268 (DFT, a=6.437)', plots.bragg_from_cif(
                    inp / 'mp-23268.cif', m.info ), '--' ) ]
    review.plot_structures( structs, 0, 'NaI' )

def curves_of( f ):
    return { el : compare.full_vdos( f, el ) for el in elements }

def plot_vdos():
    review.plot_vdos( [ ( lbl, curves_of( f ) ) for lbl, f in vdos_files() ],
                      { 'Na' : 0.5, 'I' : 0.5 }, 0.025 )

def plot_msd():
    # msd of the three curves against the Debye-Waller factors of Krishna et
    # al. 1998 (295K) and the msd of 129I of Kemerink et al. 1986.
    plt = plots.plt()
    T = np.linspace( 2, 600, 120 )
    vf = vdos_files()
    msd = [ [ msd_at( f, t ) for t in T ] for _, f in vf ]
    kr = krishna()
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 4.0 ),
                             layout = 'constrained', sharey = True )
    for k, ( ax, el ) in enumerate( zip( axs, elements, strict = True ) ):
        last = k == 1
        for ( lbl, _ ), m, st in zip( vf, msd, compare.styles(
                [ lb for lb, _ in vf ] ), strict = True ):
            ax.plot( T, [ x[el] for x in m ], label = lbl if last else None,
                     **st )
        ax.errorbar( [ 295 ], [ kr[el][0] * B2MSD ], [ kr[el][1] * B2MSD ],
                     fmt = 'o', ms = 4, color = 'k', label = compare.measured(
                         'Krishna et al. 1998 (X-ray powder, B/(8 pi^2))' )
                     if last else None )
        if el == 'I':
            Tk, u, e = kemerink_msd()
            ax.errorbar( Tk, u, e, fmt = 's', ms = 3, mfc = 'none',
                         color = 'k', label = compare.measured(
                             'Kemerink et al. 1986 (129I Moessbauer)' ) )
        ax.set_title( el, loc = 'left' )
        ax.set_xlabel( 'Temperature [K]' )
        ax.set_xlim( 0, 600 )
    axs[0].set_ylabel( 'msd [Aa^2]' )
    axs[0].set_ylim( 0, None )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd.svg' )

def cv_mol( f, T ):
    # Harmonic Cv per mol of NaI of a data file.
    return 2 * compare.cv_file( f, T )

def debye_t( cv, T ):
    # Debye temperatures (K) of the Debye models with heat capacities cv
    # (J/(K mol NaI)) at temperatures T.
    from scipy.optimize import brentq
    def cvd( th, t ):
        return 2 * compare.cv( *compare.debye_vdos( th ), t )
    return np.array( [ brentq( lambda th, c = c, t = t: cvd( th, t ) - c,
                               20, 2000 ) for c, t in zip( cv, T,
                                                         strict = True ) ] )

def plot_thermo_low():
    # Debye temperatures of the harmonic Cv of the three curves against
    # those of the Cv of Berg and Morrison 1957 (Cp - (Cp - Cv) of their
    # Table 2), from 2.5 to 270K, and Cv/Cv(measured) - 1.
    plt = plots.plt()
    Tb, cp, d = berg()
    cvm = cp - d
    T = np.geomspace( 2.0, 300, 80 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    vf = vdos_files()
    for ( lbl, f ), st in zip( vf, compare.styles( [ lb for lb, _ in vf ] ),
                               strict = True ):
        axs[0].plot( T, debye_t( cv_mol( f, T ), T ), label = lbl, **st )
        axs[1].plot( Tb, cv_mol( f, Tb ) / cvm - 1, marker = 'o', ms = 2,
                     **st )
    axs[0].plot( Tb, debye_t( cvm, Tb ), 'ko', ms = 3, mfc = 'none',
                 label = compare.measured( 'Berg and Morrison 1957, Cv' ) )
    th, e = claytor()['theta0_specific_heat']
    axs[0].errorbar( [ 2.4 ], [ th ], [ e ], fmt = 'k^', ms = 4,
                     label = compare.measured(
                         'Claytor and Marshall 1960, T -> 0' ) )
    axs[0].set_ylabel( 'Debye temperature [K]' )
    axs[1].set_ylabel( 'Cv / Cv(measured) - 1' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( 2, 300 )
    axs[0].legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'thermo_low.svg' )
    for lbl, f in files():
        r = cv_mol( f, Tb ) / cvm - 1
        print( f'{lbl}: Cv/Cv(Berg and Morrison)-1 at ' + ', '.join(
            f'{t:g}K {x:+.3f}' for t, x in zip( Tb, r, strict = True )
            if t in ( 3, 5, 10, 20, 30, 50, 100, 200, 270 ) ) )

def plot_thermo():
    T, cp, S = compare.janaf( janaf_table, tmin = 100 )
    dev = compare.plot_thermo( vdos_files(), T, cp / 2, S / 2, 'NIST-JANAF',
                               930, name = 'thermo.svg' )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 100, 200, 298.15, 500, 900 ) ) )

def plot_xs():
    review.plot_xs( [ ( lbl, f, ls ) for ( lbl, f ), ls in zip(
        files(), ( '-', '--', ':', '-.' ), strict = True ) ],
                    ( 293.15, 77 ) )

def xs_differences():
    # Largest relative differences of the total cross sections (0.3 to
    # 10Aa) of the candidates to those of the file, with and without Bragg
    # scattering, at 293.15 and 77K, and the wavelength where they are.
    wl = np.linspace( 0.3, 10.0, 971 )
    def xs( f, cfg ):
        m = NC.load( f'{f};{cfg}' )
        return m.scatter.xsect( wl = wl ) + m.absorption.xsect( wl = wl )
    for t in ( 293.15, 77 ):
        for cfg in ( '', ';bragg=0' ):
            c = f'temp={t}K{cfg}'
            ref = xs( files()[0][1], c )
            for lbl, f in files()[1:]:
                r = xs( f, c ) / ref - 1
                i = int( np.argmax( np.abs( r ) ) )
                print( f'Total cross section at {t:g}K{cfg}, {lbl}: largest'
                       f' difference to the file {r[i]:+.2%} at'
                       f' {wl[i]:.2f}Aa' )

def bragg_ratios():
    # Bragg intensities (F^2 with the Debye-Waller factors) of the
    # candidates against those of the file, at 293.15 and 77K, by d.
    for t in ( 293.15, 77 ):
        ref = NC.createInfo( f'{files()[0][1]};temp={t}K' )
        fs0 = { tuple( h[:3] ) : ( h[4], h[5] ) for h in ref.hklList() }
        for lbl, f in files()[1:]:
            info = NC.createInfo( f'{f};temp={t}K' )
            r = [ ( fs0[k][0], h[5] / fs0[k][1] ) for h in info.hklList()
                  for k in [ tuple( h[:3] ) ] if k in fs0 ]
            print( f'Bragg F^2 at {t:g}K, {lbl} / {files()[0][0]}: '
                   + ', '.join( f'd={d:.3f} {x:.3f}' for d, x in r
                if any( abs( d - dd ) < 0.03 for dd in ( 2.0, 1.4, 1.0,
                                                          0.8 ) ) ) )

def element_check():
    # Free cross sections (scattering plus 1/v absorption) of I and Na in
    # NCrystal against the total cross sections measured by Koester et al.
    # at 1.26 and 5.19eV (where the neutron-electron term, weighted by the
    # atomic form factor over all angles, is negligible).
    for el, sub in ( ( 'I', '22001022' ), ( 'Na', '21660017' ) ):
        ad = NC.atomDB( el )
        A = ad.averageMassAMU() / 1.00866491595
        free = ad.scatteringXS() * ( A / ( A + 1 ) )**2
        d = json.loads( ( matutils.subdir( 'input' )
                          / f'exfor_{sub}.json' ).read_text() )['data']
        cols = dict( zip( d['heads'], d['data'], strict = True ) )
        E = cols.get( 'EN-MEAN', cols.get( 'EN' ) )
        x, err = cols['DATA'], cols['DATA-ERR']
        for e, v, s in zip( E, x, err, strict = True ):
            nc = free + ad.captureXS() * np.sqrt( 0.0253 / e )
            print( f'{el}: EXFOR {sub} at {e:g} eV {v:.3f}({1e3 * s:.0f}) b,'
                   f' NCrystal free {nc:.3f} b ({nc / v - 1:+.2%},'
                   f' {( nc - v ) / s:+.1f} esd)' )

# Directions of the dispersion plot: wave vector at xi=1 (units of 2 pi/a)
# and the largest xi, and the points of Table I of Woods et al. 1963.
directions = { 'Gamma-X' : ( ( 1, 0, 0 ), 1.0 ),
               'Gamma-L' : ( ( 1, 1, 1 ), 0.5 ) }
points = { 'Gamma' : ( 'Gamma', 0.0 ), 'X' : ( 'Gamma-X', 1.0 ),
           'L' : ( 'Gamma-L', 0.5 ) }
# Branch of each name in the frequencies of phonondb sorted at X and L (and
# at Gamma along Gamma-X): TA (twice), LA, TO (twice), LO.
branch_index = { 'TA' : 0, 'LA' : 2, 'TO' : 3, 'LO' : 5 }

@functools.cache
def phonondb():
    return phonons.load( matutils.subdir( 'input' )
                         / 'phonondb_mp-23268_phonopy_params.yaml.xz' )

def modes( hs ):
    # Frequencies (n,6, THz) and eigenvectors of phonondb at its relaxed
    # cell at wave vectors hs (n,3, units of 2 pi/a).
    ph = phonondb()
    ph.run_qpoints( hs @ ph.primitive.cell.T / ( 2 * ph.primitive.cell[0][1] ),
                    with_eigenvectors = True )
    return ph.qpoints.frequencies, ph.qpoints.eigenvectors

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
    # Branches (THz) of phonondb along the directions, at xi in steps of
    # 0.01 (at xi=0 the limit along the direction, LO split from TO).
    out = {}
    for name, ( h, xmax ) in directions.items():
        xi = np.round( np.arange( 0, xmax + 1e-9, 0.01 ), 2 )
        x = track( *modes( np.outer( np.maximum( xi, 1e-4 ), h ) ) )
        out[name] = { 'xi' : xi.tolist(), 'branches' : x.T[ np.argsort(
            x[1] ) ], 'max_second_difference' : float( np.abs( np.diff(
                x, 2, axis = 0 ) ).max() ) }
    return out

def at_points():
    # Frequencies of phonondb at the points of Woods et al. 1963, by name.
    out = {}
    for k, ( dn, xi ) in points.items():
        h = np.array( directions['Gamma-X' if dn == 'Gamma' else dn][0],
                      float ) * max( xi, 1e-4 )
        f = np.sort( modes( h[None,:] )[0][0] )
        out[k] = { br : float( f[i] ) for br, i in branch_index.items() }
    return out

def deviations():
    # (point, branch, measured, esd, phonondb, relative difference).
    calc = at_points()
    return [ ( k, br, f, e, calc[k][br], calc[k][br] / f - 1 )
             for k, v in woods().items() for br, ( f, e ) in v.items() ]

def deviations_shell():
    # As deviations(), for the shell model VI of Cowley et al. 1963.
    calc = shell()['points']
    return [ ( k, br, f, e, calc[k][br], calc[k][br] / f - 1 )
             for k, v in woods().items() for br, ( f, e ) in v.items() ]

def frequencies():
    for k, br, f, e, c, d in deviations():
        print( f'{br} at {k}: Woods et al. 1963 {f:.2f}({1e2 * e:.0f}) THz'
               f' ({THZ_MEV * f:.2f} meV), phonondb {c:.3f} THz ({d:+.1%})' )
    # Table II of Woods et al. 1963 against the dielectric constant and the
    # LO/TO ratio of phonondb.
    w2 = { r['quantity'] : ( float( r['value'] ), float( r['esd'] ) )
           for r in rows( 'woods1963_table2.csv' ) }
    eps = float( phonondb().nac_params['dielectric'][0][0] )
    g = at_points()['Gamma']
    print( f'eps_inf: Woods et al. 1963 {w2["eps_inf"][0]}'
           f'({1e2 * w2["eps_inf"][1]:.0f}), phonondb {eps:.3f}'
           f' ({eps / w2["eps_inf"][0] - 1:+.1%}). LO/TO at Gamma: measured'
           f' {w2["nu_LO/nu_TO"][0]}({1e2 * w2["nu_LO/nu_TO"][1]:.0f}),'
           f' phonondb {g["LO"] / g["TO"]:.3f}' )
    T, E = manley()
    c = at_points()['L']['LA'] * THZ_MEV
    print( f'LA at L: Manley et al. 2009 {E[0]} meV at {T[0]:g}K, phonondb'
           f' {c:.2f} meV ({c / E[0] - 1:+.1%})' )
    d = np.array( [ x[5] for x in deviations() ] )
    ds = np.array( [ x[5] for x in deviations_shell() ] )
    print( 'Against Woods et al. 1963 (10 modes): phonondb rms'
           f' {np.sqrt( np.mean( d**2 ) ):.1%}, mean {d.mean():+.1%}; shell'
           f' model VI rms {np.sqrt( np.mean( ds**2 ) ):.1%}, mean'
           f' {ds.mean():+.1%}: ' + ', '.join(
               f'{br} at {k} {c:.3f} ({x:+.1%})'
               for k, br, _, _, c, x in deviations_shell() ) )
    sm = shell()
    c = claytor()
    print( 'Elastic constants (GPa) of the shell model VI: ' + ', '.join(
        f'{k} {x:.2f} ({x / ( 10 * c[k][0] ) - 1:+.1%} from Claytor and'
        ' Marshall 1960)' for k, x in zip( ( 'C11', 'C12', 'C44' ),
                                          sm['elastic_GPa'], strict = True ) )
           + '; sound velocities ' + ', '.join(
               f'{d} {b} {v:.3f}' for d, b, v in sm['sound'] ) + ' km/s' )
    for dn, br, v in sound_velocities():
        print( f'Claytor and Marshall 1960, sound {dn} {br}: {v:.0f} m/s' )

def sound_velocities():
    # Sound velocities (m/s) of the elastic constants of Claytor and Marshall
    # 1960 at 4.2K with the density of the file (293K): (direction,
    # branch, velocity).
    c = claytor()
    c11, c12, c44 = ( 1e10 * c[k][0] for k in ( 'C11', 'C12', 'C44' ) )
    rho = 1e3 * NC.createInfo( str( files()[0][1] ) ).density
    return ( ( 'Gamma-X', 'LA', np.sqrt( c11 / rho ) ),
             ( 'Gamma-X', 'TA', np.sqrt( c44 / rho ) ),
             ( 'Gamma-L', 'LA', np.sqrt( ( c11 + 2 * c12 + 4 * c44 )
                                         / ( 3 * rho ) ) ),
             ( 'Gamma-L', 'TA', np.sqrt( ( c11 - c12 + c44 ) / ( 3 * rho ) ) ) )

def plot_dispersion():
    # Branches of phonondb and of the shell model VI of Cowley et al. 1963
    # along Gamma-X and Gamma-L against the frequencies
    # of Woods et al. 1963 (about 100K), the LA mode at L of Manley et al.
    # 2009 (300K), and the sound velocities of the elastic constants of
    # Claytor and Marshall 1960 (4.2K) as lines from Gamma.
    plt = plots.plt()
    b = bands()
    a = cell_phonondb()
    fig, axs = plt.subplots( 1, 2, figsize = ( 6.4, 4.0 ), sharey = True,
                             layout = 'constrained', width_ratios = [ 1.0,
                                                                     0.866 ] )
    w = woods()
    for ax, ( dn, ( h, xmax ) ) in zip( axs, directions.items(),
                                         strict = True ):
        d = b[dn]
        for i, br in enumerate( d['branches'] ):
            ax.plot( d['xi'], THZ_MEV * np.asarray( br ), 'C0-', lw = 1,
                     label = compare.candidate( 'phonondb mp-23268' )
                     if i == 0 else None )
        d = shell()['bands'][dn]
        for i, br in enumerate( d['branches'] ):
            ax.plot( d['xi'], THZ_MEV * np.asarray( br ), 'C2--', lw = 1,
                     label = compare.candidate(
                         'shell model VI, Cowley et al. 1963 (100 K)' )
                     if i == 0 else None )
        for k, ( pdn, xi ) in points.items():
            if pdn not in ( dn, 'Gamma' ) or k not in w:
                continue
            for br, ( f, e ) in w[k].items():
                ax.errorbar( [ xi ], [ THZ_MEV * f ], [ THZ_MEV * e ],
                             fmt = 'ko', ms = 3, label = compare.measured(
                                 'Woods et al. 1963 (100 K)' )
                             if ( k, br ) == ( 'X', 'TA' ) else None )
        if dn == 'Gamma-L':
            T, E = manley()
            ax.errorbar( [ 0.5 ], [ E[0] ], [ 0.2 ], fmt = 'ks', ms = 3,
                         mfc = 'none', label = compare.measured(
                             f'Manley et al. 2009 ({T[0]:g} K)' ) )
        hn = np.linalg.norm( h )
        for sdn, br, v in sound_velocities():
            if sdn != dn:
                continue
            x = np.array( [ 0, 0.15 ] )
            q = 2 * np.pi / ( a * 1e-10 ) * hn * x
            ax.plot( x, 1e3 * 6.582119569e-16 * v * q, 'k--', lw = 0.8,
                     label = compare.measured(
                         'sound, Claytor and Marshall 1960 (4.2 K)' )
                     if ( dn, br ) == ( 'Gamma-X', 'LA' ) else None )
        ax.set_xlim( 0, xmax )
        ax.set_title( dn, loc = 'left' )
        ax.set_xlabel( 'xi [2 pi/a]' )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, 23 )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'dispersion.svg' )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            msd = ', '.join( f'{x.atomData.displayLabel()} {x.msd:.5f}'
                             for x in info.atominfos )
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K'
                   f' [Aa^2]: {msd}' )
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )
    for el in elements:
        for lbl, f in files():
            E, g = compare.full_vdos( f, el )
            print( f'{el}, {lbl}: mean energy '
                   f'{1e3 * np.trapezoid( E * g, E ):.2f} meV' )
        x = ph['elements'][el]
        print( f'{el}, phonopy: msd at 293K {x["msd"]:.5f} Aa^2, mean '
               f'energy {1e3 * x["mean_energy"]:.2f} meV' )
    el = ph['elastic']
    c = claytor()
    print( 'Elastic constants (GPa) of phonondb: ' + ', '.join(
        f'{k} {el[k]:.2f} ({el[k] / ( 10 * c[k][0] ) - 1:+.1%} from Claytor'
        ' and Marshall 1960)' for k in ( 'C11', 'C12', 'C44' ) )
           + f', Debye temperature for T -> 0 {el["debye0_K"]:.1f} K' )
    for lbl, f in files():
        T = np.array( [ 2.0 ] )
        print( f'{lbl}: Debye temperature of Cv at 2K'
               f' {debye_t( cv_mol( f, T ), T )[0]:.1f} K' )
    kr = krishna()
    for lbl, f in files():
        m = msd_at( f, 295 )
        z = { e : ( m[e] / B2MSD - kr[e][0] ) / kr[e][1] for e in elements }
        print( f'{lbl}: msd at 295K against Krishna et al. 1998: '
               + ', '.join( f'{e} {m[e]:.5f} ({z[e]:+.1f} esd)'
                            for e in elements ) )
    Tk, u, _ = kemerink_msd()
    for lbl, f in files():
        r = [ msd_at( f, t )['I'] / x - 1 for t, x in zip( Tk, u,
                                                          strict = True ) ]
        print( f'{lbl}: msd of I against Kemerink et al. 1986: ' + ', '.join(
            f'{t:g}K {x:+.1%}' for t, x in zip( Tk, r, strict = True ) ) )
        s = kemerink_stats( f )
        print( f'{lbl}: against Kemerink et al. from 30 to 225K: mean'
               f' {s["mean"]:+.1%}, chi2/N {s["chi2"]:.1f}, at 12K'
               f' {s["t12"]:+.1f} esd' )

def kemerink_stats( f ):
    # The msd of I of a data file against Kemerink et al. 1986 from 30 to
    # 225K (without the point at 12K, printed below the one at 30K): mean
    # relative difference and chi2 per point with the total uncertainties of
    # kemerink_msd(), and the difference at 12K in uncertainties.
    Tk, u, eu = kemerink_msd()
    m = np.array( [ msd_at( f, t )['I'] for t in Tk ] )
    sel = Tk >= 30
    i12 = int( np.argmin( np.abs( Tk - 12 ) ) )
    return { 'mean' : float( np.mean( m[sel] / u[sel] - 1 ) ),
             'chi2' : float( np.mean( ( ( m - u ) / eu )[sel]**2 ) ),
             't12' : float( ( m[i12] - u[i12] ) / eu[i12] ) }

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
    # Per data file: Cv/Cv(Berg and Morrison)-1 at the temperatures of their
    # Table 2 and Cv/Cp-1 and the relative change of the phonon energies
    # implied by the entropy of NIST-JANAF (compare.softening_file, positive
    # where the measured entropy is lower) at its temperatures from 100 to
    # 900K.
    Tb, cp, d = berg()
    T, cpj, S = compare.janaf( janaf_table, tmin = 100, tmax = 900 )
    out = {}
    for lbl, f in files():
        out[lbl] = { 'berg' : cv_mol( f, Tb ) / ( cp - d ) - 1,
                     'cp' : compare.cv_file( f, T ) / ( cpj / 2 ) - 1,
                     's' : compare.softening_file( f, T, S / 2 ) }
    return list( Tb ), list( T ), out

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def validation( b ):
    # Texts of the validation page, written for the scaled phonondb curves
    # (output/NaI_sg225_SodiumIodide.ncmat) as the data file of the
    # material, with the unscaled phonondb curves as an extra data file.
    Tb, T, th = thermo_numbers()
    _, lp, ls, lc = [ lbl for lbl, _ in files() ]
    labels = [ ls, lp, lc ]
    fs = dict( files() )
    names = { ls : fn, lp : 'phonondb', lc : 'the shell model' }
    ib = { t : Tb.index( t ) for t in ( 3, 5, 10, 20, 50, 100, 270 ) }
    ij = { t : T.index( t ) for t in ( 100, 200, 298.15, 500, 900 ) }
    s = scaling()
    msd = { lbl : msd_at( fs[lbl], 295 ) for lbl in labels }
    kr = krishna()
    Tk, uk, _ = kemerink_msd()
    m4 = { lbl : msd_at( fs[lbl], Tk[0] )['I'] / uk[0] - 1 for lbl in labels }
    devs = deviations()
    ks = { lbl : kemerink_stats( fs[lbl] ) for lbl in labels }
    el = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['elastic']
    c = claytor()
    t5 = ( 3, 5, 10, 20, 50, 100, 270 )
    def bt( lbl ):
        return signed( th[lbl]['berg'][ib[t]] for t in t5 )
    _, cpb, dcb = berg()
    Ta = np.array( Tb )
    def above( lbl ):
        # Where the harmonic Cv is above the measured Cp by more than the
        # limits of error (from 3K, the value at 2.5K being extrapolated).
        r = ( 1 + th[lbl]['berg'] ) * ( cpb - dcb ) / cpb - 1
        m = ( Ta >= 3 ) & ( r > berg_limits( Ta ) )
        return ( f'from {Ta[m].min():g} to {Ta[m].max():g} K (by up to'
                 f' {pct( r[m].max() )})' )
    th0, eth0 = c['theta0_specific_heat']
    d2 = { lbl : debye_t( cv_mol( fs[lbl], [ 2.0 ] ), [ 2.0 ] )[0]
           for lbl in labels }
    fit = pct( max( abs( x - 1 ) for x in s['cv_ratio_scaled'] ) )
    scaled_txt = (
        f'The VDOS curves of {fn} are those of phonondb mp-23268 (PBEsol,'
        f' with the LO-TO splitting) with the energies below'
        f' {1e3 * s["e1"]:.0f} meV scaled up by {100 * ( s["s"] - 1 ):.1f}%,'
        f' tapering to no change at {1e3 * s["e2"]:.0f} meV: an empirical'
        ' correction fitted to the heat capacity of Berg and Morrison 1957'
        f' from 3 to 30 K (within {fit}).' )
    cp_comment = (
        'Berg and Morrison 1957 (adiabatic calorimetry, limits of error 2%'
        ' at 3 K, 0.5% from 10 to 20 K, 0.2% above), smoothed Cp, with'
        ' NIST-JANAF table I-015 (melting point 933 K) on request. Cp'
        f' exceeds the harmonic Cv by {pct( dcb[ib[100]] / cpb[ib[100]] )}'
        f' at 100 K and {pct( dcb[ib[270]] / cpb[ib[270]] )} at'
        ' 270 K (thermal expansion, Cp - Cv of the publication). '
        + scaled_txt + ' Against their Cv (Cp minus Cp - Cv) at 3, 5, 10,'
        f' 20, 50, 100 and 270 K, the harmonic Cv of {fn} is {bt( ls )}, that'
        f' of the unscaled phonondb curves {bt( lp )}, that of the shell'
        ' model VI of Cowley et al. 1963 (fitted to the dispersion, not to'
        f' the heat capacity) {bt( lc )}. Beyond the limits of error, the'
        f' harmonic Cv is above the measured Cp for {fn} {above( ls )}, for'
        f' the unscaled phonondb curves {above( lp )} and for the shell model'
        f' {above( lc )}. Claytor and Marshall 1960 give a Debye'
        f' temperature for T -> 0 of {th0:.0f}({eth0:.0f}) K from Cp from'
        f' 2.4 to 8 K, the Cv of {fn} gives {d2[ls]:.0f} K at 2 K, phonondb'
        f' {d2[lp]:.0f} K, the shell model {d2[lc]:.0f} K.' )
    def st( lbl ):
        return signed( th[lbl]['s'][ij[t]] for t in ( 100, 298.15, 900 ) )
    s_comment = (
        'NIST-JANAF table I-015 (melting point 933 K). The entropy implies'
        f' phonon energies which differ from those of {fn} by {st( ls )} at'
        f' 100, 298.15 and 900 K, and from those of phonondb by {st( lp )},'
        ' positive where the measured entropy is lower. Above 100 K the'
        ' measured entropy includes the softening of the phonons by thermal'
        ' expansion, which the harmonic curves lack: the curves of'
        f' {fn} are fitted to the heat capacity below 30 K.' )
    def msd_comment( e ):
        u, eu = kr[e][0] * B2MSD, kr[e][1] * B2MSD
        txt = ', '.join( f'{names[lbl]} {msd[lbl][e]:.4f} Aa^2'
                         f' ({( msd[lbl][e] - u ) / eu:+.1f} esd)'
                         for lbl in labels )
        out = (
            'Geeta Krishna et al. 1998: Debye-Waller factors from integrated'
            ' X-ray powder intensities at 295 K, corrected for thermal'
            f' diffuse scattering, B = {kr[e][0]:.2f}({1e2 * kr[e][1]:.0f})'
            f' Aa^2, a mean squared displacement of {u:.4f}({1e4 * eu:.0f})'
            f' Aa^2. At 295 K: {txt}.' )
        if e == 'I':
            def kt( lbl ):
                return ( f'{names[lbl]} {pct( m4[lbl] )}'
                         f' {"above" if m4[lbl] > 0 else "below"} it' )
            out += (
                ' Kemerink et al. 1986: 129I Moessbauer recoilless fractions'
                f' f from 4.2 to {Tk[-1]:g} K as -ln(f)/k^2 (27.77 keV),'
                ' with the uncertainty at 4.2 K added to those relative to'
                ' 4.2 K (in full up to 114 K, half above). The value at 12 K'
                ' is printed below the one at 30 K, and the points scatter by'
                ' more than their uncertainties. From 30 to'
                f' {Tk[-1]:g} K the msd of I of {fn} is on average'
                f' {ks[ls]["mean"]:+.1%} from the measured one, that of'
                f' phonondb {ks[lp]["mean"]:+.1%}, that of the shell model'
                f' {ks[lc]["mean"]:+.1%}. The curves are harmonic and'
                ' lack the softening by thermal expansion. At 4.2 K (f ='
                ' 0.60(4), msd uncertainty 13%) the msd of I of '
                + ', that of '.join( kt( lbl ) for lbl in labels ) + '.' )
        return out
    disp_order = ', '.join( f'{br} at {k}' for k, br, *_ in devs )
    disp_comment = (
        'Phonon frequencies of NaI measured by Woods et al. 1963 (inelastic'
        ' neutron scattering on a single crystal at about 100 K, Table I of'
        ' the publication, from smoothed curves), the LA mode at L measured'
        ' by Manley et al. 2009 at 300 K (higher temperatures on request),'
        ' and lines from Gamma for the sound velocities of the elastic'
        ' constants measured by Claytor and Marshall 1960 at 4.2 K, against'
        ' the branches of phonondb mp-23268, from which the VDOS curves of'
        f' {fn} are made, at its relaxed cell (a = {cell_phonondb():.4f} Aa).'
        f' The phonondb branches differ from Woods et al. ({disp_order}) by'
        f' {signed( d[5] for d in devs )}. Its elastic constants are'
        f' C11 {el["C11"]:.1f}, C12 {el["C12"]:.1f} and C44'
        f' {el["C44"]:.2f} GPa, against {10 * c["C11"][0]:.1f},'
        f' {10 * c["C12"][0]:.1f} and {10 * c["C44"][0]:.2f} GPa measured.'
        ' The acoustic modes along [100] are too soft, so the VDOS curves of'
        f' {fn} raise the energies below {1e3 * s["e2"]:.0f} meV (no'
        ' dispersion is calculated for them). On request: the branches of'
        ' the shell model VI of Cowley et al. 1963, fitted to the frequencies'
        ' of Woods et al. and to the elastic constants, which differ from'
        f' them by {signed( d[5] for d in deviations_shell() )}.' )
    msd2 = max( d['max_second_difference'] for d in b.values() )
    line_reason = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap: the largest second difference along a branch'
        f' is {msd2:.3f} THz, and the curves were checked by eye.' )
    reason_pdb = (
        'The VDOS of phonondb mp-23268 (PBEsol, with the LO-TO splitting'
        ' from its Born charges, at its relaxed cell, a ='
        f' {cell_phonondb():.4f} Aa) without the empirical scaling of'
        f' {fn}. Its TA mode at X is'
        f' {pct( next( d[5] for d in devs if d[:2] == ( "X", "TA" ) ) )}'
        ' below the one measured by Woods et al. 1963, its elastic constant'
        f' C44 {pct( el["C44"] / ( 10 * c["C44"][0] ) - 1 )} below the one'
        ' measured by Claytor and Marshall 1960, and its harmonic Cv'
        f' {pct( th[lp]["berg"][ib[10]] )} above the Cv of Berg and Morrison'
        f' 1957 at 10 K ({fn}: {th[ls]["berg"][ib[10]]:+.1%}). At 295 K its'
        f' msd are {msd[lp]["Na"]:.4f} Aa^2 (Na) and {msd[lp]["I"]:.4f}'
        f' Aa^2 (I), against {kr["Na"][0] * B2MSD:.4f}'
        f'({1e4 * kr["Na"][1] * B2MSD:.0f}) and {kr["I"][0] * B2MSD:.4f}'
        f'({1e4 * kr["I"][1] * B2MSD:.0f}) Aa^2 measured by Geeta Krishna'
        f' et al. 1998 ({fn}: {msd[ls]["Na"]:.4f} and {msd[ls]["I"]:.4f}'
        ' Aa^2). Its msd of I is on average'
        f' {ks[lp]["mean"]:+.1%} from the 129I Moessbauer values of Kemerink'
        f' et al. 1986 from 30 to 225 K ({fn}: {ks[ls]["mean"]:+.1%}), and'
        ' the entropy of NIST-JANAF implies phonon energies'
        f' {th[lp]["s"][ij[298.15]]:+.1%} from its own at 298.15 K ({fn}:'
        f' {th[ls]["s"][ij[298.15]]:+.1%}).' )
    sm = shell()
    d2s = max( sm['bands'][dn]['max_second_difference'] for dn in directions )
    line_reason_shell = (
        'Branches at steps of 0.01 in xi, followed through crossings by'
        ' eigenvector overlap: the largest second difference along a branch'
        f' is {d2s:.3f}'
        ' THz, and the curves were checked by eye.' )
    ds = deviations_shell()
    reason_cowley = (
        'The VDOS of the shell model VI of Cowley et al. 1963 (Table III of'
        ' the publication), fitted by the authors to the phonon dispersion'
        ' measured by Woods et al. 1963 at 100 K and to the elastic and'
        ' dielectric constants, recalculated at their cell (a ='
        f' {sm["parameters"]["a"]:.4f} Aa). It gives the frequencies of'
        f' Woods et al. ({disp_order}) within {signed( d[5] for d in ds )},'
        f' elastic constants C11, C12, C44 = {sm["elastic_GPa"][0]:.1f},'
        f' {sm["elastic_GPa"][1]:.1f} and {sm["elastic_GPa"][2]:.2f} GPa'
        ' (Claytor and Marshall 1960 at 4.2 K:'
        f' {10 * c["C11"][0]:.1f}, {10 * c["C12"][0]:.1f} and'
        f' {10 * c["C44"][0]:.2f} GPa), and a harmonic Cv'
        f' {th[lc]["berg"][ib[10]]:+.1%} from that of Berg and Morrison 1957'
        f' at 10 K ({fn}: {th[ls]["berg"][ib[10]]:+.1%}). At 295 K its msd'
        f' are {msd[lc]["Na"]:.4f} Aa^2 (Na) and {msd[lc]["I"]:.4f} Aa^2 (I)'
        f' ({fn}: {msd[ls]["Na"]:.4f} and {msd[ls]["I"]:.4f} Aa^2), its msd'
        f' of I is on average {ks[lc]["mean"]:+.1%} from the values of'
        f' Kemerink et al. 1986 from 30 to 225 K, and the entropy of'
        ' NIST-JANAF implies phonon energies'
        f' {th[lc]["s"][ij[298.15]]:+.1%} from its own at 298.15 K.' )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {e}"
cfg = [""]
comment = {q( msd_comment( e ) )}
xmin = 2
xmax = 900

[[plot.data]]
literature = "krishna1998_nai_{e.lower()}"
element = "{e}"

''' + ( '''[[plot.data]]
literature = "kemerink1986_nai"
element = "I"

''' if e == 'I' else '' ) for e in elements )
    return f'''\
# Validation of {fn} against the measured heat capacity,
# entropy, displacements and phonon frequencies.

[[datafile]]
file = "{fn_phonondb}"
label = "phonondb (PBEsol)"
reason = {q( reason_pdb )}
extra = true

[[datafile]]
file = "{produce.fn_cowley}"
label = "shell model VI, Cowley et al. 1963"
reason = {q( reason_cowley )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 2
xmax = 300

[[plot.data]]
literature = "berg1957_nai"
divide_by = 2
gamma = [0, 0]

[[plot.data]]
literature = "janaf_i015_nai"
divide_by = 2
gamma = [0, 0]
extra = true

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 900

[[plot.data]]
literature = "janaf_i015_nai_entropy"
divide_by = 2
gamma = [0, 0]

{plots_msd}[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-L"]
direction_vectors = {{ "Gamma-X" = [1, 0, 0], "Gamma-L" = [1, 1, 1] }}
comment = {q( disp_comment )}

[[plot.data]]
literature = "woods1963_nai"

[[plot.data]]
literature = "manley2009_nai"
extra_temperatures = [555, 660, 768]

[[plot.data]]
literature = "claytor1960_nai_sound"

[[plot.data]]
literature = "togo_phonondb_mp23268_nai"
line = true
line_reason = {q( line_reason )}
vdos_of_datafile = "{fn_phonondb}"

[[plot.data]]
literature = "cowley1963_nai_model6"
line = true
line_reason = {q( line_reason_shell )}
vdos_of_datafile = "{produce.fn_cowley}"
extra = true

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of NaI is shown: the'
                     ' spectra measured by inelastic neutron scattering are'
                     ' given in figures only. The measured phonon'
                     ' frequencies are in the plot of the phonon'
                     ' dispersion.' )}
'''

def datalib():
    # Files for ncrystal-datalib: validation plots, the measured data, the
    # branches of phonondb, and the two candidates.
    b = bands()
    compare.export_validation( fn, validation( b ) )
    compare.export_datafile( fn_phonondb )
    compare.export_datafile( produce.fn_cowley )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table I-015 (sodium iodide)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 900 )
    origin = ( ' of crystalline NaI per mol of NaI, from 100 to'
               f' {T[-1]:g} K, from table I-015 of NIST-JANAF (melting point'
               ' 933 K). An evaluation of calorimetry, so shown as'
               ' calculated.' )
    compare.export_literature(
        'janaf_i015_nai', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_i015_nai_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    Tb, cpb, _ = berg()
    sel = Tb >= 3
    acc = berg_limits( Tb[sel] )
    compare.export_literature(
        'berg1957_nai', ref(
            [ 'W.T.Berg', 'J.A.Morrison' ], 'The thermal properties of alkali'
            ' halide crystals. I. The heat capacity of potassium chloride,'
            ' potassium bromide, potassium iodide and sodium iodide between'
            ' 2.8 and 270 K', 'Proceedings of the Royal Society of London A'
            ' 242 (1957) 467-477', 1957, '10.1098/rspa.1957.0189' ),
        'Heat capacity Cp of NaI per mol of NaI, smoothed values at rounded'
        ' temperatures from 3 to 270 K of Table 2 of the publication'
        ' (adiabatic calorimetry with two calorimeters, thermochemical'
        ' calorie 4.184 J), without the value at 2.5 K, which is printed in'
        ' brackets below the lowest measurement (2.8 K). The uncertainties'
        ' are the limits of error of the publication: 2% at 3 K, 0.5% from'
        ' 10 to 20 K and 0.2% above 20 K, interpolated in between.',
        'heat_capacity', [ { 'temperatures_K' : Tb[sel].tolist(),
                             'cp_J_per_K_mol' : [ round( x, 5 ) for x in
                                                  cpb[sel] ],
                             'cp_err_J_per_K_mol' : [
                                 float( f'{x:.2g}' ) for x in
                                 acc * cpb[sel] ] } ] )
    kr = krishna()
    for e in elements:
        compare.export_literature(
            f'krishna1998_nai_{e.lower()}', ref(
                [ 'P.Geeta Krishna', 'K.G.Subhadra', 'D.B.Sirdeshmukh' ],
                'X-ray determination of Debye-Waller factors of NaBr and'
                ' NaI', 'Acta Crystallographica A54 (1998) 253', 1998,
                '10.1107/S0108767397017388' ),
            f'Debye-Waller factor B of {e} in NaI from integrated X-ray'
            ' powder intensities (Cu Ka) at room temperature, 295(3) K,'
            ' corrected for thermal diffuse scattering, as given in Table 1'
            ' of the publication' + (
                ' (the abstract prints the esd as 0.20 Aa^2).'
                if e == 'Na' else '.' ), 'debye_waller_b',
            [ { 'temperatures_K' : [ 295.0 ], 'b_AA2' : [ kr[e][0] ],
                'b_err_AA2' : [ kr[e][1] ] } ] )
    Tk, uk, ek = kemerink_msd()
    compare.export_literature(
        'kemerink1986_nai', ref(
            [ 'G.J.Kemerink', 'N.Ravi', 'H.de Waard' ], 'Debye-Waller'
            ' factors of 129I in CuI, SnTe, ZnTe and the alkali iodides LiI,'
            ' NaI, KI, RbI and CsI determined by Mossbauer spectroscopy',
            'Journal of Physics C: Solid State Physics 19'
            ' (1986) 4897-4915', 1986, '10.1088/0022-3719/19/25/009' ),
        'Mean squared displacement of I in NaI, -ln(f)/k^2, from the'
        ' recoilless fractions f of the 27.77 keV Moessbauer line of 129I'
        ' (k = 14.073/Aa) of Table 4 of the publication, from 4.2 to'
        f' {Tk[-1]:g} K. The uncertainties add the relative uncertainty of f'
        ' at 4.2 K (Table 3) in quadrature to those relative to 4.2 K of'
        ' Table 4, in full up to the Debye temperature of the fit of the'
        ' publication (114 K) and half of it above, as the caption of its'
        ' Fig. 9 suggests. The value at 12 K is printed below the one at'
        ' 30 K (f = 0.478(12) and 0.481(13)), and shown as printed.', 'msd',
        [ { 'temperatures_K' : Tk.tolist(),
            'msd_AA2' : [ round( float( x ), 6 ) for x in uk ],
            'msd_err_AA2' : [ float( f'{x:.2g}' ) for x in ek ] } ] )
    series = []
    for k, v in woods().items():
        dn, xi = points[k]
        for br, ( f, e ) in v.items():
            sr = { 'temperature_K' : 100.0, 'direction' : dn, 'branch' : br,
                   'xi' : [ xi ], 'frequency_THz' : [ f ],
                   'frequency_err_THz' : [ e ] }
            if dn == 'Gamma':
                sr['method'] = 'neutron'
            series.append( sr )
    compare.export_literature(
        'woods1963_nai', ref(
            [ 'A.D.B.Woods', 'B.N.Brockhouse', 'R.A.Cowley', 'W.Cochran' ],
            'Lattice dynamics of alkali halide crystals. II. Experimental'
            ' studies of KBr and NaI', 'Physical Review 131 (1963)'
            ' 1025-1029', 1963, '10.1103/PhysRev.131.1025' ),
        'Phonon frequencies of a single crystal of NaI at temperatures'
        ' within 10 K of 100 K (taken as 100 K) measured by coherent'
        ' inelastic neutron scattering (triple-axis spectrometer, Chalk'
        ' River), at Gamma, X = (0,0,1) and L = (1/2,1/2,1/2) in units of'
        ' 2 pi/a, from Table I of the publication (read from smoothed'
        ' curves), with their uncertainties. Here X is at xi = 1 along'
        ' (xi,0,0) and L at xi = 0.5 along (xi,xi,xi). One series per'
        ' branch and wave vector.', 'dispersion', series )
    Tm, Em = manley()
    compare.export_literature(
        'manley2009_nai', ref(
            [ 'M.E.Manley', 'A.J.Sievers', 'J.W.Lynn', 'S.A.Kiselev',
              'N.I.Agladze', 'Y.Chen', 'A.Llobet', 'A.Alatas' ],
            'Intrinsic localized modes observed in the high-temperature'
            ' vibrational spectrum of NaI', 'Physical Review B 79 (2009)'
            ' 134304', 2009, '10.1103/PhysRevB.79.134304' ),
        'Energy of the LA mode at the zone boundary along [111] (L, xi = 0.5'
        ' along (xi,xi,xi) in units of 2 pi/a) of single crystals of NaI'
        ' (with 0.2% Tl) measured by inelastic neutron scattering'
        ' (triple-axis spectrometer BT-7 at NIST), as given in the text of'
        ' the publication, at four temperatures, with the uncertainty of'
        ' 0.2 meV the text gives.', 'dispersion',
        [ { 'temperature_K' : float( t ), 'direction' : 'Gamma-L',
            'branch' : 'LA', 'xi' : [ 0.5 ], 'energy_meV' : [ float( e ) ],
            'energy_err_meV' : [ 0.2 ] } for t, e in zip( Tm, Em,
                                                          strict = True ) ] )
    rho = NC.createInfo( str( files()[0][1] ) ).density
    compare.export_literature(
        'claytor1960_nai_sound', ref(
            [ 'R.N.Claytor', 'B.J.Marshall' ], 'Specific heat and elastic'
            ' constants of sodium iodide at low temperatures', 'Physical'
            ' Review 120 (1960) 332-334', 1960, '10.1103/PhysRev.120.332' ),
        'Sound velocities of NaI at 4.2 K from the elastic constants of the'
        ' abstract of the publication (C11 = 37.61, C12 = 7.98 and'
        ' C44 = 7.81 GPa, ultrasonic pulse measurements on single'
        f' crystals), with the density {rho:.3f} g/cm^3 of the cell of'
        ' NBS Circular 539, vol. IV (26 C): longitudinal (LA) and transverse'
        ' (TA) waves along [100] (Gamma-X) and [111] (Gamma-L). No'
        ' uncertainties are given.', 'sound_velocity',
        [ { 'temperature_K' : 4.2, 'direction' : dn, 'branch' : br,
            'velocity_m_per_s' : round( float( v ) ),
            'method' : 'elastic constants' }
          for dn, br, v in sound_velocities() ] )
    along = ( ', along (xi,0,0) (Gamma-X) and (xi,xi,xi) (Gamma-L) in units'
              ' of 2 pi/a of the cubic cell, xi in steps of 0.01, one series'
              ' per branch, followed through crossings by the overlap of the'
              ' eigenvectors at neighbouring wave vectors. At xi = 0 the'
              ' limit along the direction (LO split from TO).' )
    uuid = phonondb_url.rsplit( '/', 1 )[1]
    compare.export_literature(
        'togo_phonondb_mp23268_nai', ref(
            [ 'A.Togo' ], 'First-principles phonon calculations with phonopy'
            ' and phono3py', 'Journal of the Physical Society of Japan 92'
            ' (2023) 012001', 2023, '10.7566/JPSJ.92.012001' ),
        'Phonon branches of NaI calculated with phonopy from the force'
        ' constants of phonondb (A. Togo, PBEsol, with the non-analytic term'
        f' from Born charges), entry mp-23268, {phonondb_url}, the same'
        f' calculation as the phonon spectra of {fn_phonondb}, at its relaxed'
        f' cell (a = {cell_phonondb():.4f} Aa)' + along, 'dispersion',
        [ { 'direction' : dn, 'xi' : d['xi'],
            'frequency_THz' : [ round( float( y ), 3 ) + 0.0 for y in br ] }
          for dn, d in b.items() for br in d['branches'] ],
        terms = 'CC-BY-4.0', stated_at = f'https://mdr.nims.go.jp/datasets/{uuid}',
        calculated = True )
    sm = shell()
    compare.export_literature(
        'cowley1963_nai_model6', ref(
            [ 'R.A.Cowley', 'W.Cochran', 'B.N.Brockhouse', 'A.D.B.Woods' ],
            'Lattice dynamics of alkali halide crystals. III. Theoretical',
            'Physical Review 131 (1963) 1030-1039', 1963,
            '10.1103/PhysRev.131.1030' ),
        'Phonon branches of NaI calculated in ncrystal-dataprep'
        ' (materials/NaI_sg225_SodiumIodide, scripts/shellmodel.py) from'
        ' the parameters of the shell model VI of Table III of the'
        ' publication, fitted by the authors to the dispersion measured at'
        ' 100 K, at the cell of its Table IV (a ='
        f' {sm["parameters"]["a"]:.4f} Aa), the calculation behind the phonon'
        f' spectra of {produce.fn_cowley}' + along, 'dispersion',
        [ { 'direction' : dn, 'xi' : sm['bands'][dn]['xi'],
            'frequency_THz' : [ round( float( y ), 3 ) + 0.0 for y in br ] }
          for dn in directions for br in sm['bands'][dn]['branches'] ],
        calculated = True )

def main():
    plot_structures()
    plot_vdos()
    plot_msd()
    plot_thermo_low()
    plot_thermo()
    plot_dispersion()
    frequencies()
    plot_xs()
    xs_differences()
    bragg_ratios()
    element_check()
    datalib()
    summary()

if __name__ == '__main__':
    main()
