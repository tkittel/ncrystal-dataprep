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
# Si-O distances, VDOS curves, heat capacity and entropy against NIST-JANAF,
# msd against the measured displacements, and total cross sections of the
# old, delivered and proposed file. Also a check of the uij orientation with
# independent structure factors, and the files for ncrystal-datalib:
# validation plots, the data of NIST-JANAF and Kihara 1990, and the variant
# with the VDOS curves of alpha-quartz.

import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn, fn_alpha

from ncdataprep import compare, matutils, review

name = 'Beta-quartz'
janaf_table = 'O-037'
elements = ( 'Si', 'O' )
OLD = compare.old( 'phonondb 2018 + OCLIMAX (Ramic)' )
NEW = compare.proposed( 'alpha-quartz, phonondb (mp-7000, PBEsol)' )
ALT1 = compare.candidate( 'phonondb (mp-6922, PBEsol), unstable' )
ALT2 = compare.candidate( 'Materials Project (mp-6922, pheasy), unstable' )
# Ueq (Aa^2) of the uij (U11 U22 U33 U12 U13 U23) of Kihara 1990:
kihara = ( ( 848, 'cod_9005025.cif', ( 4.9965, 5.4570 ),
             ( 0.02646, 0.02011, 0.01991, 0.01005, 0, 0 ),
             ( 0.04942, 0.05464, 0.05853, 0.02471, 0, -0.03218 ) ),
           ( 891, 'cod_9005029.cif', ( 4.9972, 5.4569 ),
             ( 0.02647, 0.02106, 0.02037, 0.01053, 0, 0 ),
             ( 0.05256, 0.05484, 0.05853, 0.02628, 0, -0.03099 ) ),
           ( 1078, 'cod_9005033.cif', ( 4.9965, 5.4546 ),
             ( 0.02912, 0.02267, 0.02216, 0.01134, 0, 0 ),
             ( 0.06023, 0.05729, 0.06105, 0.03012, 0, -0.03061 ) ) )

def measured():
    out = []
    for t, _, ( a, c ), usi, uo in kihara:
        cell = ( a, a, c, 90, 90, 120 )
        u = { 'Si' : review.ueq( cell, usi ), 'O' : review.ueq( cell, uo ) }
        print( f'Kihara 1990, Ueq at {t}K: Si {u["Si"]:.4f}, O {u["O"]:.4f}'
               ' Aa^2' )
        out.append( ( compare.measured( f'Kihara 1990, X-ray, {t}K (Ueq)' ),
                      t, u ) )
    return out

def files():
    # (label, file, line style) of the data files.
    return ( ( 'old file (NCrystal 4.4.6)', matutils.subdir( 'input' ) / fn,
               '--' ),
             ( 'delivered file (old VDOS)', matutils.subdir( 'results' ) / fn,
               '-' ),
             ( 'proposed (alpha-quartz curves)', matutils.subdir( 'output' )
               / fn_alpha, ':' ) )

def dyn():
    # (label, file) of the VDOS curves compared in the msd and thermo plots.
    out = matutils.subdir( 'output' )
    return ( ( OLD, matutils.subdir( 'input' ) / fn ),
             ( NEW, out / fn_alpha ),
             ( ALT1, out / fn.replace( '.ncmat', '_phonondb.ncmat' ) ),
             ( ALT2, out / fn.replace( '.ncmat', '_mp.ncmat' ) ) )

def structures( temp ):
    inp = matutils.subdir( 'input' )
    cifs = ( ( 'COD 9005025 (Kihara 1990, X-ray, 848K)',
               inp / 'cod_9005025.cif', None ),
             ( 'COD 9005029 (Kihara 1990, 891K)', inp / 'cod_9005029.cif',
               None ),
             ( 'COD 9005033 (Kihara 1990, 1078K)', inp / 'cod_9005033.cif',
               None ),
             ( 'COD 1011200 (Wyckoff 1926)', inp / 'cod_1011200.cif', None ),
             ( 'mp-6922 (relaxed)', inp / 'mp-6922.cif', None ) )
    return review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                              'old file (Wyckoff 1926)', cifs, temp )

def vdos():
    out = matutils.subdir( 'output' )
    c = {}
    for key in ( 'alpha', 'phonondb', 'mp' ):
        E, g = review.read_curves( out / f'vdos_{key}.txt' )
        c[key] = { e : ( E, g[e] ) for e in elements }
    review.plot_vdos( [
        ( OLD, { e : compare.full_vdos( matutils.subdir( 'input' ) / fn, e )
                 for e in elements } ),
        ( NEW, c['alpha'] ), ( ALT1, c['phonondb'] ), ( ALT2, c['mp'] ) ],
                      produce.fractions, 0.17 )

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

def cartesian( u ):
    # The tensor of uij (CIF convention) in Cartesian axes, in the cell of
    # the data file.
    c = produce.cell
    A = compare.lattice( NC.createInfo( str( matutils.subdir( 'results' )
                                             / fn ) ) )
    assert abs( np.linalg.norm( A[:, 2] ) - c['c'] ) < 1e-9
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    return A @ N @ tensor( u ) @ N @ A.T

def msd_at( f, t ):
    info = NC.createInfo( f'{f};temp={t}K' )
    return { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }

def file_uij( f, el, t ):
    # The uij of the site of element el as NCrystal makes them at
    # temperature t: the shape of the file scaled to the msd of the element.
    u = next( s[4] for s in produce.site_list() if s[0] == el )
    cell = ( *( produce.cell[k] for k in ( 'a', 'b', 'c', 'alpha', 'beta',
                                           'gamma' ) ), )
    return np.asarray( u ) * msd_at( f, t )[el] / review.ueq( cell, u )

def kihara_ueq():
    # {T: {element: Ueq}} of Kihara 1990, the tensors checked to be
    # positive definite.
    out = {}
    for t, _, ( a, c ), usi, uo in kihara:
        cell = ( a, a, c, 90, 90, 120 )
        for u in ( usi, uo ):
            assert np.linalg.eigvalsh( tensor( u ) ).min() > 0
        out[t] = { 'Si' : review.ueq( cell, usi ), 'O' : review.ueq( cell,
                                                                    uo ) }
    return out

def thermo_numbers():
    # Cv/Cp-1 and the change of the phonon energies implied by the entropy
    # (dlnE, positive where the measured entropy is lower), per data file,
    # at the temperatures of NIST-JANAF above the alpha-beta transition (per
    # mol of atoms).
    T, cp, S = compare.janaf( janaf_table, tmin = 848, tmax = 1300 )
    return list( T ), [ ( compare.cv_file( f, T ) / ( cp / 3 ) - 1,
                          ( compare.entropy_file( f, T ) - S / 3 )
                          / ( 3 * compare.R ) )
                        for _, f in candidates() ]

def candidates():
    return ( ( fn, matutils.subdir( 'results' ) / fn ),
             ( 'alpha-quartz', matutils.subdir( 'output' ) / fn_alpha ) )

def validation():
    T, ( ( c, s ), ( ca, sa ) ) = thermo_numbers()
    at = { t : T.index( t ) for t in ( 900, 1000, 1100, 1300 ) }
    f, fa = ( f for _, f in candidates() )
    k = kihara_ueq()
    m = { t : msd_at( f, t ) for t in k }
    ma = { t : msd_at( fa, t ) for t in k }
    rel = lambda x, y: f'{100 * ( x / y - 1 ):+.0f}%' # noqa: E731
    reason = (
        'VDOS curves of alpha-quartz, calculated with Phonopy from the'
        ' PBEsol phonon calculation of mp-7000 in phonondb, as harmonic'
        ' calculations of beta-quartz have many unstable modes. The'
        ' entropy of NIST-JANAF implies phonon energies within'
        f' {pct( max( abs( sa[:at[1100] + 1] ) ) )} of its own from 900 to'
        f' 1100 K ({fn}: {spct( s[at[900]] )} to {spct( s[at[1100]] )}).'
        ' Its mean squared displacements at 848 K,'
        f' {ma[848]["Si"]:.4f} (Si) and {ma[848]["O"]:.4f} Aa^2 (O), are'
        f' {rel( ma[848]["Si"], k[848]["Si"] )} and'
        f' {rel( ma[848]["O"], k[848]["O"] )} from the Ueq measured by'
        f' Kihara 1990 ({fn}: {rel( m[848]["Si"], k[848]["Si"] )} and'
        f' {rel( m[848]["O"], k[848]["O"] )}): the large anharmonic motion'
        ' of O in beta-quartz is not in either.' )
    cp_comment = (
        'NIST-JANAF table O-037 (quartz, an evaluation of calorimetry),'
        ' above the transition from alpha-quartz at 847 K. The harmonic Cv'
        f' of {fn} is {spct( c[at[900]] )} and {spct( c[at[1300]] )} from Cp'
        f' at 900 and 1300 K, that of the alpha-quartz curves'
        f' {spct( ca[at[900]] )} and {spct( ca[at[1300]] )}. No heat'
        ' capacities of beta-quartz below 900 K are among the data used.' )
    s_comment = (
        'NIST-JANAF table O-037 (quartz). The entropy implies phonon'
        f' energies {spct( s[at[900]] )}, {spct( s[at[1100]] )} and'
        f' {spct( s[at[1300]] )} from those of {fn} at 900, 1100 and 1300'
        f' K, and {spct( sa[at[900]] )}, {spct( sa[at[1100]] )} and'
        f' {spct( sa[at[1300]] )} from those of the alpha-quartz curves.' )
    def msd_comment( el ):
        return (
            f'Ueq of {el} from the anisotropic displacements of Kihara 1990'
            ' (X-ray diffraction on a single crystal, uncertainties not in'
            ' the CIF): ' + ', '.join( f'{k[t][el]:.4f}' for t in k )
            + ' Aa^2 at ' + ', '.join( f'{t}' for t in k ) + f' K. {fn}'
            ' gives ' + ', '.join( f'{m[t][el]:.4f}' for t in k )
            + ' Aa^2 (' + ', '.join( rel( m[t][el], k[t][el] ) for t in k )
            + '), the alpha-quartz curves ' + ', '.join(
                f'{ma[t][el]:.4f}' for t in k ) + ' Aa^2 (' + ', '.join(
                rel( ma[t][el], k[t][el] ) for t in k ) + ').' )
    comps = { 'Si' : ( 'U11', 'U22', 'U33', 'U12' ),
              'O' : ( 'U11', 'U22', 'U33', 'U12', 'U23' ) }
    idx = { n : i for i, n in enumerate( ( 'U11', 'U22', 'U33', 'U12',
                                           'U13', 'U23' ) ) }
    def uij_comment( el ):
        u = { t : us[elements.index( el )] for t, _, _, *us in kihara }
        uf = file_uij( f, el, 848 )
        an = lambda x: matutils.anisotropy( # noqa: E731
            np.linalg.eigvalsh( cartesian( x ) ) )
        cs = comps[el]
        zero = [ n for n in idx if n not in cs ]
        return ( 'Kihara 1990 (X-ray diffraction on a single crystal at'
                 f' {", ".join( str( t ) for t in u )} K, uncertainties not'
                 ' in the CIF). The curves have the shape of the uij of'
                 f' {el} in {fn}, those of Kihara 1990 at 848 K, scaled to'
                 ' the mean squared displacement of its phonon spectrum. At'
                 f' 848 K they give {", ".join( cs )} of ' + ', '.join(
                     f'{uf[idx[n]]:.4f}' for n in cs ) + ' Aa^2, measured '
                 + ', '.join( f'{u[848][idx[n]]:.4f}' for n in cs )
                 + f' Aa^2 ({" and ".join( zero )} = 0 by symmetry): the'
                 f' shapes are the same, with anisotropy {an( uf ):.2f}'
                 ' (largest minus smallest principal value, over their'
                 ' mean), and the size differs as the mean squared'
                 ' displacement.' )
    plots_msd = ''.join( f'''\
[[plot]]
kind = "msd"
title = "displacements of {el}"
cfg = [""]
comment = {q( msd_comment( el ) )}
xmin = 848
xmax = 1300

[[plot.data]]
literature = "kihara1990_betaquartz_{el.lower()}"
element = "{el}"

''' for el in elements )
    plots_uij = ''.join( f'''\
[[plot]]
kind = "uij"
title = "anisotropic displacements of {el}"
cfg = [""]
comment = {q( uij_comment( el ) )}
xmin = 848
xmax = 1300
max_shown = {2 * len( comps[el] )}
max_shown_reason = {q( 'A curve and a measured series for each of the'
                       f' {len( comps[el] )} components that are not zero'
                       ' by symmetry.' )}

[[plot.data]]
literature = "kihara1990_betaquartz_uij_{el.lower()}"

''' for el in elements )
    return f'''\
# Validation of {fn} against the heat capacity and
# entropy of NIST-JANAF and the displacements of Si and O from X-ray
# diffraction on a single crystal.

[[datafile]]
file = "{fn_alpha}"
label = "alpha-quartz phonons, phonondb (PBEsol)"
reason = {q( reason )}
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = {q( cp_comment )}
xmin = 848
xmax = 1300

[[plot.data]]
literature = "janaf_o037_betaquartz"
divide_by = 3
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = {q( s_comment )}
xmin = 848
xmax = 1300

[[plot.data]]
literature = "janaf_o037_betaquartz_entropy"
divide_by = 3
gamma = [0, 0]

{plots_msd}{plots_uij}[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = {q( 'No measured phonon spectrum of beta-quartz is among'
                     ' the data used.' )}
'''

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def datalib():
    # Files for ncrystal-datalib: validation plots, the data of NIST-JANAF
    # and Kihara 1990, and the data file with the VDOS curves of
    # alpha-quartz.
    compare.export_validation( fn, validation() )
    compare.export_datafile( fn_alpha )
    jref = ref( [ 'M.W.Chase' ], 'NIST-JANAF Thermochemical Tables, Fourth'
                ' Edition, table O-037 (silicon oxide, quartz)', 'Journal of'
                ' Physical and Chemical Reference Data, Monograph 9 (1998)',
                1998, '10.18434/T42S31' )
    T, cp, S = compare.janaf( janaf_table, tmin = 848, tmax = 1300 )
    origin = ( ' of beta-quartz per mol of SiO2, from 900 to 1300 K, from'
               ' table O-037 of NIST-JANAF (quartz, beta above 847 K, stable'
               ' to about 1079 K and metastable above). An evaluation of'
               ' calorimetry, so shown as calculated.' )
    compare.export_literature(
        'janaf_o037_betaquartz', jref, 'Heat capacity Cp' + origin,
        'heat_capacity', [ { 'temperatures_K' : T.tolist(),
                             'cp_J_per_K_mol' : cp.tolist() } ],
        calculated = True )
    compare.export_literature(
        'janaf_o037_betaquartz_entropy', jref, 'Entropy' + origin,
        'entropy', [ { 'temperatures_K' : T.tolist(),
                       's_J_per_K_mol' : S.tolist() } ], calculated = True )
    kref = ref( [ 'K.Kihara' ], 'An X-ray study of the temperature'
                ' dependence of the quartz structure', 'European Journal of'
                ' Mineralogy 2 (1990) 63-77', 1990, '10.1127/ejm/2/1/0063' )
    how = ( ' from the refinements of X-ray diffraction on a single crystal'
            ' at 848, 891 and 1078 K, as given in COD entries 9005025,'
            ' 9005029 and 9005033 (without uncertainties).' )
    pos = { s[0] : [ round( x % 1, 4 ) for x in s[1:4] ]
            for s in produce.site_list() }
    temps = [ float( t ) for t, *_ in kihara ]
    ku = kihara_ueq()
    idx = { n : i for i, n in enumerate( ( 'U11', 'U22', 'U33', 'U12',
                                           'U13', 'U23' ) ) }
    for i, ( el, cs ) in enumerate( ( ( 'Si', ( 'U11', 'U22', 'U33',
                                               'U12' ) ),
                                      ( 'O', ( 'U11', 'U22', 'U33', 'U12',
                                               'U23' ) ) ) ):
        e = el.lower()
        compare.export_literature(
            f'kihara1990_betaquartz_{e}', kref, 'Mean squared displacement'
            f' (Ueq, from the anisotropic displacements) of {el} in'
            ' beta-quartz' + how, 'msd',
            [ { 'temperatures_K' : temps,
                'msd_AA2' : [ round( ku[t][el], 5 ) for t, *_ in kihara ] } ] )
        zero = [ n for n in idx if n not in cs ]
        compare.export_literature(
            f'kihara1990_betaquartz_uij_{e}', kref, 'Anisotropic'
            f' displacements {", ".join( cs )} of {el} in beta-quartz'
            f' ({" and ".join( zero )} = 0 by symmetry), in the setting of'
            ' the publication (P6_222),' + how, 'uij',
            [ { 'site' : el, 'position' : pos[el], 'component' : n,
                'temperatures_K' : temps,
                'uij_AA2' : [ r[3 + i][idx[n]] for r in kihara ] }
              for n in cs ] )

def main():
    s = structures( 848 )
    review.print_distances( s, ( ( 'Si', 'O', 4 ), ) )
    review.plot_structures( s, 2, name, 848 )
    review.check_uij( matutils.subdir( 'results' ) / fn, produce.site_list(),
                      produce.hall, lambda el, u: [ *u[:5], -u[5] ]
                      if el == 'O' else u, 'U23 of O negated' )
    vdos()
    review.plot_thermo( dyn(), 'O-037', 3, 1300,
                        ( 900, 1000, 1100, 1300 ), tmin = 848 )
    review.plot_msd( dyn(), elements, measured(), tmax = 1300 )
    review.plot_xs( [ ( lbl, f, ls ) for lbl, f, ls in files() ],
                    ( 848, 1000 ) )
    datalib()
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements, 848 )
    review.phonopy_summary( ( 'phonondb', 'mp', 'alpha' ) )

if __name__ == '__main__':
    main()
