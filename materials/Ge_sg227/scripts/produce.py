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





# Writes results/Ge_sg227.ncmat: the header rewritten, the data lines as in
# the file of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008567, VDOS
# digitised from the measured phonon DOS of Nelin and Nilsson 1972). Also
# output/Ge_sg227_mp.ncmat, the same with the VDOS of the Materials Project
# (mp-32), for comparisons.

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils

fn = 'Ge_sg227.ncmat'
fn_mp = 'Ge_sg227_mp.ncmat'
mpid = 32

header = """
Germanium (Ge, diamond, cubic, SG-227 / Fd-3m)

Under usual conditions this phase exists from 0 to 1211K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008567
   https://www.crystallography.net/cod/9008567.html

That entry (AMCSD 0011245) has a=5.65735Aa, within 0.01% of precision
measurements at 298K (the first three entries below). The site is written
as (0,0,1/2), equivalent to (0,0,0) of the entry.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9011050.html
   https://www.crystallography.net/cod/9011629.html
   https://www.crystallography.net/cod/9011999.html
   https://www.materialsproject.org/materials/mp-32

The VDOS curve was digitised by T. Kittelmann with the engauge digitizer
software from Figure 3 of:

   "Phonon Density of States in Germanium at 80 K Measured by Neutron
    Spectrometry"
   G. Nelin and G. Nilsson
   Phys. Rev. B 5 (1972) 3151
   DOI: https://dx.doi.org/10.1103/PhysRevB.5.3151

The curve, measured at 80K, is used at all temperatures. Its mean squared
displacement (msd) at 293K, 0.00692Aa^2, is 4% below the measured
0.00722(13)Aa^2 (B=0.57(1)Aa^2, N. M. Butt et al., Acta Cryst. A44 (1988)
396, https://doi.org/10.1107/S0108767387011929), and its entropy at 298K
implies phonon energies 1.1% higher than the measured one (P. Flubacher,
A. J. Leadbetter and J. A. Morrison, Phil. Mag. 4 (1959) 273,
https://doi.org/10.1080/14786435908233340). The phonons of the Materials
Project (mp-32) are softer: msd 0.00840Aa^2 at 293K, 16% above the
measured one.

Above 1eV the scattering cross section, 8.36b, is 1.9% below the measured
free atom value of 8.53(2)b (L. Koester, K. Knopf and W. Waschkowski,
Z. Phys. A 327 (1987) 129, https://doi.org/10.1007/BF01292400). About 1%
of this is from neutron-electron scattering, which NCrystal leaves out.

The site is cubic (-43m), so its displacements are isotropic (no uij).
"""

def mp_composer():
    # The data file with the phonon DOS of the Materials Project, from 2meV
    # (E^2 below) on a grid of 0.1meV.
    E, g, _ = compare.mp_phonon_dos( mpid )
    Eg = np.arange( 0.002, 0.0350, 0.0001 )
    d = np.interp( Eg, E, g )
    d = [ float( f'{x:.5g}' ) for x in d / d.max() ]
    comp = NC.NCMATComposer( str( matutils.subdir( 'input' ) / fn ) )
    comp.clear_comments()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         f'As {fn}, with the phonon DOS of the Materials',
                         f'Project (mp-{mpid}, pheasy) as its VDOS curve.' ] )
    comp.set_dyninfo_vdos( 'Ge', ( float( Eg[0] ), float( Eg[-1] ) ), d )
    return comp

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    matutils.write_ncmat( mp_composer(), fn_mp, where = 'output' )

if __name__ == '__main__':
    main()
