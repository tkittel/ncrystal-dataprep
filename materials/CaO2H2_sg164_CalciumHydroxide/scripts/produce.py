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

# The data file: structure and uij of Desgranges et al. 1993 (COD 1001768),
# and the VDOS curves of the earlier file (all phonon calculations found for
# Ca(OH)2 are unstable, so no replacement is proposed). Also data files with
# the phonondb and Materials Project curves, candidates shown on the
# validation page.

from scipy.optimize import brentq

from ncdataprep import matutils, review

fn = 'CaO2H2_sg164_CalciumHydroxide.ncmat'
fractions = { 'Ca' : 1 / 5, 'O' : 2 / 5, 'H' : 2 / 5 }
hall = 456 # spglib's number of the setting
cell = { 'a' : 3.589, 'b' : 3.589, 'c' : 4.911, 'alpha' : 90, 'beta' : 90,
         'gamma' : 120 }
spacegroup = 164
# Sites and uij (U11 U22 U33 U12 U13 U23) of COD 1001768:
sites = { 'Ca' : ( ( 0, 0, 0 ), ( 0.0042, 0.0042, 0.0145, 0.0021, 0, 0 ) ),
          'O' : ( ( 1/3, 2/3, 0.7663 ),
                  ( 0.0082, 0.0082, 0.0106, 0.0041, 0, 0 ) ),
          'H' : ( ( 1/3, 2/3, 0.5744 ),
                  ( 0.051, 0.051, 0.0157, 0.0255, 0, 0 ) ) }

header = """
Calcium hydroxide (Ca(OH)2, portlandite, trigonal, SG-164 / P-3m1)

Under usual conditions this phase exists from 0K until it decomposes into CaO
and water vapour, at about {tdec}K under 1 bar of water vapour (NIST-JANAF),
and at lower temperatures under lower water vapour pressures.

Structure converted from:

   "Hydrogen thermal motion in calcium hydroxide: Ca(OH)2"
   Desgranges, L., Grebille, D., Calvarin, G., Chevrier, G., Floquet, N.
   and Niepce, J.-C. [Acta Crystallographica B 49, 1993]
   DOI: https://dx.doi.org/10.1107/S0108768193003556
   Crystallography Open Database entry 1001768
   https://www.crystallography.net/cod/1001768.html

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

The anisotropic displacements (uij) are those measured by neutron
diffraction at room temperature, with one H site [4]. Only their shapes are
used, the magnitudes of the displacements follow from the VDOS curves.

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group. The
phonon calculations available for this material are unstable (they have
imaginary modes), and these curves are much too soft: they start at 5.0meV,
below which NCrystal extrapolates them as E^2, the measured entropy [6]
implies phonon energies {sd} higher at 298K, and the mean squared
displacements at 293K are {mh}Aa^2 (H), {mo}Aa^2 (O) and {mca}Aa^2
(Ca), while neutron diffraction [4,5] gives Ueq of about 0.04Aa^2 (H, or
0.03Aa^2 for each of three split H sites), 0.01Aa^2 (O) and 0.01Aa^2 (Ca).
From 80 to 300K, the measured Ueq [4] grow by 0.0126Aa^2 (H), 0.0052Aa^2 (O)
and 0.0045Aa^2 (Ca), and these msd by {dh}Aa^2, {do}Aa^2 and {dca}Aa^2.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for Ca(OH)2 (mp-23879) of its version of 2015-11-24. A later version
      is at:
    https://mdr.nims.go.jp/datasets/f5b9281b-dded-4072-9be7-00e15e28beb5
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: Desgranges, L. et al., Acta Crystallographica B 49 (1993) 812,
      https://doi.org/10.1107/S0108768193003556
 [5]: Busing, W. R. and Levy, H. A., "Neutron diffraction study of calcium
      hydroxide", Journal of Chemical Physics 26 (1957) 563,
      https://doi.org/10.1063/1.1743345
 [6]: M. W. Chase, "NIST-JANAF Thermochemical Tables, Fourth Edition",
      J. Phys. Chem. Ref. Data, Monograph 9 (1998), tables Ca-020, Ca-027
      and H-064, https://doi.org/10.18434/T42S31
"""

compatible = ( 'https://www.crystallography.net/cod/1008781.html',
               'https://www.crystallography.net/cod/1000045.html',
               'https://www.crystallography.net/cod/1529752.html',
               'https://www.materialsproject.org/materials/mp-23879' )

# The VDOS paragraphs of the variants with the curves of the phonon
# calculations (replacing that of the header and the reference to OCLIMAX):
variants = {
    'phonondb' : """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-23879 (P-3m1) in the later version of phonondb [2], made
at its relaxed cell, after symmetrising the force constants and leaving out
the imaginary modes ({nim} on a mesh of {mesh}, the lowest at {fmin}THz).
""",
    'c2' : """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-626644 in phonondb, a C2 structure with H off the 3-fold
axis, made at its relaxed cell (10% smaller in volume than measured),
after symmetrising the force constants and leaving out the imaginary modes
({nim} on a mesh of {mesh}, the lowest at {fmin}THz):
    https://mdr.nims.go.jp/datasets/5b9a8d57-0582-41cf-8eab-46698beb0ff2
""",
    'mp' : """\
The VDOS curves were calculated with Phonopy[1] from the force constants
of the Materials Project for mp-23879 (VASP and pheasy, with Born charges,
P-3m1 at its relaxed cell, 5% smaller in volume than measured), after
symmetrising them and leaving out the imaginary modes ({nim} on a mesh of
{mesh}, the lowest at {fmin}THz):
    https://www.materialsproject.org/materials/mp-23879
""" }
variants_end = """\
The measured entropy [6] implies phonon energies {sd} {hl} than those of
the curves at 298K, and the mean squared displacements at 293K are
{mh}Aa^2 (H), {mo}Aa^2 (O) and {mca}Aa^2 (Ca), while neutron
diffraction [4,5] gives Ueq of about 0.04Aa^2 (H), 0.01Aa^2 (O) and
0.01Aa^2 (Ca).
"""

def site_list():
    # (element, x, y, z, uij) of the sites.
    return [ ( lbl, *p, review.symmetrised_uij( u, p, cell, hall ) )
             for lbl, ( p, u ) in sites.items() ]

def composer( text ):
    return review.composer( text, cell, spacegroup, site_list() )

def old():
    return review.old_curves( matutils.subdir( 'input' ) / fn )

def softening( c, t = 298.15 ):
    # Phonon energies implied by the NIST-JANAF entropy at t, relative to
    # those of the curves c (as compare.softening).
    s = review.janaf_entropy( 'Ca-020', 5, t )
    return brentq( lambda f: review.entropy( c, fractions, t / ( 1 + f ) )
                   - s, -0.7, 2.0 )

def tdec():
    return review.decomposition_temperature( 'Ca-020', ( 'Ca-027', 'H-064' ) )

def msd_rise( c, t1, t2 ):
    # Rise of the msd (Aa^2, 4 decimals as text) per element of a composer
    # from t1 to t2 (K).
    m = [ { ai.atomData.displayLabel() : ai.msd for ai in c.load(
        f'temp={t}K;comp=bragg' ).info.atominfos } for t in ( t1, t2 ) ]
    return { e : f'{m[1][e] - m[0][e]:.4f}' for e in m[0] }

def text():
    c = review.with_curves( composer( '' ), old() )
    m = review.msd( c )
    d = msd_rise( c, 80, 300 )
    return header.replace( 'COMPATIBLE', '\n'.join(
        f'   {u}' for u in compatible ) ).format(
            tdec = f'{tdec():.0f}'[:-1] + '0', sd = f'{softening( old() ):.0%}',
            mh = m['H'], mo = m['O'], mca = m['Ca'], dh = d['H'],
            do = d['O'], dca = d['Ca'] )

def variant_curves( key ):
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / f'vdos_{key}.txt', fractions )

def variant_text( key ):
    # The header of the data file with the curves of output/vdos_<key>.txt.
    t = text()
    c = variant_curves( key )
    m = review.msd( review.with_curves( composer( '' ), c ) )
    p = review.phonopy_results( key )
    vdos = ( variants[key] + '\n' + variants_end ).format(
        nim = p['n_imaginary'], mesh = 'x'.join( str( n )
                                                for n in p['mesh'] ),
        fmin = f'{p["min_frequency_THz"]:.2f}',
        sd = f'{abs( softening( c ) ):.1%}',
        hl = 'higher' if softening( c ) > 0 else 'lower',
        mh = m['H'], mo = m['O'], mca = m['Ca'] )
    start = t.index( 'The VDOS curves were calculated' )
    refs = t.index( 'References:' )
    # (without the references to OCLIMAX, and to phonondb but for its
    # P-3m1 entry)
    cut = t.index( ' [3]:' if key == 'phonondb' else ' [2]:' )
    end = t.index( ' [4]:' )
    return t[:start] + vdos + '\n' + t[refs:cut] + t[end:]

def main():
    matutils.write_ncmat( review.with_curves( composer( text() ), old() ),
                          fn )
    for key in ( 'phonondb', 'c2', 'mp' ):
        matutils.write_ncmat( review.with_curves( composer(
            variant_text( key ) ), variant_curves( key ) ),
                              fn.replace( '.ncmat', f'_{key}.ncmat' ),
                              where = 'output' )

if __name__ == '__main__':
    main()
