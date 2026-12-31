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





# Writes results/C_sg227_Diamond.ncmat: the header rewritten, the data lines
# as in the file of NCrystal 4.4.6 (structure of Wyckoff 1963, COD 9008564,
# VDOS digitised from Xie et al. 1999). Also output/C_sg227_Diamond_mp.ncmat,
# the same with the VDOS of the Materials Project (mp-66), for comparisons.

import NCrystal as NC
import numpy as np

from ncdataprep import compare, matutils

fn = 'C_sg227_Diamond.ncmat'
fn_mp = 'C_sg227_Diamond_mp.ncmat'
mpid = 66

header = """
Diamond (C, cubic, SG-227 / Fd-3m)

Under usual conditions this phase is metastable (graphite is the stable
form of carbon), but it persists from 0K to far above room temperature.

Structure converted from:

   "Second edition. Interscience Publishers, New York, New York"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008564
   https://www.crystallography.net/cod/9008564.html

That entry (AMCSD 0011242) has a=3.56679Aa, within 0.01% of precision
measurements at 293 to 298K (the first two entries below).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012290.html
   https://www.crystallography.net/cod/9011997.html
   https://www.crystallography.net/cod/2300702.html
   https://www.materialsproject.org/materials/mp-66

The VDOS curve was digitised by T. Kittelmann with the engauge digitizer
software from Figure 9 (the curve at 0GPa) of:

   "High-pressure thermal expansion, bulk modulus, and phonon structure of
    diamond"
   J. Xie, S. P. Chen, J. S. Tse, S. de Gironcoli and S. Baroni
   Phys. Rev. B 60 (1999) 9444
   DOI: https://dx.doi.org/10.1103/PhysRevB.60.9444

It agrees with the phonons of the Materials Project (mp-66): mean squared
displacement (msd) at 293K 0.00181Aa^2 for both. The neutron powder
refinement of A. Houben et al., J. Appl. Cryst. 56 (2023) 633 (COD
2300702) gives 0.00171Aa^2 (a second refinement of the same sample, COD
2300703, gives 0.00050Aa^2). The heat capacity is 1.6 to 2.4% below the
measured one from 160 to 300K, and the entropy at 300K 1.5% below that
integrated from it (R. J. Corruccini and J. J. Gniewek, NBS Monograph 21
(1960), Table 4, https://doi.org/10.6028/NBS.MONO.21).

Known problem: from 15 to 60K the heat capacity is 10 to 15% above the
measured one, which a harmonic heat capacity can not be. The curve starts
at 40.5meV, and NCrystal extends it below as E^2 (1.1% of the modes), with
a Debye temperature at 0K of 2110K against 2200K measured (NBS Monograph
21, Table 3). This part carries little of the msd (within 1.4% of that of
the Materials Project at all temperatures).

The site is cubic (-43m), so its displacements are isotropic (no uij).
"""

def mp_composer():
    # The data file with the phonon DOS of the Materials Project, from 10meV
    # (E^2 below) on a grid of 0.5meV.
    E, g, _ = compare.mp_phonon_dos( mpid )
    Eg = np.arange( 0.010, 0.165, 0.0005 )
    d = np.interp( Eg, E, g )
    d = [ float( f'{x:.5g}' ) for x in d / d.max() ]
    comp = NC.NCMATComposer( str( matutils.subdir( 'input' ) / fn ) )
    comp.clear_comments()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         f'As {fn}, with the phonon DOS of the Materials',
                         f'Project (mp-{mpid}, pheasy) as its VDOS curve.' ] )
    comp.set_dyninfo_vdos( 'C', ( float( Eg[0] ), float( Eg[-1] ) ), d )
    return comp

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( matutils.with_header( src, header ), fn )
    matutils.write_ncmat( mp_composer(), fn_mp, where = 'output' )

if __name__ == '__main__':
    main()
