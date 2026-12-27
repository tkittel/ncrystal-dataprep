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
# measured Debye-Waller factor, heat capacity and entropy against NIST-JANAF,
# and total cross sections against EXFOR. Also the files for
# ncrystal-datalib: validation plots and data from publications.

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
# Eq. (1): electronic heat capacity coefficient of Cu, 0.69434 mJ/(K^2 mol)
# (range used: +-1%).
gamma = 0.69434e-3
gamma_range = [ 6.87e-4, 7.01e-4 ]

# EXFOR subentries shown on the validation page (and in xs_exfor.svg), then
# those shown on request.
exfor_shown = [ '30362002', '11795002', '31579004', '20965004', '22505002' ]
exfor_extra = [ '22505003', '41323004', '30776010', '11791002', '13733008' ]
# Single crystals, compared without Bragg scattering.
exfor_single = [ '13733006', '13733007' ]

def exfor( s ):
    # Energies (eV) and cross sections of an EXFOR subentry in input/: as
    # compare.exfor, also for energies in keV (Dilg and Mannhart 1974).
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

def plot_xs_exfor( plt ):
    m = NC.load( f'{data_file()};temp=293.15K' )
    xs = lambda E: m.scatter.xsect( ekin = E ) + m.absorption.xsect( # noqa
        ekin = E )
    Em = np.geomspace( 5e-6, 10, 800 )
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
    m0 = NC.load( f'{data_file()};temp=293.15K;bragg=0' )
    for s in exfor_single:
        en, y = exfor( s )
        r = y / ( m0.scatter.xsect( ekin = en ) + m0.absorption.xsect(
            ekin = en ) )
        bands = [ ( lo, hi, ( en >= lo ) & ( en < hi ) ) for lo, hi in (
            ( 0.003, 0.01 ), ( 0.01, 0.05 ), ( 0.05, 0.2 ), ( 0.2, 1 ),
            ( 1, 2 ) ) ]
        print( f'EXFOR {s} (single crystal): data/file without Bragg '
               'scattering, median at', ', '.join(
                   f'{lo:g}-{hi:g} eV {np.median( r[sel] ):.3f}'
                   for lo, hi, sel in bands if sel.any() ) )

validation = """
# Validation of Cu_sg225.ncmat against measured total cross sections and
# Debye-Waller factor, and evaluated heat capacities and entropies.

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
above at all energies to 10 eV (where the cross section hardly depends on the \
phonons), likely a normalisation offset."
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
is 9% above at all energies, which suggests a normalisation offset of the \
same kind."
xmin = 3e-3
xmax = 2

""" + ''.join( f'[[plot.data]]\nexfor = "{s}"\nnote = "single crystal"\n\n'
               for s in exfor_single ) + """\
[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "NIST-JANAF table Cu-001 (an evaluation), less the electronic part. \
At 100 K Cv of Cu_sg225.ncmat is 0.8% above Cp: its phonons (298 K) are \
slightly too soft there. Above, Cp exceeds the harmonic Cv by thermal \
expansion and anharmonicity (by 2.6% at 298 K and 5.6% at 600 K), so the \
entropy tests the phonons there."
xmin = 2
xmax = 800

[[plot.data]]
literature = "janaf_cu001_cu"
gamma = [6.87e-04, 7.01e-04]
gamma_reference = "10.1063/1.555728"

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "The entropy at a temperature tests the mean phonon energies there: \
NIST-JANAF, less the electronic part, implies phonon energies within 1.1% of \
those of Cu_sg225.ncmat from 100 to 400 K (0.2% at 298 K), and 2.9% lower at \
600 K, where the phonons soften."
xmin = 5
xmax = 800

[[plot.data]]
literature = "janaf_cu001_cu_entropy"
gamma = [6.87e-04, 7.01e-04]
gamma_reference = "10.1063/1.555728"

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Butt et al. 1988 recommend B = 0.57(1) Aa^2 at 293 K, the mean of \
diffraction measurements corrected for thermal diffuse scattering, a mean \
squared displacement of 0.0072(1) Aa^2. Cu_sg225.ncmat gives 0.0069 Aa^2, 5% \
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
    compare.export_validation( fn, validation.lstrip( '\n' ) )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table Cu-001 (copper)', 'Journal of Physical and'
                ' Chemical Reference Data, Monograph 9 (1998)', 1998,
                '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmax = 800 )
    origin = ( ' of crystalline copper from 100 to 800 K, from table Cu-001'
               ' of NIST-JANAF, including the electronic part. An'
               ' evaluation, so shown as calculated.' )
    compare.export_literature(
        'janaf_cu001_cu', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_cu001_cu_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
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
