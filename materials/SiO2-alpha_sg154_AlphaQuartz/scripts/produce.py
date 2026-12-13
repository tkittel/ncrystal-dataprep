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

# Writes SiO2-alpha_sg154_AlphaQuartz.ncmat: structure of Antao et al. (2008,
# COD 9013321) with its representative positions, VDOS curves of the earlier
# file, and shapes of the displacements (uij) from phonondb
# (scripts/phonons.py).

from phonons import cell, sites, spacegroup

from ncdataprep import matutils, review

fn = 'SiO2-alpha_sg154_AlphaQuartz.ncmat'
fractions = { 'Si' : 1 / 3, 'O' : 2 / 3 }
hall = 443 # spglib's number of the setting

header = """
Alpha-quartz (SiO2, low quartz, trigonal, SG-154 / P3_221)

Under usual conditions this phase exists from 0 to 847K, where it transforms
to beta-quartz (NIST-JANAF).

Structure converted from:

   "State-of-the-art high-resolution powder x-ray diffraction (HRPXRD)
    illustrated with Rietveld structure refinement of quartz, sodalite,
    tremolite, and meionite"
   Antao, S. M., Hassan, I., Wang, J., Lee, P. L. and Toby, B. H. [The
   Canadian Mineralogist 46, 2008]
   DOI: https://dx.doi.org/10.3749/canmin.46.5.1501
   Crystallography Open Database entry 9013321
   https://www.crystallography.net/cod/9013321.html

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

The VDOS curves were calculated using VASP DFT[1], with Phonopy[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group. They
start at 9.5meV, below which NCrystal extrapolates them as E^2. The mean
squared displacements at 293K are {msi}Aa^2 (Si) and {mo}Aa^2 (O), while
single-crystal X-ray diffraction [4] gives Ueq of 0.0067Aa^2 and 0.0126Aa^2
at 298K, and the measured entropy [5] implies phonon energies within {sd} of
the curves from 100 to 800K.

References:
 [1]: Kresse, G. and Furthmuller, J., "Efficient iterative schemes for ab
      initio total-energy calculations using a plane-wave basis set",
      Physical Review B 54 (1996) 11169,
      https://doi.org/10.1103/PhysRevB.54.11169
 [2]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: Kihara, K., "An X-ray study of the temperature dependence of the
      quartz structure", European Journal of Mineralogy 2 (1990) 63,
      https://doi.org/10.1127/ejm/2/1/0063
 [5]: M. W. Chase, "NIST-JANAF Thermochemical Tables, Fourth Edition",
      J. Phys. Chem. Ref. Data, Monograph 9 (1998), table O-037,
      https://doi.org/10.18434/T42S31
 [6]: Kyoto University database of phonon calculations (phonondb), SiO2
      (mp-7000):
    https://mdr.nims.go.jp/datasets/ee371b43-32fd-4451-a705-f02fe8f2fb2d

The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-7000 (the other
hand, P3_121, inverted) in phonondb [6]. Only the shapes are used, the
magnitudes of the displacements follow from the VDOS curves.
"""

compatible = ( 'https://www.crystallography.net/cod/9005017.html',
               'https://www.crystallography.net/cod/9000775.html',
               'https://www.crystallography.net/cod/2300370.html',
               'https://www.crystallography.net/cod/5000035.html',
               'https://www.materialsproject.org/materials/mp-6930' )

def site_list( with_uij = True ):
    # (element, x, y, z[, uij]) of the sites.
    ph = review.phonopy_results()['sites']
    return [ ( lbl, *p, *( [ review.symmetrised_uij(
        ph[lbl]['uij'], p, cell, hall ) ] if with_uij else [] ) )
             for lbl, p in sites.items() ]

def composer( text, with_uij = True ):
    return review.composer( text, cell, spacegroup, site_list( with_uij ) )

def old():
    return review.old_curves( matutils.subdir( 'input' ) / fn )

def max_softening( c ):
    # Largest deviation of the phonon energies implied by the NIST-JANAF
    # entropy from those of the curves c, 100 to 800K.
    return max( abs( review.entropy( c, fractions, t )
                     - review.janaf_entropy( 'O-037', 3, t ) ) / 8.314462618
                / 3 for t in ( 100, 200, 298.15, 500, 800 ) )

def text():
    m = review.msd( review.with_curves( composer( '' ), old() ) )
    return header.replace( 'COMPATIBLE', '\n'.join(
        f'   {u}' for u in compatible ) ).format(
            msi = m['Si'], mo = m['O'], sd = f'{max_softening( old() ):.0%}' )

def candidate( key ):
    # File name and composer of a data file with the phonopy curves of key
    # (output/vdos_<key>.txt), for comparisons only.
    c = review.ncmat_curves( matutils.subdir( 'output' ) / f'vdos_{key}.txt',
                             fractions )
    return ( fn.replace( '.ncmat', f'_{key}.ncmat' ), review.with_curves(
        composer( f'Comparison only: VDOS curves of output/vdos_{key}.txt.' ),
        c ) )

def main():
    matutils.write_ncmat( review.with_curves( composer( text() ), old() ),
                          fn )
    for key in ( 'phonondb', 'mp' ):
        f, c = candidate( key )
        matutils.write_ncmat( c, f, where = 'output' )

if __name__ == '__main__':
    main()
