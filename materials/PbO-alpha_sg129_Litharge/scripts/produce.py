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

# Writes PbO-alpha_sg129_Litharge.ncmat: structure of Boher et al. (1985,
# COD 9012701, X-ray powder diffraction at 295K) with its representative
# positions, VDOS curves of the earlier file, and shapes of the
# displacements (uij) from phonondb (scripts/phonons.py). Also
# output/PbO-alpha_sg129_Litharge_phonondb.ncmat with the proposed dynamics:
# the VDOS curves of phonondb, a candidate shown on the validation page.

import json

import NCrystal as NC
from phonons import cell, sites
from scipy.optimize import brentq

from ncdataprep import compare, matutils, phonons

fn = 'PbO-alpha_sg129_Litharge.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )

header = """
Litharge (alpha-PbO, lead monoxide, tetragonal, SG-129 / P4/nmm)

Under usual conditions this phase is stable up to 762K, where it turns into
beta-PbO (massicot), see NIST-JANAF and:

  Risold, D., Nagata, J.-I. and Suzuki, R. O., "Thermodynamic description
  of the Pb-O system", Journal of Phase Equilibria 19 (1998) 213

Below 208K the structure is slightly distorted (incommensurately
modulated), see:

  Moreau, J., Kiat, J. M., Garnier, P. and Calvarin, G., "Incommensurate
  phase in lead monoxide alpha-PbO below 208K", Physical Review B 39
  (1989) 10296

Structure converted from:

   "Monoxyde quadratique PbO alpha(I): Description de la transition
    structurale ferroelastique"
   Boher, P., Garnier, P., Gavarri, J. R. and Hewat, A. W. [Journal of
   Solid State Chemistry 57, 1985] (X-ray powder diffraction, 295K)
   DOI: https://dx.doi.org/10.1016/0022-4596(85)90197-5
   Crystallography Open Database entry 9012701
   https://www.crystallography.net/cod/9012701.html

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

DYNAMICS
The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-19921 in the
current version of phonondb [2]. Only the shapes are used, the magnitudes of
the displacements follow from the VDOS curves.
"""

dyn_old = """\
The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group. They
start at 1.5meV with densities which NCrystal extrapolates (as E^2) to
too many modes below 2meV, so that the mean squared displacements at 293K
are {mpb}Aa^2 (Pb) and {mo}Aa^2 (O), while neutron diffraction at 300K [4]
gives 0.0185Aa^2 and 0.0236Aa^2. The measured entropy [5] implies phonon
energies {sd} higher than those of the curves at 298K.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for PbO (mp-19921) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/f4723f6f-8050-49d9-909c-68196ed68b1b
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: The paper of the structure reference above, its neutron
      diffraction data at 300K (COD 9012697).
 [5]: M. W. Chase, "NIST-JANAF Thermochemical Tables, Fourth Edition",
      J. Phys. Chem. Ref. Data, Monograph 9 (1998), table O-005,
      https://doi.org/10.18434/T42S31
"""

dyn_new = """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-19921 in phonondb [2]. The mean squared displacements
at 293K are {mpb}Aa^2 (Pb) and {mo}Aa^2 (O), while neutron diffraction
at 300K [3] gives 0.0185Aa^2 and 0.0236Aa^2, and the measured entropy [4]
implies phonon energies {sd} higher than those of the curves at 298K.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), PbO
      (mp-19921):
    https://mdr.nims.go.jp/datasets/f4723f6f-8050-49d9-909c-68196ed68b1b
 [3]: The paper of the structure reference above, its neutron
      diffraction data at 300K (COD 9012697).
 [4]: M. W. Chase, "NIST-JANAF Thermochemical Tables, Fourth Edition",
      J. Phys. Chem. Ref. Data, Monograph 9 (1998), table O-005,
      https://doi.org/10.18434/T42S31
"""

compatible = ( 'https://www.crystallography.net/cod/9012700.html',
               'https://www.crystallography.net/cod/9012697.html',
               'https://www.crystallography.net/cod/2310434.html' )

def uij( site ):
    # Rounded to 4 digits, with the zeros of the site symmetry exact.
    return [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
             for u in site['uij'] ]

def site_list( with_uij = True ):
    # (element, x, y, z[, uij]) of the sites.
    ph = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                     .read_text() )['phonondb']['sites']
    return [ ( lbl, *origin2( p ),
               *( [ uij( ph[lbl] ) ] if with_uij else [] ) )
             for lbl, p in sites.items() ]

def origin2( p ):
    # Position p of origin choice 1 (the CIF, phonons.py) in origin choice 2
    # (129:2, as in earlier versions of the file). The uij stay the same.
    x, y, z = p
    return ( ( x + 0.25 ) % 1, ( y - 0.25 ) % 1, z )

def composer( text, with_uij = True ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = '129:2' )
    comp.set_atomsites( site_list( with_uij ) )
    return comp

def with_old_curves( comp ):
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    return comp

def with_phonondb( comp ):
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = curves.read_text().splitlines()[2].split()[3:]
    for el in ( 'Pb', 'O' ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
            curves, keys.index( el ) + 1 ) )
    return comp

def dynamics( comp ):
    # msd at 293K, and the relative change of phonon energies implied by the
    # entropy at 298.15K (as compare.softening), of a composer with VDOS
    # curves.
    info = comp.load( 'temp=293K;comp=bragg' ).info
    curves = [ ( di.fraction, compare.full_curve( di.vdosOrigEgrid(),
                                                  di.vdosOrigDensity() ) )
               for di in info.dyninfos ]
    _, _, S = compare.janaf( 'O-005', 298.15, 298.15 )
    d = brentq( lambda f: sum( w * compare.entropy( E, g, 298.15 / ( 1 + f ) )
                               for w, ( E, g ) in curves ) - S[0] / 2,
                -0.7, 2.0 )
    return { ai.atomData.displayLabel() : f'{ai.msd:.4f}'
             for ai in info.atominfos } | { 'sd' : f'{d:.1%}' }

def text( dyn ):
    return header.replace( 'COMPATIBLE', '\n'.join(
        f'   {u}' for u in compatible ) ).replace( 'DYNAMICS', dyn )

def main():
    for dyn, add, f, where in ( ( dyn_old, with_old_curves, fn, 'results' ),
                                ( dyn_new, with_phonondb, fn_phonondb,
                                  'output' ) ):
        d = dynamics( add( composer( '' ) ) )
        comp = add( composer( text( dyn.format( mpb = d['Pb'], mo = d['O'],
                                                sd = d['sd'] ) ) ) )
        matutils.write_ncmat( comp, f, where = where )

if __name__ == '__main__':
    main()
