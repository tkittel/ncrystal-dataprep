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



# Writes results/Cs_sg229.ncmat: the X-ray cell at 78K of Barrett (1956, COD
# 9011011), and the VDOS of the own DFPT calculation (PBE, scripts/dft.py)
# at the cell where PBE gives zero pressure, a=6.160Aa, with its energies
# scaled to the entropy of Alcock et al. 1994 at 298.15K. Also output/: the
# proposed file (Cs_sg229.ncmat), with the VDOS of the force constants that
# Mizuki and Stassis (1986) fitted to the phonons they measured at 280K,
# and other candidates for comparisons: the force constants of Nuecker and
# Buchenau (1985) at 290 and 100K (Cs_sg229_nucker290.ncmat,
# Cs_sg229_nucker100.ncmat), the DFPT curve of results/Cs_sg229.ncmat
# (Cs_sg229_dfpt_scaled.ncmat) and unscaled (Cs_sg229_dfpt.ncmat), the same
# calculation at the measured cell at 5K (Cs_sg229_dfpt_5K.ncmat), and two
# machine-learned potentials (Cs_sg229_sevennet.ncmat, Cs_sg229_mace.ncmat,
# scripts/mlip.py).

import functools

import candidates
import NCrystal as NC
from measured import alcock, alcock_entropy

from ncdataprep import bvk, compare, matutils

fn = 'Cs_sg229.ncmat'
a = 6.067

# Candidates: label, source and cell of the force constants, data file in
# output/. results/Cs_sg229.ncmat is '298K' with the header it has had.
CANDS = { 'mizuki' : ( 'Born-von Karman, Mizuki and Stassis 1986, 280K',
                       'mizuki', None, fn ),
          'nucker290' : ( 'Born-von Karman, Nuecker and Buchenau 1985, 290K',
                          'nucker290', None, 'Cs_sg229_nucker290.ncmat' ),
          'nucker100' : ( 'Born-von Karman, Nuecker and Buchenau 1985, 100K',
                          'nucker100', None, 'Cs_sg229_nucker100.ncmat' ),
          '298K' : ( 'DFPT (PBE), a=6.160Aa, scaled to the entropy at 298K',
                     'dfpt', 6.160, 'Cs_sg229_dfpt_scaled.ncmat' ),
          'dfpt' : ( 'DFPT (PBE), a=6.160Aa', 'dfpt', 6.160,
                     'Cs_sg229_dfpt.ncmat' ),
          'dfpt_5K' : ( 'DFPT (PBE) at the cell at 5K, a=6.045Aa', 'dfpt',
                        6.045, 'Cs_sg229_dfpt_5K.ncmat' ),
          'sevennet' : ( 'SevenNet-omat, a=6.160Aa', 'sevennet-omat',
                         6.160, 'Cs_sg229_sevennet.ncmat' ),
          'mace' : ( 'MACE-MPA-0, a=6.045Aa', 'mace-mpa-0', 6.045,
                     'Cs_sg229_mace.ncmat' ) }
PROPOSED = 'mizuki'
RESULTS = '298K'

def path( key ):
    return matutils.subdir( 'output' ) / CANDS[key][3]

@functools.cache
def scale_298K():
    # Factor on the energies of the proposed VDOS which matches the entropy
    # of Alcock et al. at 298.15K (electronic part removed).
    x, g = bvk.curve( candidates.at_cell( 'dfpt', 6.160 ) )
    T, S = alcock_entropy()
    return float( 1 + compare.softening(
        *compare.full_curve( ( x[0], x[-1] ), g ), T[-1:], S[-1:],
        alcock['gamma'] )[0] )

def mesh( key ):
    _, src, c, _ = CANDS[key]
    E, w = candidates.at_cell( src, c )
    return ( E * scale_298K() if key == '298K' else E ), w

header = """
Caesium (Cs, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 301.6K (melting point).

Structure converted from:

   "X-ray study of the alkali metals at low temperatures"
   Barrett, C. S. [Acta Crystallographica 9, 1956]
   DOI: https://dx.doi.org/10.1107/S0365110X56001790
   Crystallography Open Database entry 9011011
   https://www.crystallography.net/cod/9011011.html

The cell is that measured at 78K, a=6.067Aa (6.045Aa at 5K, entry 9011010
below). NCrystal does not model thermal expansion: at room temperature the
cell is about 1.6% larger (an estimate, no measured cell of solid Cs near
room temperature was found), so densities and cross sections per volume
are about 5% too high there, and Bragg edges about 1.6% too short in
wavelength.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9011010.html
   https://www.materialsproject.org/materials/mp-1

{vdos}

The site is cubic (m-3m), so its displacements are isotropic (no uij).
"""

common = """
The VDOS curve was calculated for NCrystal by density functional
perturbation theory (Quantum ESPRESSO, PBE, SG15 pseudopotential, 4x4x4
q-points) at a=6.160Aa, the cell where PBE gives zero pressure. PBE
overestimates the cell of Cs (6.045Aa at 5K): calculated there, the
phonons are 5% too stiff at 20K.
"""

ref_mizuki = """\
   "Lattice dynamics of bcc Cs"
   J. Mizuki and C. Stassis, Phys. Rev. B 34 (1986) 5890
   https://doi.org/10.1103/PhysRevB.34.5890"""

ref_nucker = """\
   "Phonons in cesium"
   N. Nuecker and U. Buchenau, Phys. Rev. B 31 (1985) 5479
   https://doi.org/10.1103/PhysRevB.31.5479"""

ref_alcock = """\
   "Thermodynamic properties of the group IA elements"
   C. B. Alcock, M. W. Chase and V. P. Itkin, J. Phys. Chem. Ref. Data 23
   (1994) 385, https://doi.org/10.1063/1.555945"""

vdos = {
    'mizuki' : f"""
The VDOS curve was calculated for NCrystal from the force constants of
the seventh-neighbour Born-von Karman model fitted to the phonon
dispersion measured on single crystals at 280K, Table II of [1], with the
neighbour shells taken as 111, 200, 220, 311, 222, 400 and 331 (units
a/2), which [1] does not state. Its branches are within {{rms}}% (rms) of
the 67 phonon frequencies measured there. Its Debye temperature at 0K is
{{th0}}K, against 40.0(10)K from the heat capacity [3].

Cs melts at 301.6K and its phonons soften strongly on heating. Near room
temperature the measured entropy [3] implies energies {{s298}}% above those
of this curve at 298K, and the mean squared displacement at 293K,
{{msd}}Aa^2, is within {{dn290}}% of that of the force constants fitted at 290K
in [2]. At lower temperatures this curve is too soft: the entropy implies
energies 10 to 19% higher from 10 to 200K, and its heat capacity is
{{c10}}% too high at 10K and {{c20}}% at 20K.

References:
 [1]:
{ref_mizuki}
 [2]:
{ref_nucker}
 [3]:
{ref_alcock}""",
    'nucker290' : f"""
The VDOS curve was calculated for NCrystal from the force constants of
the third-neighbour Born-von Karman model fitted to neutron time-of-flight
spectra of polycrystals at 290K, Table II of the publication below (the
row printed 2XY used as 2YY), with the neighbour shells taken as 111, 200
and 220 (units a/2), which it does not state:

{ref_nucker}

Its branches are {{rms}}% (rms) from the phonon frequencies measured on
single crystals at 280K by Mizuki and Stassis (Phys. Rev. B 34 (1986)
5890). The mean squared displacement at 293K is {{msd}}Aa^2.""",
    'nucker100' : f"""
The VDOS curve was calculated for NCrystal from the force constants of
the third-neighbour Born-von Karman model fitted to neutron time-of-flight
spectra of polycrystals at 100K, Table II of the publication below (the
row printed 2XY used as 2YY), with the neighbour shells taken as 111, 200
and 220 (units a/2), which it does not state:

{ref_nucker}

The phonons of Cs soften on heating, so this curve suits low
temperatures: the measured entropy (Alcock et al. 1994) implies energies
within 6% of it up to 200K, but {{s298}}% below at 298K. The mean squared
displacement at 293K is {{msd}}Aa^2.""",
    '298K' : common + f"""
Cs melts at 301.6K and its phonons soften strongly on heating: at 298K
the measured entropy [1] implies energies {{s298u}}% below those calculated.
The energies of this curve are therefore scaled by {{scale:.3f}}, to match
the entropy at 298.15K (an empirical correction). Its mean squared
displacement at 293K, {{msd}}Aa^2 (unscaled {{msdu}}Aa^2), is still {{dm}}% and
{{dn}}% below those of the force constants fitted to the phonons measured at
280K [2] and 290K [3]: the calculated spectrum lacks the soft modes
measured near room temperature. The 0.221Aa^2 of [4] at 293K, within {{dp}}%
of this curve, is the harmonic displacement of the phonons measured at
100K [3], not of those at room temperature. Below 200K the entropy
implies energies 6 to 12% above those of this curve, and its heat
capacity is {{c10}}% too high at 10K: up to 100K the unscaled curve, shown
on the validation page, fits the entropy within {{s100u}}% and the heat
capacity within {{c100u}}%.

References:
 [1]:
{ref_alcock}
 [2]:
{ref_mizuki}
 [3]:
{ref_nucker}
 [4]:
   "Debye-Waller factors and absorptive scattering factors of elemental
   crystals"
   L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, Acta Cryst. A52
   (1996) 456, https://doi.org/10.1107/S010876739600089X""",
    'dfpt_scaled' : common + """
Cs melts at 301.6K and its phonons soften strongly on heating: at 298K
the measured entropy (Alcock et al. 1994) implies energies 9% below those
calculated. The energies of this curve are therefore scaled by
{scale:.3f}, to match the entropy at 298.15K (an empirical correction).
Its branches are {rms}% (rms) from the phonon frequencies measured at 280K
by Mizuki and Stassis (Phys. Rev. B 34 (1986) 5890), {mean}% too high on
average, and its mean squared displacement at 293K, {msd}Aa^2, is {dmsd}%
below that of the force constants they fitted.""",
    'dfpt' : common + """
Unscaled, so too stiff near room temperature (9% in energy at 298K by
the measured entropy of Alcock et al. 1994).""",
    'dfpt_5K' : """
The VDOS curve was calculated by density functional perturbation theory
(Quantum ESPRESSO, PBE, SG15 pseudopotential, 4x4x4 q-points) at the cell
at 5K, a=6.045Aa.""",
    'sevennet' : """
The VDOS curve is from harmonic phonons of the machine-learned potential
SevenNet-omat (7net-mf-ompa, omat24 modality) at a=6.160Aa.""",
    'mace' : """
The VDOS curve is from harmonic phonons of the machine-learned potential
MACE-MPA-0 at the cell at 5K, a=6.045Aa (unstable at larger cells).""" }

# Numbers quoted in the headers (printed by scripts/plots.py): rms and mean
# of the branches against the frequencies of Mizuki and Stassis (%), Debye
# temperature at 0K (K), msd at 293K (Aa^2), the phonon energies the entropy
# implies at 298K against the curve (%), heat capacity against the
# evaluated one at 10 and 20K (%), and msd against other curves (%). For
# the header of results/ ('298K'), also the entropy and heat capacity of
# the unscaled DFPT curve up to 100K (%).
quoted = { 'mizuki' : { 'rms' : '4.8', 'th0' : '41.2', 's298' : '3.7',
                        'msd' : '0.266', 'dn290' : '2', 'c10' : '19',
                        'c20' : '5' },
           'nucker290' : { 'rms' : '15.8', 'msd' : '0.272' },
           'nucker100' : { 's298' : '7', 'msd' : '0.222' },
           'dfpt_scaled' : { 'rms' : '11.9', 'mean' : '4.9', 'msd' : '0.226',
                             'dmsd' : '15' },
           '298K' : { 's298u' : '9', 'msd' : '0.226', 'msdu' : '0.185',
                      'dm' : '15', 'dn' : '17', 'dp' : '2', 'c10' : '16',
                      's100u' : '2.3', 'c100u' : '4' } }

def composer( key, results = False ):
    # Composer of a candidate: '298K' with the header of
    # results/Cs_sg229.ncmat if results, else with its header in output/.
    comp = NC.NCMATComposer()
    k = 'dfpt_scaled' if key == '298K' and not results else key
    v = vdos[k].strip( '\n' )
    if key == '298K':
        v = v.format( scale = scale_298K(), **quoted.get( k, {} ) )
    elif k in quoted:
        v = v.format( **quoted[k] )
    h = header.format( vdos = v )
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *h.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'Cs', 0, 0, 0 ) ] )
    return comp

def main():
    for key, ( lbl, _, _, f ) in CANDS.items():
        comp = composer( key )
        Ew = mesh( key )
        comp.set_dyninfo_vdos( 'Cs', *bvk.curve( Ew ) )
        matutils.write_ncmat( comp, f, where = 'output' )
        if key == RESULTS:
            comp = composer( key, results = True )
            comp.set_dyninfo_vdos( 'Cs', *bvk.curve( Ew ) )
            matutils.write_ncmat( comp, fn )
        s = candidates.stats( Ew )
        print( f'{lbl}: msd at 293.15K {s["msd"]:.4f} Aa^2, mean energy'
               f' {s["mean"]:.3f} meV, largest {s["emax"]:.3f} meV' )

if __name__ == '__main__':
    main()
