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

# Writes Li3N_sg191_LithiumNitride.ncmat: structure of Kawada et al. (1986,
# COD 1544904), with the VDOS curves of the earlier file and no uij (see
# README.md). Also output/Li3N_sg191_LithiumNitride_phonondb.ncmat with the
# VDOS curves of the later phonondb entry instead, a candidate shown on the
# validation page.

import json

import NCrystal as NC
import numpy as np
from phonons import cell, element, sites, spacegroup

from ncdataprep import compare, matutils, phonons

fn = 'Li3N_sg191_LithiumNitride.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )

header = """
Lithium nitride (alpha-Li3N, hexagonal, SG-191 / P6/mmm)

Under usual conditions this phase exists from 0 to the melting point near
1086K.

Structure converted from:

   "Time-of-flight neutron diffraction study of Li3N at high temperature"
   Kawada, I. et al. [Mineralogical Journal 13, 1986] (sample at 20C)
   DOI: https://dx.doi.org/10.2465/minerj.13.28
   Crystallography Open Database entry 1544904
   https://www.crystallography.net/cod/1544904.html

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group. The
current version of the calculation [2] has unstable (imaginary) modes: the
silent B2g mode (Li at 1/3,2/3,0 moving along c) and its branch near
Gamma, which are stable in the measured phonons and the model fitted to
them [5], so that the calculated Li displacements along c are too large.
The mean squared displacements at 293K are {mli}Aa^2 (Li) and {mn}Aa^2
(N), while the structure reference gives 0.011Aa^2 and 0.008Aa^2 (with
large uncertainties), and the measured entropy [4] implies phonon
energies {sd} higher than those of the curves at 298K.

The displacements are anisotropic (Li at 1/3,2/3,0 more along c), but no
uij are given: the measured ones are uncertain, and the calculated ones
unreliable.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for Li3N (mp-2251) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/68608b7d-8a12-4b8f-9d83-93de275e7c2e
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: M. W. Chase, "NIST-JANAF Thermochemical Tables, Fourth Edition",
      J. Phys. Chem. Ref. Data, Monograph 9 (1998), table Li-034,
      https://doi.org/10.18434/T42S31
 [5]: Kress, W., Grimm, H., Press, W. and Lefebvre, J., "Lattice
      vibrations in lithium nitride, Li3N", Physical Review B 22 (1980)
      4620, https://doi.org/10.1103/PhysRevB.22.4620
"""

# The VDOS paragraph of the variant with the curves of phonondb (replacing
# that of the header, with the references renumbered without OCLIMAX):
vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-2251 (with Born charges) in the later version of
phonondb [2], made at its relaxed cell (a={a:.4f}, c={c:.4f}Aa). It has
{n} unstable (imaginary) frequencies on the mesh (down to {fmin:.2f}THz),
left out: the silent B2g mode (Li at 1/3,2/3,0 moving along c) and its
branch near Gamma, which are stable in the measured phonons and the model
fitted to them [4], so that the calculated Li displacements along c are too
large. The mean squared displacements at 293K are {{mli}}Aa^2 (Li) and
{{mn}}Aa^2 (N), while the structure reference gives 0.011Aa^2 and
0.008Aa^2 (with large uncertainties), and the measured entropy [3] implies
phonon energies {{sdw}} than those of the curves at 298K.
"""

def phonondb_header():
    d = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                    .read_text() )['phonondb']
    a, c = d['cell'][0][0], d['cell'][2][2]
    vdos = vdos_phonondb.lstrip( '\n' ).format(
        a = a, c = c, n = d['n_imaginary'], fmin = d['min_frequency_THz'] )
    start = header.index( 'The VDOS curves were calculated' )
    end = header.index( '\n\n', start )
    oclimax = header.index( ' [3]:' )
    janaf = header.index( ' [4]:' )
    return ( header[:start] + vdos.rstrip( '\n' ) + header[end:oclimax]
             + header[janaf:].replace( ' [4]:', ' [3]:' )
             .replace( ' [5]:', ' [4]:' ) )

compatible = ( 'https://www.crystallography.net/cod/4002499.html', )

def site_list():
    # (element, x, y, z) of the sites (no uij).
    return [ ( element( lbl ), *p ) for lbl, p in sites.items() ]

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = spacegroup )
    comp.set_atomsites( site_list() )
    return comp

def with_old_curves( comp ):
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    return comp

def dynamics( comp ):
    # msd at 293K, and the change of phonon energies implied by the entropy
    # at 298.15K, of a composer with VDOS curves.
    info = comp.load( 'temp=293K;comp=bragg' ).info
    curves = [ ( di.fraction, compare.full_curve( di.vdosOrigEgrid(),
                                                  di.vdosOrigDensity() ) )
               for di in info.dyninfos ]
    E = np.unique( np.concatenate( [ c[0] for _, c in curves ] ) )
    g = sum( w * np.interp( E, *c, right = 0.0 ) for w, c in curves )
    _, _, S = compare.janaf( 'Li-034', 298.15, 298.15 )
    d = compare.softening( E, g, [ 298.15 ], S / 4 )[0]
    return { ai.atomData.displayLabel() : f'{ai.msd:.4f}'
             for ai in info.atominfos } | { 'sd' : f'{d:.1%}' }

def with_phonondb_curves( comp ):
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Li', 'N' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    return comp

def text( template, d ):
    return template.replace( 'COMPATIBLE', '\n'.join(
        f'   {u}' for u in compatible ) ).format(
            mli = d['Li'], mn = d['N'], sd = d['sd'],
            sdw = d['sd'].lstrip( '-' )
            + ( ' lower' if d['sd'].startswith( '-' ) else ' higher' ) )

def main():
    d = dynamics( with_old_curves( composer( '' ) ) )
    matutils.write_ncmat( with_old_curves( composer( text( header, d ) ) ),
                          fn )
    d = dynamics( with_phonondb_curves( composer( '' ) ) )
    matutils.write_ncmat( with_phonondb_curves( composer( text(
        phonondb_header(), d ) ) ), fn_phonondb, where = 'output' )

if __name__ == '__main__':
    main()
