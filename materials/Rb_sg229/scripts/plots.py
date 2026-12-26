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
# VDOS curve, heat capacity against NIST-JANAF, heat capacity and entropy
# against the tables of Alcock et al. 1994 (with the phonon softening at
# higher temperatures they imply, and the msd it gives), and total cross
# sections (old and new file, and against EXFOR). Also the files for
# ncrystal-datalib: validation plots, data from publications and the data
# file of the 205K candidate.

import bvk
import NCrystal as NC
import numpy as np
import produce

from ncdataprep import compare, matutils, plots

fn = 'Rb_sg229.ncmat'
el = 'Rb'
mass = 85.468
janaf_table = 'Rb-002'
tmelt = 312.45
exfor_joki = '11443004'

# C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic properties of
# the group IA elements", J. Phys. Chem. Ref. Data 23 (1994) 385, Table 5.5
# (adopted Cp and S of Rb, J/(K mol)) and Table 5.1 (adopted electronic
# heat capacity coefficient gamma).
alcock = { 'doi' : '10.1063/1.555945',
           'url' : 'https://srd.nist.gov/jpcrdreprint/1.555945.pdf',
           'table' : 'Table 5.5', 'gamma' : 2.61e-3 }
alcock_T = [ 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100,
             110, 120, 130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230,
             240, 250, 260, 270, 280, 290, 298.15 ]
alcock_cp = [ 1.555, 6.883, 12.258, 16.139, 18.834, 20.465, 21.563, 22.373,
              22.991, 23.477, 24.181, 24.654, 24.991, 25.261, 25.521, 25.697,
              25.904, 26.117, 26.325, 26.525, 26.716, 26.900, 27.081, 27.261,
              27.448, 27.646, 27.861, 28.100, 28.369, 28.675, 29.025, 29.385,
              29.838, 30.427, 31.031 ]
alcock_S = [ 0.5299, 3.1748, 7.0091, 11.118, 15.042, 18.630, 21.871, 24.806,
             27.478, 29.927, 34.274, 38.039, 41.354, 44.314, 46.988, 49.429,
             51.673, 53.755, 55.698, 57.521, 59.239, 60.865, 62.407, 63.876,
             65.279, 66.623, 67.914, 69.16, 70.359, 71.523, 72.655, 73.757,
             74.833, 75.890, 76.741 ]

def files():
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn ),
             ( 'new file', matutils.subdir( 'results' ) / fn ) )

def plot_structures( plt ):
    inp = matutils.subdir( 'input' )
    new = NC.load( f'{matutils.subdir( "results" ) / fn};temp=293.15K'
                   ';comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, new.info ) # noqa: E731
    curves = [ ( 'new file, COD 9012876 (Kelly and Pearson 1955, 297K, '
                 'a=5.700)', new, '-' ),
               ( 'old file, COD 9008550 (Wyckoff 1963, 78K, a=5.605)',
                 cif( 'cod_9008550.cif' ), '-' ),
               ( 'COD 9012879 (Kelly and Pearson 1955, 297K, a=5.697)',
                 cif( 'cod_9012879.cif' ), ':' ),
               ( 'COD 9011008 (Barrett 1956, 5K, a=5.585)',
                 cif( 'cod_9011008.cif' ), ':' ) ]
    wl = np.linspace( 0.5, 9.0, 3401 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.6 ), layout = 'constrained' )
    for lbl, m, ls in curves:
        ax.plot( wl, m.scatter.xsect( wl = wl ), ls, lw = 1, label = lbl )
    ax.set_xlabel( 'Neutron wavelength [Aa]' )
    ax.set_ylabel( 'Bragg cross section [barn/atom]' )
    ax.set_title( 'Rb at 293.15 K, structures compared' )
    ax.set_xlim( wl[0], wl[-1] )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'structures.svg' )

def vdos_curves( s_ext ):
    # VDOS curves compared (label, (E, g)): kept, candidates (s_ext:
    # energy scale of the extrapolation to 293K).
    old = compare.full_vdos( matutils.subdir( 'input' ) / fn )
    new = compare.full_vdos( matutils.subdir( 'output' ) / produce.fn_205 )
    s_ent = float( np.exp( compare.softening( *old, [ 298.15 ],
                                              [ alcock_S[-1] ],
                                              alcock['gamma'] )[0] ) )
    return ( ( compare.old( 'Landolt-Boernstein, 120K curve of Copley and '
                            'Brockhouse 1973, kept' ), old ),
             ( compare.candidate( 'force constants at 205K of Copley and '
                                  'Brockhouse 1973' ), new ),
             ( compare.candidate( f'205K curve, energies x{s_ext:.3f} '
                                  '(extrapolated to 293K)' ),
               scaled( new, s_ext ) ),
             ( compare.candidate( f'120K curve, energies x{s_ent:.3f} '
                                  '(entropy at 298.15K)' ),
               scaled( old, s_ent ) ) )

def scaled( c, s ):
    return c[0] * s, c[1] / s

def extrapolation():
    # Energy scale from the 205K model towards 293.15K, from the change of
    # the mean phonon energy of the models from 120 to 205K.
    m = {}
    for t in ( 120, 205 ):
        E, w = produce.model( t )
        m[t] = float( np.average( E.mean( axis = 1 ), weights = w ) )
    print( 'mean phonon energy of the models (meV): ', ' '.join(
        f'{t}K {v:.3f}' for t, v in m.items() ) )
    return ( m[205] / m[120] ) ** ( ( 293.15 - 205 ) / ( 205 - 120 ) )

def msd_of( c, T ):
    # msd (Aa^2) of a VDOS curve (E in eV from 0, g normalised) at
    # temperature T: hbar^2/(2M) <coth(E/2kT)/E> (2.0901e-3 Aa^2 eV amu).
    E, g = c[0][1:], c[1][1:]
    f = g / E / np.tanh( E / ( 2 * compare.KB * T ) )
    return 2.0901e-3 / mass * np.trapezoid( np.concatenate(
        ( [ 2 * compare.KB * T * g[0] / E[0]**2 ], f ) ),
        np.concatenate( ( [ 0.0 ], E ) ) )

def sears_msd( T ):
    # msd (Aa^2) of the model of V. F. Sears and S. A. Shelley, Acta Cryst.
    # A47 (1991) 441, eqs. 14 and 15 with Table 1 (Rb: nu_m 1.51 THz,
    # T_m 72.5K, f_-2 5.304, f_2 0.468), above T=0.2 T_m.
    y = np.asarray( T ) / 72.5
    J = 2 * 5.304 * y + 1 / ( 6 * y ) - 0.468 / ( 360 * y**3 )
    return 39.904 * J / ( 85.468 * 1.51 ) / ( 8 * np.pi**2 )

def plot_vdos( plt, cs ):
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, ( E, g ) ), st in zip( cs, compare.styles(
            [ lb for lb, _ in cs ] ), strict = True ):
        ax.plot( 1e3 * E, g / 1e3, label = lbl, **st )
    x, g = bvk.vdos( produce.model( 120 ), 0.03 )
    ax.plot( 1e3 * x, g / 1e3, ':', color = 'k', lw = 0.8,
             label = 'force constants at 120K of Copley and Brockhouse 1973'
             ' (as the kept curve)' )
    ax.set_xlabel( 'Energy [meV]' )
    ax.set_ylabel( 'VDOS [1/meV]' )
    ax.set_xlim( 0, None )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'vdos.svg' )
    for lbl, ( E, g ) in cs:
        print( f'{lbl}: mean phonon energy '
               f'{1e3 * np.trapezoid( E * g, E ):.3f} meV' )

def plot_thermo( plt, cs ):
    # Cv of the curves against Cp-gamma*T of Alcock et al., and the mean
    # shift of the phonon energies implied by the measured entropy.
    T = np.asarray( alcock_T, dtype = float )
    cpl = np.asarray( alcock_cp ) - alcock['gamma'] * T
    fig, axs = plt.subplots( 3, 1, figsize = ( 6.4, 7.4 ), sharex = True,
                             layout = 'constrained' )
    for ( lbl, ( E, g ) ), st in zip( cs, compare.styles(
            [ lb for lb, _ in cs ] ), strict = True ):
        cv = np.array( [ compare.cv( E, g, t ) for t in T ] )
        d = compare.softening( E, g, T, alcock_S, alcock['gamma'] )
        axs[0].plot( T, cv, label = lbl, **st )
        axs[1].plot( T, cv / cpl - 1, marker = 'o', ms = 2, **st )
        axs[2].plot( T, 100 * d, marker = 'o', ms = 2, **st )
        print( f'{lbl}:' )
        for t, a, b, c in zip( T, cv, cpl, d, strict = True ):
            if t in ( 10, 20, 30, 50, 100, 120, 200, 280, 298.15 ):
                print( f'  T={t:g}K: Cv/(Cp-gamma T)-1 {a / b - 1:+.3f}, '
                       f'energies from entropy {100 * c:+.1f}%' )
    axs[0].plot( T, cpl, 'ko', ms = 3, label = compare.measured(
        'Cp - gamma T, Alcock et al. 1994' ) )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol)]' )
    axs[0].legend( frameon = False, fontsize = 6 )
    axs[1].set_ylabel( 'Cv / (Cp - gamma T) - 1' )
    axs[2].set_ylabel( 'Phonon energies\nfrom entropy [%]' )
    axs[2].set_xlabel( 'Temperature [K]' )
    axs[2].set_xlim( 0, 300 )
    for ax in axs[1:]:
        ax.axhline( 0, color = 'k', lw = 0.5 )
    plots.save( fig, 'thermo.svg' )

def plot_msd( plt, cs ):
    # msd of the curves, with the model of Sears and Shelley (fitted to the
    # 120K distribution of Copley and Brockhouse). No measured msd of Rb.
    T = np.linspace( 5, 310, 62 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    for ( lbl, c ), st in zip( cs, compare.styles( [ lb for lb, _ in cs ] ),
                               strict = True ):
        m = [ msd_of( c, t ) for t in T ]
        ax.plot( T, m, label = lbl, **st )
        print( f'{lbl}: msd at 120, 205, 293.15K', ' '.join(
            f'{msd_of( c, t ):.4f}' for t in ( 120, 205, 293.15 ) ) )
    ts = np.array( [ 50, 100, 150, 200, 250, 293 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C0', mfc = 'none',
             label = 'model of Sears and Shelley 1991 (120K distribution)' )
    print( f'Sears and Shelley: msd at 293K {sears_msd( 293 ):.4f}' )
    ax.set_xlabel( 'Temperature [K]' )
    ax.set_ylabel( 'msd [Aa^2]' )
    ax.set_xlim( 0, 310 )
    ax.set_ylim( 0, None )
    ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'msd.svg' )

def plot_cv():
    _, dev = compare.plot_cv( ( ( 'file', files()[1][1] ), (
        'candidate (205K force constants)', matutils.subdir( 'output' )
        / produce.fn_205 ) ), janaf_table, tmelt )
    for lbl, x in dev.items():
        print( f'{lbl}: Cv/Cp(JANAF)-1 at 100, 200, 250, 298.15K:',
               ' '.join( f'{v:+.3f}' for v in x[:4] ) )

def plot_xs( plt ):
    # Total cross sections of the old and new file, at 293.15 and 77 K.
    wl = np.linspace( 0.3, 12.0, 2400 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ),
                             layout = 'constrained' )
    for i, t in enumerate( ( '293.15K', '77K' ) ):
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
        ax.set_ylim( 0, None )
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'xs.svg' )

def plot_xs_exfor( plt ):
    # Joki et al. 1955 (no sample details or temperature in EXFOR).
    E, xs, _ = compare.exfor( exfor_joki )
    f = matutils.subdir( 'results' ) / fn
    m = NC.load( f'{f};temp=293.15K' )
    Em = np.geomspace( 0.01, 12, 600 )
    model = m.scatter.xsect( ekin = Em ) + m.absorption.xsect( ekin = Em )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.0 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( E, xs, 'o', ms = 2, color = 'C1',
                 label = f'Joki et al. 1955 (EXFOR {exfor_joki})' )
    axs[0].plot( Em, model, lw = 1, color = 'k', label = 'new file, 293.15K' )
    axs[0].set_ylabel( 'Total cross section [barn]' )
    axs[0].set_ylim( 0, None )
    axs[0].legend( frameon = False, fontsize = 8 )
    r = xs / ( m.scatter.xsect( ekin = E ) + m.absorption.xsect( ekin = E ) )
    axs[1].plot( E, r, 'o', ms = 2, color = 'C1' )
    axs[1].axhline( 1, color = 'k', lw = 0.5 )
    axs[1].set_ylabel( 'Data / new file' )
    axs[1].set_xlabel( 'Neutron energy [eV]' )
    axs[1].set_xscale( 'log' )
    axs[1].set_xlim( Em[0], Em[-1] )
    plots.save( fig, 'xs_exfor.svg' )
    sel = E < 1.0
    print( f'Joki et al.: data/model below 1 eV: mean {r[sel].mean():.3f},'
           f' std {r[sel].std():.3f} ({sel.sum()} points)' )

validation = """
# Validation of Rb_sg229.ncmat against evaluated heat capacities and
# entropies. The only total cross sections of rubidium in the thermal range
# (Joki et al. 1955, EXFOR 11443004) are left out: 13% below the file and
# below the free atom scattering cross section of Rb (6.6 b) above 1 eV.

[[datafile]]
file = "Rb_sg229_205K.ncmat"
label = "force constants at 205 K"
reason = "Phonons of the force constants Copley and Brockhouse 1973 fitted to \
the phonons they measured at 205 K: entropy within 0.5% of the evaluated one \
at 298 K (Rb_sg229.ncmat 2.3% below), mean squared displacement at 293 K \
0.213 Aa^2 (Rb_sg229.ncmat 0.176 Aa^2), but entropy 7% too high at 50 K and \
heat capacity 18% too high at 10 K. Fewer phonons were measured at 205 K, \
with larger errors."
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "The values adopted by Alcock et al. 1994 from the calorimetry of \
rubidium, less the electronic part. Rb_sg229.ncmat is within 3.1% from 20 to \
100 K, and 8% above at 10 K. Above, the measured Cp exceeds the harmonic Cv \
by thermal expansion and anharmonicity (Cv of all the spectra is 18% below Cp \
at 298 K), so the heat capacity can not test the phonon spectra near room \
temperature: the entropy plot does."
xmin = 2
xmax = 300

[[plot.data]]
literature = "alcock1994_rb"
gamma = [2.56e-03, 2.66e-03]
gamma_reference = "10.1063/1.555945"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the phonon energies there. \
Rb_sg229.ncmat, from phonons measured at 120 K, is within 2.6% of the \
evaluated entropy from 50 to 200 K (0.0% at 150 K), 2.3% below at 298 K, \
where it implies phonon energies 7% lower, and 7% above at 20 K. The phonons \
of rubidium soften on heating. The spectrum of the force constants at 205 K \
(on request) fits at 298 K but is too soft below 200 K."
xmin = 5
xmax = 300

[[plot.data]]
literature = "alcock1994_rb_entropy"
gamma = [2.56e-03, 2.66e-03]
gamma_reference = "10.1063/1.555945"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of rubidium was found: those in \
the literature are calculated from force constants fitted to phonons measured \
by neutron scattering."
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
    # and the data file of the 205K candidate.
    compare.export_validation( fn, validation.lstrip( '\n' ) )
    compare.export_datafile( produce.fn_205 )
    aref = ref( [ 'C.B.Alcock', 'M.W.Chase', 'V.P.Itkin' ], 'Thermodynamic'
                ' properties of the group IA elements', 'Journal of Physical'
                ' and Chemical Reference Data 23 (1994) 385', 1994,
                alcock['doi'], alcock['url'] )
    origin = ( ' of crystalline rubidium from 5 to 298.15 K, the values'
               f' adopted in {alcock["table"]} of the publication from the'
               ' calorimetry of Martin 1970 below 3 K and of Filby and Martin'
               ' 1965 above, including the electronic part (gamma ='
               ' 2.61(5) mJ/(K^2 mol), section 5.6 there). An evaluation, so'
               ' shown as calculated.' )
    compare.export_literature(
        'alcock1994_rb', aref, 'Heat capacity Cp' + origin, 'heat_capacity',
        [ { 'temperatures_K' : alcock_T, 'cp_J_per_K_mol' : alcock_cp } ],
        calculated = True )
    compare.export_literature(
        'alcock1994_rb_entropy', aref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : alcock_T, 's_J_per_K_mol' : alcock_S } ],
        calculated = True )

def summary():
    for lbl, f in files():
        for t in ( 293.15, 77 ):
            info = NC.createInfo( f'{f};temp={t}K' )
            a = info.atominfos[0]
            print( f'{lbl}: density {info.density:.4f} g/cm3, msd at {t}K '
                   f'{a.msd:.5f} Aa^2, Debye temperature '
                   f'{a.debyeTemperature:.1f}K' )
    E, g = compare.full_vdos( files()[1][1] )
    print( f'mean phonon energy {1e3 * np.trapezoid( E * g, E ):.3f} meV' )

def main():
    plt = plots.plt()
    plot_structures( plt )
    cs = vdos_curves( extrapolation() )
    plot_vdos( plt, cs )
    plot_thermo( plt, cs )
    plot_msd( plt, cs )
    plot_cv()
    plot_xs( plt )
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
