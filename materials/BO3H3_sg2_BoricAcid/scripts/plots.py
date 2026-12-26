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
# distances, the VDOS curves, heat capacity and entropy against the
# calorimetry of Johnston and Kerr (1950), msd against the measured
# displacements (mean, in the layers and normal to them), and total cross
# sections of the data file of NCrystal 4.4.6 and of the proposed one. Also
# a check of the uij with independent structure factors, the effect of the
# msd on Bragg cross sections, and the validation data for
# ncrystal-datalib.

import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils, plots, review

name = 'B(OH)3'
elements = ( 'H', 'O', 'B' )
OLD = compare.old( 'Bezerra da Silva 2018 (PBE+TS, digitised)' )
CRAVEN = 'Craven 1966, neutron, D3BO3 (D as H)'

def measured():
    # (label, temperature, {element: (Ueq, in the layers, normal)}).
    inp = matutils.subdir( 'input' )
    return ( ( compare.measured( 'Wu 2022, X-ray, 100K' ), 100,
               produce.directions( inp / 'wu2022_100K.cif', 2 ) ),
             ( compare.measured( 'Gajhede 1986, X-ray, 105K' ), 105,
               produce.directions( inp / 'cod_9007675.cif', 2 ) ),
             ( compare.measured( 'COD 7134159, X-ray, 167(90)K' ), 167,
               produce.directions( inp / 'cod_7134159.cif', 0 ) ),
             ( compare.measured( CRAVEN ), 293, produce.measured_msd() ),
             ( compare.measured( 'Wu 2022, X-ray, 296K' ), 296,
               produce.directions( inp / 'wu2022_296K.cif', 2 ) ) )

def johnston():
    # Johnston and Kerr 1950: (T, Cp) of Table I and (T, Cp, S) of Table
    # II, in J/(K mol) of B(OH)3 (they take 1 cal = 4.1833 international
    # joules, 4.184 J within 0.01%).
    inp = matutils.subdir( 'input' )
    t1, t2 = ( np.loadtxt( [ ln for ln in ( inp / f'johnston1950_table{n}.csv'
                                            ).read_text().splitlines()
                             if not ln.startswith( '#' ) ][1:],
                           delimiter = ',' ) for n in ( 1, 2 ) )
    return ( ( t1[:, 0], 4.184 * t1[:, 2] ),
             ( t2[:, 0], *( 4.184 * t2[:, 1:].T ) ) )

def files():
    # (label, file, line style) of the data files.
    return ( ( compare.old( '105K structure' ),
               matutils.subdir( 'input' ) / fn, '--' ),
             ( compare.proposed( 'room temperature structure' ),
               matutils.subdir( 'results' ) / fn, '-' ) )

def gajhede():
    # Text of COD 9007675 with the Uiso of O1 fixed: 0.123 for 0.0123 (its
    # uij give Ueq 0.0128, see UPSTREAM_ERRORS.md).
    t = ( matutils.subdir( 'input' ) / 'cod_9007675.cif' ).read_text()
    old = 'O1 0.42559 0.30116 0.26361 0.12300'
    assert t.count( old ) == 1
    return t.replace( old, old[:-7] + '0.01230' )

def structures():
    inp = matutils.subdir( 'input' )
    cifs = ( ( 'COD 9014010 (Zachariasen 1934)', inp / 'cod_9014010.cif',
               None ),
             ( 'COD 9007675 (Gajhede 1986, 105K, O1 Uiso fixed)', gajhede(),
               None ),
             ( 'COD 7134159 (X-ray, 167(90)K)', inp / 'cod_7134159.cif', None ),
             ( 'mp-23791 (relaxed)', inp / 'mp-23791.cif', None ) )
    s = review.structures( matutils.subdir( 'results' ) / fn, inp / fn,
                           compare.old( 'Gajhede 1986, 105K' ), cifs )
    return [ ( compare.proposed( 'Zachariasen 1954, Craven 1966' ),
               *s[0][1:] ),
             *s[1:] ]

def plot_directions( meas, tmax = 450 ):
    # msd of the VDOS curves in the layers and normal to them (scaled by the uij
    # measured shapes, as NCrystal does), against the measured ones,
    # with the in-plane U of Zachariasen 1954 (B = 2.37 Aa^2 for B and O, at
    # room temperature).
    plt = plots.plt()
    T = np.linspace( 5, tmax, 60 )
    old = [ review.msd_at( matutils.subdir( 'input' ) / fn, t ) for t in T ]
    shape = { e : ( v[1] / v[0], v[2] / v[0] )
              for e, v in produce.measured_msd().items() }
    zach = ( compare.measured( 'Zachariasen 1954, X-ray, in the layers' ),
             293, dict.fromkeys( 'BO', ( 0, 2.37 / ( 8 * np.pi**2 ), 0 ) ) )
    fig, axs = plt.subplots( 2, 3, figsize = ( 6.4, 5.6 ),
                             layout = 'constrained', sharex = True )
    seen = set()
    for r, d in enumerate( ( 'in the layers', 'normal to the layers' ) ):
        for k, e in enumerate( elements ):
            ax = axs[r][k]
            last = r == 0 and k == 0
            ax.plot( T, [ m[e] * shape[e][r] for m in old ],
                     label = OLD if last else None,
                     **compare.style( OLD ) )
            for ( lbl, t, u ), mk in zip( ( *meas, zach ), 'odv^<s',
                                          strict = True ):
                if e in u and u[e][r + 1]:
                    ax.plot( [ t ], [ u[e][r + 1] ], mk, ms = 5, mfc = 'none',
                             color = 'k', label = None if lbl in seen
                             else lbl )
                    seen.add( lbl )
            ax.set_title( f'{e}, {d}', loc = 'left', fontsize = 8 )
            ax.set_xlim( 0, tmax )
            ax.set_ylim( 0, None )
            if r:
                ax.set_xlabel( 'Temperature [K]' )
        axs[r][0].set_ylabel( 'msd [Aa^2]' )
    fig.legend( loc = 'outside lower center', ncols = 2, frameon = False,
                fontsize = 6 )
    plots.save( fig, 'msd_layers.svg' )

def ratios( meas ):
    # File VDOS msd over measured msd, per element and direction.
    for lbl, t, u in meas:
        m = review.msd_at( matutils.subdir( 'input' ) / fn, t )
        sh = produce.measured_msd()
        print( f'VDOS curves / {lbl.removeprefix( "MEASURED: " )} at {t}K: '
               + ', '.join(
                   f'{e} ' + ' '.join(
                       f'{m[e] * s / v:.2f}' for s, v in zip(
                           ( 1, sh[e][1] / sh[e][0], sh[e][2] / sh[e][0] ),
                           u[e], strict = True ) )
                   for e in elements if e in u ) + ' (mean, in, normal)' )

def xs_ratios():
    # Total cross section per atom of the proposed file over that of
    # NCrystal 4.4.6, and the macroscopic one.
    wl = np.array( [ 0.5, 1.0, 1.8, 4.0, 6.0, 8.0 ] )
    for t in ( 293.15, 20 ):
        old, new = ( compare.total_xs( review.load( f, '', t ), wl )
                     for _, f, _ in files() )
        print( f'total cross section per atom, proposed / NCrystal 4.4.6 at'
               f' {t:g}K: ' + ', '.join( f'{w:g}Aa {r:.3f}' for w, r
                                         in zip( wl, new / old,
                                                 strict = True ) ) )

def thermo():
    # Cv and entropy of the file against Johnston and Kerr (Table II), per
    # mol of atoms, with the deviations printed. Returns them at the
    # temperatures of Table II.
    _, ( T, cp, S ) = johnston()
    dyn = ( ( OLD, matutils.subdir( 'results' ) / fn ), )
    dev = compare.plot_thermo( dyn, T, cp / 7, S / 7,
                               'Johnston and Kerr 1950', 310 )
    dc, ds = dev[OLD]
    print( 'Cv/Cp-1 and phonon energies from entropy, against Johnston and'
           ' Kerr:', ', '.join( f'{t:g}K {c:+.3f} {100 * x:+.1f}%' for t, c, x
                               in zip( T, dc, ds, strict = True ) ) )
    return T, dc, ds

def bragg():
    # Bragg cross sections of the file over those with the msd of Craven and
    # Sabine (VDOS curves scaled in energy), and the layer reflection.
    wl = np.array( [ 1.0, 2.0, 3.0, 4.0, 6.0 ] )
    r = produce.bragg_factors( wl )
    print( 'Bragg cross section at 293K, file over msd of Craven and'
           ' Sabine: ' + ', '.join( f'{w:g}Aa {x:.2f}' for w, x
                                    in zip( wl, r, strict = True ) ) )
    mm = produce.measured_msd()
    c, s = produce.scaled_curves( { e : v[0] for e, v in mm.items() } )
    print( 'energy scale factors for the msd of Craven and Sabine:',
           { e : round( float( v ), 3 ) for e, v in s.items() } )
    f2 = [ { round( h.d, 4 ) : h.f2 for h in review.with_curves(
        produce.composer( '' ), x ).load( 'temp=293K;comp=bragg'
                                          ).info.hklObjects() }
           for x in ( produce.old(), c ) ]
    d = max( f2[0], key = lambda k: f2[0][k] if k > 3 else 0 )
    print( f'strongest reflection above 3Aa (d {d}Aa): F^2 file over msd of'
           f' Craven and Sabine {f2[0][d] / f2[1][d]:.2f}' )
    return r

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title,
             'publication' : publication, 'year' : year, 'doi' : doi }

def export_ueq( ident, reference, what, T, u, elements, **kw ):
    # Ueq per element (u: {element: (Ueq, ..)} for each temperature of T) as
    # literature data, one data set per element: ident_<element>.
    for e in elements:
        name = { 'B' : 'boron', 'O' : 'oxygen',
                 'H' : 'deuterium (for hydrogen)' }[e]
        compare.export_literature(
            f'{ident}_{e.lower()}', reference,
            f'Equivalent isotropic displacement Ueq of {name} in boric acid,'
            f' mean over its sites, {what}', 'msd',
            [ { 'temperatures_K' : [ float( t ) for t in T ],
                'msd_AA2' : [ round( float( x[e][0] ), 4 ) for x in u ] } ],
            **kw )

def datalib( meas, thermo_dev, br ):
    wu = ref( [ 'Z.Wu', 'J.C.Roldao', 'F.Rauch', 'A.Friedrich', 'M.Ferger',
                'F.Wuerthner', 'J.Gierschner', 'T.B.Marder' ],
              'Pure Boric Acid Does Not Show Room-Temperature Phosphorescence'
              ' (RTP)', 'Angewandte Chemie International Edition 61 (2022)'
              ' e202200599', 2022, '10.1002/anie.202200599' )
    craven = ref( [ 'B.M.Craven', 'T.M.Sabine' ], 'A neutron diffraction'
                  ' study of orthoboric acid D3 11BO3', 'Acta Crystallographica'
                  ' 20 (1966) 214-219', 1966, '10.1107/S0365110X66000446' )
    gajhede = ref( [ 'M.Gajhede', 'S.Larsen', 'S.Rettrup' ], 'Electron density'
                   ' of orthoboric acid determined by X-ray diffraction at 105'
                   ' K and ab initio calculations', 'Acta Crystallographica'
                   ' B42 (1986) 545-552', 1986, '10.1107/S0108768186097720' )
    das = ref( [ 'S.Das', 'K.Yadava', 'C.M.Reddy', 'S.Saha' ], 'Boric acid'
               ' as supramolecular graphite', 'Chemical Communications 61'
               ' (2025) 17649-17652', 2025, '10.1039/d4cc05586a' )
    jk = ref( [ 'H.L.Johnston', 'E.C.Kerr' ], 'Low Temperature Heat'
              ' Capacities of Inorganic Solids. I. The Heat Capacity of Boric'
              ' Acid from 16 to 296 K. Description of The Ohio State'
              ' University Solid Calorimeters', 'Journal of the American'
              ' Chemical Society 72 (1950) 4733-4738', 1950,
              '10.1021/ja01166a107' )
    u = { lbl.removeprefix( 'MEASURED: ' ) : v for lbl, _, v in meas }
    export_ueq( 'craven1966_bo3h3', craven, 'from the anisotropic'
                ' displacements of Table 3 of the publication, single crystal'
                ' neutron diffraction on D3 11BO3 (93% D), temperature not'
                ' stated (presumably room temperature), R 0.13, no extinction'
                ' correction.', [ 293 ], [ u[CRAVEN] ], 'BOH' )
    export_ueq( 'wu2022_bo3h3', wu, 'from the anisotropic displacements of'
                ' the CIF files of the supporting information, single crystal'
                ' X-ray diffraction at 100 K (Cu Ka, R 0.043) and 296 K (Mo'
                ' Ka, R 0.047), H riding, no extinction correction.',
                [ 100, 296 ], [ u['Wu 2022, X-ray, 100K'],
                                u['Wu 2022, X-ray, 296K'] ], 'BO',
                terms = 'CC-BY-4.0',
                stated_at = 'https://doi.org/10.1002/anie.202200599' )
    export_ueq( 'gajhede1986_bo3h3', gajhede, 'from the anisotropic'
                ' displacements of COD 9007675, single crystal X-ray'
                ' diffraction at 105 K (multipole refinement).', [ 105 ],
                [ u['Gajhede 1986, X-ray, 105K'] ], 'BO', terms = 'CC0-1.0',
                stated_at = 'https://www.crystallography.net/cod/' )
    export_ueq( 'cod7134159_bo3h3', das, 'from the anisotropic'
                ' displacements of COD 7134159, single crystal X-ray'
                ' diffraction, temperature given as 167(90) K (its volume is'
                ' that of the structure at 105 K).', [ 167 ],
                [ u['COD 7134159, X-ray, 167(90)K'] ], 'BO',
                terms = 'CC0-1.0',
                stated_at = 'https://www.crystallography.net/cod/' )
    ( T1, cp1 ), ( T2, _, S2 ) = johnston()
    cal = ( ' converted from cal/(K mol) with 1 cal = 4.184 J (the publication'
            ' takes 1 cal = 4.1833 international joules, the same within'
            ' 0.01%)' )
    compare.export_literature(
        'johnston1950_bo3h3', jk, 'Heat capacity of crystalline boric acid'
        ' (recrystallised, 0.7992 mol) per mol of B(OH)3, measured by'
        ' calorimetry, from Table I of the publication,' + cal + '. The point'
        ' at 217.01 K is 3% above its neighbours, as printed.',
        'heat_capacity', [ { 'temperatures_K' : T1, 'cp_J_per_K_mol' : [
            float( f'{x:.4g}' ) for x in cp1 ] } ] )
    compare.export_literature(
        'johnston1950_bo3h3_entropy', jk, 'Entropy of crystalline boric acid'
        ' per mol of B(OH)3, from the heat capacities measured by calorimetry'
        ' (Debye T^3 law below 17 K, 0.18 cal/(K mol) of the 21.21 cal/(K mol)'
        ' at 298.16 K), from Table II of the publication,' + cal + '. Without'
        ' a disorder entropy of the hydrogen bonds (0.69 cal/(K mol) if frozen'
        ' in, discussed in the publication).', 'entropy',
        [ { 'temperatures_K' : T2, 's_J_per_K_mol' : [
            float( f'{x:.4g}' ) for x in S2 ] } ] )
    rel = {}
    for lbl, t, v in meas:
        m = review.msd_at( matutils.subdir( 'results' ) / fn, t )
        rel[lbl.removeprefix( 'MEASURED: ' )] = {
            e : m[e] / v[e][0] for e in v }
    def rr( k, els = 'BO' ):
        r = [ f'{rel[k][e]:.2f} ({e})' for e in els ]
        return ', '.join( r[:-1] ) + ' and ' + r[-1]
    T, dc, ds = thermo_dev
    at = { t : ( c, x ) for t, c, x in zip( T, dc, ds, strict = True ) }
    data = ''.join( f"""
[[plot.data]]
literature = "{ident}_{e.lower()}"
element = "{e}"{note}{extra}
""" for ident, els, note, extra in (
        ( 'craven1966_bo3h3', 'BOH', '', '' ),
        ( 'wu2022_bo3h3', 'BO', '', '' ),
        ( 'gajhede1986_bo3h3', 'BO', '', '' ),
        ( 'cod7134159_bo3h3', 'BO', '', '\nextra = true' ) )
        for e in els )
    data = data.replace( 'literature = "craven1966_bo3h3_h"\nelement = "H"',
                         'literature = "craven1966_bo3h3_h"\nelement = "H"'
                         '\nnote = "D in D3BO3"' )
    compare.export_validation( fn, f"""\
[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Ueq of B, O and D (for H) from the neutron study of Craven and \
Sabine 1966 (D3 11BO3, room temperature), and of B and O from X-ray studies \
at 100 and 296 K (Wu et al. 2022) and at 105 K (Gajhede et al. 1986, COD \
9007675). The phonon spectra of {fn} give {rr( CRAVEN, 'BOH' )} of Craven and \
Sabine, {rr( 'Wu 2022, X-ray, 296K' )} of Wu et al. at 296 K, \
{rr( 'Wu 2022, X-ray, 100K' )} of Wu et al. at 100 K, and \
{rr( 'Gajhede 1986, X-ray, 105K' )} of Gajhede et al. at 105 K: they were \
calculated at a cell 6.5% smaller, and the modes normal to the layers are too \
stiff. The two studies near 100 K differ by a factor 1.7. With the msd of \
Craven and Sabine, Bragg cross sections at 293 K would be {br[0]:.1f} times \
lower at 1 Aa and {br[2]:.2f} times at 3 Aa. All atoms move 2.4 to 3.2 times \
more normal to the layers than in them (uij of the file, those of D for H). \
On request: COD 7134159 (X-ray, given as 167(90) K, with the volume of the \
structure at 105 K)."
max_shown = 8
max_shown_reason = "Four studies of B and O at 100 to 296 K: their spread \
is part of the case."
xmin = 5
xmax = 400
{data}
[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Calorimetry of Johnston and Kerr 1950, 16.7 to 301 K. The harmonic \
heat capacity of {fn} is {-100 * at[100][0]:.0f}% below it at 100 K, \
{-100 * at[200][0]:.0f}% at 200 K and {-100 * at[298.16][0]:.0f}% at 298 K. \
Part of this is the difference of Cp and Cv, large in boric acid (volume \
expansion 2.6e-4/K near room temperature, Lonappan 1955), so the heat \
capacity is a weaker test than the displacements. Johnston and Kerr see a \
broad excess from about 20 to 150 K, which they relate to disorder of the \
hydrogen bonds."
xmin = 10
xmax = 310

[[plot.data]]
literature = "johnston1950_bo3h3"
divide_by = 7
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Entropy from the calorimetry of Johnston and Kerr 1950, 17 to \
300 K. The entropy of {fn} is below it at all temperatures: the measured \
entropy implies phonon energies {-100 * at[100][1]:.0f}% (100 K) to \
{-100 * at[298.16][1]:.0f}% (298 K) lower than those of {fn}."
xmin = 10
xmax = 310

[[plot.data]]
literature = "johnston1950_bo3h3_entropy"
divide_by = 7
gamma = [0, 0]

[[plot]]
kind = "vdos"
title = "phonon spectra"
cfg = [""]
no_data_reason = "No measured phonon spectrum per element of boric acid \
was found: the inelastic neutron spectrum measured on TOSCA (Parker, STFC \
eData 2015) weighs the modes by their neutron cross sections, mostly H."
""" )

def main():
    s = structures()
    review.print_distances( s, ( ( 'B', 'O', 3 ), ( 'O', 'H', 1 ) ) )
    review.plot_structures( s, 0, name )
    review.check_uij( matutils.subdir( 'results' ) / fn, produce.site_list(),
                      produce.hall, lambda _, u: [ u[2], u[1], u[0], u[5],
                                                   u[4], u[3] ],
                      'U11 and U33 swapped' )
    review.plot_vdos( [ ( OLD, { e : compare.full_vdos(
        matutils.subdir( 'input' ) / fn, e ) for e in elements } ) ],
                      produce.fractions, 0.4 )
    dyn = ( ( OLD, matutils.subdir( 'input' ) / fn ), )
    th = thermo()
    meas = measured()
    review.plot_msd( dyn, elements, [ ( lbl, t, { e : v[0] for e, v
                                                  in u.items() } )
                                      for lbl, t, u in meas ], tmax = 450 )
    plot_directions( meas )
    ratios( meas )
    review.plot_xs( list( files() ), ( 293.15, 20 ) )
    xs_ratios()
    review.summary( [ ( lbl, f ) for lbl, f, _ in files() ], elements )
    datalib( meas, th, bragg() )

if __name__ == '__main__':
    main()
