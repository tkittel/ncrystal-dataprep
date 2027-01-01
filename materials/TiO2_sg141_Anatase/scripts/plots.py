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
# Ti-O distances, VDOS curves, heat capacity against the measurements of
# Shomate 1947 (52 to 296 K), heat capacity and entropy against NIST-JANAF,
# msd against the measured displacements, and total cross sections of the
# old, delivered and proposed file. Also a check of the uij orientation with
# independent structure factors, and the files for ncrystal-datalib, for the
# proposed data file as final: validation plots, the data of Shomate 1947,
# NIST-JANAF, Howard et al. 1991 and Horn et al. 1972.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils, plots, review

name = 'Anatase'
janaf_table = 'O-042'
elements = ( 'Ti', 'O' )
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic)' )
NEW = compare.proposed( 'phonondb mp-390 (PBEsol)' )
ALT1 = compare.candidate( 'Materials Project (mp-390)' )
SHOMATE = 'Shomate 1947'
# Stated maximum precision uncertainty of Shomate 1947 (p. 219).
shomate_unc = 0.003
# Ranges (K) of the measured points of Shomate 1947 averaged.
shomate_ranges = ( ( 52, 70 ), ( 70, 100 ), ( 100, 150 ), ( 150, 200 ),
                   ( 200, 250 ), ( 250, 300 ) )
# Ueq (Aa^2) of the CIF files (Howard 1991 with its uij columns in the right
# order, see UPSTREAM_ERRORS.md):
measured = ( ( compare.measured( 'Howard 1991, neutron (Ueq)' ), 295,
               { 'Ti' : 0.0058, 'O' : 0.0072 } ),
             ( compare.measured( 'Horn 1972, X-ray (Uiso)' ), 298,
               { 'Ti' : 0.00494, 'O' : 0.00776 } ) )

def files():
    # (label, file, line style) of the data files.
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn,
               '--' ),
             ( 'delivered file (old VDOS)', matutils.subdir( 'results' ) / fn,
               '-' ),
             ( 'proposed (phonondb)', matutils.subdir( 'output' ) / fn,
               ':' ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( NEW, matutils.subdir( 'output' ) / fn ) )

def structures():
    inp = matutils.subdir( 'input' )
    cifs = ( ( 'COD 9008213 (Horn 1972, X-ray, 25C)', inp / 'cod_9008213.cif',
               None ),
             ( 'COD 9015929 (Howard 1991, neutron, uij fixed)',
               review.cif_uij_relabelled( inp / 'cod_9015929.cif' ), None ),
             ( 'COD 7206075 (Rezaee 2011, X-ray powder)',
               inp / 'cod_7206075.cif', None ),
             ( 'COD 5000223 (Horn 1972, 300C)', inp / 'cod_5000223.cif',
               None ),
             ( 'mp-390 (relaxed)', inp / 'mp-390.cif', None ) )
    return review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                              'old file (Horn 1972)', cifs )

def vdos():
    out = matutils.subdir( 'output' )
    E, ph = review.read_curves( out / 'vdos_phonondb.txt' )
    Em, mp = review.read_curves( out / 'vdos_mp.txt' )
    review.plot_vdos( [
        ( OLD, { e : compare.full_vdos( matutils.subdir( 'input' ) / fn, e )
                 for e in elements } ),
        ( NEW, { e : ( E, ph[e] ) for e in elements } ),
        ( ALT1, { e : ( Em, mp[e] ) for e in elements } ) ],
                      produce.fractions, 0.11 )

def mp_total():
    # Total VDOS of the Materials Project (mp-390), normalised.
    E, mp = review.read_curves( matutils.subdir( 'output' ) / 'vdos_mp.txt' )
    g = sum( produce.fractions[e] * mp[e] for e in elements )
    return E, g / np.trapezoid( g, E )

def cv_only( T ):
    # {label: Cv} per mol of atoms at temperatures T of the curves of dyn()
    # and of the Materials Project.
    out = { lbl : compare.cv_file( f, T ) for lbl, f in dyn() }
    E, g = mp_total()
    out[ALT1] = np.array( [ compare.cv( E, g, t ) for t in T ] )
    return out

def cv_s( T ):
    # {label: (Cv, S)} per mol of atoms at temperatures T of the curves of
    # dyn() and of the Materials Project.
    E, g = mp_total()
    s = { lbl : compare.entropy_file( f, T ) for lbl, f in dyn() }
    s[ALT1] = np.array( [ compare.entropy( E, g, t ) for t in T ] )
    return { lbl : ( c, s[lbl] ) for lbl, c in cv_only( T ).items() }

def shomate_numbers():
    # Per curve: Cv/Cp-1 at the measured points of Shomate 1947, their mean
    # over shomate_ranges, S(298.15K)/S-1 against Shomate's S(298.16K), and
    # the Debye temperatures at 0K and at the first measured point.
    T, cp, s298, _ = produce.shomate()
    d = cv_s( np.concatenate( ( T, [ 298.15 ] ) ) )
    c1 = cv_only( [ 1.0 ] )
    th = compare.debye_from_cv( T[:1], cp[:1] / 3 )[0]
    de = { lbl : compare.softening_file( f, [ 298.15 ], [ s298 / 3 ] )[0]
           for lbl, f in dyn() }
    de[ALT1] = compare.softening( *mp_total(), [ 298.15 ], [ s298 / 3 ] )[0]
    out = {}
    for lbl, ( c, sv ) in d.items():
        dev = c[:-1] / ( cp / 3 ) - 1
        out[lbl] = { 'dev' : dev, 'raw' : [ dev[m].mean() for m in
                                             compare.in_ranges(
                                                 T, shomate_ranges,
                                                 closed = True ) ],
                     's298' : sv[-1] / ( s298 / 3 ) - 1,
                     'de' : de[lbl],
                     'theta0' : compare.debye_from_t3( c1[lbl][0] ),
                     'theta1' : compare.debye_from_cv( T[:1], c[:1] )[0] }
    return T, cp, out, th

def plot_shomate():
    # Cv of the curves against the Cp measured by Shomate 1947, and Cv/Cp-1
    # at the measured points with the stated precision (band), per mol of
    # atoms.
    plt = plots.plt()
    T, cp, n, th = shomate_numbers()
    Tc = np.linspace( 5, 310, 200 )
    curves = cv_only( Tc )
    fig, axs = plt.subplots( 2, 1, figsize = ( 6.4, 5.6 ), sharex = True,
                             layout = 'constrained' )
    labels = list( n )
    for lbl, st in zip( labels, compare.styles( labels ), strict = True ):
        axs[0].plot( Tc, curves[lbl], label = f'Cv, {lbl}', **st )
        axs[1].plot( T, 100 * n[lbl]['dev'], marker = 'o', ms = 2.5,
                     label = lbl, **st )
    meas = compare.measured( f'{SHOMATE} (adiabatic calorimetry)' )
    axs[0].plot( T, cp / 3, 'o', ms = 3, label = f'Cp, {meas}',
                 **compare.style( meas ) )
    axs[1].axhspan( -100 * shomate_unc, 100 * shomate_unc, color = '0.85',
                    label = f'precision of {SHOMATE} (0.3%)' )
    axs[1].axhline( 0, color = 'k', lw = 0.5 )
    axs[0].set_ylabel( 'Heat capacity\n[J/(K mol atoms)]' )
    axs[1].set_ylabel( 'Cv / Cp - 1 [%]' )
    axs[1].set_xlabel( 'Temperature [K]' )
    axs[1].set_xlim( 0, 310 )
    axs[0].set_ylim( 0, None )
    for ax in axs:
        ax.legend( frameon = False, fontsize = 7 )
    plots.save( fig, 'shomate.svg' )
    print( f'{SHOMATE}: Debye temperature of the measured Cp at {T[0]:g} K'
           f' {th:.0f} K' )
    for lbl, d in n.items():
        print( f'{lbl}: mean Cv/Cp-1 against {SHOMATE} ' + ', '.join(
            f'{lo}-{hi} K {spct( x )}' for ( lo, hi ), x in zip(
                shomate_ranges, d['raw'], strict = True ) )
               + f'. S(298.15K)/S-1 {spct( d["s298"] )}, Debye temperature'
               f' at 0 K {d["theta0"]:.0f} K, at {T[0]:g} K'
               f' {d["theta1"]:.0f} K' )

def pct( x ):
    # A relative difference as a percentage, without sign.
    return f'{100 * abs( x ):.1f}%'

def spct( x ):
    # A relative difference as a percentage, with sign.
    return f'{100 * x + 0:+.1f}%'

def q( text ):
    # A text as a TOML string (on one line).
    return json.dumps( text, ensure_ascii = False )

def tensor( u ):
    return np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                       [ u[4], u[5], u[2] ] ] )

def howard():
    # {element: (uij, Ueq)} of Howard et al. 1991 (COD 9015929, with its uij
    # columns relabelled, see UPSTREAM_ERRORS.md), at the positions of the
    # data file, the tensors checked to be positive definite.
    lines = review.cif_uij_relabelled(
        matutils.subdir( 'input' ) / 'cod_9015929.cif' ).splitlines()
    i = lines.index( '_atom_site_aniso_label' )
    cols = []
    while lines[i].startswith( '_' ):
        cols.append( lines[i].removeprefix( '_atom_site_aniso_' ) )
        i += 1
    out = {}
    while i < len( lines ) and lines[i].strip() and lines[i] != 'loop_':
        v = dict( zip( cols, lines[i].split(), strict = True ) )
        u = [ float( v[f'U_{c}'] ) for c in ( '11', '22', '33', '12', '13',
                                               '23' ) ]
        assert np.linalg.eigvalsh( tensor( u ) ).min() > 0
        out[v['label']] = ( u, sum( u[:3] ) / 3 )
        i += 1
    return out

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def file_uij( f, el, t ):
    # The uij of the site of element el as NCrystal makes them at
    # temperature t: the shape of the file scaled to the msd of the element
    # (Ueq = msd, tetragonal cell).
    u = next( s[4] for s in produce.site_list() if s[0] == el )
    return np.asarray( u ) * msd_at( f, t )[el] / ( sum( u[:3] ) / 3 )

def thermo_numbers():
    # Cv/Cp-1 and the relative change of the phonon energies implied by the
    # entropy (compare.softening_file, positive where the measured entropy is
    # lower), per data file, at the temperatures of NIST-JANAF (per mol of
    # atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1200 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 3 ) - 1,
                          compare.softening_file( f, T, S / 3 ) )
                        for _, f, _ in files()[1:] ]

def validation():
    T, ( ( c, s ), ( cpd, spd ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 100, 200, 298.15, 500, 1000, 1200 ) }
    # The heat capacity plot ends where Cp of NIST-JANAF exceeds the
    # harmonic Cv of both curves by more than they differ.
    xmax = next( t for t, x, y in zip( T, c, cpd, strict = True )
                 if min( -x, -y ) > abs( x - y ) )
    f, fpd = ( f for _, f, _ in files()[1:] )
    h = howard()
    tm = measured[0][1]
    m, mpd = msd_at( f, tm ), msd_at( fpd, tm )
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    Ts, _, n, th = shomate_numbers()
    _, _, s298, u298 = produce.shomate()
    new, old = n[NEW], n[OLD]
    rng = lambda d: ', '.join( spct( x ) for x in d['raw'][:3] ) # noqa: E731
    oclimax = 'the curves made with OCLIMAX from the 2018 version of' \
        ' phonondb mp-390'
    cp_comment = (
        f'{SHOMATE} (adiabatic calorimetry of a 99.3% powder, {Ts[0]:g} to'
        f' {Ts[-1]:g} K, precision 0.3%) and NIST-JANAF table O-042 (an'
        f' evaluation, from 100 K). The harmonic Cv of {fn} (phonondb'
        f' mp-390) is {rng( new )} from the measured Cp on average from 52'
        f' to 70, 70 to 100 and 100 to 150 K, and {spct( new["raw"][-1] )}'
        ' from 250 to 300 K: its low energy phonons are too soft (Cv can not'
        ' exceed Cp, so the excess is a lower bound of the error).'
        f' {oclimax[0].upper()}{oclimax[1:]} are softer still:'
        f' {rng( old )} and {spct( old["raw"][-1] )}. Debye temperature of'
        f' the measured Cp at {Ts[0]:g} K: {th:.0f} K, of {fn}'
        f' {new["theta1"]:.0f} K. From {xmax:g} K Cp of NIST-JANAF exceeds'
        ' the harmonic Cv of both curves by more than they differ (by'
        f' thermal expansion and anharmonicity), so the plot ends at'
        f' {xmax:g} K. No heat capacities of anatase below {Ts[0]:g} K are'
        ' among the data used.' )
    s_comment = (
        f'{SHOMATE} (S(298.16 K) = {s298:.2f} J/(K mol), uncertainty'
        f' {u298:.2f}, of which 4% extrapolated below 52 K) and NIST-JANAF'
        ' table O-042 (anatase, metastable with respect to rutile at all'
        f' temperatures). The harmonic entropy of {fn} is'
        f' {spct( new["s298"] )} from that of {SHOMATE} at 298.15 K, which'
        f' implies phonon energies {pct( new["de"] )} above those of'
        f' {fn} ({oclimax}: {spct( old["s298"] )}, implied phonon energies'
        f' {pct( old["de"] )} higher). Against NIST-JANAF the'
        f' implied phonon energies are {pct( spd[at[100]] )} and'
        f' {pct( spd[at[1000]] )} above those of {fn} at 100 and 1000 K'
        f' ({oclimax}: {pct( s[at[100]] )} and {pct( s[at[1000]] )}).' )
    horn = measured[1][2]
    msd_comment = { el : (
        f'Ueq of {el} from the anisotropic displacements of Howard et al.'
        ' 1991 (Rietveld refinement of neutron powder diffraction at room'
        f' temperature, taken as {tm} K, uncertainties not in the CIF):'
        f' {h[el][1]:.4f} Aa^2. {fn} gives {mpd[el]:.4f} Aa^2 at {tm} K'
        f' ({rel( mpd[el], h[el][1] )}), {oclimax} {m[el]:.4f} Aa^2'
        f' ({rel( m[el], h[el][1] )}). Shown on request: Uiso of Horn et'
        ' al. 1972 (X-ray diffraction on a single crystal at 25 C),'
        f' {horn[el]:.4f} Aa^2.' ) for el in elements }
    def uij_comment( el ):
        u, uf = h[el][0], file_uij( fpd, el, tm )
        an = lambda x: matutils.anisotropy( # noqa: E731
            np.linalg.eigvalsh( tensor( x ) ) )
        comps = ( 'U11 and U33', ( 0, 2 ) ) if el == 'Ti' else \
            ( 'U11, U22 and U33', ( 0, 1, 2 ) )
        return ( 'Howard et al. 1991 (neutron powder, room temperature,'
                 f' taken as {tm} K, uncertainties not in the CIF). The'
                 f' curves have the shape of the uij of {el} in {fn},'
                 ' scaled to the mean squared displacement of its phonon'
                 f' spectrum. At {tm} K they give {comps[0]} of '
                 + ', '.join( f'{uf[k]:.4f}' for k in comps[1] )
                 + ' Aa^2, measured ' + ', '.join(
                     f'{u[k]:.4f}' for k in comps[1] ) + ' Aa^2'
                 + ( ' (U22 = U11, ' if el == 'Ti' else ' (' )
                 + 'the others 0 by symmetry). The anisotropy (largest minus'
                 ' smallest principal value, over their mean) is'
                 f' {an( uf ):.2f} in the curves and {an( u ):.2f} measured.' )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment[el] )}
xmin = 5
xmax = 1200

[[plot.data]]
literature = "howard1991_anatase_{el.lower()}"
element = "{el}"

[[plot.data]]
literature = "horn1972_anatase_{el.lower()}"
element = "{el}"
extra = true

''' for el in elements )
    plots_uij = ''.join( f'''\
[[plot]]
kind = "uij"
title = "anisotropic displacements of {el}"
cfg = [""]
comment = {q( uij_comment( el ) )}
xmin = 5
xmax = 1200

[[plot.data]]
literature = "howard1991_anatase_uij_{el.lower()}"

''' for el in elements )
    return f'''\
# Validation of {fn} against the heat capacity and entropy
# measured by Shomate 1947, those of NIST-JANAF and the displacements of Ti
# and O from neutron diffraction on a powder.

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 5
xmax = {xmax:g}

[[plot.data]]
literature = "shomate1947_anatase"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "janaf_o042_anatase"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 5
xmax = 1200

[[plot.data]]
literature = "shomate1947_anatase_entropy"
divide_by = 3
gamma = [0, 0]

[[plot.data]]
literature = "janaf_o042_anatase_entropy"
divide_by = 3
gamma = [0, 0]

{plots_msd}{plots_uij}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of anatase is among the data'
                     ' used.' )}
'''

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    # Files for ncrystal-datalib, for the proposed data file as final:
    # validation plots, the data of Shomate 1947, NIST-JANAF, Howard et al.
    # 1991 and Horn et al. 1972.
    compare.export_validation( fn, validation() )
    sref = ref( [ 'C.H.Shomate' ], 'Heat capacities at low temperatures of'
                ' titanium dioxide (rutile and anatase)', 'Journal of the'
                ' American Chemical Society 69 (1947) 218-219', 1947,
                '10.1021/ja01194a008' )
    Ts, cps, s298, u298 = produce.shomate()
    how = ( ' of anatase (99.3% TiO2, a powder, corrected for 0.3% water)'
            ' per mol of TiO2, by adiabatic calorimetry, converted from'
            ' defined calories (4.1833 international joules, the unit of'
            ' 4.1840 J) to J.' )
    compare.export_literature(
        'shomate1947_anatase', sref, 'Heat capacity Cp' + how + ' All'
        f' measured points of Table I, {Ts[0]:g} to {Ts[-1]:g} K (the value'
        ' at 298.16 K, read from a smooth curve, left out). Stated maximum'
        ' precision uncertainty 0.3%.', 'heat_capacity',
        [ { 'temperatures_K' : Ts.tolist(),
            'cp_J_per_K_mol' : [ round( x, 4 ) for x in cps ] } ] )
    compare.export_literature(
        'shomate1947_anatase_entropy', sref, 'Entropy S(298.16 K)' + how
        + ' Table II: from the measured points above 52 K, and extrapolated'
        ' below with a sum of Debye and Einstein functions fitted to them'
        ' (0.50 of 11.93 cal/(K mol)).', 'entropy',
        [ { 'temperatures_K' : [ 298.16 ],
            's_J_per_K_mol' : [ round( s298, 2 ) ],
            's_err_J_per_K_mol' : [ round( u298, 2 ) ] } ] )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table O-042 (titanium oxide, anatase)', 'Journal'
                ' of Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 100, tmax = 1200 )
    origin = ( ' of anatase per mol of TiO2, from 100 to 1200 K, from table'
               ' O-042 of NIST-JANAF (anatase is metastable with respect to'
               ' rutile at all temperatures). An evaluation of calorimetry,'
               ' so shown as calculated.' )
    compare.export_literature(
        'janaf_o042_anatase', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_o042_anatase_entropy', jref, 'Entropy' + origin, 'entropy',
        [ { 'temperatures_K' : T.tolist(), 's_J_per_K_mol' : S.tolist() } ],
        calculated = True )
    href = ref( [ 'C.J.Howard', 'T.M.Sabine', 'F.Dickson' ], 'Structural and'
                ' thermal parameters for rutile and anatase', 'Acta'
                ' Crystallographica B47 (1991) 462-468', 1991,
                '10.1107/S010876819100335X' )
    tm = measured[0][1]
    how = ( ' from the Rietveld refinement of neutron powder diffraction at'
            f' room temperature (taken as {tm} K), as given in COD entry'
            ' 9015929 (without uncertainties), whose uij columns are in the'
            ' order U11, U12, U13, U22, U23, U33 but labelled U11, U22, U33,'
            ' U12, U13, U23 (relabelled here).' )
    pos = { s[0] : [ round( x % 1, 4 ) for x in s[1:4] ]
            for s in produce.site_list() }
    for el, ( u, ueq ) in howard().items():
        e = el.lower()
        compare.export_literature(
            f'howard1991_anatase_{e}', href, 'Mean squared displacement (Ueq,'
            f' the mean of U11, U22 and U33) of {el} in anatase' + how,
            'msd', [ { 'temperatures_K' : [ float( tm ) ],
                       'msd_AA2' : [ round( ueq, 5 ) ] } ] )
        comps = ( 'U11', 'U33' ) if el == 'Ti' else ( 'U11', 'U22', 'U33' )
        compare.export_literature(
            f'howard1991_anatase_uij_{e}', href, 'Anisotropic displacements'
            f' {" and ".join( ( ", ".join( comps[:-1] ), comps[-1] ) )} of'
            f' {el} in anatase ('
            + ( 'U22 = U11, ' if el == 'Ti' else '' ) + 'the others 0 by'
            ' symmetry), in the setting I4_1/amd (origin choice 1) of the'
            ' publication,' + how, 'uij',
            [ { 'site' : el, 'position' : pos[el], 'component' : k,
                'temperatures_K' : [ float( tm ) ],
                'uij_AA2' : [ u[ ( 'U11', 'U22', 'U33' ).index( k ) ] ] }
              for k in comps ] )
    horef = ref( [ 'M.Horn', 'C.F.Schwerdtfeger', 'E.P.Meagher' ],
                 'Refinement of the structure of anatase at several'
                 ' temperatures', 'Zeitschrift fur Kristallographie 136'
                 ' (1972) 273-281', 1972, '10.1524/zkri.1972.136.3-4.273' )
    tx, ux = measured[1][1:]
    for el in elements:
        compare.export_literature(
            f'horn1972_anatase_{el.lower()}', horef, 'Mean squared'
            f' displacement (Uiso) of {el} in anatase, from the refinement'
            ' of X-ray diffraction on a natural single crystal at 25 C, as'
            ' given in COD entry 9008213 (without uncertainties).', 'msd',
            [ { 'temperatures_K' : [ float( tx ) ],
                'msd_AA2' : [ ux[el] ] } ] )

def main():
    s = structures()
    review.print_distances( s, ( ( 'Ti', 'O', 6 ), ) )
    review.plot_structures( s, 2, name )
    review.check_uij( matutils.subdir( 'results' ) / fn, produce.site_list(),
                      produce.hall, lambda el, u: [ u[1], u[0], *u[2:] ]
                      if el == 'O' else u, 'U11, U22 of O swapped' )
    vdos()
    plot_shomate()
    review.plot_thermo( dyn(), 'O-042', 3, 1200,
                        ( 100, 200, 298.15, 500, 1000 ) )
    ph = review.phonopy_results()['elements']
    review.plot_msd( dyn(), elements, measured, ( (
        compare.candidate( 'phonondb (phonopy)' ), 293,
        { e : v['msd'] for e, v in ph.items() } ), ) )
    review.plot_xs( [ ( lbl, f, ls ) for lbl, f, ls in files() ],
                    ( 293.15, 77 ) )
    datalib()
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements )
    review.phonopy_summary( ( 'phonondb', 'mp' ) )

if __name__ == '__main__':
    main()
