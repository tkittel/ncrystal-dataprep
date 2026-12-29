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


# Writes KBr_sg225_PotassiumBromide.ncmat as it is in NCrystal (the review
# found no error that a quick fix would correct). Also, in output/, the
# proposed KBr_sg225_PotassiumBromide.ncmat, with the VDOS curves of
# phonondb mp-23251 (with the LO-TO splitting from its Born charges) and the
# header brought up to docs/ncmat_style.md, shown on the validation page as
# a candidate, and KBr_sg225_PotassiumBromide_shellmodel.ncmat, the same with
# the VDOS curves of the shell model fitted to the phonon frequencies
# measured at 90 K (scripts/shellmodel.py), an alternative.

import json
import lzma

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'KBr_sg225_PotassiumBromide.ncmat'
fn_shellmodel = fn.replace( '.ncmat', '_shellmodel.ncmat' )
a = 6.6
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/a9c62dd8-dc6f-411b-9f86-'
                 '352f32b5d1b6' )

header = """
Potassium bromide (KBr, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1007K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, rocksalt structure"
   Wyckoff, R. W. G. (1963)
   Crystallography Open Database entry 9008650
   https://www.crystallography.net/cod/9008650.html

Its lattice parameter is that of the NBS powder pattern (a=6.6000Aa at
25C, H. E. Swanson and E. Tatge, NBS Circular 539, vol. I, 1953).

This crystal structure is also compatible with structure obtained from:

   https://www.materialsproject.org/materials/mp-23251

The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-23251 in phonondb [2], with the LO-TO splitting from its
Born charges, at its relaxed cell (a={a_pdb:.4f}Aa). Their mean squared
displacements at 293K, {msd_k:.4f}Aa^2 (K) and {msd_br:.4f}Aa^2 (Br), agree with
the Debye-Waller factor measured by neutron powder diffraction at room
temperature [3], B=2.33(9)Aa^2 (0.0295(11)Aa^2).

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for KBr (mp-23251):
    {url}
 [3]: Butt, N. M., Ahmed, N., Beg, M. M., Atta, M. A., Aslam, J. and Khan,
      Q. H., "The Debye-Waller factor of KBr by powder elastic neutron
      diffraction", Acta Crystallographica A32 (1976) 674,
      https://doi.org/10.1107/S0567739476001435

Both sites are cubic (m-3m), so their displacements are isotropic (no
uij).
"""

vdos_shellmodel = """
The VDOS curves were calculated from a shell model of the form of [1], with
both ions polarisable and nearest neighbour and Br-Br short range forces,
fitted to the phonon frequencies of KBr measured at 90K by inelastic
neutron scattering [2] (rms deviation {rms:.1f}%) and to the high frequency
dielectric constant at 2K, {eps:.2f} [3], at a={a_model}Aa, on a mesh of
{n}^3 wave vectors (Gaussian broadening of 0.3meV). Their mean squared
displacements at 293K are {msd_k:.4f}Aa^2 (K) and {msd_br:.4f}Aa^2 (Br): at room
temperature the phonon frequencies are lower than at 90K.

References:
 [1]: R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods,
      "Lattice dynamics of alkali halide crystals. III. Theoretical",
      Physical Review 131 (1963) 1030, https://doi.org/10.1103/PhysRev.131.1030
 [2]: A. D. B. Woods, B. N. Brockhouse, R. A. Cowley and W. Cochran,
      "Lattice dynamics of alkali halide crystals. II. Experimental studies
      of KBr and NaI", Physical Review 131 (1963) 1025,
      https://doi.org/10.1103/PhysRev.131.1025
 [3]: R. P. Lowndes and D. H. Martin, "Dielectric dispersion and the
      structures of ionic lattices", Proceedings of the Royal Society of
      London A 308 (1969) 473, https://doi.org/10.1098/rspa.1969.0021
"""

def variant_header( vdos ):
    # The header with the paragraph on the VDOS curves and the references
    # replaced.
    start = header.index( 'The VDOS curves were calculated' )
    end = header.index( 'Both sites are cubic' )
    return header[:start] + vdos.lstrip( '\n' ) + '\n' + header[end:]

def cell_phonondb():
    # Lattice parameter (Aa) of the cubic cell of the phonondb calculation.
    with lzma.open( matutils.subdir( 'input' )
                    / 'phonondb_mp-23251_phonopy_params.yaml.xz', 'rt' ) as f:
        lines = f.read().split( 'unit_cell:' )[1].splitlines()
    i = next( i for i, t in enumerate( lines ) if 'lattice:' in t )
    return float( lines[i+1].split( '[' )[1].split( ',' )[0] )

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = a, alpha = 90, beta = 90, gamma = 90,
                     spacegroup = 225 )
    comp.set_atomsites( [ ( 'K', 0, 0, 0 ), ( 'Br', 0.5, 0.5, 0.5 ) ] )
    return comp

def curves( key = 'phonondb' ):
    # The VDOS curves of phonondb (or of the shell model) for the data file:
    # {element: (egrid, density)}.
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    return { el : phonons.ncmat_vdos( f, keys.index( el ) + 1 )
             for el in ( 'K', 'Br' ) }

def msd_293( c ):
    # msd at 293K of the elements of a composer.
    info = NC.directMultiCreate( c.create_ncmat(), 'temp=293K' ).info
    return { x.atomData.displayLabel() : x.msd for x in info.atominfos }

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    c = composer( '' )
    for el, cv in curves().items():
        c.set_dyninfo_vdos( el, *cv )
    msd = msd_293( c )
    comp = composer( header.format( a_pdb = cell_phonondb(), url = phonondb_url,
                                    msd_k = msd['K'], msd_br = msd['Br'] ) )
    for el, cv in curves().items():
        comp.set_dyninfo_vdos( el, *cv )
    matutils.write_ncmat( comp, fn, where = 'output' )
    sm = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel_fit.json' )
                     .read_text() )
    n = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                    .read_text() )['mesh']
    c = composer( '' )
    for el, cv in curves( 'shellmodel' ).items():
        c.set_dyninfo_vdos( el, *cv )
    msd = msd_293( c )
    comp = composer( variant_header( vdos_shellmodel.format(
        rms = 100 * sm['fit']['rms_deviation'], eps = sm['fit']['eps_inf'],
        a_model = sm['model']['a'], n = n, msd_k = msd['K'],
        msd_br = msd['Br'] ) ) )
    for el, cv in curves( 'shellmodel' ).items():
        comp.set_dyninfo_vdos( el, *cv )
    matutils.write_ncmat( comp, fn_shellmodel, where = 'output' )

if __name__ == '__main__':
    main()
