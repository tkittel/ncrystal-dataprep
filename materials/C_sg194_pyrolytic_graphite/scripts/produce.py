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


# Writes C_sg194_pyrolytic_graphite.ncmat: structure of Trucano and Chen
# (1975, COD 9011577) and the shape of the displacements (uij) from the
# X-ray refinement at 293K of Chen, Trucano and Stewart (1977) as quoted by
# Chen and Trucano (1978). In results/ with the VDOS curve of the stdlib
# file (ENDF/B-VIII.0), in output/ with the proposed one, of the own DFPT
# (LDA). Also, in output/ and only for comparisons, files with the VDOS of
# the force model of Nicklow et al. (1972) and of the Materials Project
# (mp-48).

import csv
import json
import textwrap

import numpy as np
from phonons import sites

from ncdataprep import compare, matutils, review

fn = 'C_sg194_pyrolytic_graphite.ncmat'
hall = 488   # spglib, P6_3/mmc
cell = { 'a' : 2.464, 'b' : 2.464, 'c' : 6.711, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }

def chen():
    # Table 1 of Chen and Trucano (1978): rows (source, site) -> (U11, U33),
    # esd dropped.
    f = matutils.subdir( 'input' ) / 'chen1978_table1.csv'
    rows = csv.DictReader( line for line in f.read_text().splitlines()
                           if not line.startswith( '#' ) )
    return { ( r['source'], r['site'] ) : tuple(
        float( r[k].split( '(' )[0] ) for k in ( 'U11', 'U33' ) )
             for r in rows }

def uij_measured():
    # uij (CIF convention) of each site from the refinement with extinction
    # corrections, with the relations of the site symmetry (-6m2):
    # U22 = U11, U12 = U11/2, U13 = U23 = 0.
    t = chen()
    out = {}
    for s in sites:
        u11, u33 = t[( 'Chen 1977 with extinction', s )]
        out[s] = ( u11, u11, u33, u11 / 2, 0.0, 0.0 )
    return out

def anisotropy( u ):
    # Anisotropy (matutils.anisotropy) of uij in the cell of the file.
    A = review._lattice( cell )
    N = np.diag( np.linalg.norm( np.linalg.inv( A ), axis = 1 ) )
    U = np.array( [ [ u[0], u[3], u[4] ], [ u[3], u[1], u[5] ],
                    [ u[4], u[5], u[2] ] ] )
    return matutils.anisotropy( np.linalg.eigvalsh( A @ N @ U @ N @ A.T ) )

def site_list():
    # (element, x, y, z, uij) of the sites, uij checked against their
    # symmetry.
    u = uij_measured()
    out = []
    for s, p in sites.items():
        su = review.symmetrised_uij( u[s], p, cell, hall )
        assert np.allclose( su, u[s] ), ( s, su, u[s] )
        assert anisotropy( su ) > matutils.ANISO_THRESHOLD
        out.append( ( 'C', *p, su ) )
    return out

def curves( key, emin = 0.0005 ):
    # VDOS curve of C of output/vdos_<key>.txt as in a data file.
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / f'vdos_{key}.txt', [ 'C' ], emin = emin )

header = """
Graphite (C, hexagonal, SG-194 / P6_3/mmc)

Suitable for pyrolytic graphite and HOPG (e.g. monochromators, analysers
and filters, used as single crystals with large mosaicity) and, as a
powder, for polycrystalline graphite (e.g. nuclear graphite in reactors).
Real samples have stacking faults, turbostratic disorder and pores, which
are not modelled: pores in polycrystalline graphite add small angle
scattering at long wavelengths.

Structure converted from:

   "Structure of graphite by neutron diffraction"
   Trucano, P. and Chen, R. [Nature 258, 1975]
   DOI: https://dx.doi.org/10.1038/258136a0
   Crystallography Open Database entry 9011577
   https://www.crystallography.net/cod/9011577.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9000046.html
   https://www.crystallography.net/cod/9008569.html
   https://www.materialsproject.org/materials/mp-48

DYNAMICS
WRAP The anisotropic displacements (uij) have the shape of those of the
X-ray charge density refinement at 293K with extinction corrections of
Chen, Trucano and Stewart (Acta Cryst. A33 (1977) 823), as given by Chen
and Trucano [CHEN] (U11 {u11a} and {u11b}Aa^2, U33 {u33}Aa^2, anisotropy
{an:.1f}). Only the shape is used, the magnitudes follow from the VDOS curve.
The neutron refinement of the structure (Trucano and Chen) fixed U11.

WRAP In graphite U33/U11 rises with temperature ({r20:.1f} at 20K, {r300:.1f}
at 300K and {r1000:.1f} at 1000K with the force model of Nicklow et al.
[DISP], which follows their measured phonons along c and the bending
branch), while the file has one shape: at the same msd, its U33 is
{d20:.0%} too high at 20K and {d1000:.0%} too low at 1000K if the model is
right.

The magic comment below makes NCrystal treat single crystals of this
material as layered crystals, rotated around the c axis:
NCRYSTALMATCFG[lcaxis=0,0,1]

References:
REFERENCES"""

dyn_old = """\
WRAP The VDOS curve is that of the crystalline graphite of the ENDF/B-VIII.0
thermal scattering library [ENDF] (file tsl-crystalline-graphite.leapr).
Its harmonic heat capacity differs from the measured one [CP] by
{c100:+.1%} at 100K and {c300:+.1%} at 300K, but by {c20:+.0%} at 20K and
{c42:+.0%} at 42K, as its lowest phonons (interlayer and bending modes)
are too stiff. Its mean squared displacement
at 293K, {msd}Aa^2, is {dm:.0%} below the Ueq of [CHEN] ({ueq:.4f}Aa^2).
"""

dyn_new = """\
WRAP The VDOS curve was calculated for NCrystal with density functional
perturbation theory (DFPT) in {code} [QE], with the LDA functional, which
binds the layers (relaxed cell a={ra:.4f}Aa, c={rc:.4f}Aa), a PAW
pseudopotential made for LDA with the recipe of pslibrary 1.0.0 [PSL]
(60 Ry cutoff), a k-point mesh of {kgrid}, force constants from a q-point
grid of {qgrid}, and Phonopy [PHONOPY]. How it was done: [OWN]. Against
the phonons measured by Nicklow et al. [DISP]: interlayer shear modes
4% low at Gamma and 12% low at A, compression modes 5 to 7% low, in-plane
branches close, but the bending branch too low near Gamma (by 11 to 37% below
xi=0.1, 13% at the first point of the q-point grid, xi=1/12), which
raises the displacements along c. Its harmonic heat capacity differs
from the measured one [CP] by
{c20:+.0%} at 20K, {c30:+.0%} at 30K, {c60:+.0%} at 60K, {c100:+.1%} at
100K and {c300:+.1%} at 300K. Its mean squared displacement at 293K is
{msd}Aa^2 (Ueq of [CHEN]: {ueq:.4f}Aa^2).
"""

dyn_cand = """\
WRAP For comparisons only: VDOS curve {what}. Its harmonic heat capacity
differs from the measured one [CP] by {c20:+.0%} at 20K, {c42:+.0%} at
42K, {c100:+.1%} at 100K and {c300:+.1%} at 300K, and its mean squared
displacement at 293K is {msd}Aa^2 (Ueq of [CHEN]: {ueq:.4f}Aa^2).
"""

what = {
    'nicklow' : """\
of the fourth-neighbour force model of Nicklow et al. [DISP], fitted to
their phonon dispersion of pyrolytic graphite, calculated with Phonopy
[PHONOPY]""",
    'mp' : """\
calculated with Phonopy [PHONOPY] from the force constants of mp-48 of the
Materials Project [MP] (pheasy, c = 7.08Aa, without van der Waals
binding)""" }

references = {
    'CHEN' : """\
Chen, R. and Trucano, P., "Comparisons of atomic thermal motions for
graphite at 300 K based on X-ray, neutron, and phonon-spectrum data",
Acta Crystallographica A 34 (1978) 979,
https://doi.org/10.1107/S0567739478002004""",
    'DISP' : """\
Nicklow, R., Wakabayashi, N. and Smith, H. G., "Lattice dynamics of
pyrolytic graphite", Physical Review B 5 (1972) 4951,
https://doi.org/10.1103/PhysRevB.5.4951""",
    'CP' : """\
DeSorbo, W. and Tyler, W. W., "The specific heat of graphite from 13
to 300K", Journal of Chemical Physics 21 (1953) 1660,
https://doi.org/10.1063/1.1698640""",
    'ENDF' : """\
Brown, D. A. et al., "ENDF/B-VIII.0: The 8th major release of the
nuclear reaction data library", Nuclear Data Sheets 148 (2018) 1,
https://doi.org/10.1016/j.nds.2018.02.001""",
    'QE' : """\
Giannozzi, P. et al., "Advanced capabilities for materials modelling with
Quantum ESPRESSO", Journal of Physics: Condensed Matter 29 (2017) 465901,
https://doi.org/10.1088/1361-648X/aa8f79""",
    'PSL' : """\
Dal Corso, A., "Pseudopotentials periodic table: From H to Pu",
Computational Materials Science 95 (2014) 337,
https://doi.org/10.1016/j.commatsci.2014.07.043""",
    'PHONOPY' : """\
"First principles phonon calculations in materials science",
 Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)""",
    'OWN' : """\
Section "Own calculation" of the README of C_sg194_pyrolytic_graphite in
ncrystal-dataprep:
https://github.com/tkittel/ncrystal-dataprep/blob/HEAD/materials/C_sg194_pyrolytic_graphite/README.md#own-calculation""",
    'MP' : """\
Materials Project, phonons of C (mp-48):
https://www.materialsproject.org/materials/mp-48""" }

def text( dyn ):
    # Header with the dynamics text dyn, references numbered in the order
    # of their first citation.
    u = uij_measured()
    t = header.replace( 'DYNAMICS', dyn )
    keys = sorted( ( k for k in references if f'[{k}]' in t ),
                   key = lambda k: t.index( f'[{k}]' ) )
    refs = []
    for i, k in enumerate( keys, 1 ):
        t = t.replace( f'[{k}]', f'[{i}]' )
        lines = references[k].split( '\n' )
        refs += [ f' [{i}]: {lines[0]}',
                  *( f'      {x}' for x in lines[1:] ) ]
    return t.replace( 'REFERENCES', '\n'.join( refs ) ).replace(
        '{u11a}', f'{u["C1"][0]:.4f}' ).replace(
        '{u11b}', f'{u["C2"][0]:.4f}' ).replace(
        '{u33}', f'{u["C1"][2]:.4f}' ).replace(
        '{an:.1f}', f'{anisotropy( u["C1"] ):.1f}' ).format(
        **shape_numbers() )

def shape_numbers():
    # U33/U11 of the force model of Nicklow et al. at 20, 300 and 1000K, and
    # the relative error of U33 with the measured shape at the same Ueq at 20
    # and 1000K.
    m = review.phonopy_results( 'nicklow' )['msd_axes']
    T = m['temperatures']
    r = { t : m['C1']['U33'][T.index( t )] / m['C1']['U11'][T.index( t )]
          for t in ( 20, 300, 1000 ) }
    u = uij_measured()['C1']
    r0 = u[2] / u[0]
    def u33( x ):
        return 3 * x / ( 2 + x )
    return { 'r20' : r[20], 'r300' : r[300], 'r1000' : r[1000],
             'd20' : u33( r0 ) / u33( r[20] ) - 1,
             'd1000' : 1 - u33( r0 ) / u33( r[1000] ) }

def ueq():
    # Mean Ueq of the measured uij of the sites (Aa^2).
    return float( np.mean( [ review.ueq( tuple( cell.values() ), u )
                             for u in uij_measured().values() ] ) )

def desorbo():
    # Measured Cp of DeSorbo and Tyler (J/(K mol)), T (K), all points.
    f = matutils.subdir( 'input' ) / 'desorbo1953_table1.csv'
    d = np.array( [ [ float( x ) for x in line.split( ',' ) ]
                    for line in f.read_text().splitlines()
                    if line[:1].isdigit() ] )
    return d[:, 0], d[:, 2] * 4.184

# Electronic heat capacity, gamma T, J/(K^2 mol): Nicklow et al. (Fig. 10,
# 0.6e-5 cal/(K^2 mol)).
GAMMA = 0.6e-5 * 4.184

def cv_excess( c, temps ):
    # Harmonic Cv of curves c over the measured lattice Cp (gamma T removed)
    # at the measured points nearest to temps, - 1.
    T, cp = desorbo()
    E, g = compare.full_curve( *c['C'] )
    out = []
    for t in temps:
        i = int( np.argmin( np.abs( T - t ) ) )
        out.append( compare.cv( E, g, T[i] ) / ( cp[i] - GAMMA * T[i] ) - 1 )
    return out

def composer( txt ):
    return review.composer( txt, cell, 194, site_list() )

def msd( c ):
    return review.msd( review.with_curves( composer( '' ), c ), 293 )

def wrapped( t ):
    # Paragraphs of t starting with WRAP refilled to 76 columns.
    out = [ textwrap.fill( ' '.join( par[5:].split() ), 76 )
            if par.startswith( 'WRAP ' ) else par
            for par in t.split( '\n\n' ) ]
    return '\n\n'.join( out ) + ( '\n' if t.endswith( '\n' ) else '' )

def write( c, dyn, filename, where, **kw ):
    m = float( msd( c )['C'] )
    c20, c30, c42, c60, c100, c300 = cv_excess(
        c, ( 20, 30, 42, 60, 100, 300 ) )
    d = dyn.format( c20 = c20, c30 = c30, c42 = c42, c60 = c60,
                    c100 = c100, c300 = c300,
                    msd = f'{m:.4f}', ueq = ueq(), dm = 1 - m / ueq(), **kw )
    comp = review.with_curves( composer( wrapped( text( d ) ) ), c )
    return matutils.write_ncmat( comp, filename, where = where )

def dft():
    # Settings and relaxed cell of the own DFPT (dft.py), for the header.
    d = json.loads( ( matutils.subdir( 'output' ) / 'dft.json' ).read_text() )
    return { 'code' : d['code'], 'ra' : d['relaxed_cell_aa'][0],
             'rc' : d['relaxed_cell_aa'][1],
             'kgrid' : 'x'.join( str( n ) for n in d['kgrid'] ),
             'qgrid' : 'x'.join( str( n ) for n in d['qgrid'] ) }

def candidate_curves():
    # VDOS curves of the candidates not proposed (ENDF/B-VIII.0 aside).
    return { 'nicklow' : curves( 'nicklow' ), 'mp' : curves( 'mp' ) }

def main():
    old = review.old_curves( matutils.subdir( 'input' ) / fn )
    write( old, dyn_old, fn, 'results' )
    write( curves( 'dfpt' ), dyn_new, fn, 'output', **dft() )
    for k, c in candidate_curves().items():
        write( c, dyn_cand, fn.replace( '.ncmat', f'_{k}.ncmat' ), 'output',
               what = ' '.join( what[k].split() ) )

if __name__ == '__main__':
    main()
