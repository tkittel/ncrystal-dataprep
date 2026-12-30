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


# Writes AgBr_sg225_SilverBromide.ncmat as it is in NCrystal (the review
# found no error that a quick fix would correct). Also, in output/, the
# proposed AgBr_sg225_SilverBromide.ncmat, with the VDOS curves of the shell
# model fitted to the phonon frequencies measured at 85 K
# (scripts/shellmodel.py) and the header brought up to docs/ncmat_style.md,
# AgBr_sg225_SilverBromide_phonondb.ncmat, the same with the VDOS curves of
# phonondb mp-23231 (with the LO-TO splitting from its Born charges), an
# alternative, and AgBr_sg225_SilverBromide_mp.ncmat, with those of the
# force constants of the Materials Project (mp-23231), compared in the
# README only.

import json
import lzma

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'AgBr_sg225_SilverBromide.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
a = 5.7745
emin = 0.001 # eV
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/cd5771d6-f15d-4e6c-b843-'
                 'eb405fd98477' )
# Mean B (Aa^2) of AgBr at room temperature, Srinivas and Sirdeshmukh 1984.
b_mean, b_mean_err = 2.14, 0.06

header = """
Silver bromide (AgBr, bromargyrite, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 705K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, rocksalt structure"
   Wyckoff, R. W. G. (1963)
   Crystallography Open Database entry 9008596
   https://www.crystallography.net/cod/9008596.html

Its lattice parameter is that of the NBS powder pattern (a=5.7745Aa at
26C, H. E. Swanson, R. K. Fuyat and G. M. Ugrinic, NBS Circular 539,
vol. IV, 1955).

This crystal structure is also compatible with structures obtained from:

   https://www.crystallography.net/cod/9011682.html (a=5.7721Aa)
   https://www.materialsproject.org/materials/mp-23231

The VDOS curves were calculated from a shell model of the form of [1], with
both ions polarisable and nearest neighbour and Br-Br short range forces,
fitted to the phonon frequencies of AgBr measured at 85K by inelastic
neutron scattering [2] (rms deviation {rms:.1f}%) and to the high frequency
dielectric constant at 2K, 4.68 [3] (model {eps:.2f}), at a={a_model}Aa, on a
mesh of {n}^3 wave vectors (Gaussian broadening of 0.3meV). Their mean
squared displacements at 293K are {msd_ag:.4f}Aa^2 (Ag) and {msd_br:.4f}Aa^2
(Br): their mass weighted mean, B={b:.2f}Aa^2, agrees with the mean
Debye-Waller factor measured by X-ray powder diffraction at room
temperature [4], B={b_mean}({b_err:.0f})Aa^2.

References:
 [1]: R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods,
      "Lattice dynamics of alkali halide crystals. III. Theoretical",
      Physical Review 131 (1963) 1030, https://doi.org/10.1103/PhysRev.131.1030
 [2]: B. Dorner, W. von der Osten and W. Buhrer, "Lattice dynamics of
      AgBr", Journal of Physics C 9 (1976) 723,
      https://doi.org/10.1088/0022-3719/9/5/013
 [3]: R. P. Lowndes and D. H. Martin, "Dielectric dispersion and the
      structures of ionic lattices", Proceedings of the Royal Society of
      London A 308 (1969) 473, https://doi.org/10.1098/rspa.1969.0021
 [4]: K. Srinivas and D. B. Sirdeshmukh, "X-ray determination of the
      Debye-Waller factors and Debye temperatures of AgCl and AgBr",
      Pramana 23 (1984) 595, https://doi.org/10.1007/BF02846681

Both sites are cubic (m-3m), so their displacements are isotropic (no
uij).
"""

vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-23231 in phonondb [2], with the LO-TO splitting from its
Born charges, at its relaxed cell (a={a_pdb:.4f}Aa). Their mean squared
displacements at 293K are {msd_ag:.4f}Aa^2 (Ag) and {msd_br:.4f}Aa^2 (Br).

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for AgBr (mp-23231):
    {url}
"""

vdos_mp = """
The VDOS curves were calculated with Phonopy from the force constants of
the Materials Project for mp-23231 (pheasy), with the LO-TO splitting from
its Born charges, at their relaxed cell. Their mean squared displacements
at 293K are {msd_ag:.4f}Aa^2 (Ag) and {msd_br:.4f}Aa^2 (Br).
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
                    / 'phonondb_mp-23231_phonopy_params.yaml.xz', 'rt' ) as f:
        lines = f.read().split( 'unit_cell:' )[1].splitlines()
    i = next( i for i, t in enumerate( lines ) if 'lattice:' in t )
    return float( lines[i+1].split( '[' )[1].split( ',' )[0] )

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = a, alpha = 90, beta = 90, gamma = 90,
                     spacegroup = 225 )
    comp.set_atomsites( [ ( 'Ag', 0, 0, 0 ), ( 'Br', 0.5, 0.5, 0.5 ) ] )
    return comp

def curves( key ):
    # The VDOS curves of output/vdos_<key>.txt for the data file: {element:
    # (egrid, density)}, from emin (NCrystal extrapolates as E^2 below: the
    # transverse acoustic branches of AgBr are so low that from the default
    # 2meV this would raise the msd of phonondb by 4%).
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    return { el : phonons.ncmat_vdos( f, keys.index( el ) + 1,
                                     emin = emin )
             for el in ( 'Ag', 'Br' ) }

def msd_293( c ):
    # msd at 293K of the elements of a composer.
    info = NC.directMultiCreate( c.create_ncmat(), 'temp=293K' ).info
    return { x.atomData.displayLabel() : x.msd for x in info.atominfos }

def mean_b( msd ):
    # Mass weighted mean B (Aa^2) of the msd of Ag and Br (Aa^2).
    m = { el : NC.atomDB( el ).averageMassAMU() for el in msd }
    return 8 * 3.141592653589793**2 * sum( m[e] * msd[e] for e in msd ) / sum(
        m.values() )

def write( text, key, filename ):
    # Writes output/filename with the header text(msd_ag, msd_br, b) (msd at
    # 293K and their mass weighted mean B) and the curves of key.
    c = composer( '' )
    for el, cv in curves( key ).items():
        c.set_dyninfo_vdos( el, *cv )
    msd = msd_293( c )
    comp = composer( text( msd_ag = msd['Ag'], msd_br = msd['Br'],
                           b = mean_b( msd ) ) )
    for el, cv in curves( key ).items():
        comp.set_dyninfo_vdos( el, *cv )
    matutils.write_ncmat( comp, filename, where = 'output' )

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    sm = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel_fit.json' )
                     .read_text() )
    n = json.loads( ( matutils.subdir( 'output' ) / 'shellmodel.json' )
                    .read_text() )['mesh']
    write( lambda **k: header.format(
        rms = 100 * sm['fit']['rms_deviation'], eps = sm['fit']['eps_inf'],
        a_model = sm['model']['a'], n = n, b_mean = b_mean,
        b_err = 100 * b_mean_err, **k ), 'shellmodel', fn )
    write( lambda **k: variant_header( vdos_phonondb ).format(
        a_pdb = cell_phonondb(), url = phonondb_url, **k ), 'phonondb',
           fn_phonondb )
    write( lambda **k: variant_header( vdos_mp ).format( **k ), 'mp', fn_mp )

if __name__ == '__main__':
    main()
