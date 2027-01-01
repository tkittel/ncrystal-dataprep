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



# Writes PbS_sg225_LeadSulfide.ncmat as it is in NCrystal (the review found
# no error that a quick fix would correct). Also, in output/, the proposed
# PbS_sg225_LeadSulfide.ncmat, with the VDOS curves of the shell model fitted
# to the phonon frequencies measured at 296 K (scripts/shellmodel.py) and
# the header brought up to docs/ncmat_style.md, and two alternatives with
# the same header but other VDOS curves: PbS_sg225_LeadSulfide_phonondb.ncmat
# (phonopy on phonondb mp-21276 with its Born charges, the force constants
# behind the file in NCrystal, with imaginary modes left out) and
# PbS_sg225_LeadSulfide_mp.ncmat (phonopy on the force constants of the
# Materials Project for mp-21276).

import json
import lzma

import NCrystal as NC

from ncdataprep import matutils, phonons

fn = 'PbS_sg225_LeadSulfide.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
fn_mp = fn.replace( '.ncmat', '_mp.ncmat' )
a = 5.9362
elements = ( 'Pb', 'S' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/6c97c259-6390-4865-a396-'
                 'bdeca24bee2e' )
# Grid start of the VDOS curves (eV). Those of the shell model start at 1meV:
# there they are converged in the mesh (36^3 and 72^3 agree), below it the
# Gaussian broadening (0.3meV) raises g/E^2. From 1 to 2meV g/E^2 of Pb
# rises by 26% (the TA branches soften quickly), so a start at 2meV would
# put 8% of the 1/E^2 weight of Pb on the E^2 law below it, 1meV 3%. The
# DFT curves (phonopy meshes) are noisy below 2meV, where they start.
EMIN = { 'shellmodel' : 0.001, 'phonondb' : 0.002, 'mp' : 0.002 }

header = """
Lead sulfide (PbS, galena, cubic, SG-225 / Fm-3m)

Under usual conditions this phase exists from 0 to 1386K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, Rocksalt structure"
   Wyckoff, R. W. G. (1963)
   Crystallography Open Database entry 9008694
   https://www.crystallography.net/cod/9008694.html

Its lattice parameter is that of the NBS powder pattern (a=5.9362Aa at
26C, H. E. Swanson and R. K. Fuyat, NBS Circular 539, vol. II, 1953).

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/5000087.html
   https://www.crystallography.net/cod/9000001.html
   https://www.crystallography.net/cod/9013400.html
   https://www.crystallography.net/cod/9013401.html
   https://www.crystallography.net/cod/9013402.html
   https://www.crystallography.net/cod/9013403.html

The Materials Project entry of PbS is relaxed to a cell slightly distorted
from rock salt (space group Pnma at a tolerance of 0.01Aa, Fm-3m only at
0.1Aa, a=5.976Aa from its volume):

   https://www.materialsproject.org/materials/mp-21276

{vdos}
Both sites are cubic (m-3m), so their displacements are isotropic (no
uij).
"""

vdos_shellmodel = """
The VDOS curves were calculated from a shell model of the form of [1], with
both ions polarisable and nearest neighbour, Pb-Pb and S-S short range
forces, fitted for PbS_sg225_LeadSulfide.ncmat (not one of the published
models of [2]) to the phonon frequencies of PbS measured at 296K by
inelastic neutron scattering [2] (rms deviation {rms:.1f}%) and to the
elastic constants and the high frequency dielectric constant used there,
at a={a_model}Aa, on a mesh of {n}^3 wave vectors (Gaussian broadening of
0.3meV), with the E^2 law of sound waves below {emin:.0f}meV. Their mean
squared displacements at 293K, {msd_pb:.4f}Aa^2 (Pb) and {msd_s:.4f}Aa^2
(S), compare with the Debye-Waller factors measured by single crystal
X-ray diffraction at 298K [3], B=1.29(2)Aa^2 (Pb) and 1.23(4)Aa^2 (S),
0.0163Aa^2 and 0.0156Aa^2.

References:
 [1]: R. A. Cowley, W. Cochran, B. N. Brockhouse and A. D. B. Woods,
      "Lattice dynamics of alkali halide crystals. III. Theoretical",
      Physical Review 131 (1963) 1030,
      https://doi.org/10.1103/PhysRev.131.1030
 [2]: M. M. Elcombe, "The crystal dynamics of lead sulphide", Proceedings
      of the Royal Society of London A 300 (1967) 210,
      https://doi.org/10.1098/rspa.1967.0166
 [3]: Y. Noda, K. Masumoto, S. Ohba, Y. Saito, K. Toriumi, Y. Iwata and
      I. Shibuya, "Temperature dependence of atomic thermal parameters of
      lead chalcogenides, PbS, PbSe and PbTe", Acta Crystallographica C43
      (1987) 1443, https://doi.org/10.1107/S0108270187091509
"""

vdos_phonondb = """
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-21276 in phonondb [2], with the LO-TO splitting from its
Born charges, at its relaxed cell (a={a_pdb:.4f}Aa). This calculation has
imaginary modes (the transverse optic branch near the zone centre and the
lowest branch at X, {imag:.1f}% of all modes), which are left out. Their
mean squared displacements at 293K are {msd_pb:.4f}Aa^2 (Pb) and
{msd_s:.4f}Aa^2 (S).

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for PbS (mp-21276):
    {url}
"""

vdos_mp = """
The VDOS curves were calculated with Phonopy[1] from the force constants
of the Materials Project for mp-21276 [2] (pheasy), at its relaxed
cell (a={a_mp:.4f}Aa from the volume of the force constant calculation),
whose small distortion splits the transverse optic modes at the zone
centre (2.04 to 2.56THz). Imaginary modes near the zone centre
({imag:.2f}% of all modes) are left out. Their mean squared displacements at
293K are {msd_pb:.4f}Aa^2 (Pb) and {msd_s:.4f}Aa^2 (S).

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: The Materials Project, phonons of mp-21276,
      https://www.materialsproject.org/materials/mp-21276
"""

def cell_phonondb():
    # Lattice parameter (Aa) of the cubic cell of the phonondb calculation.
    with lzma.open( matutils.subdir( 'input' )
                    / 'phonondb_mp-21276_phonopy_params.yaml.xz', 'rt' ) as f:
        lines = f.read().split( 'unit_cell:' )[1].splitlines()
    i = next( i for i, t in enumerate( lines ) if 'lattice:' in t )
    return float( lines[i+1].split( '[' )[1].split( ',' )[0] )

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( a = a, b = a, c = a, alpha = 90, beta = 90, gamma = 90,
                     spacegroup = 225 )
    comp.set_atomsites( [ ( 'Pb', 0, 0, 0 ), ( 'S', 0.5, 0.5, 0.5 ) ] )
    return comp

def curves( key ):
    # The VDOS curves of output/vdos_<key>.txt for the data file: {element:
    # (egrid, density)}.
    f = matutils.subdir( 'output' ) / f'vdos_{key}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    return { el : phonons.ncmat_vdos( f, keys.index( el ) + 1,
                                      emin = EMIN[key] )
             for el in elements }

def msd_293( cv ):
    # msd at 293K of the elements with VDOS curves cv.
    c = composer( '' )
    for el, x in cv.items():
        c.set_dyninfo_vdos( el, *x )
    info = NC.directMultiCreate( c.create_ncmat(), 'temp=293K' ).info
    return { x.atomData.displayLabel() : x.msd for x in info.atominfos }

def imaginary( key ):
    # Percentage of imaginary modes on the mesh of scripts/phonons.py.
    r = json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                    .read_text() )[key]
    n = r['mesh'][0] * r['mesh'][1] * r['mesh'][2]
    return 100 * r['n_imaginary'] / ( 6 * n )

def write( name, vdos, key, **kw ):
    cv = curves( key )
    msd = msd_293( cv )
    text = header.replace( '{vdos}', vdos.lstrip( '\n' ).format(
        msd_pb = msd['Pb'], msd_s = msd['S'], **kw ) )
    comp = composer( text )
    for el, x in cv.items():
        comp.set_dyninfo_vdos( el, *x )
    matutils.write_ncmat( comp, name, where = 'output' )

def main():
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    out = matutils.subdir( 'output' )
    sm = json.loads( ( out / 'shellmodel_fit.json' ).read_text() )
    n = json.loads( ( out / 'shellmodel.json' ).read_text() )['mesh']
    write( fn, vdos_shellmodel, 'shellmodel',
           rms = 100 * sm['fit']['rms_deviation'], a_model = sm['model']['a'],
           n = n, emin = 1e3 * EMIN['shellmodel'] )
    write( fn_phonondb, vdos_phonondb, 'phonondb', a_pdb = cell_phonondb(),
           url = phonondb_url, imag = imaginary( 'phonondb' ) )
    ph = json.loads( ( out / 'phonons.json' ).read_text() )['mp']
    write( fn_mp, vdos_mp, 'mp', a_mp = ph['a'], imag = imaginary( 'mp' ) )

if __name__ == '__main__':
    main()
