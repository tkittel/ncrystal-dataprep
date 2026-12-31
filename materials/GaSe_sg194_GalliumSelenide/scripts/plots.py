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


# Plots for the README: Bragg cross sections of the structures compared
# (with the epsilon polytype, and without uij), distances, total cross
# sections of the data file of NCrystal 4.4.6 and of the proposed one, VDOS
# curves, msd against the measured Beq, and heat capacity and entropy
# against Tyurin et al. 2014. Also a check of the uij with independent
# structure factors, and the validation data for ncrystal-datalib (for the
# proposed file output/GaSe_sg194_GalliumSelenide.ncmat).

import json

import NCrystal as NC
import numpy as np
import produce
from produce import fn

from ncdataprep import compare, matutils, review

OLD = compare.old( 'NCrystal 4.4.6, Ga and Se swapped' )
NEW = compare.proposed( 'phonondb mp-1943 (PBEsol), phonopy' )
OCL = compare.candidate( 'phonondb mp-1943 (PBEsol), OCLIMAX' )
proposed = matutils.subdir( 'output' ) / fn
oclimax = matutils.subdir( 'output' ) / produce.fn_oclimax
JANDL = compare.candidate( 'Born-von Karman, Jandl et al. 1976' )
jandl = matutils.subdir( 'output' ) / produce.fn_jandl

# A. V. Tyurin, K. S. Gavrichev, A. V. Khoroshilov and V. P. Zlomanov,
# Inorganic Materials 50 (2014) 233, table on p. 235: smoothed Cp and S
# (J/(K mol GaSe)) of epsilon-GaSe, below 300K from the adiabatic
# calorimetry of Tyurin et al. 2004, above from their DSC. Taken from the
# text layer of the PDF (pdftotext), checked against the page image. Checks:
# second differences of Cp smooth (largest step from the linear interpolation of
# neighbours 0.2 J/(K mol), at 60K, where the step size changes), H(298.15K)
# from Cp within 0.03% of the table, Phi = S - H/T within 0.07% in every row.
tyurin_T = ( 15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 110, 120,
             130, 140, 150, 160, 170, 180, 190, 200, 210, 220, 230, 240, 250,
             260, 270, 280, 290, 298.15, 300, 310, 320, 330, 340, 360, 380,
             400, 420, 440, 460, 480, 500, 520, 540, 560, 580, 600, 620, 640,
             660, 700 )
tyurin_cp = ( 1.208, 3.100, 5.122, 7.236, 9.403, 11.58, 13.74, 15.84, 19.74,
              23.24, 26.37, 29.16, 31.63, 33.81, 35.71, 37.36, 38.79, 40.01,
              41.06, 41.96, 42.72, 43.39, 43.97, 44.49, 44.97, 45.42, 45.82,
              46.20, 46.55, 46.87, 47.18, 47.46, 47.69, 47.73, 47.99, 48.25,
              48.50, 48.74, 49.25, 49.80, 50.40, 51.09, 51.86, 52.67, 53.50,
              54.33, 55.12, 55.86, 56.56, 57.23, 57.89, 58.56, 59.27, 60.03,
              61.77 )
tyurin_S = ( 0.3608, 0.9638, 1.871, 2.990, 4.268, 5.666, 7.156, 8.713, 11.95,
             15.26, 18.57, 21.84, 25.05, 28.17, 31.19, 34.12, 36.94, 39.66,
             42.27, 44.79, 47.21, 49.54, 51.78, 53.94, 56.02, 58.03, 59.97,
             61.85, 63.67, 65.43, 67.14, 68.80, 70.12, 70.41, 71.98, 73.51,
             75.00, 76.45, 79.25, 81.93, 84.50, 86.97, 89.37, 91.69, 93.95,
             96.15, 98.30, 100.4, 102.4, 104.4, 106.4, 108.3, 110.2, 112.0,
             115.6 )

def files():
    # (label, file, line style) of the data files.
    return ( ( OLD, matutils.subdir( 'input' ) / fn, '--' ),
             ( NEW, proposed, '-' ) )

def dyn():
    # (label, file) of the VDOS candidates.
    return ( ( OCL, oclimax ), ( NEW, proposed ), ( JANDL, jandl ) )

def epsilon( dynamics ):
    # The epsilon polytype built from the layers of the file (produce.py).
    c = NC.NCMATComposer()
    c.set_cellsg( **produce.cell, spacegroup = 187 )
    c.set_atomsites( produce.epsilon_sites() )
    c.transfer_dyninfo_objects( dynamics, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def without_uij( dynamics ):
    c = NC.NCMATComposer()
    c.set_cellsg( **produce.cell, spacegroup = 194 )
    c.set_atomsites( [ s[:4] for s in produce.site_list() ] )
    c.transfer_dyninfo_objects( dynamics, strict = True )
    return NC.directLoad( c.create_ncmat(), 'temp=293.15K;comp=bragg' )

def structures():
    inp = matutils.subdir( 'input' )
    cifs = ( ( 'COD 9008968 (Wyckoff 1963)', inp / 'cod_9008968.cif', None ),
             ( 'COD 1530863 (Tatarinova 1956)', inp / 'cod_1530863.cif',
               None ),
             ( 'mp-1943 (relaxed)', inp / 'mp-1943.cif', None ),
             ( 'epsilon, COD 2105478 (Cenzual 1991)',
               inp / 'cod_2105478.cif', None ) )
    s = review.structures( proposed, inp / fn, OLD, cifs )
    dynamics = s[0][1].info
    return [ ( compare.proposed( 'Benazeth 1988' ), *s[0][1:] ),
             ( 'proposed without uij', without_uij( dynamics ), '-.' ),
             *s[1:],
             ( 'epsilon from the layers of Benazeth 1988', epsilon( dynamics ),
               '--' ) ]

def f2( structs ):
    # Squared structure factors (barn) of the first reflexions at 293.15K.
    for lbl, m, _ in structs:
        hkl = { tuple( int( x ) for x in h.hkl_label ) : h.f2
                for h in m.info.hklObjects() }
        print( f'F^2 of {lbl}: ' + ', '.join(
            f'{"".join( str( i ) for i in k )} {hkl.get( k, 0.0 ):.2f}'
            for k in ( ( 0, 0, 2 ), ( 0, 0, 4 ), ( 0, 0, 6 ), ( 0, 0, 8 ),
                       ( 1, 0, 0 ), ( 1, 0, 1 ), ( 1, 0, 3 ) ) ) )

def check_uij():
    # Structure factors of the proposed file against an independent sum over
    # the listed sites and uij (P6_3/mmc, spglib hall number 488), also with
    # U11 and U33 exchanged.
    review.check_uij( proposed, produce.site_list(), 488,
                      lambda _, u: [ u[2], u[2], u[0], u[2] / 2, 0, 0 ],
                      'U11 and U33 exchanged' )

def ratios():
    # Total cross section of the proposed file over that of NCrystal 4.4.6,
    # and the longest Bragg edges.
    wl = np.array( [ 1.0, 2.0, 4.0, 5.0, 6.0, 8.0, 10.0 ] )
    for t in ( 293.15, 20 ):
        for what, xs in ( ( 'total', compare.total_xs ),
                          ( 'scattering', lambda m, w: m.scatter.xsect(
                              wl = w ) ) ):
            old, new = ( xs( NC.load( f'{f};temp={t}K' ), wl )
                         for _, f, _ in files() )
            print( f'{what} cross section, proposed / NCrystal 4.4.6 at '
                   f'{t:g}K: ' + ', '.join(
                       f'{w:g}Aa {r:.3f}' for w, r
                       in zip( wl, new / old, strict = True ) ) )
    for lbl, f, _ in files():
        info = NC.createInfo( f )
        print( f'{lbl}: density {info.density:.4f} g/cm3, Bragg edges '
               + ', '.join( f'{h.hkl_label} {2 * h.d:.3f}'
                            for h in list( info.hklObjects() )[:4] ) + ' Aa' )

def bragg_dw():
    # Bragg cross sections of the two VDOS candidates (with the same
    # structure) at 293.15K: the effect of their different msd.
    wl = np.linspace( 0.5, 16.5, 1601 )
    a, b = ( NC.load( f'{f};temp=293.15K;comp=bragg' ).scatter.xsect( wl = wl )
             for _, f in dyn()[:2] )
    k = b > 0
    print( 'Bragg cross section, OCLIMAX / phonopy curves - 1: mean '
           f'{np.mean( a[k] / b[k] - 1 ):+.3f}, at 1Aa '
           f'{np.interp( 1.0, wl, a / b - 1 ):+.3f}, 2Aa '
           f'{np.interp( 2.0, wl, a / b - 1 ):+.3f}' )

def msd():
    m = { lbl : review.msd_at( f, 293.15 ) for lbl, f in dyn() }
    for el, b in produce.measured_msd().items():
        print( f'{el}: msd at 293.15K ' + ', '.join(
            f'{lbl} {v[el]:.5f} ({v[el] / b:.3f})' for lbl, v in m.items() )
            + f', Beq of Benazeth et al. {b:.5f} Aa^2' )
    review.plot_msd( list( dyn() ), ( 'Ga', 'Se' ), [
        ( compare.measured( 'Benazeth 1988, Beq (X-ray)' ), 293,
          produce.measured_msd() ) ], tmax = 700 )

def thermo():
    T = np.array( tyurin_T )
    dev = compare.plot_thermo( list( dyn() ), T, np.array( tyurin_cp ) / 2,
                               np.array( tyurin_S ) / 2,
                               compare.measured( 'Tyurin 2014 (epsilon)' ),
                               700 )
    for lbl, ( dc, ds ) in dev.items():
        print( f'{lbl}: Cv/Cp-1 and phonon energies from entropy at',
               ', '.join( f'{t:g}K {c:+.3f} {100 * s:+.1f}%' for t, c, s
                          in zip( T, dc, ds, strict = True )
                          if t in ( 15, 20, 30, 50, 70, 100, 150, 200,
                                    298.15, 500 ) ) )

def theta0():
    # Debye temperature at 0K of the curves (per element), against 187K of
    # the model of Jandl et al. on their own cell (p. 690).
    for lbl, f in dyn():
        print( f'{lbl}: theta0 ' + ', '.join(
            f'{el} {compare.theta0( *compare.full_vdos( f, el ) ):.1f}K'
            for el in ( 'Ga', 'Se' ) ) )

def jandl_sound():
    # Debye temperature at 0K of the sound velocities of the model of Jandl
    # et al. (slopes at |q| = 0.003/Aa, 3000 random directions) and the
    # velocities (m/s) along c.
    a, c = produce.cell['a'], produce.cell['c']
    lat = np.array( [ [ a, 0, 0 ], [ -a / 2, a * np.sqrt( 3 ) / 2, 0 ],
                      [ 0, 0, c ] ] )
    m, terms = produce.jandl_terms()
    d = np.random.default_rng( 1 ).normal( size = ( 3000, 3 ) )
    d /= np.linalg.norm( d, axis = 1 )[:, None]
    d[0] = ( 0, 0, 1 )
    k = 0.003
    v = np.array( [ np.sort( produce.jandl_modes(
        lat @ ( k * u ) / ( 2 * np.pi ), m, terms )[0] )[:3]
                    * produce.MEV * 1e3 / produce.HBAR / ( k * 1e10 )
                    for u in d ] )
    n = 8 / ( abs( np.linalg.det( lat ) ) * 1e-30 )
    th = ( produce.HBAR / 1.380649e-23 * ( 6 * np.pi**2 * n )**( 1 / 3 )
           * np.mean( v**-3.0 )**( -1 / 3 ) )
    print( f'{JANDL}: Debye temperature at 0K of the sound velocities'
           f' {th:.1f}K, velocities along c ' + ' '.join(
               f'{x:.0f}' for x in v[0] ) + ' m/s' )

def vdos():
    curves = [ ( lbl, { el : compare.full_vdos( f, el )
                        for el in ( 'Ga', 'Se' ) } ) for lbl, f in dyn() ]
    review.plot_vdos( curves, { 'Ga' : 0.5, 'Se' : 0.5 }, 0.04 )

def phonopy_summary():
    d = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json'
                      ).read_text() )
    print( f'phonondb: mesh {d["mesh"]}, {d["n_imaginary"]} imaginary '
           f'frequencies, 2018 files against NIMS: {d["phonondb_2018"]}' )
    for e, v in d['elements'].items():
        print( f'phonondb (phonopy), {e}: msd at 293K {v["msd"]:.5f} Aa^2' )
    for lbl, st in d['sites'].items():
        ax = [ v['U'] for v in st['axes'] ]
        print( f'phonondb, {lbl}: uij {[ round( x, 5 ) for x in st["uij"] ]},'
               f' anisotropy {matutils.anisotropy( ax ):.3f}' )

def ref( authors, title, publication, year, doi ):
    return { 'authors' : authors, 'title' : title, 'publication' : publication,
             'year' : year, 'doi' : doi }

def datalib():
    bref = ref( [ 'S.Benazeth', 'Nguyen-Huy Dung', 'M.Guittard',
                  'P.Laruelle' ], 'Affinement sur monocristal de la structure'
                ' du polytype 2H du seleniure de gallium GaSe forme beta',
                'Acta Crystallographica C44 (1988) 234-236', 1988,
                '10.1107/S0108270187010102' )
    for el, ( _, b ) in produce.benazeth.items():
        compare.export_literature(
            f'benazeth1988_gase_{el.lower()}', bref,
            f'Equivalent isotropic displacement Beq of {el} in beta-GaSe at'
            ' 293 K, from Table 1 of the publication: single crystal X-ray'
            ' diffraction (Mo Ka, 119 reflexions, R 0.057), corrected for'
            ' absorption and extinction, from anisotropic displacements which'
            ' are not printed. No uncertainty is given.',
            'debye_waller_b', [ { 'temperatures_K' : [ 293.0 ],
                                  'b_AA2' : [ b ] } ] )
    tref = ref( [ 'A.V.Tyurin', 'K.S.Gavrichev', 'A.V.Khoroshilov',
                  'V.P.Zlomanov' ], 'Heat capacity and thermodynamic'
                ' functions of GaSe from 300 to 700 K', 'Inorganic Materials'
                ' 50 (2014) 233', 2014, '10.1134/S0020168514030157' )
    note = ( ' of epsilon-GaSe per mol of GaSe, smoothed values of the table'
             ' of the publication (spline fit by the IVTANTERMO program):'
             ' below 300 K from adiabatic calorimetry (Tyurin et al., Russ.'
             ' J. Phys. Chem. 78 (2004) 1539), above from differential'
             ' scanning calorimetry (accuracy 3%). Smoothed values of'
             ' measurements, so shown as calculated.' )
    compare.export_literature(
        'tyurin2014_gase', tref, 'Heat capacity Cp' + note, 'heat_capacity',
        [ { 'temperatures_K' : list( tyurin_T ),
            'cp_J_per_K_mol' : list( tyurin_cp ) } ], calculated = True )
    compare.export_literature(
        'tyurin2014_gase_entropy', tref, 'Entropy S' + note, 'entropy',
        [ { 'temperatures_K' : list( tyurin_T ),
            's_J_per_K_mol' : list( tyurin_S ) } ], calculated = True )
    compare.export_validation( fn, validation )
    compare.export_datafile( produce.fn_oclimax )

validation = """\
[[datafile]]
file = "GaSe_sg194_GalliumSelenide_oclimax.ncmat"
label = "phonondb mp-1943 (PBEsol), OCLIMAX"
reason = "VDOS curves made by K. Ramic with OCLIMAX from the same phonondb \
calculation as those of GaSe_sg194_GalliumSelenide.ncmat (made with \
phonopy). Their first point (2.25 meV) is too high, and NCrystal extends \
them below it as E^2, so they have more weight at low energies: \
displacements at 293 K 1.29 (Ga) and 1.31 (Se) times the measured ones \
(GaSe_sg194_GalliumSelenide.ncmat: 1.10 and 1.12), so Bragg cross sections \
4.5% lower at 2 Aa and 12% lower at 1 Aa, and a heat capacity 31% above the \
measured one at 20 K (GaSe_sg194_GalliumSelenide.ncmat: 23%)."
extra = true

[[plot]]
kind = "heat_capacity"
title = "heat capacity"
cfg = [""]
comment = "Smoothed heat capacity of epsilon-GaSe (Tyurin et al. 2014, \
adiabatic calorimetry below 300 K), whose layers are those of beta-GaSe, \
stacked otherwise. A harmonic Cv can not exceed the measured Cp, but that of \
GaSe_sg194_GalliumSelenide.ncmat does below about 200 K, by 23% at 20 K, 6% \
at 50 K and 3% at 100 K: its lowest phonon energies are somewhat too low. \
The curves made with OCLIMAX (on request) are further above (31%, 8% and \
3.5%)."
xmin = 10
xmax = 700

[[plot.data]]
literature = "tyurin2014_gase"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "entropy"
title = "entropy"
cfg = [""]
comment = "Entropy of epsilon-GaSe evaluated by Tyurin et al. 2014 from their \
heat capacity. GaSe_sg194_GalliumSelenide.ncmat is 3.3% above it at \
298 K, as if its phonon energies were 5% too low on average, the curves made \
with OCLIMAX (on request) 4.4%. Above 400 K the measured heat capacity, by \
calorimetry with 3% accuracy, rises well above the harmonic one."
xmin = 10
xmax = 700

[[plot.data]]
literature = "tyurin2014_gase_entropy"
divide_by = 2
gamma = [0, 0]

[[plot]]
kind = "msd"
title = "displacements"
cfg = [""]
comment = "Beq of Ga and Se at 293 K from single crystal X-ray diffraction \
(Benazeth et al. 1988), which errors of the absorption correction may have \
lowered. GaSe_sg194_GalliumSelenide.ncmat gives 1.10 (Ga) and 1.12 (Se) \
times these values, so Bragg intensities 1% too low at d = 2 Aa and 5% at \
1 Aa, if the measured values are right. The curves made with OCLIMAX (on \
request) give 1.29 and 1.31 times them (4% and 14% too low)."
xmin = 5
xmax = 400

[[plot.data]]
literature = "benazeth1988_gase_ga"
element = "Ga"

[[plot.data]]
literature = "benazeth1988_gase_se"
element = "Se"

[[plot]]
kind = "vdos"
title = "phonon spectrum"
cfg = [""]
no_data_reason = "No measured phonon spectrum of GaSe was found, only \
phonon energies at the zone centre and along some directions (dispersion)."
"""

def main():
    s = structures()
    review.print_distances( s, ( ( 'Ga', 'Ga', 1 ), ( 'Ga', 'Se', 3 ),
                                 ( 'Se', 'Se', 1 ) ) )
    review.plot_structures( s, 0, 'GaSe', wl = np.linspace( 0.5, 16.5,
                                                            1601 ) )
    f2( s )
    check_uij()
    review.plot_xs( list( files() ), ( 293.15, 20 ), wl = np.linspace(
        0.3, 10.0, 486 ) )
    ratios()
    bragg_dw()
    vdos()
    msd()
    thermo()
    theta0()
    jandl_sound()
    review.summary( list( dyn() ), ( 'Ga', 'Se' ) )
    phonopy_summary()
    datalib()

if __name__ == '__main__':
    main()
