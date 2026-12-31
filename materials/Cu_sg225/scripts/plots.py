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



# Plots for the README: Bragg cross sections of the structures compared, the
# VDOS curve (with the phonons of the Materials Project), the msd against the
# measured Debye-Waller factor, heat capacity and entropy against NIST-JANAF
# and against calorimetry (Stevens and Boerio-Goates 2004, Bissengaliyeva et
# al. 2011, Dai et al. 2016), and total cross sections against EXFOR. Also the
# files for ncrystal-datalib: validation plots and data from publications.

import json

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils, plots

fn = 'Cu_sg225.ncmat'
el = 'Cu'
mpid = 30
janaf_table = 'Cu-001'

# N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
# (1988) 396, Table 1: recommended (measured) B of Cu at 293K and its
# uncertainty (Aa^2).
butt = ( 0.57, 0.01 )

# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1: model
# of the Debye-Waller factor fitted to a measured phonon DOS (M, nu_m in THz,
# T_m in K, f_-2, f_2).
sears = ( 63.546, 7.29, 350, 3.737, 0.479 )

# G. K. White and S. J. Collocott, J. Phys. Chem. Ref. Data 13 (1984) 1251,
# Eq. (1): the copper reference equation of Osborne et al. 1967, Cp = sum of
# A_i T^(2i-1) mJ/(K mol) from 1 to 25K (standard deviation 0.4%), with A_1
# the electronic heat capacity coefficient gamma (range used: +-1%).
refeq = ( 6.9434e-1, 4.7548e-2, 1.6314e-6, 9.4786e-8, -1.3639e-10,
          5.3898e-14 )
gamma = 1e-3 * refeq[0]
gamma_range = [ 6.87e-4, 7.01e-4 ]
# Same publication, Table 2: Cp - Cv from the measured expansion and bulk
# modulus. It follows the Nernst-Lindemann form Cp - Cv = A Cp^2 T, with A
# from 3.8e-6 to 4.0e-6 mol/J between 100 and 500K (Cv is rounded to 0.01
# J/(K mol) there, too coarse below).
nl_a = 3.9e-6

# Calorimetry from the ThermoML archive of NIST TRC: the measured Cp, with
# expanded uncertainties (95%) evaluated there. Stevens and Boerio-Goates 2004
# (adiabatic, 99.999% Cu) is the main set. Its 10 points below ste_tmin (6.56
# to 14.81K) are left out: they are 1 to 28% above the copper reference
# equation, which the points of Bissengaliyeva et al. 2011 (adiabatic) and
# Dai et al. 2016 (relaxation) follow within about 2%. The latter two also
# show below 16K, and Bissengaliyeva et al. give smoothed entropies.
STE = 'Stevens and Boerio-Goates 2004'
BIS = 'Bissengaliyeva et al. 2011'
DAI = 'Dai et al. 2016'
ste_tmin = 16.0
# Comparisons: ranges (K) of the measured Cp of Stevens and Boerio-Goates,
# the range of those of the others below ste_tmin, temperatures (K) against
# the reference equation and the entropy.
cp_ranges = ( ( 16, 30 ), ( 30, 60 ), ( 60, 100 ), ( 100, 200 ),
              ( 200, 300 ), ( 300, 400 ) )
low_range = ( 6, ste_tmin )
ref_at = ( 2, 4, 6, 10, 15, 20, 25 )
s_at = ( 50, 100, 200, 298.15, 390 )

# EXFOR subentries shown on the validation page (and in xs_exfor.svg), then
# those shown on request.
exfor_shown = [ '30362002', '11795002', '31579004', '20965004', '22505002' ]
exfor_extra = [ '22505003', '41323004', '30776010', '11791002', '13733008' ]
# Single crystals, compared without Bragg scattering.
exfor_single = [ '13733006', '13733007' ]

def data_file():
    return matutils.subdir( 'results' ) / fn

def label():
    return compare.old( 'Fig. 4 of Nicklow et al. 1967 (298K), kept' )

def mp_curve():
    # Phonon DOS of the Materials Project as a VDOS curve on a uniform grid
    # from 0.5 meV (E^2 below, as in NCrystal).
    E, g, a = compare.mp_phonon_dos( mpid )
    Eu = np.linspace( 5e-4, E[-1], 400 )
    return Eu, np.interp( Eu, E, g ), a

def mp_material( T ):
    E, g, _ = mp_curve()
    c = NC.NCMATComposer( str( data_file() ) )
    c.set_dyninfo_vdos( el, ( E[0], E[-1] ), g )
    return NC.directMultiCreate( c.create_ncmat(), f'temp={T}K' )

def plot_structures():
    inp = matutils.subdir( 'input' )
    m = NC.load( f'{data_file()};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m.info ) # noqa: E731
    structs = [ ( f'{fn}, COD 9008468 (Wyckoff 1963, a=3.61496)', m, '-' ),
                ( 'COD 5000216 (Swanson and Tatge 1953, a=3.615)',
                  cif( 'cod_5000216.cif' ), ':' ),
                ( 'COD 9013014 (Suh et al. 1988, 293K, a=3.613)',
                  cif( 'cod_9013014.cif' ), ':' ),
                ( f'mp-{mpid} (DFT, a=3.577)', cif( f'mp-{mpid}.cif' ),
                  '--' ) ]
    from ncdataprep import review
    review.plot_structures( structs, 0, el )

def plot_vdos( plt ):
    E, g = compare.full_vdos( data_file() )
    Em, gm, a = mp_curve()
    curves = ( ( label(), ( E, g ) ),
               ( compare.candidate( f'Materials Project mp-{mpid} (DFT, '
                                    f'a={a:.3f})' ), ( Em, gm ) ) )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( x, y ) ), st in zip( curves, compare.styles(
            [ lb for lb, _ in curves ] ), strict = True ):
        ax.plot( 1e3 * x, y / 1e3, label = lbl, **st )
        Em = 1e3 * np.trapezoid( x * y, x )
        print( f'{lbl}: mean phonon energy {Em:.2f} meV, cut-off '
               f'{1e3 * x[y > 0][-1]:.2f} meV' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def sears_msd( T ):
    # msd (Aa^2) of the model of Sears and Shelley 1991, eqs. 14 and 15,
    # above T=0.2 T_m.
    M, nu, Tm, fm2, f2 = sears
    y = np.asarray( T, dtype = float ) / Tm
    J = 2 * fm2 * y + 1 / ( 6 * y ) - f2 / ( 360 * y**3 )
    return 39.904 * J / ( M * nu ) / ( 8 * np.pi**2 )

def plot_msd( plt ):
    T = np.linspace( 5, 800, 60 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    msd_f = [ NC.createInfo( f'{data_file()};temp={t}K' ).atominfos[0].msd
              for t in T ]
    msd_m = [ mp_material( t ).info.atominfos[0].msd for t in T ]
    cl = compare.candidate( f'Materials Project mp-{mpid} (DFT)' )
    for lbl, v, st in zip( ( label(), cl ), ( msd_f, msd_m ),
                           compare.styles( [ label(), cl ] ), strict = True ):
        ax.plot( T, v, label = lbl, **st )
    ts = np.array( [ 100, 200, 293, 400, 600, 800 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C0', mfc = 'none',
             label = 'model of Sears and Shelley 1991 (from a measured DOS)' )
    b = 8 * np.pi**2
    ax.errorbar( [ 293 ], [ butt[0] / b ], [ butt[1] / b ], fmt = 'o', ms = 5,
                 mfc = 'none', color = 'k', capsize = 3,
                 label = compare.measured( f'B={butt[0]:g}({butt[1]:g})Aa^2, '
                                           'Butt et al. 1988' ) )
    m293 = NC.createInfo( f'{data_file()};temp=293.15K' ).atominfos[0].msd
    print( f'msd at 293.15K: file {m293:.6f}, mp-{mpid} '
           f'{mp_material( 293.15 ).info.atominfos[0].msd:.6f}, Sears and '
           f'Shelley (293K) {sears_msd( 293 ):.6f}, Butt et al. '
           f'{butt[0] / b:.5f}({butt[1] / b:.5f}) Aa^2' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, T[-1] )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

def plot_thermo():
    # Cv and entropy of the file against Cp and S of NIST-JANAF less the
    # electronic part (gamma T), up to 800K.
    T, cp, S = compare.janaf( janaf_table, tmax = 800 )
    g = gamma * T
    dev = compare.plot_thermo( ( ( label(), data_file() ), ), T, cp - g,
                               S - g, 'NIST-JANAF Cu-001, less gamma T', 800 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/(Cp-gamma T)-1 and phonon energies from entropy:',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True ) ) )

def thermoml( name, n ):
    # Data set n of input/<name>_thermoml.json: T (K), value and expanded
    # uncertainty (95%).
    d = json.loads( ( matutils.subdir( 'input' )
                      / f'{name}_thermoml.json' ).read_text() )
    p = next( p for p in d['PureOrMixtureData']
              if p['nPureOrMixtureDataNumber'] == n )
    return np.array( [ ( v['VariableValue'][0]['nVarValue'],
                         v['PropertyValue'][0]['nPropValue'],
                         v['PropertyValue'][0]['CombinedUncertainty']
                         ['nCombExpandUncertValue'] )
                       for v in p['NumValues'] ] ).T

def measured_cp():
    # The measured Cp used: {label: (T, Cp, uncertainty)}.
    t, cp, u = thermoml( 'stevens2004', 1 )
    sel = t >= ste_tmin
    return { STE : ( t[sel], cp[sel], u[sel] ),
             BIS : thermoml( 'bissengaliyeva2011', 1 ),
             DAI : thermoml( 'dai2016', 6 ) }

def refeq_cp( T ):
    return 1e-3 * sum( a * np.asarray( T )**( 2 * i + 1 )
                       for i, a in enumerate( refeq ) )

def refeq_s( T ):
    return 1e-3 * sum( a * np.asarray( T )**( 2 * i + 1 ) / ( 2 * i + 1 )
                       for i, a in enumerate( refeq ) )

def lattice_cv( T, cp, u ):
    # Measured Cp as the harmonic Cv of the lattice: less Cp - Cv (nl_a) and
    # gamma T, with its relative uncertainty (that of Cp and of gamma).
    cv = cp - nl_a * cp**2 * T - gamma * T
    return cv, np.hypot( u, 0.01 * gamma * T ) / cv

def stevens_s():
    # Entropy from the measured Cp of Stevens and Boerio-Goates (trapezoids of
    # Cp/T), from that of the reference equation at the first point (0.08
    # J/(K mol)), with its uncertainty for fully correlated errors of Cp.
    t, cp, u = measured_cp()[STE]
    acc = lambda y: np.concatenate( ( [ 0.0 ], np.cumsum( # noqa: E731
        0.5 * ( y[1:] + y[:-1] ) * np.diff( t ) ) ) )
    s0 = refeq_s( t[0] )
    return t, s0 + acc( cp / t ), 0.004 * s0 + acc( u / t )

def thermo_curves():
    # The VDOS curves compared with the calorimetry: (label, (E, g)).
    Em, gm, _ = mp_curve()
    return ( ( label(), compare.full_vdos( data_file() ) ),
             ( compare.candidate( f'Materials Project mp-{mpid} (DFT)' ),
               compare.full_curve( ( Em[0], Em[-1] ), gm ) ) )

def cv_of( c, T ):
    return np.array( [ compare.cv( *c, t ) for t in T ] )

def s_of( c, T ):
    return np.array( [ compare.entropy( *c, t ) for t in T ] )

def numbers():
    # Per curve of thermo_curves(): Cv against the reference equation less
    # gamma T at ref_at, the mean Cv/Cv(measured)-1 over the points of
    # Stevens and Boerio-Goates in cp_ranges and over those of
    # Bissengaliyeva et al. and Dai et al. in low_range, and the entropy
    # against that of Stevens and Boerio-Goates less gamma T at s_at (S/S-1,
    # and the change of the phonon energies it implies, positive where the
    # measured entropy is lower), with the uncertainties.
    m = measured_cp()
    t, cp, u = m[STE]
    cvm, ucv = lattice_cv( t, cp, u )
    ranges = [ ( t >= lo ) & ( t < hi ) for lo, hi in cp_ranges ]
    low = {}
    for k in ( BIS, DAI ):
        tk, ck, uk = m[k]
        sel = ( tk >= low_range[0] ) & ( tk < low_range[1] )
        low[k] = ( tk[sel], *lattice_cv( tk[sel], ck[sel], uk[sel] ) )
    ts, S, us = stevens_s()
    at = np.asarray( s_at )
    sm = np.interp( at, ts, S ) - gamma * at
    rt = np.asarray( ref_at, dtype = float )
    out = {}
    for lbl, c in thermo_curves():
        r = cv_of( c, t ) / cvm - 1
        sc = s_of( c, at )
        out[lbl] = {
            'ref' : cv_of( c, rt ) / ( refeq_cp( rt ) - gamma * rt ) - 1,
            'ste' : [ r[x].mean() for x in ranges ],
            'low' : { k : ( cv_of( c, tk ) / cvk - 1 ).mean()
                      for k, ( tk, cvk, _ ) in low.items() },
            's' : sc / sm - 1,
            'dlnE' : ( sc - sm ) / ( 3 * compare.R ) }
    unc = { 'ste' : [ ucv[x].mean() for x in ranges ],
            'low' : { k : uk.mean() for k, ( _, _, uk ) in low.items() },
            's' : np.interp( at, ts, us ) / sm }
    return out, unc

def plot_calorimetry( plt ):
    # Cv of the curves against the measured Cp as lattice Cv (Cp - Cv and
    # gamma T removed): Cv/T^3, Cv/Cv(measured)-1 (band: uncertainty of
    # Stevens and Boerio-Goates), and the phonon energies implied by the
    # entropy of Stevens and Boerio-Goates and of Bissengaliyeva et al.
    m = measured_cp()
    curves = thermo_curves()
    sts = compare.styles( [ lb for lb, _ in curves ] )
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 8.4 ), sharex = True,
                             layout = 'constrained' )
    Tc = np.geomspace( 2, 400, 200 )
    for ( lbl, c ), st in zip( curves, sts, strict = True ):
        axs[0].plot( Tc, 1e3 * cv_of( c, Tc ) / Tc**3, label = lbl, **st )
    tr = np.geomspace( 1, 25, 60 )
    axs[0].plot( tr, 1e3 * ( refeq_cp( tr ) - gamma * tr ) / tr**3, ':',
                 color = 'k', lw = 1.2, label = 'copper reference equation'
                 ' (Osborne et al. 1967), less gamma T' )
    marks = { STE : 'o', BIS : 'x', DAI : '^' }
    for k, ( t, cp, u ) in m.items():
        cv, ucv = lattice_cv( t, cp, u )
        meas = compare.measured( k )
        axs[0].plot( t, 1e3 * cv / t**3, marks[k], ms = 3, mfc = 'none',
                     color = 'k', label = meas )
        for ( _, c ), st in zip( curves, sts, strict = True ):
            axs[1].plot( t, 100 * ( cv_of( c, t ) / cv - 1 ), marks[k],
                         ms = 3, mfc = 'none', color = st['color'] )
    t, cp, u = m[STE]
    _, ucv = lattice_cv( t, cp, u )
    axs[1].fill_between( t, -100 * ucv, 100 * ucv, color = '0.85',
                         label = f'uncertainty of {STE} (95%)' )
    for ( lbl, c ), st in zip( curves, sts, strict = True ):
        axs[1].plot( tr, 100 * ( cv_of( c, tr ) / ( refeq_cp( tr )
                                                    - gamma * tr ) - 1 ),
                     label = f'{lbl}, against the reference equation', **st )
    ts, S, us = stevens_s()
    tb, Sb, _ = thermoml( 'bissengaliyeva2011', 4 )
    for ( lbl, c ), st in zip( curves, sts, strict = True ):
        for k, ( tk, sk ), mk in ( ( STE, ( ts, S ), 'o' ),
                                   ( BIS, ( tb, Sb ), 'x' ) ):
            tt, ss = tk[tk >= 20], sk[tk >= 20]
            axs[2].plot( tt, 100 * ( s_of( c, tt ) - ss + gamma * tt )
                         / ( 3 * compare.R ), mk, ms = 3, mfc = 'none',
                         color = st['color'], label = f'{lbl}, {k}' )
    sel = ts >= 20
    du = 100 * us[sel] / ( 3 * compare.R )
    axs[2].fill_between( ts[sel], -du, du, color = '0.85',
                         label = f'uncertainty of {STE} (95%)' )
    axs[0].set_ylim( 0, None )
    axs[0].set_ylabel( 'Cv / T^3 of the lattice\n[mJ/(K^4 mol)]' )
    axs[1].set_ylabel( 'Cv / Cv(measured) - 1 [%]' )
    axs[1].set_ylim( -15, 15 )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_ylim( -4, 2 )
    axs[2].set_xscale( 'log' )
    axs[2].set_xlim( 2, 400 )
    axs[2].set_xlabel( 'Temperature [K]' )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 6 )
    plots.save( fig, 'calorimetry.svg' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x:+.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    xs = lambda E: m.scatter.xsect( ekin = E ) + m.absorption.xsect( # noqa
        ekin = E )
    Em = np.geomspace( 5e-6, 10, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, xs( Em ), lw = 1, color = 'k', label = f'{fn}, 293.15K' )
    for i, s in enumerate( exfor_shown + exfor_extra ):
        E, y = compare.exfor( s )[:2]
        r = y / xs( E )
        mk = 'o' if s in exfor_shown else 'x'
        axs[0].plot( E, y, mk, ms = 2, color = f'C{i % 10}',
                     label = f'EXFOR {s}' )
        axs[1].plot( E, r, mk, ms = 2, color = f'C{i % 10}' )
        sel = E < 0.1
        if sel.any():
            print( f'EXFOR {s}: data/file below 0.1 eV median '
                   f'{np.median( r[sel] ):.3f} ({sel.sum()} points)' )
    axs[0].set_xscale( 'log' )
    axs[0].set_yscale( 'log' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].legend( frameon = False, fontsize = 6, ncols = 2 )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylim( 0.7, 1.4 )
    axs[1].set_ylabel( f'Data / {fn}' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )
    m0 = NC.load( f'{data_file()};temp=293.15K;bragg=0' )
    for s in exfor_single:
        en, y = compare.exfor( s )[:2]
        r = y / ( m0.scatter.xsect( ekin = en ) + m0.absorption.xsect(
            ekin = en ) )
        bands = [ ( lo, hi, ( en >= lo ) & ( en < hi ) ) for lo, hi in (
            ( 0.003, 0.01 ), ( 0.01, 0.05 ), ( 0.05, 0.2 ), ( 0.2, 1 ),
            ( 1, 2 ) ) ]
        print( f'EXFOR {s} (single crystal): data/file without Bragg '
               'scattering, median at', ', '.join(
                   f'{lo:g}-{hi:g} eV {np.median( r[sel] ):.3f}'
                   for lo, hi, sel in bands if sel.any() ) )

validation_xs = """
[[plot]]
kind = "total_xs"
title = "polycrystals"
cfg = [""]
extra_cfg = ["temp=77K"]
comment = "Kropff et al. 1977, Havens et al. 1948 and Skoy et al. 2002 lie \
between 5% below and 3% above Cu_sg225.ncmat from 0.02 to 10 eV. Below the \
Bragg cut-off (4.7 meV) the very cold neutron data of Dilg and Mannhart 1974 \
and of Knorr 1966 at 300 K are within 2%. Shown on request: Knorr 1966 at 77 \
K (2% below the curve at 77 K), Zhitarev et al. 1981, Seppi et al. 1958, the \
fine powder of Adib et al. 1979, and the powder of Harvey et al. 1982, 9% \
above from 0.1 to 10 eV (where the cross section hardly depends on the \
phonons), likely a normalisation offset, and more at lower energies (11% from \
0.02 to 0.1 eV, 1.7 times below the Bragg cut-off)."
xmin = 5e-6
xmax = 10

""" + ''.join( f'[[plot.data]]\nexfor = "{s}"\n\n' for s in exfor_shown ) + \
    ''.join( f'[[plot.data]]\nexfor = "{s}"\nextra = true\n\n'
             for s in exfor_extra ) + """\
[[plot]]
kind = "total_xs"
title = "single crystals"
cfg = ["bragg=0"]
comment = "Single crystals of Harvey et al. 1982, compared with a curve \
without Bragg diffraction (bragg=0). The data are within 1% of it at 3 to 10 \
meV, 4% above at 1 to 2 eV and 4 to 17% above in between, with peaks where \
the crystal reflects. Their powder (on request in the plot of polycrystals) \
is 9% above from 0.1 to 10 eV, which suggests a normalisation offset of the \
same kind."
xmin = 3e-3
xmax = 2

""" + ''.join( f'[[plot.data]]\nexfor = "{s}"\nnote = "single crystal"\n\n'
               for s in exfor_single )

def validation():
    n, unc = numbers()
    f = n[label()]
    mp = next( v for k, v in n.items() if k != label() )
    rng = { r : k for k, r in enumerate( cp_ranges ) }
    ra = { t : k for k, t in enumerate( ref_at ) }
    sa = { t : k for k, t in enumerate( s_at ) }
    t, cp, _ = measured_cp()[STE]
    cpcv = lambda x: nl_a * np.interp( x, t, cp ) * x # noqa: E731
    T, _, S = compare.janaf( janaf_table, tmax = 800 )
    j600 = ( s_of( thermo_curves()[0][1], [ 600 ] )[0]
             - S[T == 600][0] + gamma * 600 ) / ( 3 * compare.R )
    cp_comment = (
        f'Adiabatic calorimetry of {STE} (99.999% Cu, from 16 K, with'
        ' uncertainties of 95% evaluated by NIST TRC,'
        f' {pct( unc["ste"][rng[( 30, 60 )]] )} from 30 K) and of {BIS},'
        f' relaxation calorimetry of {DAI} on request, less the electronic'
        f' part. The harmonic Cv of {fn} (phonons fitted at 298 K) is above'
        ' the measured heat capacity, less Cp - Cv, by'
        f' {pct( f["ste"][rng[( 30, 60 )]] )} at 30 to 60 K (where Cp - Cv'
        f' is below {pct( cpcv( 60 ) )}) and'
        f' {pct( f["ste"][rng[( 60, 100 )]] )} at 60 to 100 K, and'
        f' {pct( f["ref"][ra[4]] )} and {pct( f["ref"][ra[10]] )} above the'
        ' copper reference equation (Osborne et al. 1967, a fit to'
        ' measurements within 0.4%) at 4 and 10 K: its phonons are about 1%'
        ' too soft at low temperatures (Cv can not exceed Cp, so the excess'
        ' is a lower bound of the error). The phonons of Materials Project'
        f' mp-30 (DFT, not shown) give {spct( mp["ste"][rng[( 30, 60 )]] )}'
        f' at 30 to 60 K and {spct( mp["ref"][ra[10]] )} at 10 K. The plot'
        ' ends at 150'
        f' K: above, Cp - Cv ({pct( cpcv( 150 ) )} at 150 K and'
        f' {pct( cpcv( 300 ) )} at 300 K, from the expansion data evaluated'
        ' by White and Collocott 1984) is larger than the differences'
        ' between these curves, and the entropy tests the phonons there.'
        f' The 10 points of {STE} below 16 K are left out: they are 1 to 28%'
        ' above the reference equation, which the other sets follow within'
        ' 2%.' )
    dl = lambda d: ', '.join( spct( d['dlnE'][sa[x]] ) # noqa: E731
                              for x in ( 100, 200, 298.15 ) )
    s_comment = (
        f'Entropy of {BIS} (smoothed from their calorimetry, 5 to 320 K) and'
        ' of NIST-JANAF table Cu-001 (an evaluation, to 800 K), less the'
        ' electronic part. The entropy at a temperature tests the mean'
        ' phonon energies there. Integrated from the Cp of'
        f' {STE} (uncertainty {pct( unc["s"][sa[298.15]] )}), it implies'
        f' phonon energies {dl( f )} from those of {fn} at 100, 200 and 298'
        f' K, and {dl( mp )} from those of Materials Project mp-30 (DFT, not'
        ' shown), which are too stiff at room temperature. NIST-JANAF'
        f' implies phonon energies {spct( j600 )} from those of {fn} at'
        ' 600 K, where the phonons soften.' )
    g = 'gamma = [6.87e-04, 7.01e-04]\ngamma_reference = "10.1063/1.555728"'
    return f"""\
# Validation of {fn} against measured total cross sections,
# heat capacities, entropies and Debye-Waller factor.

{validation_xs.lstrip()}[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 2
xmax = 150

[[plot.data]]
literature = "stevens2004_cu"
{g}

[[plot.data]]
literature = "bissengaliyeva2011_cu"
{g}

[[plot.data]]
literature = "dai2016_cu"
extra = true
{g}

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 800

[[plot.data]]
literature = "bissengaliyeva2011_cu_entropy"
{g}

[[plot.data]]
literature = "janaf_cu001_cu_entropy"
{g}

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Butt et al. 1988 recommend B = 0.57(1) Aa^2 at 293 K, the mean of \
diffraction measurements corrected for thermal diffuse scattering, a mean \
squared displacement of 0.0072(1) Aa^2. {fn} gives 0.0069 Aa^2, 5% \
less."
xmin = 2
xmax = 1358

[[plot.data]]
literature = "butt1988_cu"
element = "Cu"
"""

def ref( authors, title, publication, year, doi = None, url = None ):
    r = { 'authors' : authors, 'title' : title, 'publication' : publication,
          'year' : year }
    if doi:
        r['doi'] = doi
    if url:
        r['url'] = url
    return r

def datalib():
    # Files for ncrystal-datalib: validation plots and data from
    # publications.
    compare.export_validation( fn, validation() )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table Cu-001 (copper)', 'Journal of Physical and'
                ' Chemical Reference Data, Monograph 9 (1998)', 1998,
                '10.18434/T42S31' )
    T, _, S = compare.janaf( janaf_table, tmax = 800 )
    compare.export_literature(
        'janaf_cu001_cu_entropy', jref, 'Entropy of crystalline copper from'
        ' 100 to 800 K, from table Cu-001 of NIST-JANAF, including the'
        ' electronic part. An evaluation, so shown as calculated.',
        'entropy', [ { 'temperatures_K' : T.tolist(),
                       's_J_per_K_mol' : S.tolist() } ], calculated = True )
    nist = 'https://www.nist.gov/open/license'
    src = lambda doi: ( # noqa: E731
        ' from the ThermoML file of the publication in the ThermoML archive'
        ' of NIST TRC'
        f' (https://trc.nist.gov/ThermoML/{doi}.json), with the expanded'
        ' uncertainties (95%) evaluated there, including the electronic'
        ' part.' )
    m = measured_cp()
    ser = lambda k: [ { 'temperatures_K' : m[k][0], # noqa: E731
                        'cp_J_per_K_mol' : m[k][1],
                        'cp_err_J_per_K_mol' : m[k][2] } ]
    doi = '10.1016/j.jct.2004.06.008'
    compare.export_literature(
        'stevens2004_cu', ref( [ 'R.Stevens', 'J.Boerio-Goates' ],
                               'Heat capacity of copper on the ITS-90'
                               ' temperature scale using adiabatic'
                               ' calorimetry', 'The Journal of Chemical'
                               ' Thermodynamics 36 (2004) 857-863', 2004,
                               doi ),
        'Heat capacity Cp of copper (99.999%), measured by adiabatic'
        f' calorimetry from {m[STE][0][0]:g} to {m[STE][0][-1]:g} K,'
        + src( doi ) + ' The 10 points below 16 K (6.56 to 14.81'
        ' K) are left out: they are 1 to 28% above the copper reference'
        ' equation (Osborne et al. 1967, as given by White and Collocott'
        ' 1984), which other measurements (Bissengaliyeva et al. 2011, Dai'
        ' et al. 2016) follow within about 2%.', 'heat_capacity',
        ser( STE ), stated_at = nist )
    doi = '10.1021/je100658y'
    bref = ref( [ 'M.R.Bissengaliyeva', 'D.B.Gogol', 'S.T.Taymasova',
                  'N.S.Bekturganov' ], 'Measurement of heat capacity by'
                ' adiabatic calorimetry and calculation of thermodynamic'
                ' functions of standard substances: copper, benzoic acid,'
                ' and heptane (for calibration of an adiabatic calorimeter)',
                'Journal of Chemical & Engineering Data 56 (2011) 195-204',
                2011, doi )
    compare.export_literature(
        'bissengaliyeva2011_cu', bref, 'Heat capacity Cp of copper'
        ' (99.995%), measured by vacuum adiabatic calorimetry from 4.34 to'
        ' 323.56 K (data set 1),' + src( doi ), 'heat_capacity', ser( BIS ),
        stated_at = nist )
    tb, Sb, ub = thermoml( 'bissengaliyeva2011', 4 )
    compare.export_literature(
        'bissengaliyeva2011_cu_entropy', bref, 'Entropy of copper'
        ' (99.995%), the smoothed values of the publication (data set 4)'
        ' from its adiabatic calorimetry, 5 to 320 K,' + src( doi ),
        'entropy', [ { 'temperatures_K' : tb, 's_J_per_K_mol' : Sb,
                       's_err_J_per_K_mol' : ub } ], stated_at = nist )
    doi = '10.1016/j.jct.2015.08.031'
    compare.export_literature(
        'dai2016_cu', ref( [ 'R.Dai', 'S.Zhang', 'N.Yin', 'Z.-C.Tan',
                             'Q.Shi' ], 'Low-temperature heat capacity and'
                           ' standard thermodynamic functions of'
                           ' beta-D-(-)-arabinose (C5H10O5)', 'The Journal'
                           ' of Chemical Thermodynamics 92 (2016) 60-65',
                           2016, doi ),
        'Heat capacity Cp of copper (99.9999%), measured by relaxation'
        ' calorimetry from 1.93 to 398.65 K (data set 6),' + src( doi ),
        'heat_capacity', ser( DAI ), stated_at = nist )
    compare.export_literature(
        'butt1988_cu', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                              'G.Heger' ], 'Compilation of temperature'
                            ' factors of cubic elements', 'Acta'
                            ' Crystallographica A44 (1988) 396-398', 1988,
                            '10.1107/S0108767387011929' ),
        'Debye-Waller factor of copper at 293 K, the value recommended in'
        ' Table 1 of the publication from diffraction measurements.',
        'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                              'b_AA2' : [ butt[0] ],
                              'b_err_AA2' : [ butt[1] ] } ] )

def summary():
    for t in ( 293.15, 100, 20 ):
        info = NC.createInfo( f'{data_file()};temp={t}K' )
        a = info.atominfos[0]
        print( f'{fn}: density {info.density:.4f} g/cm3, msd at {t}K '
               f'{a.msd:.6f} Aa^2, Debye temperature '
               f'{a.debyeTemperature:.1f}K' )
    E, g = compare.full_vdos( data_file() )
    print( f'mean phonon energy {1e3 * np.trapezoid( E * g, E ):.2f} meV' )
    n, unc = numbers()
    ts, S, _ = stevens_s()
    tb, Sb, _ = thermoml( 'bissengaliyeva2011', 4 )
    print( f'Entropy integrated from {STE} against the smoothed one of {BIS}:',
           ', '.join( f'{t:g}K {spct( np.interp( t, ts, S ) / s - 1 )}'
                      for t, s in zip( tb, Sb, strict = True )
                      if t in ( 50, 100, 200, 298.15 ) ) )
    T, cp, Sj = compare.janaf( janaf_table, tmax = 300 )
    t, cps, _ = measured_cp()[STE]
    print( f'{STE} against NIST-JANAF, Cp and S:', ', '.join(
        f'{x:g}K {spct( np.interp( x, t, cps ) / c - 1 )}'
        f' {spct( np.interp( x, ts, S ) / y - 1 )}'
        for x, c, y in zip( T, cp, Sj, strict = True ) ) )
    for lbl, d in n.items():
        print( f'{lbl}:' )
        print( '  Cv/Cv-1 against the reference equation: ' + ', '.join(
            f'{t:g}K {spct( x )}' for t, x in zip( ref_at, d['ref'],
                                                    strict = True ) ) )
        print( f'  against {STE}: ' + ', '.join(
            f'{lo}-{hi}K {spct( x )} ({pct( e )})' for ( lo, hi ), x, e
            in zip( cp_ranges, d['ste'], unc['ste'], strict = True ) ) )
        print( f'  {low_range[0]:g}-{low_range[1]:g}K: ' + ', '.join(
            f'{k} {spct( x )} ({pct( unc["low"][k] )})'
            for k, x in d['low'].items() ) )
        print( '  entropy S/S-1 and phonon energies from it: ' + ', '.join(
            f'{t:g}K {spct( s )} ({pct( e )}) {spct( x )}' for t, s, e, x
            in zip( s_at, d['s'], unc['s'], d['dlnE'], strict = True ) ) )

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos( plt )
    plot_msd( plt )
    plot_thermo()
    plot_calorimetry( plt )
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
