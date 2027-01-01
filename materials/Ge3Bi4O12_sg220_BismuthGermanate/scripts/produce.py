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




# Writes Ge3Bi4O12_sg220_BismuthGermanate.ncmat to results/: the data file of
# NCrystal as it is (no error that needs a quick fix was found). Also, in
# output/, the data file proposed for it under the same name: structure of
# COD 1536787 as in the file (with its representative positions), VDOS
# curves of phonondb mp-23560 with their energies below 20 meV scaled up
# (the acoustic modes to the measured elastic constants), uij of O and Ge
# from phonondb, header following docs/ncmat_style.md. And the alternative
# with the curves of phonondb as calculated,
# Ge3Bi4O12_sg220_BismuthGermanate_phonondb.ncmat.

import json

import NCrystal as NC
from phonons import a, sites

from ncdataprep import matutils, phonons

fn = 'Ge3Bi4O12_sg220_BismuthGermanate.ncmat'
fn_phonondb = fn.replace( '.ncmat', '_phonondb.ncmat' )
phonondb_url = ( 'https://mdr.nims.go.jp/datasets/95605119-d1d4-4788-9a00-'
                 '73bb0b6ee38b' )
uij_sites = ( 'Ge', 'O' )
# phonons.warp(): energies below e1 scaled by the factor scale(), tapering
# linearly to no change at e2. e1 is just below the lowest optical mode at
# Gamma (5.9 meV) and above most of the acoustic branches, e2 is chosen
# with the heat capacity of Popov et al. 2010 from 56 to 100 K (see
# README.md).
e1, e2 = 0.005, 0.020

head = """
Bismuth germanate (Bi4Ge3O12, BGO, eulytite structure, cubic, SG-220 / I-43d)

Under usual conditions this phase exists from 0 to 1323K.

Structure converted from:

   "Neutron diffraction study of single crystals of Bi4 Ge3 O12 with
    eulitine structure"
   Radaev S F, Muradyan L A, Kargin Yu F, Sarin V A, Kanepit V N and
   Simonov V I [Kristallografiya 35, 361-364 (1990)]
   Crystallography Open Database entry 1536787
   https://www.crystallography.net/cod/1536787.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/1007142.html
   https://www.materialsproject.org/materials/mp-23560

The cell is that of [1] at 293K (a=10.524Aa). X-ray powder diffraction
gives a=10.5187Aa at 25C [2], and single crystals 10.5180Aa at room
temperature [3].
"""

# Paragraphs with numbers are reflowed (see reflow).
dyn_scaled = """
The VDOS curves were calculated with Phonopy [4] from the PBEsol phonon
calculation of mp-23560 in phonondb [5] (at its relaxed cell,
a={apdb:.3f}Aa, without Born charges). Its acoustic modes are too soft:
their sound velocities give a Debye temperature of {thpdb:.0f}K, against
{thel:.0f}K from the measured elastic constants [6]. Phonon energies below
5meV are therefore scaled up by that ratio, {scale:.2f}, tapering linearly
to no change at 20meV. This end of the taper is fitted to the heat
capacity of [7] from 60 to 100K. The linear taper maps 10 to 20meV onto
{f10:.1f} to 20meV, which raises the VDOS just below 20meV by up to a
factor {jump:.2f}: an artefact of the map, not a measured feature. The
harmonic heat capacity then differs by {cvlo:+.1f} to {cvhi:+.1f}% from the
measured one [7] from 60 to 300K (unscaled: up to {cv0:+.1f}% at 60K). It is
above it by more than the stated uncertainty of 1% at {over}K, where a harmonic
heat capacity should be below it, but another calorimetry [8] is
{jlo:.1f} to {jhi:.1f}% above [7] from 100 to 300K. The rise of the mean
squared displacements from 220 to 480K, not used for the scaling, is
{slo:.0f} to {shi:.0f}% above that measured by X-ray diffraction [3]
(unscaled: {s0lo:.0f} to {s0hi:.0f}%).
"""

dyn_unscaled = """
The VDOS curves were calculated with Phonopy [4] from the PBEsol phonon
calculation of mp-23560 in phonondb [5] (at its relaxed cell,
a={apdb:.3f}Aa, without Born charges), as calculated. The harmonic heat
capacity differs by {cvlo:+.1f} to {cvhi:+.1f}% from the measured one [7]
from 60 to 300K. It is above it by more than the stated uncertainty of 1% at
{over}K, where a harmonic heat capacity should be below it (another
calorimetry [8] is {jlo:.1f} to {jhi:.1f}% above [7] from 100 to 300K). The
rise of the mean squared displacements from 220 to 480K is {slo:.0f} to
{shi:.0f}% above that measured by X-ray diffraction [3].
The sound velocities of the calculation give a Debye temperature of
{thpdb:.0f}K, against {thel:.0f}K from the measured elastic constants
[6].
"""

tail = """
The shapes of the anisotropic displacements (uij) of O and Ge were
calculated with Phonopy for 293K from the same calculation. Only the
shapes are used, the magnitudes follow from the VDOS curves. The X-ray
refinements of [3] from 220 to 480K give the same principal axes for O
(within {angle:.0f} degrees). Bi is isotropic in the calculation and
nearly so in [3] (no uij).

References:
 [1]: The structure reference above.
 [2]: Morris M C, McMurdie H F, Evans E H, Paretzkin B, Parker H S and
      Pyrros N P, "Standard X-ray diffraction powder patterns", NBS
      Monograph 25, section 20 (1984) 18,
      https://doi.org/10.6028/NBS.MONO.25-20
 [3]: Serebrennikova P S, Shlegel V N and Gromilov S A, CrystEngComm 28
      (2026) 130, https://doi.org/10.1039/d5ce00563a
 [4]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [5]: Kyoto University database of phonon calculations (phonondb),
      Bi4Ge3O12 (mp-23560):
    {url}
 [6]: Schweppe H, IEEE Trans. Sonics Ultrason. 16 (1969) 219, as quoted
      in [7] (c11=115.8GPa, c12=27.0GPa, c44=43.6GPa, with c12 and c44
      exchanged as printed there, as the sound velocities given there
      require)
 [7]: Popov P A, Moiseev N V, Shlegel V N and Ivannikova N V, Physics of
      the Solid State 52 (2010) 1855,
      https://doi.org/10.1134/S1063783410090118
 [8]: Junod A and Roulet C, J. Cryst. Growth 69 (1984) 138,
      https://doi.org/10.1016/0022-0248(84)90020-4
"""

def reflow( text, width = 76 ):
    # Paragraphs without indented lines rewrapped to width.
    import textwrap
    out = []
    for p in text.strip( '\n' ).split( '\n\n' ):
        lines = p.split( '\n' )
        if len( lines ) > 1 and not any( ln.startswith( ' ' )
                                          for ln in lines ):
            out.append( textwrap.fill( ' '.join( lines ), width = width ) )
        else:
            out.append( p )
    return '\n\n'.join( out ) + '\n'

def phonopy_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )

def uij( lbl ):
    ph = phonopy_results()['sites']
    u = [ round( x, 5 ) + 0.0 for x in ph[lbl]['uij'] ]
    if lbl == 'Ge':
        # Site symmetry -4 along x for (3/8,0,1/4): U22=U33, U12=U13=U23=0.
        u[2] = u[1] = round( 0.5 * ( u[1] + u[2] ), 5 )
        u[3] = u[4] = u[5] = 0.0
    return u

def curves():
    # Curves of phonondb per element, with values below 1e-6 of the maximum
    # (tails of the smearing) set to 0.
    f = matutils.subdir( 'output' ) / 'vdos_phonondb.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    out = {}
    for el in sites:
        eg, g = phonons.ncmat_vdos( f, keys.index( el ) + 1 )
        out[el] = ( eg, [ x if x >= 1e-6 else 0.0 for x in g ] )
    return out

def scale():
    # Ratio of the Debye temperatures of the acoustic modes from the
    # measured elastic constants and from the sound velocities of phonondb
    # (2 decimals).
    import plots
    th = plots.debye_temperatures()
    return round( th['measured'] / th['phonondb'], 2 )

def composer( text, s, lo = e1, hi = e2 ):
    # Data file text with the phonondb curves warped with phonons.warp( E, s,
    # lo, hi ) (as calculated for s = 1).
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 220 )
    comp.set_atomsites( [ ( el, *p, *( [ uij( el ) ] if el in uij_sites
                                       else [] ) )
                          for el, p in sites.items() ] )
    for el, c in curves().items():
        if s == 1.0:
            comp.set_dyninfo_vdos( el, *c )
            continue
        eg, g = phonons.warped( c, lambda E: phonons.warp( E, s, lo, hi ) )
        comp.set_dyninfo_vdos( el, eg, [ x if x >= 1e-6 else 0.0
                                         for x in g ] )
    return comp

def numbers( s ):
    # Numbers of the header which depend on the curves and the measurements
    # (computed as in plots.py).
    import plots
    f = matutils.subdir( 'output' ) / 'tmp_header.ncmat'
    f.write_text( composer( '', s ).create_ncmat() )
    T, cp = plots.popov()
    sel = T >= 60
    r = 100 * ( plots.cv_per_formula( f, T[sel] ) / cp[sel] - 1 )
    sl = plots.slope_ratios( f )
    over = plots.run_text( T[sel][r > 1.0] )
    f.unlink()
    return { 'cvlo' : min( r ), 'cvhi' : max( r ), 'cv60' : r[0],
             'over' : over,
             'slo' : 100 * ( min( sl.values() ) - 1 ),
             'shi' : 100 * ( max( sl.values() ) - 1 ) }

def main():
    import plots
    src = matutils.subdir( 'input' ) / fn
    matutils.write_ncmat_text( src.read_text(), fn )
    s = scale()
    th = plots.debye_temperatures()
    n0, n1 = numbers( 1.0 ), numbers( s )
    jp = plots.junod_over_popov()
    common = { 'apdb' : phonopy_results()['sound_velocities']['a_phonondb'],
               'thpdb' : th['phonondb'], 'thel' : th['measured'],
               'url' : phonondb_url, 'angle' : plots.max_axis_angle( 'O' ),
               'jlo' : 100 * min( jp ), 'jhi' : 100 * max( jp ) }
    f10, jump = plots.warp_artefact( s )
    text = head + '\n' + reflow( dyn_scaled.format(
        scale = s, cv0 = n0['cv60'], s0lo = n0['slo'], s0hi = n0['shi'],
        f10 = 1e3 * f10, jump = jump, **n1, **common ) ) + '\n' + reflow(
            tail.format( **common ) )
    matutils.write_ncmat( composer( text, s ), fn, where = 'output' )
    text = ( head + '\n' + reflow( dyn_unscaled.format( **n0, **common ) )
             + '\n' + reflow( tail.format( **common ) ) )
    matutils.write_ncmat( composer( text, 1.0 ), fn_phonondb,
                          where = 'output' )
    print( f'scale {s}, Debye temperatures {th}' )
    print( 'header numbers, unscaled:', n0 )
    print( 'header numbers, scaled:', n1 )

if __name__ == '__main__':
    main()
