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
# Debye temperatures from the measured entropies (Alcock et al. 1993,
# NIST-JANAF) and from the Debye-Waller factors of Peng et al. 1996, VDOS
# curves (Debye model of the file, candidates from force constants), msd,
# heat capacity, and total cross sections of the old and new file. Also the
# files for ncrystal-datalib: validation plots, data from publications and
# the data file of the candidate from force constants.

import bvk
import NCrystal as NC
import numpy as np
import produce
from scipy.optimize import brentq

from ncdataprep import compare, matutils, plots

fn = 'Ca_sg229_Calcium-gamma.ncmat'
el = 'Ca'
janaf_table = 'Ca-003'
ttrans, tmelt = 716.0, 1115.0

# C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
# the group IIA elements", J. Phys. Chem. Ref. Data 22 (1993) 1, Table 4-10
# (adopted Cp and S of beta-Ca, J/(K mol), from the transition to the
# melting point) and section 4.7 (adopted electronic heat capacity
# coefficient, of alpha-Ca: none is known for beta-Ca).
alcock = { 'doi' : '10.1063/1.555935',
           'url' : 'https://srd.nist.gov/jpcrdreprint/1.555935.pdf',
           'table' : 'Table 4-10', 'gamma' : 1.99e-3 }
alcock_T = [ 716, 800, 900, 1000, 1100, 1115 ]
alcock_cp = [ 29.95, 30.16, 31.01, 32.53, 34.72, 35.11 ]
alcock_S = [ 68.78, 72.11, 75.71, 79.05, 82.25, 82.72 ]

# L.-M. Peng et al., Acta Cryst. A52 (1996) 456, Table 1: Debye-Waller
# factors B (Aa^2) of bcc Ca, calculated from a phonon density of states
# (outside the temperatures where the phase exists).
peng_T = [ 85, 90, 110, 120, 130, 140, 160, 170, 180, 190, 210, 220, 230,
           240, 260, 270, 280 ]
peng_B = [ 0.7556, 0.8000, 0.9777, 1.0665, 1.1553, 1.2441, 1.4216, 1.5104,
           1.5991, 1.6878, 1.8651, 1.9537, 2.0423, 2.1308, 2.3078, 2.3963,
           2.4847 ]

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ) )

def janaf_beta():
    # T, Cp and S of beta-Ca where it is stable (the table also has the
    # metastable phase below the transition and above the melting point).
    return compare.janaf( janaf_table, ttrans, tmelt )

def theta_from_msd( msd, T, th_file ):
    # Debye temperature giving msd at temperature T.
    f = matutils.subdir( 'results' ) / fn
    return th_file * brentq( lambda s: compare.scaled_msd(
        f, [ T ], [ s ] )[0] - msd, 0.25, 3.0 )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    cfg = 'temp=800K'
    new = NC.load( f'{matutils.subdir( "results" ) / fn};{cfg};comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info, # noqa: E731
                                          cfg = cfg )
    curves = [ ( 'new file, COD 9011034 (Bernstein and Smith 1959, 740K, '
                 'a=4.480)', new, '-' ),
               ( 'old file, COD 9008530 (Wyckoff 1963, 773K, a=4.38)',
                 cif( 'cod_9008530.cif' ), '-' ),
               ( 'COD 9012732 (Schottmiller et al. 1958, 888K, a=4.488)',
                 cif( 'cod_9012732.cif' ), ':' ),
               ( 'mp-21 (DFT, a=4.404)', cif( 'mp-21.cif' ), '--' ) ]
    wl = np.linspace( 0.5, 7.0, 3001 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Ca (bcc) at 800 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def plot_debye( plt, th_file ):
    # Debye temperatures from the measured entropies of beta-Ca, and from
    # the B factors of Peng et al. (msd = B/8pi^2).
    Tj, _, Sj = janaf_beta()
    tha = compare.debye_from_entropy( alcock_T, alcock_S, alcock['gamma'] )
    thj = compare.debye_from_entropy( Tj, Sj, alcock['gamma'] )
    thp = [ theta_from_msd( b / ( 8 * np.pi**2 ), t, th_file )
            for t, b in zip( peng_T, peng_B, strict = True ) ]
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.axhline( th_file, color = 'k', lw = 1, label = 'file '
                f'({th_file:.1f}K)' )
    ax.plot( alcock_T, tha, 'o-', ms = 3, lw = 1, label = 'from the entropy'
             ', Alcock et al. 1993' )
    ax.plot( Tj, thj, 's--', ms = 3, lw = 1, label = 'from the entropy, '
             'NIST-JANAF' )
    ax.plot( peng_T, thp, 'k^', ms = 3, label = 'from B of Peng et al. 1996 '
             '(harmonic, below the phase range)' )
    ax.axvspan( ttrans, tmelt, color = '0.9', lw = 0 )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'Debye temperature [K]' )
    ax.set_xlim( 0, 1200 )
    ax.legend( frameon = False, fontsize = 8, loc = 'lower left' )
    plots.save( fig, 'debye.svg' )
    for t, x in zip( alcock_T, tha, strict = True ):
        print( f'T={t}K: Debye temperature from the entropy (Alcock et al.)'
               f' {x:.1f}K ({x / th_file - 1:+.1%})' )
    for t, x in zip( Tj, thj, strict = True ):
        print( f'T={t:g}K: Debye temperature from the entropy (JANAF) '
               f'{x:.1f}K' )
    for t, x in zip( peng_T, thp, strict = True ):
        if t in ( 85, 140, 210, 280 ):
            print( f'T={t}K: Debye temperature from B of Peng et al. '
                   f'{x:.1f}K' )
    return tha

def vdos_curves( th_file ):
    # VDOS curves compared (label, (E, g)): kept, candidates.
    return ( ( compare.old( f'Debye model, {th_file:.1f}K, kept' ),
               compare.debye_vdos( th_file ) ),
             ( compare.candidate( 'force constants of Heiroth et al. 1986 '
                                  '(726K)' ),
               compare.full_vdos( matutils.subdir( 'output' )
                                  / produce.fn_heiroth ) ),
             ( compare.candidate( 'force constants of Heiroth et al. 1986 '
                                  '(750K)' ),
               bvk.vdos( produce.model( 750 ), 0.05 ) ) )

def msd_of( c, T ):
    # msd (Aa^2) of a VDOS curve (E in eV from 0, g normalised) at
    # temperature T: hbar^2/(2M) <coth(E/2kT)/E> (2.0901e-3 Aa^2 eV amu).
    E, g = c[0][1:], c[1][1:]
    f = g / E / np.tanh( E / ( 2 * compare.KB * T ) )
    return 2.0901e-3 / produce.mass * np.trapezoid( np.concatenate(
        ( [ 2 * compare.KB * T * g[0] / E[0]**2 ], f ) ),
        np.concatenate( ( [ 0.0 ], E ) ) )

def sears_msd( T ):
    # msd (Aa^2) of the model of V. F. Sears and S. A. Shelley, Acta Cryst.
    # A47 (1991) 441, eqs. 14 and 15 with Table 1 (bcc Ca: nu_m 4.97 THz,
    # T_m 239K, f_-2 5.220, f_2 0.470), above T=0.2 T_m.
    y = np.asarray( T ) / 239
    J = 2 * 5.220 * y + 1 / ( 6 * y ) - 0.470 / ( 360 * y**3 )
    return 39.904 * J / ( produce.mass * 4.97 ) / ( 8 * np.pi**2 )

def plot_vdos( plt, cs ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( E, g ) ), st in zip( cs, compare.styles(
            [ lb for lb, _ in cs ] ), strict = True ):
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
        f = np.where( E > 0, g / np.where( E > 0, E, 1 )**2, 0 )
        d = compare.softening( E, g, alcock_T, alcock_S, alcock['gamma'] )
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( E * g, E ):.3f} meV, cut-off '
               f'{1e3 * E[g > 0][-1]:.2f} meV, <(E_m/E)^2> with E_m=4.97 '
               f'THz {np.trapezoid( f, E ) * ( 4.97 * 4.135667696e-3 )**2:.3f}'
               ', energies from entropy', ' '.join(
                   f'{t}K {100 * x:+.1f}%' for t, x in zip(
                       alcock_T, d, strict = True ) ) )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )

def plot_msd( plt, th_file, tha, cs ):
    T = np.linspace( ttrans, tmelt, 41 )
    f = matutils.subdir( 'results' ) / fn
    est = compare.scaled_msd( f, alcock_T, tha / th_file )
    pk = np.mean( np.asarray( peng_B ) / np.asarray( peng_T ) )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, c ), st in zip( cs, compare.styles( [ lb for lb, _ in cs ] ),
                               strict = True ):
        ax.plot( T, [ msd_of( c, t ) for t in T ], label = lbl, **st )
        print( f'{lbl}: msd at', ' '.join(
            f'{t}K {msd_of( c, t ):.4f}' for t in ( 740, 800, 1000, 1100 ) ),
            'Aa^2' )
    ax.plot( alcock_T, est, 'o:', ms = 3, lw = 1, color = 'C4', label =
             'Debye model with the entropy of Alcock et al. at each '
             'temperature' )
    ax.plot( T, pk * T / ( 8 * np.pi**2 ), ':', lw = 1, color = 'C2',
             label = 'Peng et al. 1996, B/T of 85-280K extrapolated' )
    ts = np.array( [ 750, 850, 950, 1050 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C1', mfc = 'none',
             label = 'model of Sears and Shelley 1991' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( ttrans, tmelt )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )
    for t, e in zip( alcock_T, est, strict = True ):
        m = NC.createInfo( f'{f};temp={t}K' ).atominfos[0].msd
        print( f'msd at {t}K: file {m:.4f}, from the entropy {e:.4f} Aa^2 '
               f'({e / m - 1:+.1%}), Peng et al. extrapolated '
               f'{pk * t / ( 8 * np.pi**2 ):.4f}, Sears and Shelley '
               f'{sears_msd( t ):.4f}' )

def plot_cv( plt ):
    # Cv of the Debye model of the file against the measured Cp.
    Tj, cpj, _ = janaf_beta()
    T = np.linspace( ttrans, tmelt, 100 )
    cvf = lambda TT: compare.cv_file( files()[1][1], TT ) # noqa: E731
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    ax.plot( T, cvf( T ), lw = 1, label = 'Cv, new file '
             '(Debye model)' )
    ax.plot( Tj, cpj, 'ks', ms = 3, label = 'Cp, NIST-JANAF' )
    ax.plot( alcock_T, alcock_cp, 'ko', ms = 3, mfc = 'none',
             label = 'Cp, Alcock et al. 1993' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'Heat capacity [J/(K mol atoms)]' )
    ax.set_ylim( 0, 50 )
    ax.legend( frameon = False, fontsize = 8, loc = 'lower right' )
    plots.save( fig, 'heatcapacity.svg' )
    cv = cvf( alcock_T )
    print( 'Cv of the file, Cp of Alcock et al.:', ' '.join(
        f'{t}K {a:.2f} {b:.2f}' for t, a, b in zip( alcock_T, cv, alcock_cp,
                                                    strict = True ) ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 740 and 1000K.
    wl = np.linspace( 0.3, 10.0, 2000 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '740K', '1000K' ) ):
        for ( lbl, f ), ls in zip( files(), ( '-', '--' ), strict = True ):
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
        ax.set_ylim( 0, 1.3 * ax.get_ylim()[1] )
        ax.legend( frameon = False, fontsize = 7, ncols = 2,
                   loc = 'upper left' )
    plots.save( fig, 'xs.svg' )

validation = """
# Validation of Ca_sg229_Calcium-gamma.ncmat against evaluated heat
# capacities and entropies of beta-Ca. No total cross sections of bcc Ca
# were found.

[[datafile]]
file = "Ca_sg229_Calcium-gamma_heiroth.ncmat"
label = "force constants at 726 K"
reason = "A phonon spectrum from the force constants Heiroth et al. 1986 \
fitted to the phonons of bcc Ca they measured at 726 K, instead of the Debye \
model with 180.7 K: the same mean squared displacement within 0.2% from 740 \
to 1100 K, but entropies 2.8% (716 K) to 5.0% (1115 K) below the evaluated \
ones, where the Debye model is within 0.4% at 716 and 800 K and 2.3% below at \
1115 K. Total cross sections at 800 K differ by less than 0.4% below 4 Aa and \
by 1.5% at 8 Aa."
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = ["temp=800K"]
comment = "The values adopted by Alcock et al. 1993 for beta-Ca from drop \
calorimetry (enthalpy increments of Ditmars 1989 up to 1050 K), less an \
electronic part taken from alpha-Ca. The NIST-JANAF table (1985), from the \
data of Jauch 1946, rises to 43 J/(K mol) at the melting point, against 35 in \
Alcock et al. Above the transition at 716 K the measured Cp exceeds the \
harmonic Cv of any phonon spectrum by thermal expansion and anharmonicity (Cv \
is at most 3R, 24.9 J/(K mol)), so the heat capacity can not test the phonon \
spectrum at these temperatures: the entropy plot does."
xmin = 700
xmax = 1120

[[plot.data]]
literature = "alcock1993_ca_beta"
gamma = [1.94e-03, 2.04e-03]
gamma_reason = "The electronic heat capacity coefficient of fcc alpha-Ca, \
1.99(5) mJ/(K^2 mol) (Alcock et al. 1993, section 4.7): none is known for bcc \
beta-Ca."

[[plot]]
kind = "entropy"
title = "entropy"
cfg = ["temp=800K"]
comment = "The entropy at a temperature tests the phonon energies there. The \
Debye model of 180.7 K (from the phonons Heiroth et al. 1986 measured at 726 \
K) is within 0.4% of the evaluated entropy of beta-Ca at 716 and 800 K, 1.4% \
below at 1000 K and 2.3% at 1115 K: there it implies a Debye temperature of \
168 K and a mean squared displacement 16% larger than in the file. Part of it \
may be the electronic part, not measured for beta-Ca. The spectrum of the \
force constants of Heiroth et al. (on request) has the same mean squared \
displacement but entropies 2.8 to 5.0% too low."
xmin = 700
xmax = 1120

[[plot.data]]
literature = "alcock1993_ca_beta_entropy"
gamma = [1.94e-03, 2.04e-03]
gamma_reason = "The electronic heat capacity coefficient of fcc alpha-Ca, \
1.99(5) mJ/(K^2 mol) (Alcock et al. 1993, section 4.7): none is known for bcc \
beta-Ca."

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of bcc calcium was found: \
Heiroth et al. 1986 measured phonon dispersion curves at 726 and 750 K."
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
    # Files for ncrystal-datalib: validation plots, data from publications
    # and the data file of the candidate from force constants.
    compare.export_validation( fn, validation.lstrip( '\n' ) )
    compare.export_datafile( produce.fn_heiroth )
    aref = ref( [ 'C.B.Alcock', 'M.W.Chase', 'V.P.Itkin' ], 'Thermodynamic'
                ' properties of the group IIA elements', 'Journal of Physical'
                ' and Chemical Reference Data 22 (1993) 1', 1993,
                alcock['doi'], alcock['url'] )
    origin = ( ' of crystalline beta-Ca (bcc), from the transition at 716 K'
               f' to the melting point at 1115 K, the values of'
               f' {alcock["table"]} of the publication (its equation 4-6, from'
               ' the drop calorimetry of Ditmars 1989 up to 1050 K and'
               ' extrapolated between those data and the data of Jauch 1946'
               ' above), including the electronic part. An evaluation, so'
               ' shown as calculated.' )
    compare.export_literature(
        'alcock1993_ca_beta', aref, 'Heat capacity Cp' + origin,
        'heat_capacity',
        [ { 'temperatures_K' : alcock_T, 'cp_J_per_K_mol' : alcock_cp } ],
        calculated = True )
    compare.export_literature(
        'alcock1993_ca_beta_entropy', aref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : alcock_T, 's_J_per_K_mol' : alcock_S } ],
        calculated = True )

def summary():
    for lbl, f in files():
        for t in ( 740, 1000 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            a = info.atominfos[0]
            print( f'{lbl}: density {info.density:.4f} g/cm3, volume per '
                   f'atom {info.getStructureInfo()["volume"] / 2:.2f} Aa^3, '
                   f'msd at {t}K {a.msd:.4f} Aa^2' )
        hkl = next( NC.createInfo( str( f ) ).hklObjects() )
        print( f'{lbl}: first Bragg edge ({hkl.h[0]}{hkl.k[0]}{hkl.l[0]}) at '
               f'{2 * hkl.d:.4f} Aa' )

def main():
    plt = plots.plt()
    th_file = NC.createInfo( str( files()[1][1] ) ).dyninfos[0] \
        .debyeTemperature()
    plot_structures( plt )
    tha = plot_debye( plt, th_file )
    cs = vdos_curves( th_file )
    plot_vdos( plt, cs )
    plot_msd( plt, th_file, tha, cs )
    plot_cv( plt )
    plot_xs( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
