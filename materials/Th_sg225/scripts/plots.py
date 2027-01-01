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
# heat capacity and entropy against the measurements of Skochdopole 1954
# (with the phonon energies the entropy implies), the phonon dispersion
# measured by Reese et al. 1973 against their force constant model, msd
# against models of the phonon density of states from the measured
# dispersion, and total cross sections against EXFOR. Also the files for
# ncrystal-datalib (for the proposed file output/Th_sg225.ncmat as the data
# file): validation plots and data from publications.

import csv
import itertools

import NCrystal as NC
import numpy as np
import produce
from produce import fn

from ncdataprep import bvk, compare, matutils, plots, review

el = 'Th'
mass = 232.04
cal = 4.184

# R. E. Skochdopole, thesis, Iowa State College (1954), Table 3 (smoothed
# Cp and Cv of Th, cal/(K g-atom), rows chosen here) and Table 4 (entropy,
# rows to 298.16K), read from the page images. Cv at 150K is printed 5.894,
# as at 145K: probably a misprint for about 5.926 (neighbouring rows).
skoch_T = [ 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 120, 150, 200,
            250, 298.16 ]
skoch_cp = [ 1.106, 1.801, 2.397, 2.910, 3.355, 3.733, 4.048, 4.529, 4.878,
             5.132, 5.342, 5.482, 5.717, 5.965, 6.217, 6.392, 6.532 ]
skoch_cv = [ 1.106, 1.800, 2.396, 2.899, 3.352, 3.728, 4.042, 4.520, 4.866,
             5.117, 5.323, 5.460, 5.689, 5.894, 6.161, 6.318, 6.441 ]
skoch_ST = [ 20, 50, 100, 150, 200, 250, 298.16 ]
skoch_S = [ 0.410, 2.770, 6.135, 8.460, 10.215, 11.623, 12.760 ]

# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1, Th:
# nu_m (THz), T_m (K), f_-2, f_2 of their model of the Debye-Waller factor,
# fitted to the phonon density of states from the dispersion measured by
# Reese, Sinha and Peterson 1973. And B at 293K of L.-M. Peng et al., Acta
# Cryst. A52 (1996) 456 (Table 46), from the same density of states.
sears = ( 3.51, 168, 4.205, 0.439 )
peng_b = 0.7298

# Electronic heat capacity coefficient of Th, 11.2e-4 cal/(K^2 mol), from the
# low temperature measurements of Gordon et al. and of Smith and Wolcott, as
# quoted by Reese et al. 1973 (p. 1335).
gamma = 11.2e-4 * cal
gamma_doi = '10.1103/PhysRevB.8.1332'

# Ranges of the mean Cv/Cv(measured)-1 (K, ends included).
cv_ranges = ( ( 20, 30 ), ( 30, 50 ), ( 50, 100 ), ( 100, 200 ),
              ( 200, 300 ) )

# Branches of Table I of Reese et al. 1973: direction (as named in
# ncrystal-datalib, q = zeta times its vector in units of 2pi/a) and
# polarisation. T1 of (0,z,z) is along [0,1,-1] and T2 along [1,0,0] (their
# slopes are those of (C11-C12)/2 and C44). Along (0,z,1) the dynamical
# matrix factorises: Pi' is polarised along x, Lambda is the lower of the
# two modes polarised in the y-z plane (None).
branches = {
    '(0,0,z)L' : ( 'Gamma-X', ( 0, 0, 1 ), ( 0, 0, 1 ) ),
    '(0,0,z)T' : ( 'Gamma-X', ( 0, 0, 1 ), ( 1, 0, 0 ) ),
    '(0,z,z)L' : ( 'Gamma-K-X', ( 0, 1, 1 ), ( 0, 1, 1 ) ),
    '(0,z,z)T1' : ( 'Gamma-K-X', ( 0, 1, 1 ), ( 0, 1, -1 ) ),
    '(0,z,z)T2' : ( 'Gamma-K-X', ( 0, 1, 1 ), ( 1, 0, 0 ) ),
    '(z,z,z)L' : ( 'Gamma-L', ( 1, 1, 1 ), ( 1, 1, 1 ) ),
    '(z,z,z)T' : ( 'Gamma-L', ( 1, 1, 1 ), ( 1, -1, 0 ) ),
    "(0,z,1)Pi'" : ( 'X-W-X', ( 0, 1, 0 ), ( 1, 0, 0 ) ),
    '(0,z,1)Lambda' : ( 'X-W-X', ( 0, 1, 0 ), None ) }
directions = { 'Gamma-X' : 1.0, 'Gamma-K-X' : 1.0, 'Gamma-L' : 0.5,
               'X-W-X' : 1.0 }
THZ = 4.135667696 # meV

exfor_sets = ( ( '10956002', 'Little 1981' ), ( '10973002', 'Olsen 1982' ),
               ( '21964002', 'Kobayashi 1984' ),
               ( '21759002', 'Kobayashi 1982' ), ( '12247002', 'Havens 1951' ) )

def stdlib():
    return matutils.subdir( 'results' ) / fn

def proposed():
    return matutils.subdir( 'output' ) / fn

def files():
    return [ ( compare.old( 'Korshunov 1985' ), stdlib() ),
             ( compare.proposed( 'force constants of Reese et al. 1973' ),
               proposed() ) ]

def reese_table1():
    # Rows of Table I of Reese et al. 1973: (branch, zeta, nu, error), THz.
    f = matutils.subdir( 'input' ) / 'reese1973_tableI.csv'
    return [ ( r['branch'], float( r['zeta'] ), float( r['nu (THz)'] ),
               float( r['error (THz)'] ) )
             for r in csv.DictReader( x for x in f.read_text().splitlines()
                                      if not x.startswith( '#' ) ) ]

def model_branch( b, zeta ):
    # Frequencies (THz) of branch b of the model of Reese et al. at zeta.
    _, v, p = branches[b]
    q = np.outer( zeta, v ) + ( ( 0, 0, 1 ) if b.startswith( '(0,z,1)' )
                                else ( 0, 0, 0 ) )
    rs, phis = bvk.neighbours( produce.reese_shells() )
    w = 1.0 - np.cos( np.pi * q @ rs.T )
    D = np.einsum( 'qn,nij->qij', w, phis ) / ( produce.mass * bvk.AMU )
    if p is None:
        lam = np.linalg.eigvalsh( D[:, 1:, 1:] )[:, 0]
    else:
        e = np.array( p, dtype = float ) / np.linalg.norm( p )
        lam = D @ e @ e
        assert np.allclose( D @ e, np.outer( lam, e ),
                            atol = 1e-9 * np.abs( D ).max() )
    return np.sqrt( np.clip( lam, 0, None ) ) / ( 2 * np.pi * 1e12 )

def sears_msd( T ):
    # Eqs. 14 and 15 of Sears and Shelley (above T=0.2 T_m), msd in Aa^2.
    nu, tm, fm2, f2 = sears
    y = np.asarray( T ) / tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( mass * nu ) / ( 8 * np.pi**2 )

def plot_structures():
    inp = matutils.subdir( 'input' )
    n = review.load( stdlib(), ';comp=bragg' )
    cif = lambda f: plots.bragg_from_cif( inp / f, n.info ) # noqa: E731
    review.plot_structures(
        [ ( 'Th_sg225.ncmat (a=5.0843)', n, '-' ),
          ( 'COD 9008485 (Wyckoff 1963)', cif( 'cod_9008485.cif' ), ':' ),
          ( 'mp-37 (DFT, a=5.0473)', cif( 'mp-37.cif' ), '--' ) ], 0, 'Th' )

def thermo():
    # Cv of the curves against the measured Cv less gamma T (rows and means
    # per range), entropy against the measured entropy less gamma T (as
    # phonon energies), and the Debye temperatures at 0K.
    T = np.asarray( skoch_T, dtype = float )
    cm = cal * np.asarray( skoch_cv ) - gamma * T
    sm = cal * np.asarray( skoch_S )
    masks = compare.in_ranges( T, cv_ranges, closed = True )
    out = {}
    for lbl, f in files():
        E, g = compare.full_vdos( f )
        r = compare.cv_file( f, T ) / cm - 1
        d = compare.softening( E, g, skoch_ST, sm, gamma )
        print( f'{lbl}: theta0 (E^2 law at the first point)'
               f' {compare.theta0_e2( f ):.1f}K' )
        print( '  Cv/(Cv-gamma T)(measured)-1 ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%' for t, x in zip( T, r, strict = True )
            if t in ( 20, 30, 50, 100, 200, 298.16 ) ) )
        print( '  mean per range ' + ', '.join(
            f'{lo}-{hi}K {100 * r[k].mean():+.1f}%' for ( lo, hi ), k in
            zip( cv_ranges, masks, strict = True ) ) )
        print( '  phonon energies from entropy ' + ', '.join(
            f'{t:g}K {100 * x:+.1f}%'
            for t, x in zip( skoch_ST, d, strict = True ) ) )
        out[lbl] = ( compare.theta0_e2( f ), [ r[k].mean() for k in masks ],
                     dict( zip( skoch_ST, d, strict = True ) ) )
    S = np.interp( skoch_T, skoch_ST, skoch_S )
    compare.plot_thermo( files(), skoch_T, cm, cal * S - gamma * T,
                         'Skochdopole 1954 (Cv), less gamma T', 300 )
    return out

def effect():
    # Bragg cross sections and total cross sections at 293.15K of the
    # proposed file against Th_sg225.ncmat.
    wl = np.array( [ 0.5, 0.8, 1.0, 2.0 ] )
    ref = review.load( stdlib(), ';comp=bragg' ).scatter.xsect( wl = wl )
    m = review.load( proposed(), ';comp=bragg' )
    wlt = np.geomspace( 0.3, 10, 50 )
    dt = compare.total_xs( review.load( proposed() ), wlt ) / compare.total_xs(
        review.load( stdlib() ), wlt ) - 1
    print( f'proposed: msd at 293.15K {m.info.atominfos[0].msd:.5f} Aa^2,'
           ' Bragg at 0.5, 0.8, 1, 2Aa ' + ' '.join(
               f'{100 * ( x / y - 1 ):+.1f}%' for x, y in
               zip( m.scatter.xsect( wl = wl ), ref, strict = True ) )
           + f', total {100 * dt.min():+.2f} to {100 * dt.max():+.2f}%' )

def plot_dispersion( plt ):
    # The frequencies of Table I of Reese et al. 1973 against the branches of
    # their model. Printed: mean and rms of measured/model-1 per branch, and
    # the rms of (measured-model)/error. Returns the rms per branch and of
    # all (key 'all').
    rows = reese_table1()
    fig, axs = plt.subplots( 1, 4, figsize = ( 7.6, 3.8 ), sharey = True,
                             layout = 'constrained', width_ratios = [
                                 directions[n] + 0.2 for n in directions ] )
    ax_of = dict( zip( directions, axs, strict = True ) )
    st = compare.style( compare.proposed( '' ) )
    allr, rms = [], {}
    for b, ( name, _, _ ) in branches.items():
        z, nu, err = ( np.array( x ) for x in zip(
            *[ ( r[1], r[2], r[3] ) for r in rows if r[0] == b ],
            strict = True ) )
        calc = model_branch( b, z )
        r = nu / calc - 1
        allr += list( r )
        rms[b] = np.sqrt( ( r**2 ).mean() )
        print( f'{b}: {len( z )} points, measured/model-1 mean'
               f' {100 * r.mean():+.2f}%, rms'
               f' {100 * np.sqrt( ( r**2 ).mean() ):.2f}%, rms of'
               ' deviation/error'
               f' {np.sqrt( ( ( ( nu - calc ) / err )**2 ).mean() ):.2f}' )
        ax = ax_of[name]
        x = np.linspace( 0, directions[name], 101 )
        ax.plot( x, THZ * model_branch( b, x ), **{ **st, 'lw' : 1.2 },
                 label = ( compare.proposed( 'model of Reese et al. 1973' )
                           if b == '(0,0,z)L' else None ) )
        ax.errorbar( z, THZ * nu, THZ * err, fmt = 'o', ms = 3, mfc = 'none',
                     color = 'k', mew = 0.7, lw = 0.7, label = (
                         compare.measured( 'Reese et al. 1973, room'
                                           ' temperature' )
                         if b == '(0,0,z)L' else None ) )
    allr = np.array( allr )
    print( f'all {len( allr )} points: mean {100 * allr.mean():+.2f}%, rms'
           f' {100 * np.sqrt( ( allr**2 ).mean() ):.2f}%' )
    for name, ax in ax_of.items():
        ax.set_title( name, loc = 'left', fontsize = 9 )
        ax.set_xlim( 0, directions[name] )
        ax.set_xlabel( 'zeta' )
    axs[0].set_ylabel( 'Phonon energy [meV]' )
    axs[0].set_ylim( 0, 16 )
    fig.legend( *axs[0].get_legend_handles_labels(), loc = 'outside lower '
                'center', ncols = 2, frameon = False, fontsize = 7 )
    plots.save( fig, 'dispersion.svg' )
    rms['all'] = np.sqrt( ( allr**2 ).mean() )
    return rms

def plot_msd():
    b = 8 * np.pi**2
    review.plot_msd( files(), [ el ], [],
                     [ ( 'model of Sears and Shelley 1991', 293,
                         { el : float( sears_msd( 293 ) ) } ),
                       ( 'Peng et al. 1996', 293, { el : peng_b / b } ) ],
                     tmax = 400 )
    print( f'msd at 293K: file {review.msd_at( stdlib(), 293 )[el]:.5f},'
           f' proposed {review.msd_at( proposed(), 293 )[el]:.5f}, mesh sum'
           ' of the model'
           f' {bvk.msd( produce.reese_model(), produce.mass, 293 ):.5f},'
           f' Sears and Shelley {sears_msd( 293 ):.5f}, Peng et al.'
           f' {peng_b / b:.5f} Aa^2' )

def plot_exfor( plt ):
    m = review.load( stdlib() )
    Em = np.geomspace( 0.002, 10, 600 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, compare.total_xs( m, NC.ekin2wl( Em ) ), 'k', lw = 1,
                 label = 'Th_sg225.ncmat, 293.15K' )
    bands = ( 0.01, 0.03, 0.1, 0.3, 1.0, 3.0 )
    for i, ( s, lbl ) in enumerate( exfor_sets ):
        E, xs = compare.exfor( s )[:2]
        sel = ( E > 1e-3 ) & ( E < 10 ) & ( xs > 0 )
        E, xs = E[sel], xs[sel]
        r = xs / compare.total_xs( m, NC.ekin2wl( E ) )
        axs[0].plot( E, xs, 'o', ms = 2, color = f'C{i}',
                     label = f'{lbl} (EXFOR {s})' )
        axs[1].plot( E, r, 'o', ms = 2, color = f'C{i}' )
        parts = []
        for a, b in itertools.pairwise( bands ):
            k = ( a <= E ) & ( b > E )
            if k.sum():
                parts.append( f'{a:g}-{b:g} {np.median( r[k] ):.3f}' )
        print( f'{lbl} ({s}): data/file median per band [eV] '
               + ', '.join( parts ) )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].legend( frameon = False, fontsize = 7 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.8, 1.1 )
    axs[1].set_ylabel( 'Data / Th_sg225.ncmat' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )

# Validation plots for ncrystal-datalib, written for the proposed file
# (output/Th_sg225.ncmat) as the data file of the material.
validation = """
# Validation of Th_sg225.ncmat against measured total cross sections, heat
# capacities, entropies and phonon dispersion.

[[plot]]
kind = "total_xs"
cfg = [""]
extra_cfg = ["temp=77K"]
comment = "COMMENT_XS"
xmin = 1e-3
xmax = 10

[[plot.data]]
exfor = "10956002"

[[plot.data]]
exfor = "10973002"

[[plot.data]]
exfor = "21964002"

[[plot.data]]
exfor = "21759002"
extra = true

[[plot.data]]
exfor = "12247002"
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "COMMENT_CP"
xmin = 2
xmax = 100

[[plot.data]]
literature = "skochdopole1954_th"
gamma = [GAMMA, GAMMA]
gamma_reference = "GAMMA_DOI"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "COMMENT_S"
xmin = 5
xmax = 300

[[plot.data]]
literature = "skochdopole1954_th_entropy"
gamma = [GAMMA, GAMMA]
gamma_reference = "GAMMA_DOI"

[[plot]]
kind = "dispersion"
title = "phonon dispersion"
directions = ["Gamma-X", "Gamma-K-X", "Gamma-L", "X-W-X"]
comment = "COMMENT_DISP"

[[plot.data]]
literature = "reese1973_th"

[[plot.data]]
literature = "reese1973_th_model"
line = true
line_reason = "LINE_REASON"
branch_reason = "BRANCH_REASON"
vdos_of_cfg = ""
"""

comments = {
    'COMMENT_XS' : """Total cross sections of thorium metal. Little 1981,
    Olsen 1982 and Kobayashi 1984 lie 3 to 7% below Th_sg225.ncmat from
    0.01 to 1 eV (medians of the ratio 0.93 to 0.97) and 8 to 9% below at
    1 to 3 eV, where absorption is small. On request, Kobayashi 1982 is 0
    to 6% below from 0.01 to 1 eV and 4% at 1 to 3 eV, Havens 1951 4 to 6%
    and 8%. The phonon spectrum changes the curve by less than 0.2% there,
    so the offset points to the element data of NCrystal (bound scattering
    cross section 13.36 b), not to this data file. The Bragg edges (the
    last one at 5.87 Aa, 2.4 meV) are below the energies measured.""",
    'COMMENT_CP' : """Measured on thorium metal by Skochdopole 1954
    (smoothed Cp), less the electronic part gamma T (gamma 4.69
    mJ/(K^2 mol), measured by Gordon et al. and by Smith and Wolcott, as
    quoted by Reese et al. 1973). The phonon spectrum of Th_sg225.ncmat
    comes from force constants fitted to phonons measured at room
    temperature, which are softer than at low temperatures: its harmonic
    heat capacity is above the measured Cv of the same work by CVR1% on
    average from 20 to 30 K, CVR2% from 30 to 50 K and CVR3% from 50 to
    100 K (its Debye temperature at 0 K is THETA K, against 163.3 K from
    calorimetry).
    The spectrum digitised from a figure of Korshunov 1985, the other
    choice, gives CVO1%, CVO2% and CVO3%. Above 100 K the two
    differ by less than 0.5%, while Cp - Cv is 0.4% at 100 K and 1.4% at
    298 K (from the same work), so the plot ends at 100 K.""",
    'COMMENT_S' : """The entropy at a temperature tests the phonon
    energies there. By the measured entropy less the electronic part, the
    phonon energies of Th_sg225.ncmat are too low by S100% at 100 K and
    S298% at 298 K, those of the spectrum digitised from a figure of
    Korshunov 1985, the other choice, by SO100% and SO298%, with a mean
    squared displacement at 293 K 12% larger (0.0103 against 0.0092
    Aa^2).""",
    'COMMENT_DISP' : """Phonon frequencies measured at room temperature
    on a single crystal of thorium by Reese et al. 1973 (their Table I),
    against the branches of the seventh neighbour force constant model
    they fitted to them, from which the phonon spectrum of Th_sg225.ncmat
    is calculated. The 89 frequencies are within RMS_ALL% (rms) of the
    model. The largest deviations are in the transverse branch T1 along
    [0,1,1] (RMS_T1% rms), mostly from its point at xi = 0.1, 24% above
    the model (20% above the slope of the elastic constants, by Reese et
    al.), and in the Lambda branch along (0,xi,1) (RMS_LAMBDA%), which
    needs further neighbours. The model is 2.7% above the transverse
    phonon measured at the zone boundary X. xi is the reduced wave vector
    in units of 2pi/a along [0,0,1], [0,1,1], [1,1,1] (to 0.5) and from
    (0,0,1)
    along [0,1,0].""",
    'LINE_REASON' : """Each branch is computed from the force constants at
    steps of 0.01 in xi, smooth by construction.""",
    'BRANCH_REASON' : """Branches are labelled by their polarisation as by
    Reese et al.: L along the wave vector, T across it, along [0,1,1] T1
    along [0,1,-1] and T2 along [1,0,0], along (0,xi,1) Pi' along [1,0,0]
    and Lambda the lower of the two branches polarised in the (1,0,0)
    plane, each checked as an eigenvector of the dynamical matrix.""",
}

def datalib( numbers ):
    text = validation.lstrip( '\n' )
    for k, v in comments.items():
        text = text.replace( k, ' '.join( v.split() ) )
    for k, v in sorted( numbers.items(), key = lambda x: -len( x[0] ) ):
        text = text.replace( k, v )
    text = text.replace( 'GAMMA_DOI', gamma_doi ).replace(
        'GAMMA', f'{gamma:.4e}' )
    compare.export_validation( fn, text )
    r = { 'authors' : [ 'R.E.Skochdopole' ], 'title' : 'Low temperature'
          ' heat capacities of thorium, gadolinium and erbium',
          'publication' : 'Thesis, Iowa State College (1954)',
          'year' : 1954, 'doi' : '10.31274/rtd-180813-14191' }
    origin = ( ' of thorium metal (adiabatic calorimetry), smoothed values'
               ' of Table {} of the thesis{}, converted from cal/(K g-atom)'
               ' with 1 cal = 4.184 J. The same measurements as Griffel and'
               ' Skochdopole, J. Am. Chem. Soc. 75 (1953) 5250.' )
    compare.export_literature(
        'skochdopole1954_th', r, 'Heat capacity Cp' + origin.format(
            3, ' (a selection of its rows)' ), 'heat_capacity',
        [ { 'temperatures_K' : skoch_T, 'cp_J_per_K_mol' :
            [ round( cal * x, 4 ) for x in skoch_cp ] } ] )
    compare.export_literature(
        'skochdopole1954_th_entropy', r, 'Entropy' + origin.format( 4, '' ),
        'entropy', [ { 'temperatures_K' : skoch_ST, 's_J_per_K_mol' :
                       [ round( cal * x, 4 ) for x in skoch_S ] } ] )
    reese = { 'authors' : [ 'R.A.Reese', 'S.K.Sinha', 'D.T.Peterson' ],
              'title' : 'Phonon spectrum of thorium',
              'publication' : 'Physical Review B 8 (1973) 1332-1337',
              'year' : 1973, 'doi' : '10.1103/PhysRevB.8.1332' }
    rows = reese_table1()
    lbl = { b : b[b.index( ')' ) + 1:] for b in branches }
    compare.export_literature(
        'reese1973_th', reese, 'Phonon frequencies of a single crystal of'
        ' thorium at room temperature (296 K), measured by inelastic neutron'
        ' scattering (triple-axis spectrometer, constant Q), Table I of the'
        ' publication, with its errors (0.015 THz, or the statistical error'
        ' where larger). xi is the reduced wave vector in units of 2pi/a'
        ' along [0,0,1], [0,1,1] and [1,1,1], and from (0,0,1) along'
        ' [0,1,0] (the (0,xi,1) branches of the publication).',
        'dispersion', [ { 'temperature_K' : 296.0, 'direction' : n,
                          'branch' : lbl[b],
                          'xi' : [ r[1] for r in rows if r[0] == b ],
                          'frequency_THz' : [ r[2] for r in rows
                                              if r[0] == b ],
                          'frequency_err_THz' : [ r[3] for r in rows
                                                  if r[0] == b ] }
                        for b, ( n, _, _ ) in branches.items() ] )
    series = []
    for b, ( n, _, _ ) in branches.items():
        xi = np.round( np.arange( round( 100 * directions[n] ) + 1 ) / 100,
                       2 )
        series.append( { 'temperature_K' : 296.0, 'direction' : n,
                         'branch' : lbl[b], 'xi' : [ float( v ) for v in xi ],
                         'energy_meV' : [ float( f'{v:.4g}' ) for v in
                                          THZ * model_branch( b, xi ) ] } )
    compare.export_literature(
        'reese1973_th_model', reese, 'Phonon branches of thorium calculated'
        ' from the seventh neighbour Born-von Karman model fitted by Reese et'
        ' al. to the dispersion they measured at room temperature (force'
        ' constants of their Table III), at steps of 0.01 in xi.',
        'dispersion', series, calculated = True )

def main():
    plt = plots.plt()
    plot_structures()
    th = thermo()
    effect()
    rms = plot_dispersion( plt )
    plot_msd()
    plot_exfor( plt )
    ( _, co, so ), ( tp, cp, sp ) = ( th[lbl] for lbl, _ in files() )
    pc = lambda x: f'{100 * x:.1f}' # noqa: E731
    datalib( { 'THETA' : f'{tp:.0f}', 'S100' : pc( sp[100] ),
               'S298' : pc( sp[298.16] ), 'SO100' : pc( so[100] ),
               'SO298' : pc( so[298.16] ), 'RMS_ALL' : pc( rms['all'] ),
               'RMS_T1' : pc( rms['(0,z,z)T1'] ),
               'RMS_LAMBDA' : pc( rms['(0,z,1)Lambda'] ),
               **{ f'CVR{i + 1}' : pc( x ) for i, x in enumerate( cp[:3] ) },
               **{ f'CVO{i + 1}' : pc( x ) for i, x in enumerate( co[:3] ) } } )
    review.summary( [ ( 'Th_sg225.ncmat', stdlib() ),
                      ( 'proposed', proposed() ) ], [ el ] )

if __name__ == '__main__':
    main()
