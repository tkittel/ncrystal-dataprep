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


# Writes ZnS_sg216_Sphalerite.ncmat: zincblende structure with the lattice
# parameter of pure synthetic sphalerite of Skinner (1961, COD 9000107)
# instead of the less precise a=5.4145(90)Aa of Jumpertz (1955), VDOS curves
# of the file of NCrystal 4.4.6. Also output/ZnS_sg216_Sphalerite.ncmat, the
# proposed data file, with the VDOS curves of the later phonondb entry
# instead, which agree better with the heat capacity measured by Gurevich et
# al. (2016), and output/ZnS_sg216_Sphalerite_dfpt.ncmat, a candidate with
# the VDOS curves of the own DFPT calculation (scripts/dft.py).

import json

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'ZnS_sg216_Sphalerite.ncmat'
a = 5.4093

head = """
Zinc sulfide (ZnS, sphalerite, zinc blende, cubic, SG-216 / F-43m)

Under usual conditions this phase exists from 0 to 1293K.

Structure converted from:

   "Unit-cell edges of natural and synthetic sphalerites"
   Skinner, B. J. [American Mineralogist 46, 1961]
   Crystallography Open Database entry 9000107
   https://www.crystallography.net/cod/9000107.html

That paper has a=5.4093(2)Aa at 25C for pure synthetic ZnS. The electron
density study of Jumpertz (1955, COD 1100043) has the less precise
a=5.4145(90)Aa.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1100043.html
   https://www.crystallography.net/cod/1538617.html
   https://www.materialsproject.org/materials/mp-10695
"""

phonopy_ref = """\
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)"""

cp_ref = """\
Gurevich, V. M. et al., "Heat capacity and thermodynamic functions
      of sphalerite: Implication to sulfide solid-state galvanic cell
      measurements", Thermochimica Acta 641 (2016) 14,
      https://doi.org/10.1016/j.tca.2016.08.006"""

tail = """
Both sites are cubic (-43m), so their displacements are isotropic (no
uij).
"""

# The file of NCrystal 4.4.6, with the curves of Ramic:
header = head + f"""
The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.
They are too soft at low energies: their harmonic heat capacity is above
the measured one [4] by 17% at 20K, 5.6% at 50K and 1.5% at 100K.

References:
{phonopy_ref}
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for ZnS (mp-10695) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/e55ae1b3-b556-49b8-a1bd-83a061435410
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: {cp_ref}
""" + tail

# The proposed file, with the curves of phonondb (output/vdos_phonondb.txt
# of scripts/phonons.py, at the cell of output/phonons.json):
header_phonondb = head + f"""
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-10695 (with Born charges) in phonondb [2], made at its
relaxed cell (a=5.3551Aa). Their harmonic heat capacity is above the
measured one [3] by 6% at 20K, 2.3% at 50K and 0.4% at 100K (acoustic
phonons slightly too soft), and their entropy at 300K is 0.2% below the
measured one.

References:
{phonopy_ref},
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: phonondb of A. Togo, ZnS (mp-10695):
    https://mdr.nims.go.jp/datasets/e55ae1b3-b556-49b8-a1bd-83a061435410
 [3]: {cp_ref}
""" + tail

# The candidate with the curves of the own DFPT calculation
# (output/vdos_dfpt.txt of scripts/dft.py, at the cell of the data file).
fn_dfpt = 'ZnS_sg216_Sphalerite_dfpt.ncmat'

# Numbers quoted in its header (printed by scripts/plots.py): the measured
# phonon frequencies against the branches (rms and mean of nu/nu_calc-1, %),
# Cv/Cp-1 against Gurevich et al. at 20, 50 and 100K and S/S-1 at 300K (%),
# and the msd at 285K against Moss et al. (%).
quoted_dfpt = { 'rms' : '2.5', 'mean' : '1.9', 'c20' : '10', 'c50' : '3.9',
                'c100' : '2.4', 's300' : '1.2', 'dzn' : '+0.9',
                'ds' : '-2.3' }

header_dfpt = head + f"""
The VDOS curves were calculated for NCrystal by density functional
perturbation theory (Quantum ESPRESSO {{qe}}, PBE, SG15 ONCV pseudopotentials,
{{ecut:g}} Ry, {{k}} k-points and {{q}} q-points, with Born charges and
dielectric tensor for the LO-TO splitting) at the cell of Skinner
(a=5.4093Aa), and Phonopy[1]. PBE favours a larger cell: the pressure on
this one is {{p:.2f}} GPa. The Fourier interpolation of the {{q}} q-points gives
transverse acoustic frequencies {{igl:.1f}}% below a direct calculation
halfway from Gamma to L ({{igx:.1f}}% halfway to X).

The phonon frequencies measured at room temperature [2] are {{rms}}% (rms)
from the branches of the calculation, {{mean}}% above them on average. The
harmonic heat capacity is above the measured one [3] by {{c20}}% at 20K,
{{c50}}% at 50K and {{c100}}% at 100K, and the entropy at 300K is {{s300}}%
above the measured one (curves too soft). The mean squared displacements
at 285K are {{dzn}}% (Zn) and {{ds}}% (S) from those measured by neutron
diffraction [4].

References:
{phonopy_ref},
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: N. Vagelatos, D. Wehe and J. S. King, "Phonon dispersion and phonon
      densities of states for ZnS and ZnTe", J. Chem. Phys. 60 (1974)
      3613, https://doi.org/10.1063/1.1681581
 [3]: {cp_ref}
 [4]: B. Moss, R. K. McMullan and T. F. Koetzle, "Temperature dependence
      of thermal vibrations in cubic ZnS: A comparison of anharmonic
      models", J. Chem. Phys. 73 (1980) 495,
      https://doi.org/10.1063/1.439845
""" + tail

def dfpt_header():
    # header_dfpt with the settings, pressure and interpolation checks of
    # output/dft.json.
    d = json.loads( ( matutils.subdir( 'output' ) / 'dft.json'
                      ).read_text() )
    s, c = d['dft'], d['checks']
    def ta( k ):
        # Interpolated over direct frequency - 1 of the TA pair (%).
        return 100 * ( 1 - c[k]['interpolated_thz'][0]
                       / c[k]['direct_thz'][0] )
    return header_dfpt.format(
        qe = s['code'].split()[-1], ecut = s['ecutwfc_ry'],
        k = 'x'.join( map( str, s['kgrid'] ) ),
        q = 'x'.join( map( str, s['qgrid'] ) ), p = d['pressure_kbar'] / 10,
        igl = ta( 'GL' ), igx = ta( 'GX' ), **quoted_dfpt )

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 216 )
    comp.set_atomsites( [ ( 'Zn', 0, 0, 0 ), ( 'S', 0.25, 0.25, 0.25 ) ] )
    return comp

def main():
    comp = composer( header )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    comp = composer( header_phonondb )
    curves = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    for col, el in ( ( 1, 'S' ), ( 2, 'Zn' ) ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos( curves, col ) )
    matutils.write_ncmat( comp, fn, where = 'output' )
    comp = composer( dfpt_header() )
    curves = matutils.subdir( 'output' ) / 'vdos_dfpt.txt'
    for col, el in ( ( 1, 'Zn' ), ( 2, 'S' ) ):
        comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos( curves, col ) )
    matutils.write_ncmat( comp, fn_dfpt, where = 'output' )

if __name__ == '__main__':
    main()
