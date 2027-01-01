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


# Writes results/GaSe_sg194_GalliumSelenide.ncmat: the structure of the
# single crystal study of Benazeth et al. (1988, 293K), with Ga and Se on the
# sites where all studies of the structure put them, shapes of the
# displacements (uij) from phonondb (scripts/phonons.py), and the VDOS curves
# of the data file of NCrystal 4.4.6 (made with OCLIMAX from phonondb).
# Proposed is output/GaSe_sg194_GalliumSelenide.ncmat, the same with VDOS
# curves made with phonopy from the same calculation, closer than the curves
# made with OCLIMAX to the measured displacements and heat capacity. No
# candidate agrees with the measured heat capacity, and the choice against
# the Born-von Karman model of Jandl et al. 1976 (output/, jandl_curves) is
# open (README.md). The curves made with OCLIMAX are also written as
# output/GaSe_sg194_GalliumSelenide_oclimax.ncmat, for the validation page.

import csv
import itertools
import json

import numpy as np

from ncdataprep import matutils, review

fn = 'GaSe_sg194_GalliumSelenide.ncmat'
fn_oclimax = 'GaSe_sg194_GalliumSelenide_oclimax.ncmat'
fn_jandl = 'GaSe_sg194_GalliumSelenide_bvk_jandl1976.ncmat'
spacegroup = 194
# S. Benazeth, Nguyen-Huy Dung, M. Guittard and P. Laruelle, Acta Cryst. C 44
# (1988) 234: cell (abstract), positions and Beq (Aa^2) on 4f (Table 1).
cell = { 'a' : 3.750, 'b' : 3.750, 'c' : 15.995, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
benazeth = { 'Ga' : ( 0.1736, 1.04 ), 'Se' : ( 0.60151, 0.97 ) }

structure = """
Gallium selenide (beta-GaSe, hexagonal, SG-194 / P6_3/mmc)

Crystals of the epsilon polytype of GaSe decompose at 1194K into a melt
and gamma-GaSe [3]. The layers of GaSe (Se-Ga-Ga-Se) stack in several
polytypes, of which the beta polytype (2H) is described. Most grown
crystals are reported to be of the epsilon polytype (P-6m2), with the same
layers stacked otherwise.
With the layers of this file, the Bragg cross sections of epsilon differ
from those of this file by {eps} on average from 0.5 to 16.5Aa at 293K,
but many of its peaks are several times stronger or weaker (e.g. 13 against
53 barn at d=3.25Aa, 45 against 4 at d=3.18Aa), so this file does not
describe the diffraction peaks of epsilon crystals.

Structure converted from:

   "Affinement sur monocristal de la structure du polytype 2H du
    seleniure de gallium GaSe forme beta"
   Benazeth, S., Nguyen-Huy Dung, Guittard, M. and Laruelle, P.
   [Acta Crystallographica C 44, 1988]
   DOI: https://dx.doi.org/10.1107/S0108270187010102

Single crystal X-ray diffraction at 293K: Ga at z={zga} and Se at
z={zse} (Ga-Ga {gaga}Aa, Ga-Se {gase}Aa within a layer).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008968.html
   https://www.materialsproject.org/materials/mp-1943

The second is relaxed by DFT, with c 3.3% larger. Entry 1530863 of the
Crystallography Open Database (Tatarinova, Auleitner and Pinsker 1956,
electron diffraction) has Ga and Se swapped (Se-Se pairs at 2.32Aa).
"""

vdos_phonopy = """
The VDOS curves were calculated with phonopy [1] from the PBEsol phonon
calculation of mp-1943 in phonondb [2]. The mean squared displacements they
give at 293K (Ga {mga}, Se {mse}Aa^2) are {rga} (Ga) and {rse} (Se) times
those of the Beq measured by Benazeth et al. (Ga {bga}, Se {bse}Aa^2),
which X-ray absorption may have lowered. So Bragg intensities are {dw1}
too low at d=2Aa and {dw2} at d=1Aa, if the measured values are right. Their
heat capacity is above the one measured by Tyurin et al. [4] (epsilon
polytype) below 200K, by 23% at 20K and 6% at 50K, which a harmonic heat
capacity can not be: the lowest phonon energies are too low. Their Debye
temperature at 0K is 166 to 173K, against about 216K from the measured
heat capacity at 15 and 20K. The sound velocities along c of the
calculation (960 and 1708m/s) are a third below those of the Born-von
Karman model of Jandl et al. [5], fitted to the measured dispersion (1455
and 2502m/s): the layers are bound too weakly (PBEsol, c 2.3% above the
measured one, one cell along c in the supercell).
"""

vdos_oclimax = """
The VDOS curves were calculated by K. Ramic (ESS Spallation Physics group)
with OCLIMAX [5] from the phonopy [1] files of phonondb [2]. Above their
first point (2.25meV) they agree with the phonon density of states of
phonondb, but that point is too high and NCrystal extends the curves below
it as E^2. So the mean squared displacements they give at 293K (Ga {mga},
Se {mse}Aa^2) are about 18% above those of phonopy on the same force
constants, and {rga} (Ga) and {rse} (Se) times those of the Beq measured
by Benazeth et al. (Ga {bga}, Se {bse}Aa^2), which X-ray absorption may
have lowered. So Bragg intensities are {dw1} too low at d=2Aa and {dw2} at
d=1Aa, if the measured values are right. Their heat capacity is above the
one measured by Tyurin et al. [4] (epsilon polytype) below 200K, by 31% at
20K and 8% at 50K.
"""

refs = """
The shapes of the anisotropic displacements (uij) were calculated with
phonopy [1] for 293K from the calculation of [2]: Ga and Se move about
1.5 and 1.7 times more along c than normal to it. Only the shapes are
used, the magnitudes of the displacements follow from the VDOS curves. The
shape of Se depends on the model: the Born-von Karman model of Jandl et al.
{jref} gives 1.6 (Ga) and 1.0 (Se). They change Bragg cross sections by 0.3% on
average.

References:
 [1]: Togo, A. and Tanaka, I., "First principles phonon calculations in
      materials science", Scripta Materialia 108 (2015) 1,
      https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: phonondb of A. Togo, PBEsol calculation of GaSe (mp-1943), version
      of 2018-04-17, with the same force constants as:
     https://mdr.nims.go.jp/datasets/34b3f880-e8f4-4236-9073-ad313db19812
 [3]: Kosyakov, A. V., Nekrylov, I. N., Brezhnev, N. Yu., Malygina, E. N.
      and Zavrazhnov, A. Yu., "T-x diagram of the Ga-Se system from 48.0
      to 61.5 mol% Se by thermal analysis" (in Russian), Kondensirovannye
      Sredy i Mezhfaznye Granitsy 21 (2019) 519,
      https://doi.org/10.17308/kcmf.2019.21/2363
 [4]: Tyurin, A. V., Gavrichev, K. S., Khoroshilov, A. V. and Zlomanov, V.
      P., "Heat capacity and thermodynamic functions of GaSe from 300 to
      700 K", Inorganic Materials 50 (2014) 233,
      https://doi.org/10.1134/S0020168514030157 (smoothed values, below
      300K from adiabatic calorimetry of the same group, 2004)
{oclimax}"""

vdos_jandl = """
The VDOS curves were calculated from the axially symmetric Born-von Karman
model of Jandl et al. [5] (five bonds, force constants of Table II fitted to
the dispersion measured at 100K on a crystal of mostly the epsilon
polytype), applied to the bonds of this structure (mesh of {mesh} wave
vectors, finer near q=0). The mean squared displacements they give at 293K
(Ga {mga}, Se {mse}Aa^2) are {rga} (Ga) and {rse} (Se) times those of the
Beq measured by Benazeth et al. (Ga {bga}, Se {bse}Aa^2), and Bragg
intensities differ from those of the measured values by {dwr1} at d=2Aa and
{dwr2} at d=1Aa. Their heat capacity is below the one measured by Tyurin et
al. [4] (epsilon polytype) by up to 21% from 20 to 50K, and their entropy at
298.15K 3.5% below. Their Debye temperature at 0K (212 to 221K) agrees with
the about 216K from the measured heat capacity at 15 and 20K.
"""

ref_jandl = """\
 [{n}]: Jandl, S., Brebner, J. L. and Powell, B. M., "Lattice dynamics of
      GaSe", Physical Review B 13 (1976) 686,
      https://doi.org/10.1103/PhysRevB.13.686
"""

ref_oclimax = """\
 [5]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
"""

def uij():
    # uij (CIF convention) of the sites at 293K from phonondb, with the
    # symmetry of the sites (3m: U11=U22=2*U12, U13=U23=0) imposed.
    s = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json'
                      ).read_text() )['sites']
    res = {}
    for el in benazeth:
        u = s[el]['uij']
        u11, u33 = float( f'{u[0]:.4g}' ), float( f'{u[2]:.4g}' )
        res[el] = [ u11, u11, u33, u11 / 2, 0, 0 ]
    return res

def site_list():
    u = uij()
    return [ ( el, 1 / 3, 2 / 3, z, u[el] )
             for el, ( z, _ ) in benazeth.items() ]

def measured_msd():
    # msd (Aa^2) of the Beq of Benazeth et al.
    return { el : b / ( 8 * np.pi**2 ) for el, ( _, b ) in benazeth.items() }

def old():
    return review.old_curves( matutils.subdir( 'input' ) / fn )

def phonopy_curves():
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / 'vdos_phonondb.txt', tuple( benazeth ) )

def composer( text ):
    return review.composer( text, cell, spacegroup, site_list() )

def epsilon_sites():
    # The epsilon polytype (P-6m2, two layers per cell) built from the layer
    # of this file: Ga at +-dg and Se at +-ds from the centre of a layer.
    dg = 0.25 - benazeth['Ga'][0]
    ds = 0.75 - benazeth['Se'][0]
    # (one site per pair, the other at -z)
    return [ ( 'Ga', 0, 0, dg ), ( 'Se', 2 / 3, 1 / 3, ds ),
             ( 'Ga', 1 / 3, 2 / 3, 0.5 - dg ), ( 'Se', 0, 0, 0.5 - ds ) ]

def epsilon_difference( curves ):
    # Mean |difference| of the Bragg cross sections (0.5 to 16.5Aa, 293.15K)
    # of epsilon (epsilon_sites, same cell, isotropic) and of this file.
    import NCrystal as NC
    wl = np.linspace( 0.5, 16.5, 4001 )
    beta = review.with_curves( composer( '' ), curves ).load(
        'temp=293.15K;comp=bragg' )
    c = NC.NCMATComposer()
    c.set_cellsg( **cell, spacegroup = 187 )
    c.set_atomsites( epsilon_sites() )
    c = review.with_curves( c, curves )
    eps = c.load( 'temp=293.15K;comp=bragg' )
    a, b = beta.scatter.xsect( wl = wl ), eps.scatter.xsect( wl = wl )
    return float( np.abs( b - a ).mean() / a.mean() )

def text( vdos, curves ):
    m = review.msd( review.with_curves( composer( '' ), curves ) )
    b = measured_msd()
    c = cell['c']
    zga, zse = benazeth['Ga'][0], benazeth['Se'][0]
    gaga = ( 0.5 - 2 * zga ) * c
    gase = np.hypot( cell['a'] / np.sqrt( 3 ), ( zga - zse + 0.5 ) * c )
    excess = np.mean( [ float( m[el] ) - b[el] for el in b ] )

    def dw( d ):
        # Bragg intensities too low at d by exp(-Q^2 excess of the msd).
        return f'{1 - np.exp( -excess * ( 2 * np.pi / d )**2 ):.0%}'

    return ( structure.format( eps = f'{epsilon_difference( curves ):.0%}',
                               zga = zga, zse = zse, gaga = f'{gaga:.3f}',
                               gase = f'{gase:.3f}' )
             + vdos.format( mga = m['Ga'], mse = m['Se'],
                            rga = f'{float( m["Ga"] ) / b["Ga"]:.2f}',
                            rse = f'{float( m["Se"] ) / b["Se"]:.2f}',
                            bga = f'{b["Ga"]:.4f}', bse = f'{b["Se"]:.4f}',
                            dw1 = dw( 2.0 ), dw2 = dw( 1.0 ),
                            dwr1 = f'{-float( dw( 2.0 )[:-1] ):+.0f}%',
                            dwr2 = f'{-float( dw( 1.0 )[:-1] ):+.0f}%',
                            mesh = '30x30x8' )
             + refs.format(
                 jref = '[6]' if 'OCLIMAX' in vdos else '[5]',
                 oclimax = ref_oclimax + ref_jandl.format( n = 6 )
                 if 'OCLIMAX' in vdos else ref_jandl.format( n = 5 ) ) )

def jandl_tables():
    # Bonds (pair of elements, length in Aa) and force constants A and B
    # (N/m) of Tables I and II of Jandl et al. 1976, by bond number.
    def rows( f ):
        lines = ( matutils.subdir( 'input' ) / f ).read_text().splitlines()
        return list( csv.DictReader( x for x in lines
                                     if not x.startswith( '#' ) ) )
    bonds = { r['bond'] : ( set( r['pair'].split( '-' ) ), float( r['r_A'] ) )
              for r in rows( 'jandl1976_table1.csv' ) }
    return { k : ( *bonds[r['bond']], float( r['A_N_per_m'] ),
                   float( r['B_N_per_m'] ) )
             for k, r in ( ( r['bond'], r ) for r in rows(
                 'jandl1976_table2.csv' ) ) }

def jandl_atoms():
    # Elements and fractional positions of the 4 Ga and 4 Se of the cell.
    return [ ( el, np.array( p ) % 1 ) for el, ( z, _ ) in benazeth.items()
             for p in ( ( 1 / 3, 2 / 3, z ), ( 2 / 3, 1 / 3, z + 0.5 ),
                        ( 2 / 3, 1 / 3, -z ), ( 1 / 3, 2 / 3, 0.5 - z ) ) ]

def jandl_pairs():
    # (i, j, lattice vector, bond vector in Aa, bond number) of the bonds of
    # Table I in this structure: pairs of the elements of a bond within 0.15
    # Aa of its length. Se-Se pairs within a layer (3.75Aa, not in the
    # model) are left out: bond 3 joins adjacent layers.
    a, c = cell['a'], cell['c']
    lat = np.array( [ [ a, 0, 0 ], [ -a / 2, a * np.sqrt( 3 ) / 2, 0 ],
                      [ 0, 0, c ] ] )
    atoms = jandl_atoms()
    fc = jandl_tables()
    res = []
    for ( i, ( ei, pi ) ), ( j, ( ej, pj ) ) in itertools.product(
            enumerate( atoms ), repeat = 2 ):
        for R in itertools.product( range( -2, 3 ), repeat = 3 ):
            d = ( pj + np.array( R ) - pi ) @ lat
            r = np.linalg.norm( d )
            for k, ( els, r0, _, _ ) in fc.items():
                if ( { ei, ej } == els and ( ei == ej ) == ( len( els ) == 1 )
                     and abs( r - r0 ) < 0.15
                     and not ( k == '3' and abs( d[2] ) < 0.5 ) ):
                    res.append( ( i, j, np.array( R ), d, k ) )
    return res

AMU, HBAR, MEV = 1.66053906660e-27, 1.054571817e-34, 1.602176634e-22

def jandl_terms():
    # Masses (u) of the 8 atoms and the terms (i, j, position of j relative
    # to i in lattice units, force constant matrix in N/m) of the model.
    import NCrystal as NC
    atoms = jandl_atoms()
    m = np.array( [ NC.atomDB( el ).averageMassAMU() for el, _ in atoms ] )
    fc = jandl_tables()
    terms = []
    for i, j, R, d, k in jandl_pairs():
        u = d / np.linalg.norm( d )
        A, B = fc[k][2], fc[k][3]
        phi = -( ( A - B ) * np.outer( u, u ) + B * np.eye( 3 ) )
        terms.append( ( i, j, R + atoms[j][1] - atoms[i][1], phi ) )
    return m, terms

def jandl_modes( q, m, terms ):
    # Mode energies (eV) and eigenvectors at q (reciprocal lattice units),
    # one wave vector or an array of them.
    q = np.asarray( q, dtype = float )
    Q = q.reshape( -1, 3 )
    D = np.zeros( ( len( Q ), 24, 24 ), complex )
    for i, j, dr, phi in terms:
        D[:, 3*i:3*i+3, 3*j:3*j+3] += phi * ( np.exp(
            2j * np.pi * Q @ dr ) / np.sqrt( m[i] * m[j] ) )[:, None, None]
        D[:, 3*i:3*i+3, 3*i:3*i+3] -= phi / m[i]
    w2, v = np.linalg.eigh( D )
    E = np.sqrt( np.abs( w2 ) / AMU ) * HBAR / MEV * 1e-3
    return ( E, v ) if q.ndim > 1 else ( E[0], v[0] )

def jandl_mesh( n = ( 30, 30, 8 ) ):
    # Mode energies (eV), and the weights of Ga and Se in each mode times
    # that of its wave vector, on a shifted mesh of n wave vectors. The
    # smallest box of its cells about q=0 that holds all modes below a
    # fortieth of the highest energy (the first bins of jandl_curves) is
    # sampled again, at least 32 times finer from q=0 to its faces on each
    # axis (else only a few wave vectors fall in those bins).
    atoms = jandl_atoms()
    m, terms = jandl_terms()
    rows = { el : [ 3 * a + x for a, ( e, _ ) in enumerate( atoms )
                    if e == el for x in range( 3 ) ] for el in benazeth }
    n = np.array( n )

    def grid( k ):
        # Centres of a mesh of k cells in [-0.5, 0.5).
        return np.stack( np.meshgrid( *( ( np.arange( x ) + 0.5 ) / x - 0.5
                                         for x in k ), indexing = 'ij' ),
                         -1 ).reshape( -1, 3 )

    def modes( F ):
        E, w = [], { el : [] for el in rows }
        for i in range( 0, len( F ), 20000 ):
            e, v = jandl_modes( F[i:i+20000], m, terms )
            E.append( e )
            for el, r in rows.items():
                w[el].append( ( np.abs( v[:, r] )**2 ).sum( axis = 1 ) )
        return np.concatenate( E ), { el : np.concatenate( x )
                                      for el, x in w.items() }

    F = grid( n )
    E, w = modes( F )
    # Cells from q=0 to each cell along each axis (1 next to q=0).
    c = np.round( np.abs( F ) * n + 0.5 )
    h = c[E.min( axis = 1 ) < E.max() / 40].max( axis = 0 )
    r = np.ceil( 32 / h ).astype( int )
    low = np.all( c <= h, axis = 1 )
    Es, ws = modes( ( F[low][:, None] + grid( r ) / n ).reshape( -1, 3 ) )
    wq = np.concatenate( ( np.ones( ( ~low ).sum() ),
                           np.full( len( Es ), 1 / r.prod() ) ) )[:, None]
    return np.concatenate( ( E[~low], Es ) ), {
        el : np.concatenate( ( w[el][~low], ws[el] ) ) * wq for el in rows }

def jandl_curves( npts = 200 ):
    # VDOS curves of the model: histograms with bins of Emax/npts, without
    # the first (NCrystal extends the curves as E^2 below the first point,
    # so that point is the value of E^2 at the centre of its bin, 27/28 of
    # the mean over the bin).
    E, w = jandl_mesh()
    de = E.max() * ( 1 + 1e-9 ) / npts
    edges = np.arange( 0.0, E.max() + de, de )
    x = 0.5 * ( edges[1:] + edges[:-1] )
    res = {}
    for el, we in w.items():
        h, _ = np.histogram( E, edges, weights = we )
        h[1] *= 27 / 28
        res[el] = ( tuple( x[1:] ), list( h[1:] / h[1:].max() ) )
    return res

def main():
    comp = review.with_curves( composer( text( vdos_oclimax, old() ) ),
                               old() )
    matutils.write_ncmat( comp, fn )
    matutils.write_ncmat( comp, fn_oclimax, where = 'output' )
    cur = phonopy_curves()
    matutils.write_ncmat( review.with_curves(
        composer( text( vdos_phonopy, cur ) ), cur ), fn, where = 'output' )
    cur = jandl_curves()
    matutils.write_ncmat( review.with_curves(
        composer( text( vdos_jandl, cur ) ), cur ), fn_jandl,
                          where = 'output' )

if __name__ == '__main__':
    main()
