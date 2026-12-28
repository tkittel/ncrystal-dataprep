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

# Writes YBa2Cu3O7_sg47_YBCO.ncmat: cell and positions of Williams et al.
# 1988 (COD 1000030, joint neutron and X-ray powder refinement at 297K), all
# oxygen sites full, VDOS curves and uij shapes of the harmonic phonons of
# the machine-learned potential MACE-OMAT-0 (scripts/mlip.py, phonons.py).
# Also output/ files for comparisons: the curves of the other potentials,
# the chain oxygen occupancy of Williams et al. (0.91), and one VDOS per
# site instead of per element.

import json
import textwrap

import NCrystal as NC
import numpy as np
from measured import SCHWEISS_T, element_ueq, robie, schweiss
from validate import GAMMA, stats, zone_centre

from ncdataprep import compare, matutils, paths, review

if not matutils.material_dir().is_relative_to( paths.repo ):
    paths.repo = matutils.material_dir().parent  # outside the repository

fn = 'YBa2Cu3O7_sg47_YBCO.ncmat'
proposed = 'mace-omat-0_4x4x2'
others = ( 'mattersim-5m', 'sevennet-omat', 'mace-mpa-0' )
fn_o691 = fn.replace( '.ncmat', '_O6.91.ncmat' )
fn_sites = fn.replace( '.ncmat', '_sites.ncmat' )

# Williams et al. 1988 (COD 1000030), Pmmm. O1 chain, O2 and O3 plane, O4
# apical.
cell = { 'a' : 3.82030, 'b' : 3.88548, 'c' : 11.68349, 'alpha' : 90,
         'beta' : 90, 'gamma' : 90 }
sites = { 'Y' : ( 0.5, 0.5, 0.5 ), 'Ba' : ( 0.5, 0.5, 0.18393 ),
          'Cu1' : ( 0, 0, 0 ), 'Cu2' : ( 0, 0, 0.35501 ),
          'O1' : ( 0, 0.5, 0 ), 'O2' : ( 0.5, 0, 0.37819 ),
          'O3' : ( 0, 0.5, 0.37693 ), 'O4' : ( 0, 0, 0.15840 ) }
chain_occupancy = 0.910
spacegroup = 47
elements = ( 'Y', 'Ba', 'Cu', 'O' )

header = """
Yttrium barium copper oxide (YBa2Cu3O7, YBCO, orthorhombic, SG-47 / Pmmm)

The high-temperature superconductor (Tc near 90K) with full Cu-O chains.

Structure converted from:

   "Joint x-ray and neutron refinement of the structure of superconducting
    YBa2Cu3O7-x: Precision structure, anisotropic thermal parameters,
    strain, and cation disorder"
   Williams, A., Kwei, G. H., Von Dreele, R. B., Larson, A. C., Raistrick,
   I. D. and Bish, D. L. [Physical Review B 37, 1988]
   DOI: https://dx.doi.org/10.1103/PhysRevB.37.7960
   Crystallography Open Database entry 1000030
   https://www.crystallography.net/cod/1000030.html

Powder refinement at 297K. The chain oxygen O1 at (0,1/2,0), refined with
an occupancy of 0.910 (YBa2Cu3O6.91), is taken as a full site, for the
ideal YBa2Cu3O7. Well oxygenated crystals reach YBa2Cu3O6.98[1].

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

The VDOS curves are harmonic phonons calculated with Phonopy[2] from the
universal machine-learned interatomic potential MACE-OMAT-0[3], trained on the
PBE and PBE+U calculations of OMat24[4]: positions relaxed in the cell of
Williams et al., force constants from displacements in a 4x4x2 supercell (416
atoms), partial DOS per element on a 89x87x29 mesh. The 46 zone-centre modes
measured by Raman, infrared and neutron spectroscopy, as tabulated with DFT
in [5] and assigned by the character of the eigenvectors, are on average
MODES. From 100 to 300K the heat capacity of
YBa2Cu3O6.9 from these curves is CP100 the measured one[6] on
average (CPG after subtracting the electronic part gamma T of the
metal, with gamma 27 to 30 mJ/(K^2 mol) estimated in [7]), from 20 to 50K
CP20 above it. At 296K the mean squared
displacements of Y, Ba, Cu and O are MSD296 from those of neutron
diffraction on twinned single crystals of YBa2Cu3O6.98[1].

References:
 [1]: Schweiss, P. et al., "Static and dynamic displacements in
      RBa2Cu3O7-delta (R=Y, Ho; delta=0.05, 0.5): A neutron-diffraction
      study on single crystals", Phys. Rev. B 49, 1387 (1994),
      https://doi.org/10.1103/PhysRevB.49.1387
 [2]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [3]: Batatia, I. et al., "A foundation model for atomistic materials
      chemistry", arXiv:2401.00096, model mace-omat-0-medium,
      https://github.com/ACEsuit/mace-mp
 [4]: Barroso-Luque, L. et al., "Open Materials 2024 (OMat24) Inorganic
      Materials Dataset and Models", arXiv:2410.12771
 [5]: Bohnen, K.-P., Heid, R. and Krauss, M., "Phonon dispersion and
      electron-phonon interaction for YBa2Cu3O7 from first-principles
      calculations", Europhys. Lett. 64, 104 (2003),
      https://doi.org/10.1209/epl/i2003-00143-x
 [6]: Robie, R. A. and Hemingway, B. S., U.S. Geological Survey Open-File
      Report 94-223 (1994), https://doi.org/10.3133/ofr94223
 [7]: Junod, A. et al., "Specific Heat of La2-xSrxCuO4 and YBa2Cu3O7
      Superconductors from 1 K to Room Temperature", Jpn. J. Appl. Phys.
      26, Suppl. 26-3, 1119 (1987), https://doi.org/10.7567/JJAPS.26S3.1119

The anisotropic displacements (uij) are those of the phonons at 293K: the
measured ones of Williams et al. have U33 two to three times those of the
single crystals of [1], whose crystals are twinned (U11 = U22 for most
sites). Only their shapes are used, the magnitudes follow from the VDOS
curves, one per element: the four O sites share one mean squared
displacement (the phonons give 0.0069 to 0.0107 Aa^2 at 293K).

Limits: the measured in-plane displacements of the chain and apical O, Ba
and Cu1 exceed the calculated ones at 45 to 296K by about the same amount,
read in [1] as static displacements (e.g. 0.07 Aa of the chain O along a):
they are not included. Superconductivity and the electronic heat capacity
of the metal are not modelled. Real samples are twinned and lack some chain
oxygen (YBa2Cu3O6.9 to 6.98 at Tc near 90K): the oxygen content changes the
total cross section by under 1%.
"""

compatible = ( 'https://www.crystallography.net/cod/1008649.html',
               'https://www.crystallography.net/cod/1008353.html',
               'https://www.materialsproject.org/materials/mp-20674' )

def phonon_sites( model = proposed ):
    return json.loads( ( matutils.subdir( 'output' ) / f'mlip_{model}'
                         / 'phonons.json' ).read_text() )['sites']

def uij( model = proposed ):
    # Diagonal uij of the phonons at 293K (site symmetry mmm: no
    # off-diagonal terms), 4 significant digits.
    return { s : [ *( float( f'{x:.4g}' ) for x in v['uij'][:3] ), 0.0, 0.0,
                   0.0 ] for s, v in phonon_sites( model ).items() }

def site_list( occupancy = False, labels = None ):
    # (label, x, y, z[, occupancy], uij) of the sites, labelled by element
    # (or by labels[site]), with the chain O1 occupancy of Williams et al.
    u = uij()
    out = []
    for s, p in sites.items():
        lbl = ( labels or {} ).get( s, s.rstrip( '1234' ) )
        occ = ( chain_occupancy, ) if occupancy and s == 'O1' else ()
        out.append( ( lbl, *p, *occ, u[s] ) )
    return out

def curves( model, keys = elements ):
    return review.ncmat_curves( matutils.subdir( 'output' ) / f'mlip_{model}'
                                / 'vdos.txt', keys )

def text( numbers ):
    # The header, with the numbers in place (paragraphs with numbers
    # wrapped again at 78 characters).
    t = header.replace( 'COMPATIBLE', '\n'.join( f'   {u}'
                                                 for u in compatible ) )
    out = []
    for p in t.split( '\n\n' ):
        q = p
        if any( k in q for k in numbers ):
            for k, v in numbers.items():
                q = q.replace( k, v )
            q = textwrap.fill( ' '.join( q.split() ), 78 )
        out.append( q )
    return '\n\n'.join( out )

def numbers( f ):
    # Numbers of the header from the data file f (VDOS curves from 2 meV)
    # and the phonons of the proposed calculation: the zone-centre modes
    # (validate.py), Cv of YBa2Cu3O6.9 against Robie and Hemingway 1994,
    # msd at 296K against Schweiss et al. 1994.
    r = json.loads( ( matutils.subdir( 'output' ) / f'mlip_{proposed}'
                      / 'phonons.json' ).read_text() )
    st = stats( zone_centre( r['gamma_modes'] )[0],
                ( 'raman', 'neutron', 'ir' ) )
    ts, cp = robie()
    vd = { e : compare.full_vdos( f, e ) for e in elements }
    n = { 'Y' : 1, 'Ba' : 2, 'Cu' : 3, 'O' : 6.9 }
    def dev( lo, hi, g = 0.0 ):
        m = ( ts >= lo ) & ( ts <= hi )
        cv = np.array( [ sum( k * compare.cv( *vd[e], t )
                              for e, k in n.items() ) for t in ts[m] ] )
        return float( ( cv / ( cp[m] - g * ts[m] ) - 1 ).mean() )
    info = NC.createInfo( f'{f};temp=296K' )
    meas = element_ueq( schweiss()[SCHWEISS_T[0]] )
    msd = { ai.atomData.displayLabel() : ai.msd for ai in info.atominfos }
    msd = [ msd[e] / meas[e] - 1 for e in elements ]
    def pc( x ):
        return f'{100 * abs( x ):.1f}%'
    def side( x ):
        return 'below' if x < 0 else 'above'
    out = { 'MODES' : f'{pc( st["mean"] )} {side( st["mean"] )}'
            f' them ({pc( st["abs"] )} mean absolute difference)',
            'CP100' : f'{pc( dev( 100, 300 ) )} {side( dev( 100, 300 ) )}',
            'CPG' : ' to '.join( f'{100 * dev( 100, 300, g ):+.1f}%'
                                 for g in GAMMA ),
            'CP20' : pc( dev( 20, 50 ) ),
            'MSD296' : ', '.join( f'{100 * x:+.1f}' for x in msd[:-1] )
            + f' and {100 * msd[-1]:+.1f}%' }
    print( 'Header numbers:', out )
    return out

def main():
    def proposed_file( numbers_ ):
        return matutils.write_ncmat( review.with_curves( review.composer(
            text( numbers_ ), cell, spacegroup, site_list() ),
                                                       curves( proposed ) ),
                                     fn )
    # Written twice: the numbers of the header come from the file.
    proposed_file( numbers( proposed_file( {} ) ) )
    for m in others:
        c = review.with_curves( review.composer(
            f'As {fn}, with the VDOS curves of the potential {m}.', cell,
            spacegroup, site_list() ), curves( m ) )
        matutils.write_ncmat( c, fn.replace( '.ncmat', f'_{m}.ncmat' ),
                              where = 'output' )
    # The chain O1 with the occupancy of Williams et al. (own label, same
    # VDOS curve as the other O).
    c = review.composer( f'As {fn}, with the occupancy {chain_occupancy} of'
                         ' the chain O1 of Williams et al.', cell, spacegroup,
                         site_list( True, { 'O1' : 'Oc' } ) )
    c.set_composition( 'Oc', 'O' )
    cv = curves( proposed )
    review.with_curves( c, cv | { 'Oc' : cv['O'] } )
    matutils.write_ncmat( c, fn_o691, where = 'output' )
    # One VDOS per site (labels of their own for the Cu and O sites).
    lab = { s : f'{s[:-1]}s{s[-1]}' for s in sites if s[-1].isdigit() }
    c = review.composer( f'As {fn}, with one VDOS curve per site.', cell,
                         spacegroup, site_list( labels = lab ) )
    for s, lbl in lab.items():
        c.set_composition( lbl, s[:-1] )
    sc = curves( proposed, [ f'site_{s}' for s in sites ] )
    review.with_curves( c, { lab.get( s, s ) : sc[f'site_{s}']
                             for s in sites } )
    matutils.write_ncmat( c, fn_sites, where = 'output' )

if __name__ == '__main__':
    main()
