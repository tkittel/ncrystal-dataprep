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



# Writes MgAl2O4_sg227_MAS.ncmat: structure of Ishii et al. (1982, COD
# 9005767) with its representative positions, VDOS curves of the file of
# NCrystal 4.4.6, and shapes of the displacements (uij) of Al and O from the
# phonondb entry on NIMS MDR (scripts/phonons.py). Also
# output/MgAl2O4_sg227_MAS.ncmat with the proposed dynamics, the VDOS
# curves of that phonondb entry, and output/MgAl2O4_sg227_MAS_oclimax.ncmat,
# a copy of the file with the curves of NCrystal 4.4.6, shown on the
# validation page.

import json

import NCrystal as NC
import numpy as np
from phonons import a, sites

from ncdataprep import compare, matutils, phonons

fn = 'MgAl2O4_sg227_MAS.ncmat'
fn_oclimax = fn.replace( '.ncmat', '_oclimax.ncmat' )
fractions = { 'Mg' : 1 / 7, 'Al' : 2 / 7, 'O' : 4 / 7 }

header = """
Magnesium aluminate spinel (MgAl2O4, MAS, cubic, SG-227 / Fd-3m)

Under usual conditions this phase exists from 0 to 2408K.

Structure converted from:

   "Structure and lattice vibrations of Mg-Al spinel solid solution"
   Ishii, M., Hiraishi, J. and Yamanaka, T. [Physics and Chemistry of
   Minerals 8, 1982]
   DOI: https://dx.doi.org/10.1007/BF00309015
   Crystallography Open Database entry 9005767
   https://www.crystallography.net/cod/9005767.html

That entry is the stoichiometric sample (MgO.Al2O3) of the study, with Mg
on the tetrahedral and Al on the octahedral sites (normal spinel). Spinel
crystals usually have some Mg and Al exchanged (inversion), which is not
included here. COD 9007115 and 9001364 (inversion 0.24 and 0.32) have
nearly the same cell and O position (a 0.05% larger, u 0.3870 and 0.3865
against 0.3873), but Bragg cross sections 2-3% different.

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-3536

VDOS

The shapes of the anisotropic displacements (uij) of Al and O were
calculated with Phonopy for 293K, from the PBEsol phonon calculation of
mp-3536 of phonondb [NIMS]. Only the shapes are used, the magnitudes of the
displacements follow from the VDOS curves. The Mg site is cubic (-43m), so
its displacements are isotropic (no uij).
"""

ref1 = """\
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
"""

ref_klemme = """\
      Klemme, S. and Ahrens, M., "Low-temperature heat capacities of MgAl2O4
      and spinels of the MgCr2O4-MgAl2O4 solid solution", Physics and
      Chemistry of Minerals 34 (2007) 59,
      https://doi.org/10.1007/s00269-006-0128-4
"""

vdos_old = """\
The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group. They
are too soft at low energies: their harmonic heat capacity is {lo} from the
heat capacity measured by Klemme and Ahrens [4] on average from 10 to 50K,
and {mid} from 50 to 100K.

References:
""" + ref1 + """\
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for MgAl2O4 (mp-3536) of its version of 2018-04-17.
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: """ + ref_klemme.lstrip() + """\
 [5]: phonondb, PBEsol phonon calculation of MgAl2O4 (mp-3536) on NIMS
      MDR:
    https://mdr.nims.go.jp/datasets/3ea18722-a4c2-4189-a560-cef0d58f4d0f
"""

vdos_new = """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-3536 (without Born charges) of phonondb [2], made at its
relaxed cell. Against the heat capacity measured by Klemme and Ahrens [3]
their harmonic heat capacity is {lo} on average from 10 to 20K (too stiff),
{lo2} from 30 to 70K (too soft), and {mid} from 70 to 100K.

References:
""" + ref1 + """\
 [2]: Kyoto University database of phonon calculations (phonondb), MgAl2O4
      (mp-3536):
    https://mdr.nims.go.jp/datasets/3ea18722-a4c2-4189-a560-cef0d58f4d0f
 [3]: """ + ref_klemme.lstrip()

def klemme():
    # T (K) and Cp (J/(K mol MgAl2O4)) measured by Klemme and Ahrens 2007.
    rows = [ ln.split( ',' ) for ln in ( matutils.subdir( 'input' )
             / 'klemme2007_table1_mgal2o4.csv' ).read_text().splitlines()
             if ln and not ln.startswith( '#' ) ][1:]
    return ( np.array( [ float( r[0] ) for r in rows ] ),
             np.array( [ float( r[1] ) for r in rows ] ) )

def klemme_dev( curves, lo, hi ):
    # Mean Cv/Cp-1 of VDOS curves (element -> (egrid, density)) over the
    # points of Klemme and Ahrens 2007 from lo to hi (K).
    T, cp = klemme()
    m = abs( T - ( lo + hi ) / 2 ) <= ( hi - lo ) / 2
    cv = np.array( [ sum( fractions[el] * compare.cv(
        *compare.full_curve( *c ), t ) for el, c in curves.items() )
                     for t in T[m] ] )
    return ( cv / ( cp[m] / 7 ) - 1 ).mean()

def text( vdos, curves, ranges, nims ):
    # The header with the VDOS paragraph, its numbers (key: range of
    # temperatures) filled in, and nims the reference to the phonondb entry
    # on NIMS MDR.
    return header.replace( 'VDOS\n', vdos.format( **{
        k : f'{klemme_dev( curves, *r ):+.0%}' for k, r in ranges.items() } )
                           ).replace( '[NIMS]', nims )

def uij( site ):
    return [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
             for u in site['uij'] ]

def site_list( with_uij = True ):
    # (element, x, y, z[, uij]) of the sites.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['sites']
    return [ ( lbl, *p, *( [ uij( ph[lbl] ) ] if with_uij and lbl != 'Mg'
                           else [] ) )
             for lbl, p in sites.items() ]

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = '227:1' )
    comp.set_atomsites( site_list() )
    return comp

def main():
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    c_old = { di.atomData.displayLabel() : ( di.vdosOrigEgrid(),
                                             di.vdosOrigDensity() )
              for di in old.dyninfos }
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    c_new = { el : phonons.ncmat_vdos( f, keys.index( el ) + 1 )
              for el in ( 'Mg', 'Al', 'O' ) }
    for c, vdos, ranges, nims, outs in (
            ( c_old, vdos_old, { 'lo' : ( 10, 50 ), 'mid' : ( 50, 100 ) },
              '[5]', ( ( fn, 'results' ), ( fn_oclimax, 'output' ) ) ),
            ( c_new, vdos_new, { 'lo' : ( 10, 20 ), 'lo2' : ( 30, 70 ),
                                 'mid' : ( 70, 100 ) }, '[2]',
              ( ( fn, 'output' ), ) ) ):
        comp = composer( text( vdos, c, ranges, nims ) )
        for el, v in c.items():
            comp.set_dyninfo_vdos( el, *v )
        for name, where in outs:
            matutils.write_ncmat( comp, name, where = where )

if __name__ == '__main__':
    main()
