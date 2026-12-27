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
# VDOS curve (with the same curve with its energies scaled by 1.05, which fits
# the measured Debye-Waller factor), the msd against the measured Debye-Waller
# factor, heat capacity and entropy against NIST-JANAF, and total cross
# sections against EXFOR. Also the files for
# ncrystal-datalib: validation plots and data from publications.

import NCrystal as NC
import numpy as np
import produce

from ncdataprep import compare, matutils, plots

fn = 'Ni_sg225.ncmat'
el = 'Ni'
janaf_table = 'Ni-001'

# N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
# (1988) 396, Table 1: recommended (measured) B of Ni at 293K and its
# uncertainty (Aa^2).
butt = ( 0.37, 0.01 )

# V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441, Table 1: model
# of the Debye-Waller factor fitted to a measured phonon DOS (M, nu_m in THz,
# T_m in K, f_-2, f_2).
sears = ( 58.69, 8.97, 430, 3.364, 0.491 )

# Electronic heat capacity coefficient of Ni, 7.02 mJ/(K^2 mol), as compiled
# by C. Kittel, Introduction to Solid State Physics (range used: 6.8 to 7.3).
gamma = 7.02e-3

# EXFOR subentries shown on the validation page (and in xs_exfor.svg), then
# those shown on request.
exfor_shown = [ '11762002', '11355002', '21070002', '11468003', '21282003' ]
exfor_extra = [ '11732004', '10501015', '41323003', '30776005' ]

def exfor( s ):
    # Energies (eV) and cross sections of an EXFOR subentry in input/: as
    # compare.exfor, also for energies in keV (Dilg et al. 1974).
    import json
    d = json.loads( ( matutils.subdir( 'input' ) / f'exfor_{s}.json'
                      ).read_text() )['data']
    cols = dict( zip( d['heads'], d['data'], strict = True ) )
    if dict( zip( d['heads'], d['units'], strict = True ) ).get( 'EN' ) \
       == 'KEV':
        return 1e3 * np.asarray( cols['EN'] ), np.asarray( cols['DATA'] )
    return compare.exfor( s )[:2]

def data_file():
    return matutils.subdir( 'results' ) / fn

def label():
    return compare.old( 'Fig. 4 of Kresch et al. 2007, kept' )

def scaled():
    return matutils.subdir( 'output' ) / produce.fn_scaled

def scaled_label():
    return compare.candidate( f'kept curve, energies x{produce.scale:g} '
                              '(fits Butt et al. 1988 at 293K)' )

def plot_structures():
    inp = matutils.subdir( 'input' )
    m = NC.load( f'{data_file()};temp=293.15K;comp=bragg' )
    cif = lambda n: plots.bragg_from_cif( inp / n, m.info ) # noqa: E731
    structs = [ ( f'{fn}, COD 9008476 (Wyckoff 1963, a=3.52387)', m, '-' ),
                ( 'COD 9012427 (Jette and Foote 1935, 25C, a=3.5168 kX '
                  'read as Aa)', cif( 'cod_9012427.cif' ), ':' ),
                ( 'COD 9013024 (Suh et al. 1988, 293K, a=3.524)',
                  cif( 'cod_9013024.cif' ), ':' ),
                ( 'mp-23 (DFT, a=3.475)', cif( 'mp-23.cif' ), '--' ) ]
    from ncdataprep import review
    review.plot_structures( structs, 0, el )

def plot_vdos( plt ):
    curves = ( ( label(), compare.full_vdos( data_file() ) ),
               ( scaled_label(), compare.full_vdos( scaled() ) ) )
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
    T = np.linspace( 5, 1000, 60 )
    fig, ax = plt.subplots( figsize = ( 6.4, 3.4 ), layout = 'constrained' )
    msd_f = [ NC.createInfo( f'{data_file()};temp={t}K' ).atominfos[0].msd
              for t in T ]
    msd_m = [ NC.createInfo( f'{scaled()};temp={t}K' ).atominfos[0].msd
              for t in T ]
    cl = scaled_label()
    for lbl, v, st in zip( ( label(), cl ), ( msd_f, msd_m ),
                           compare.styles( [ label(), cl ] ), strict = True ):
        ax.plot( T, v, label = lbl, **st )
    ts = np.array( [ 100, 200, 293, 400, 600, 800, 1000 ] )
    ax.plot( ts, sears_msd( ts ), 's', ms = 4, color = 'C0', mfc = 'none',
             label = 'model of Sears and Shelley 1991 (from a measured DOS)' )
    b = 8 * np.pi**2
    ax.errorbar( [ 293 ], [ butt[0] / b ], [ butt[1] / b ], fmt = 'o', ms = 5,
                 mfc = 'none', color = 'k', capsize = 3,
                 label = compare.measured( f'B={butt[0]:g}({butt[1]:g})Aa^2, '
                                           'Butt et al. 1988' ) )
    m293 = NC.createInfo( f'{data_file()};temp=293.15K' ).atominfos[0].msd
    s293 = NC.createInfo( f'{scaled()};temp=293.15K' ).atominfos[0].msd
    print( f'msd at 293.15K: file {m293:.6f}, scaled {s293:.6f}, Sears and '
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
    # electronic part (gamma T), up to 500K (Ni is ferromagnetic below 631K:
    # the magnetic part is not removed).
    T, cp, S = compare.janaf( janaf_table, tmax = 500 )
    g = gamma * T
    dev = compare.plot_thermo( ( ( label(), data_file() ),
                                 ( scaled_label(), scaled() ) ), T, cp - g,
                               S - g, 'NIST-JANAF Ni-001, less gamma T', 500 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/(Cp-gamma T)-1 and phonon energies from entropy:',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True ) ) )

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    xs = lambda E: m.scatter.xsect( ekin = E ) + m.absorption.xsect( # noqa
        ekin = E )
    Em = np.geomspace( 1e-6, 10, 800 )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.4 ), sharex = True,
                             layout = 'constrained' )
    axs[0].plot( Em, xs( Em ), lw = 1, color = 'k', label = f'{fn}, 293.15K' )
    for i, s in enumerate( exfor_shown + exfor_extra ):
        E, y = exfor( s )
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

validation = """
# Validation of Ni_sg225.ncmat against measured total cross sections and
# Debye-Waller factor, and evaluated heat capacities and entropies.

[[plot]]
kind = "total_xs"
title = "thermal and epithermal neutrons"
cfg = [""]
comment = "The measurements spread by about 10%. Allen et al. 1954, Palevsky \
1954 and Gatti et al. 1954 are 1 to 4% below Ni_sg225.ncmat from 0.01 to 1 \
eV, Brown and Bollinger 1958 8 to 12% below. Merrison and Wiblin 1952 is 9% \
above at 1 to 3 eV and within 1% at 3 to 10 eV, where the cross section is \
nearly the free scattering plus absorption of the element data. Magnetic \
scattering (Ni is ferromagnetic below 631 K) is not included: at most 2% of \
the nuclear Bragg intensity, less in the total cross section. Shown on \
request: Havens and Rainwater 1951 (4 to 20% below), Malik et al. 1970, \
Zhitarev et al. 1981, and the fine powder of Adib et al. 1979, up to twice \
the curve below the Bragg cut-off from small-angle scattering."
xmin = 1e-4
xmax = 10

""" + ''.join( f'[[plot.data]]\nexfor = "{s}"\n\n' for s in exfor_shown ) + \
    ''.join( f'[[plot.data]]\nexfor = "{s}"\nextra = true\n\n'
             for s in exfor_extra ) + """\
[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "NIST-JANAF table Ni-001 (an evaluation), less the electronic part. \
At 100 K Cv of Ni_sg225.ncmat is 3.7% above Cp: its phonons are too soft. \
Above, Cp exceeds the harmonic Cv by thermal expansion, anharmonicity and the \
magnetic heat capacity, which rises to the Curie point at 631 K (not shown)."
xmin = 2
xmax = 500

[[plot.data]]
literature = "janaf_ni001_ni"
gamma = [6.8e-03, 7.3e-03]
gamma_reason = "The electronic heat capacity coefficient of nickel, 7.02 \
mJ/(K^2 mol) as compiled by Kittel (Introduction to Solid State Physics), \
with a margin for the spread of the measurements. It includes a magnetic \
part."

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the mean phonon energies there: \
NIST-JANAF, less the electronic part, implies phonon energies 2 to 3% above \
those of Ni_sg225.ncmat from 100 to 300 K, a lower bound, as the magnetic \
entropy is not removed."
xmin = 5
xmax = 500

[[plot.data]]
literature = "janaf_ni001_ni_entropy"
gamma = [6.8e-03, 7.3e-03]
gamma_reason = "The electronic heat capacity coefficient of nickel, 7.02 \
mJ/(K^2 mol) as compiled by Kittel (Introduction to Solid State Physics), \
with a margin for the spread of the measurements. It includes a magnetic \
part."

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Butt et al. 1988 recommend B = 0.37(1) Aa^2 at 293 K, the mean of \
diffraction measurements, a mean squared displacement of 0.0047(1) Aa^2. \
Ni_sg225.ncmat gives 0.0051 Aa^2, 10% more: its phonons are too soft. With \
the energies scaled by 1.05, Bragg cross sections at 293 K would be 3.2% \
higher at 1 Aa and 1.1% at 2 Aa."
xmin = 2
xmax = 1000

[[plot.data]]
literature = "butt1988_ni"
element = "Ni"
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
    compare.export_validation( fn, validation.lstrip( '\n' ) )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table Ni-001 (nickel)', 'Journal of Physical and'
                ' Chemical Reference Data, Monograph 9 (1998)', 1998,
                '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmax = 500 )
    origin = ( ' of crystalline nickel from 100 to 500 K, from table Ni-001'
               ' of NIST-JANAF, including the electronic part. An'
               ' evaluation, so shown as calculated.' )
    compare.export_literature(
        'janaf_ni001_ni', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_ni001_ni_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    compare.export_literature(
        'butt1988_ni', ref( [ 'N.M.Butt', 'J.Bashir', 'B.T.M.Willis',
                              'G.Heger' ], 'Compilation of temperature'
                            ' factors of cubic elements', 'Acta'
                            ' Crystallographica A44 (1988) 396-398', 1988,
                            '10.1107/S0108767387011929' ),
        'Debye-Waller factor of nickel at 293 K, the value recommended in'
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

def main():
    plt = plots.plt()
    plot_structures()
    plot_vdos( plt )
    plot_msd( plt )
    plot_thermo()
    plot_xs_exfor( plt )
    datalib()
    summary()

if __name__ == '__main__':
    main()
