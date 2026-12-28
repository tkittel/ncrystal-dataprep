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


# Writes PbO-beta_sg57_Massicot.ncmat: structure of Hill (1985, COD 9007710,
# neutron powder) with its representative positions, VDOS curves of the
# earlier file, and shapes of the displacements (uij) from phonondb
# (scripts/phonons.py). Also output/PbO-beta_sg57_Massicot_phonondb.ncmat
# with the VDOS curves of the later phonondb entry instead, a candidate
# shown on the validation page.

import json

import NCrystal as NC
from phonons import cell, sites, spacegroup

from ncdataprep import matutils, phonons

fn = 'PbO-beta_sg57_Massicot.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )

header = """
Massicot (beta-PbO, lead monoxide, orthorhombic, SG-57 / Pbcm)

Under usual conditions this phase is stable from 762K to the melting point
at 1159K (NIST-JANAF). Below 762K the tetragonal alpha-PbO (litharge) is
stable, but beta-PbO persists on cooling, and occurs as the mineral
massicot. For more details about the phase change, see:

  Risold, D., Nagata, J.-I. and Suzuki, R. O., "Thermodynamic description
  of the Pb-O system", Journal of Phase Equilibria 19 (1998) 213

Structure converted from:

   "Refinement of the structure of orthorhombic PbO (massicot) by Rietveld
    analysis of neutron powder diffraction data"
   Hill, R. J. [Acta Crystallographica C 41, 1985]
   DOI: https://dx.doi.org/10.1107/S0108270185007454
   Crystallography Open Database entry 9007710
   https://www.crystallography.net/cod/9007710.html

The earlier neutron study of Kay (1961, COD 2311040) has a 0.5% longer c
axis (4.775Aa).

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for PbO (mp-20878) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/b6ebd37d-2db1-4e84-bd23-a7ac956f39ad
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-20878 in the
later version of phonondb [2]. Only the shapes are used, the magnitudes of
the displacements follow from the VDOS curves.
"""

# The VDOS paragraph of the variant with the curves of phonondb (replacing
# that of the header and the reference to OCLIMAX):
vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-20878 (with Born charges) in the later version of
phonondb [2], made at its relaxed cell (a={a:g}, b={b:g},
c={c:g}Aa). The {n} slightly imaginary frequencies on the mesh (down to
{fmin:.3f}THz) are left out.
"""

def phonondb_header( text ):
    d = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                    .read_text() )
    a, b, c = ( d['cell'][i][i] for i in range( 3 ) )
    vdos = vdos_phonondb.lstrip( '\n' ).format(
        a = a, b = b, c = c, n = d['n_imaginary'],
        fmin = d['min_frequency_THz'] )
    start = text.index( 'The VDOS curves were calculated' )
    refs = text.index( 'References:' )
    oclimax = text.index( ' [3]:' )
    end = text.index( '\n\n', oclimax )
    return ( text[:start] + vdos + '\n'
             + text[refs:oclimax].rstrip( '\n' ) + text[end:] )

compatible = ( 'https://www.crystallography.net/cod/2311040.html', )

def uij( site ):
    # Rounded to 4 digits, with the zeros of the site symmetry (m) exact.
    return [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
             for u in site['uij'] ]

def site_list( with_uij = True ):
    # (element, x, y, z[, uij]) of the sites.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    return [ ( lbl, *p, *( [ uij( ph[lbl] ) ] if with_uij else [] ) )
             for lbl, p in sites.items() ]

def composer( text, with_uij = True ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = spacegroup )
    comp.set_atomsites( site_list( with_uij ) )
    return comp

def main():
    text = header.replace( 'COMPATIBLE', '\n'.join( f'   {u}'
                                                    for u in compatible ) )
    comp = composer( text )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    comp = composer( phonondb_header( text ) )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Pb', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    matutils.write_ncmat( comp, fn_phonondb, where = 'output' )

if __name__ == '__main__':
    main()
