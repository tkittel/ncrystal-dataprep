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


# Writes NaF_sg225_SodiumFlouride.ncmat to results/: structure of
# Deshpande (1961, COD 9007457, at 29.6C, the a=4.62Aa of NCrystal 4.4.6 is
# in kX units), VDOS curves of the file of NCrystal 4.4.6, with their known
# problems stated. Also, in output/, the proposed data file
# NaF_sg225_SodiumFlouride.ncmat (same structure, VDOS curves of the shell
# model of Buyers 1967, scripts/shellmodel.py, header following
# docs/ncmat_style.md), a copy of it as NaF_sg225_SodiumFlouride_buyers.ncmat
# (the candidate in the README), and NaF_sg225_SodiumFlouride_phonondb.ncmat
# with the VDOS curves of phonondb with the LO-TO splitting, the alternative
# shown on the validation page.

import json
import lzma

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'NaF_sg225_SodiumFlouride.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_buyers = fn.replace( '.ncmat', '_buyers.ncmat' )
a = 4.6340

header = """
Sodium fluoride (NaF, villiaumite, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1269K.

Structure converted from:

   "Thermal expansion of sodium fluoride and sodium bromide"
   Deshpande, V. T. [Acta Crystallographica 14, 1961]
   DOI: https://dx.doi.org/10.1107/S0365110X61002357
   Crystallography Open Database entry 9007457
   https://www.crystallography.net/cod/9007457.html

That entry has a=4.634Aa at 29.6C, in agreement with NBS Circular 539,
vol. I (a=4.6342Aa at 25C) and Straumanis et al. (1939, a=4.6328Aa at
25C). Crystallography Open Database entry 9008679 (Wyckoff 1963) has
a=4.62Aa, apparently a value in kX units (4.629Aa).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1562978.html
   https://www.materialsproject.org/materials/mp-682

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group.

These curves start at 13.5meV (NCrystal extends them as E^2 below) and end
at 43.2meV, without the LO branch, which measurements put at 52.3meV at the
zone centre [4]. Their heat capacity is 39 to 51% above that measured from
2.3 to 20K [5], their mean squared displacements at 293K are 5 to 11% above
the X-ray values [6,7], and the entropy of NIST-JANAF [8] implies phonon
energies 2.5 to 5.3% above theirs from 100 to 298.15K.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for NaF (mp-682) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/5cd3f5f6-cf68-4b2e-a68c-260039764f96
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: W. J. L. Buyers, "Lattice dynamics of sodium fluoride", Physical
      Review 153 (1967) 923, https://doi.org/10.1103/PhysRev.153.923
 [5]: J. A. Birch, J. G. Collins and G. K. White, Aust. J. Phys. 32 (1979)
      463, https://doi.org/10.1071/PH790463
 [6]: C. J. Howard and R. D. G. Jones, Acta Cryst. A33 (1977) 776,
      https://doi.org/10.1107/S0567739477001922
 [7]: V. C. Sharma, Acta Cryst. A30 (1974) 299,
      https://doi.org/10.1107/S0567739474000659, erratum Acta Cryst. A31
      (1975) 157, https://doi.org/10.1107/S0567739475000307
 [8]: NIST-JANAF Thermochemical Tables, table F-033 (sodium fluoride),
      https://doi.org/10.18434/T42S31

Both sites are cubic (m-3m), so their displacements are isotropic (no
uij).
"""

# The paragraphs on the VDOS curves and the references of the variants
# (replacing those of the header):
vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-682 (with Born charges, so with the LO-TO splitting) in
phonondb [2], made at its relaxed cell (a={a:.4f}Aa).

Their mean squared displacements at 293K are within 2% of the X-ray values
of [3] and [4], but their acoustic modes are too soft: their heat capacity
is 12 to 17% above that measured from 2.3 to 20K [5], and their TA
frequency at X 4.5% below that measured at room temperature [6].

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for NaF (mp-682):
    https://mdr.nims.go.jp/datasets/5cd3f5f6-cf68-4b2e-a68c-260039764f96
 [3]: C. J. Howard and R. D. G. Jones, Acta Cryst. A33 (1977) 776,
      https://doi.org/10.1107/S0567739477001922
 [4]: V. C. Sharma, Acta Cryst. A30 (1974) 299,
      https://doi.org/10.1107/S0567739474000659, erratum Acta Cryst. A31
      (1975) 157, https://doi.org/10.1107/S0567739475000307
 [5]: J. A. Birch, J. G. Collins and G. K. White, Aust. J. Phys. 32 (1979)
      463, https://doi.org/10.1071/PH790463
 [6]: W. J. L. Buyers, "Lattice dynamics of sodium fluoride", Physical
      Review 153 (1967) 923, https://doi.org/10.1103/PhysRev.153.923
"""

vdos_buyers = """
The VDOS curves were calculated from the shell model VI of [1] (Table III
there), fitted to the phonon dispersion of NaF measured by inelastic
neutron scattering at room temperature, at a={a_model}Aa (with which the
model gives the model frequencies of Table V there), on a mesh of {n}^3
wave vectors (Gaussian broadening of 0.3meV). The curves thus describe the
phonons at room temperature.

Their heat capacity agrees within 2.4% with that measured from 2.3 to 20K
[2] (scatter below 1.5%), and the entropy of NIST-JANAF [3] implies phonon
energies within 1.1% of theirs from 100 to 298.15K. Their mean squared
displacements at 293K are 5% below the X-ray value of [4] (0.01146Aa^2,
95% limits 2.8%) and 4 to 6% below that of [5].

References:
 [1]: W. J. L. Buyers, "Lattice dynamics of sodium fluoride", Physical
      Review 153 (1967) 923, https://doi.org/10.1103/PhysRev.153.923
 [2]: J. A. Birch, J. G. Collins and G. K. White, Aust. J. Phys. 32 (1979)
      463, https://doi.org/10.1071/PH790463
 [3]: NIST-JANAF Thermochemical Tables, table F-033 (sodium fluoride),
      https://doi.org/10.18434/T42S31
 [4]: C. J. Howard and R. D. G. Jones, Acta Cryst. A33 (1977) 776,
      https://doi.org/10.1107/S0567739477001922
 [5]: V. C. Sharma, Acta Cryst. A30 (1974) 299,
      https://doi.org/10.1107/S0567739474000659, erratum Acta Cryst. A31
      (1975) 157, https://doi.org/10.1107/S0567739475000307
"""

def cell_phonondb():
    # Lattice parameter (Aa) of the cubic cell of the phonondb calculation.
    with lzma.open( matutils.subdir( 'input' )
                    / 'phonondb_mp-682_phonopy_params.yaml.xz', 'rt' ) as f:
        lines = f.read().split( 'unit_cell:' )[1].splitlines()
    i = next( i for i, t in enumerate( lines ) if 'lattice:' in t )
    return float( lines[i+1].split( '[' )[1].split( ',' )[0] )

def variant_header( vdos ):
    # The header with the paragraph on the VDOS curves and the references
    # replaced.
    start = header.index( 'The VDOS curves were calculated' )
    end = header.index( 'Both sites are cubic' )
    return header[:start] + vdos.lstrip( '\n' ) + '\n' + header[end:]

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = a, alpha = 90, beta = 90, gamma = 90,
                     spacegroup = 225 )
    comp.set_atomsites( [ ( 'Na', 0, 0, 0 ), ( 'F', 0.5, 0.5, 0.5 ) ] )
    return comp

def main():
    comp = composer( header )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    matutils.write_ncmat( comp, fn )
    sm = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                     .read_text() )
    for key, f, vdos in (
            ( 'phonondb', fn_phonondb,
              vdos_phonondb.format( a = cell_phonondb() ) ),
            ( 'buyers', fn_buyers,
              vdos_buyers.format( a_model = sm['model']['a'],
                                  n = sm['mesh'] ) ) ):
        comp = composer( variant_header( vdos ) )
        curves = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
        keys = curves.read_text().splitlines()[2].split()[3:]
        for el in ( 'Na', 'F' ):
            comp.set_dyninfo_vdos( el, *phonons.ncmat_vdos(
                curves, keys.index( el ) + 1 ) )
        for g in ( ( fn, f ) if key == 'buyers' else ( f, ) ):
            matutils.write_ncmat( comp, g, where = 'output' )

if __name__ == '__main__':
    main()
