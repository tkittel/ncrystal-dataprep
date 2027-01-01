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

# The data file: structure of Catti et al. 1995 (COD 9006330) with the uij of
# Desgranges et al. 1996 (single crystal, 298K), and the VDOS curves of the
# earlier file (all phonon calculations found for Mg(OH)2 are unstable, so no
# replacement is proposed). Also data files with the phonondb curves,
# candidates shown on the validation page.

from scipy.optimize import brentq

from ncdataprep import matutils, review

fn = 'MgO2H2_sg164_MagnesiumHydroxide.ncmat'
fractions = { 'Mg' : 1 / 5, 'O' : 2 / 5, 'H' : 2 / 5 }
hall = 456 # spglib's number of the setting
cell = { 'a' : 3.14979, 'b' : 3.14979, 'c' : 4.7702, 'alpha' : 90,
         'beta' : 90, 'gamma' : 120 }
spacegroup = 164
# Sites of COD 9006330, and uij (U11 U22 U33 U12 U13 U23) from u11 and u33
# (1e-4 Aa^2) of L. Desgranges et al., Acta Cryst. B 52 (1996) 82, Table 2
# (one H site, 298K):
def _uij( u11, u33 ):
    return ( u11 * 1e-4, u11 * 1e-4, u33 * 1e-4, u11 * 5e-5, 0, 0 )

sites = { 'Mg' : ( ( 0, 0, 0 ), _uij( 61, 165 ) ),
          'O' : ( ( 1/3, 2/3, 0.2203 ), _uij( 74, 133 ) ),
          'H' : ( ( 1/3, 2/3, 0.413 ), _uij( 484, 181 ) ) }

header = """
Magnesium hydroxide (Mg(OH)2, brucite, trigonal, SG-164 / P-3m1)

Under usual conditions this phase exists from 0K until it decomposes into MgO
and water vapour, at about {tdec}K under 1 bar of water vapour (NIST-JANAF),
and at lower temperatures under lower water vapour pressures.

Structure converted from:

   "Static compression and H disorder in brucite, Mg(OH)2, to 11 GPa: a
    powder neutron diffraction study" (at ambient pressure)
   Catti, M., Ferraris, G., Hull, S. and Pavese, A. [Physics and Chemistry
   of Minerals 22, 1995]
   DOI: https://dx.doi.org/10.1007/BF00202300
   Crystallography Open Database entry 9006330
   https://www.crystallography.net/cod/9006330.html

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

The anisotropic displacements (uij) are those measured by single crystal
neutron diffraction at 298K, with one H site [6]. Only their shapes are used,
the magnitudes of the displacements follow from the VDOS curves.

The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group. The
phonon calculations available for this material are unstable (they have
imaginary modes), and these curves are too soft: they start at 11meV, below
which NCrystal extrapolates them as E^2, the measured entropy [5] implies
phonon energies {sd} higher at 298K, and the mean squared displacements at
293K are {mh}Aa^2 (H), {mo}Aa^2 (O) and {mmg}Aa^2 (Mg), while neutron
diffraction gives Ueq of 0.038Aa^2 (H, or 0.030Aa^2 for each of three split
H sites), 0.009Aa^2 (O) and 0.010Aa^2 (Mg) [6], and 0.031Aa^2 (H), 0.005Aa^2
(O) and 0.005Aa^2 (Mg) [4]. From 70 to 298K, the measured Ueq [6] grow by
0.0103Aa^2 (H), 0.0029Aa^2 (O) and 0.0031Aa^2 (Mg), and these msd by
{dh}Aa^2, {do}Aa^2 and {dmg}Aa^2.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for Mg(OH)2 (mp-30247) of its version of 2015-11-24. A later version
      is at:
    https://mdr.nims.go.jp/datasets/0cd371ad-3813-43ea-ba14-8aae0c0872b0
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: Catti, M. et al., Physics and Chemistry of Minerals 22 (1995) 200,
      https://doi.org/10.1007/BF00202300
 [5]: M. W. Chase, "NIST-JANAF Thermochemical Tables, Fourth Edition",
      J. Phys. Chem. Ref. Data, Monograph 9 (1998), tables H-057, Mg-008
      and H-064, https://doi.org/10.18434/T42S31
 [6]: Desgranges, L., Calvarin, G. and Chevrier, G., "Interlayer
      Interactions in M(OH)2: A Neutron Diffraction Study of Mg(OH)2", Acta
      Crystallographica B 52 (1996) 82,
      https://doi.org/10.1107/S0108768195008275
"""

compatible = ( 'https://www.crystallography.net/cod/1000054.html',
               'https://www.materialsproject.org/materials/mp-30247' )

# The VDOS paragraphs of the variants with the curves of the phonon
# calculations (replacing that of the header and the reference to OCLIMAX):
variants = {
    'phonondb' : """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-30247 (P-3m1) in the later version of phonondb [2], made
at its relaxed cell, after symmetrising the force constants and leaving out
the imaginary modes ({nim} on a mesh of {mesh}, the lowest at {fmin}THz).
""",
    'c2' : """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-626143 in phonondb, a C2 structure with H off the 3-fold
axis, made at its relaxed cell, after symmetrising the force constants and
leaving out the imaginary modes ({nim} on a mesh of {mesh}, the lowest at
{fmin}THz):
    https://mdr.nims.go.jp/datasets/fd71244d-b8f1-48b8-908c-21e598d29d8b
""" }
variants_end = """\
The measured entropy [5] implies phonon energies {sd} {hl} than those of
the curves at 298K, and the mean squared displacements at 293K are
{mh}Aa^2 (H), {mo}Aa^2 (O) and {mmg}Aa^2 (Mg), while neutron
diffraction gives Ueq of 0.038Aa^2 (H), 0.009Aa^2 (O) and 0.010Aa^2 (Mg)
[6], and 0.031Aa^2 (H), 0.005Aa^2 (O) and 0.005Aa^2 (Mg) [4]. From 70 to
298K, the measured Ueq [6] grow by 0.0103Aa^2 (H), 0.0029Aa^2 (O) and
0.0031Aa^2 (Mg), and these msd by {dh}Aa^2, {do}Aa^2 and {dmg}Aa^2.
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
    s = review.janaf_entropy( 'H-057', 5, t )
    return brentq( lambda f: review.entropy( c, fractions, t / ( 1 + f ) )
                   - s, -0.7, 2.0 )

def tdec():
    return review.decomposition_temperature( 'H-057', ( 'Mg-008', 'H-064' ) )

def msd_rise( c, t1, t2 ):
    # Rise of the msd (Aa^2, 4 decimals as text) per element of a composer
    # from t1 to t2 (K).
    m = [ { ai.atomData.displayLabel() : ai.msd for ai in c.load(
        f'temp={t}K;comp=bragg' ).info.atominfos } for t in ( t1, t2 ) ]
    return { e : f'{m[1][e] - m[0][e]:.4f}' for e in m[0] }

def text():
    c = review.with_curves( composer( '' ), old() )
    m = review.msd( c )
    d = msd_rise( c, 70, 298 )
    return header.replace( 'COMPATIBLE', '\n'.join(
        f'   {u}' for u in compatible ) ).format(
            tdec = f'{tdec():.0f}'[:-1] + '0', sd = f'{softening( old() ):.0%}',
            mh = m['H'], mo = m['O'], mmg = m['Mg'], dh = d['H'],
            do = d['O'], dmg = d['Mg'] )

def variant_curves( key ):
    return review.ncmat_curves( matutils.subdir( 'output' )
                                / f'vdos_{key}.txt', fractions )

def variant_text( key ):
    # The header of the data file with the curves of output/vdos_<key>.txt.
    t = text()
    c = variant_curves( key )
    comp = review.with_curves( composer( '' ), c )
    m = review.msd( comp )
    d = msd_rise( comp, 70, 298 )
    p = review.phonopy_results( key )
    vdos = ( variants[key] + '\n' + variants_end ).format(
        nim = p['n_imaginary'], mesh = 'x'.join( str( n )
                                                for n in p['mesh'] ),
        fmin = f'{p["min_frequency_THz"]:.2f}',
        sd = f'{abs( softening( c ) ):.1%}',
        hl = 'higher' if softening( c ) > 0 else 'lower',
        mh = m['H'], mo = m['O'], mmg = m['Mg'], dh = d['H'], do = d['O'],
        dmg = d['Mg'] )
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
    for key in ( 'phonondb', 'c2' ):
        matutils.write_ncmat( review.with_curves( composer(
            variant_text( key ) ), variant_curves( key ) ),
                              fn.replace( '.ncmat', f'_{key}.ncmat' ),
                              where = 'output' )

if __name__ == '__main__':
    main()
