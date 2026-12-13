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

# Writes CaCO3_sg62_Aragonite.ncmat: structure of Antao and Hassan (2009,
# COD 9013799) in its setting (Pmcn) with its representative positions,
# VDOS curves of the earlier file, and shapes of the displacements (uij)
# from the force constants of the Materials Project (scripts/phonons.py).
# Also output/ with the proposed dynamics: the VDOS curves of the same, and
# (for comparisons only) those of phonondb.

import json

import NCrystal as NC
from phonons import cell, element, sites, spacegroup

from ncdataprep import compare, matutils, phonons

fn = 'CaCO3_sg62_Aragonite.ncmat'
# Cp and S, J/(K mol CaCO3), of Robie and Hemingway (1995), p. 267:
rh_T = [ 298.15, 300, 400, 500, 600, 700, 800, 900, 1000 ]
rh_cp = [ 82.31, 82.55, 92.67, 99.80, 105.76, 111.17, 116.28, 121.22,
          126.06 ]
rh_S = [ 87.99, 88.50, 113.75, 135.22, 153.96, 170.67, 185.85, 199.84,
         212.86 ]
S298 = rh_S[0]

header = """
Aragonite (CaCO3, calcium carbonate, orthorhombic, SG-62 / Pnma, here in
the setting Pmcn)

Aragonite is the stable form of CaCO3 at high pressure. Under usual
conditions it is metastable, and turns into calcite when heated above
about 700K (the rate depends on the sample).

Structure converted from:

   "The orthorhombic structure of CaCO3, SrCO3, PbCO3 and BaCO3: Linear
    structural trends"
   Antao, S. M. and Hassan, I. [The Canadian Mineralogist 47, 2009]
   DOI: https://dx.doi.org/10.3749/canmin.47.5.1245
   Crystallography Open Database entry 9013799
   https://www.crystallography.net/cod/9013799.html

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

DYNAMICS
The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the force constants of the Materials Project for
mp-4626 [MP]. Only the shapes are used, the magnitudes of the displacements
follow from the VDOS curves.
"""

refs = """
 [4]: Robie, R. A. and Hemingway, B. S., "Thermodynamic properties of
      minerals and related substances at 298.15K and 1 bar (10^5 pascals)
      pressure and at higher temperatures", U.S. Geological Survey
      Bulletin 2131 (1995), https://doi.org/10.3133/b2131"""

dyn_old = """\
The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group. They
have too many modes below 5meV, so that the mean squared displacements at
293K are {mca}Aa^2 (Ca), {mc}Aa^2 (C) and {mo}Aa^2 (O), while the
structure reference gives 0.008Aa^2, 0.008Aa^2 and 0.012Aa^2. The
measured entropy [4] implies phonon energies {sd} higher than those of
the curves at 298K.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for CaCO3 (mp-4626) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/9c201aca-fba6-4c53-9a09-7cca8c931937
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569""" + refs + """
 [5]: Materials Project, phonons of mp-4626 (VASP and pheasy, PBE),
      https://www.materialsproject.org/materials/mp-4626
"""

dyn_new = """\
The VDOS curves were calculated with Phonopy[1] from the force constants
of the Materials Project for mp-4626 [5] (VASP and pheasy, PBE, at its
relaxed cell). The mean squared displacements at 293K are {mca}Aa^2 (Ca),
{mc}Aa^2 (C) and {mo}Aa^2 (O), while the structure reference gives
0.008Aa^2, 0.008Aa^2 and 0.012Aa^2, and the measured entropy [4] implies
phonon energies {sd} higher than those of the curves at 298K.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)""" \
    + refs + """
 [5]: Materials Project, phonons of mp-4626,
      https://www.materialsproject.org/materials/mp-4626
"""

compatible = ( 'https://www.crystallography.net/cod/4001361.html',
               'https://www.crystallography.net/cod/4001363.html',
               'https://www.crystallography.net/cod/5000085.html',
               'https://www.crystallography.net/cod/9000229.html',
               'https://www.materialsproject.org/materials/mp-4626' )

def phonopy_results( key = 'mp' ):
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )[key]

def uij( site ):
    # Rounded to 4 digits, with the zeros of the site symmetry exact.
    return [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
             for u in site['uij'] ]

def site_list( with_uij = True ):
    # (element, x, y, z[, uij]) of the sites.
    ph = phonopy_results()['sites']
    return [ ( element( lbl ), *p,
               *( [ uij( ph[lbl] ) ] if with_uij else [] ) )
             for lbl, p in sites.items() ]

def composer( text, with_uij = True ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = spacegroup )
    comp.set_atomsites( site_list( with_uij ) )
    return comp

def with_old_curves( comp ):
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    return comp

def with_calc( key ):
    def add( comp ):
        curves = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
        keys = curves.read_text().splitlines()[2].split()[3:]
        for el in ( 'Ca', 'C', 'O' ):
            comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
                curves, keys.index( el ) + 1 ) )
        return comp
    return add

def dynamics( comp ):
    # msd at 293K, and the change of phonon energies implied by the entropy
    # at 298.15K, of a composer with VDOS curves.
    info = comp.load( 'temp=293K;comp=bragg' ).info
    s = sum( di.fraction * compare.entropy( *compare.full_curve(
        di.vdosOrigEgrid(), di.vdosOrigDensity() ), 298.15 )
             for di in info.dyninfos )
    d = ( s - S298 / 5 ) / ( 3 * compare.R )
    return { ai.atomData.displayLabel() : f'{ai.msd:.4f}'
             for ai in info.atominfos } | { 'sd' : f'{d:.1%}' }

def text( dyn ):
    return header.replace( 'COMPATIBLE', '\n'.join(
        f'   {u}' for u in compatible ) ).replace( 'DYNAMICS', dyn ).replace(
            '[MP]', '[5]' )

def main():
    for dyn, add, where in ( ( dyn_old, with_old_curves, 'results' ),
                             ( dyn_new, with_calc( 'mp' ), 'output' ) ):
        d = dynamics( add( composer( '' ) ) )
        comp = add( composer( text( dyn.format(
            mca = d['Ca'], mc = d['C'], mo = d['O'], sd = d['sd'] ) ) ) )
        matutils.write_ncmat( comp, fn, where = where )
    comp = with_calc( 'phonondb' )( composer(
        'As output/CaCO3_sg62_Aragonite.ncmat, with the VDOS curves of\n'
        'phonondb (mp-4626, PBEsol) instead.' ) )
    matutils.write_ncmat( comp, fn.replace( '.ncmat', '_phonondb.ncmat' ),
                          where = 'output' )

if __name__ == '__main__':
    main()
