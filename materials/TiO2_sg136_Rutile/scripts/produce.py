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

# Writes TiO2_sg136_Rutile.ncmat: structure of Meagher and Lager (1979, COD
# 9004141) with its representative positions, VDOS curves of the earlier
# file, and shapes of the displacements (uij) from the own DFPT calculation
# (scripts/dft.py, which must have been run). Also output/ with the
# proposed file (VDOS curves and uij shapes of the own DFPT) and the other
# candidates, with the uij shapes of phonondb (scripts/phonons.py): the
# VDOS curves of phonondb with the transverse acoustic (TA) energies scaled
# to the measured ones, without that scaling, and the effective harmonic
# curves at 300K from molecular dynamics with a machine-learned potential
# (scripts/mlip.py).

import json
import textwrap

import NCrystal as NC
import numpy as np
from phonons import cell, sites, spacegroup
from scipy.optimize import brentq

from ncdataprep import compare, matutils, phonons

fn = 'TiO2_sg136_Rutile.ncmat'
fractions = { 'Ti' : 1 / 3, 'O' : 2 / 3 }
# TA energies (meV) at 300K, inelastic neutron scattering (Traylor et al.
# 1971, Table V: 3.084(31) THz at X, 3.697(69) THz at Z):
ta_measured = { k : round( v * 4.13567, 2 )
                for k, v in ( ( 'X', 3.084 ), ( 'Z', 3.697 ) ) }
e1 = 0.011 # eV, above the highest TA energy of phonondb (10.9meV at A)

header = """
Rutile (TiO2, titanium dioxide, tetragonal, SG-136 / P4_2/mnm)

Under usual conditions this phase exists from 0 to the melting point at
2130K (NIST-JANAF).

Structure converted from:

   "Polyhedral thermal expansion in the TiO2 polymorphs: Refinement of the
    crystal structure of rutile and brookite at high temperature"
   Meagher, E. P. and Lager, G. A. [The Canadian Mineralogist 17, 1979]
   (sample at 25C)
   Crystallography Open Database entry 9004141
   https://www.crystallography.net/cod/9004141.html

This crystal structure is also compatible with structure obtained from:

COMPATIBLE

DYNAMICS
UIJ
"""

uij_phonondb = """\
The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-2657 in phonondb
[2]. Only the shapes are used, the magnitudes of the displacements follow
from the VDOS curves."""

uij_phonondb_md = """\
The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the PBEsol phonon calculation of mp-2657 in the
phonondb of A. Togo:
   https://mdr.nims.go.jp/datasets/52c93f4e-c19d-4dec-8d63-616f19207388
Only the shapes are used, the magnitudes of the displacements follow from
the VDOS curves."""

uij_dfpt_old = """\
The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from a DFPT calculation for NCrystal with Quantum
ESPRESSO (LDA functional, GBRV ultrasoft pseudopotentials, cell relaxed in
LDA). Only the shapes are used, the magnitudes of the displacements follow
from the VDOS curves."""

uij_dfpt = """\
The shapes of the anisotropic displacements (uij) were calculated with
Phonopy for 293K, from the same DFPT calculation as the VDOS curves. Only
the shapes are used, the magnitudes of the displacements follow from the
VDOS curves."""

dyn_old = """\
The VDOS curves were calculated using Phonopy[1] input files from[2] and
OCLIMAX[3] software by Kemal Ramic from ESS Spallation Physics group. They
have too many and too soft low energy modes of Ti (they start at 4.5meV,
below which NCrystal extrapolates them as E^2, and the calculated
transverse acoustic modes are below the measured ones), so that the mean
squared displacements at 293K are {mti}Aa^2 (Ti) and {mo}Aa^2 (O), while
neutron diffraction [4] gives 0.0061Aa^2 and 0.0046Aa^2.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015)
 [2]: Kyoto University database of phonon calculations (phonondb), files
      for TiO2 (mp-2657) of its version of 2018-04-17. A later version is
      at:
    https://mdr.nims.go.jp/datasets/52c93f4e-c19d-4dec-8d63-616f19207388
 [3]: Cheng, Y. Q. and Ramirez-Cuesta, A. J., "Calculation of the Thermal
      Neutron Scattering Cross-Section of Solids Using OCLIMAX", Journal of
      Chemical Theory and Computation 16 (2020) 5212,
      https://doi.org/10.1021/acs.jctc.0c00569
 [4]: Howard, C. J., Sabine, T. M. and Dickson, F., "Structural and
      thermal parameters for rutile and anatase", Acta Crystallographica B
      47 (1991) 462, https://doi.org/10.1107/S010876819100335X
"""

dyn_new = """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-2657 in phonondb [2]. The calculated transverse acoustic
(TA) modes are too soft: at the zone boundary (X and Z) they are on
average {s:.2f} times below those measured at 300K [3], as expected for
these strongly anharmonic modes [4]. Phonon energies below {e1:g}meV (the TA
modes) are therefore scaled up by {s:.2f}, tapering linearly to no change at
{e2:.1f}meV, where the taper is chosen to reproduce the measured entropy at
298.15K [5]. From 200 to 1000K the entropy then implies phonon energies
within {sd} of the curves ({sd100} lower at 100K), instead of {sd0}
higher ({sd0100} at 100K), and the
mean squared displacements at 293K are {mti}Aa^2 (Ti) and {mo}Aa^2 (O)
(instead of {mti0}Aa^2 and {mo0}Aa^2). Neutron diffraction [6] gives
0.0061Aa^2 and 0.0046Aa^2.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), TiO2
      (mp-2657):
    https://mdr.nims.go.jp/datasets/52c93f4e-c19d-4dec-8d63-616f19207388
 [3]: Traylor, J. G., Smith, H. G., Nicklow, R. M. and Wilkinson, M. K.,
      "Lattice Dynamics of Rutile", Physical Review B 3 (1971) 3457,
      https://doi.org/10.1103/PhysRevB.3.3457
 [4]: Lan, T. et al., "Phonon quarticity induced by changes in phonon-
      tracked hybridization during lattice expansion and its stabilization
      of rutile TiO2", Physical Review B 92 (2015) 054304,
      https://doi.org/10.1103/PhysRevB.92.054304
 [5]: M. W. Chase, "NIST-JANAF Thermochemical Tables, Fourth Edition",
      J. Phys. Chem. Ref. Data, Monograph 9 (1998), table O-043,
      https://doi.org/10.18434/T42S31
 [6]: Howard, C. J., Sabine, T. M. and Dickson, F., "Structural and
      thermal parameters for rutile and anatase", Acta Crystallographica B
      47 (1991) 462, https://doi.org/10.1107/S010876819100335X
"""

dyn_unscaled = """\
The VDOS curves were calculated with Phonopy[1] from the PBEsol phonon
calculation of mp-2657 in phonondb [2]. The calculated transverse acoustic
modes are too soft (8 imaginary modes on the mesh, energies at the zone
boundary about 1.5 times below those measured at 300K [3]), so that the
mean squared displacements at 293K are {mti}Aa^2 (Ti) and {mo}Aa^2 (O),
while neutron diffraction [4] gives 0.0061Aa^2 and 0.0046Aa^2.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Kyoto University database of phonon calculations (phonondb), TiO2
      (mp-2657):
    https://mdr.nims.go.jp/datasets/52c93f4e-c19d-4dec-8d63-616f19207388
 [3]: Traylor, J. G., Smith, H. G., Nicklow, R. M. and Wilkinson, M. K.,
      "Lattice Dynamics of Rutile", Physical Review B 3 (1971) 3457,
      https://doi.org/10.1103/PhysRevB.3.3457
 [4]: Howard, C. J., Sabine, T. M. and Dickson, F., "Structural and
      thermal parameters for rutile and anatase", Acta Crystallographica B
      47 (1991) 462, https://doi.org/10.1107/S010876819100335X
"""

compatible = ( 'https://www.crystallography.net/cod/9001681.html',
               'https://www.crystallography.net/cod/9007531.html',
               'https://www.materialsproject.org/materials/mp-2657' )

def phonopy_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json' )
                       .read_text() )['phonondb']

def dfpt_results():
    return json.loads( ( matutils.subdir( 'output' ) / 'dfpt.json' )
                       .read_text() )

def uij( site ):
    # Rounded to 4 digits, with the zeros of the site symmetry exact.
    return [ float( f'{u:.4g}' ) if abs( u ) > 1e-8 else 0.0
             for u in site['uij'] ]

def site_list( with_uij = True, res = None ):
    # (element, x, y, z[, uij]) of the sites, uij of phonondb or of the
    # phonopy results res.
    ph = ( res or phonopy_results() )['sites']
    return [ ( lbl, *p, *( [ uij( ph[lbl] ) ] if with_uij else [] ) )
             for lbl, p in sites.items() ]

def composer( text, with_uij = True, res = None ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg( **cell, spacegroup = spacegroup )
    comp.set_atomsites( site_list( with_uij, res ) )
    return comp

def curves( name = 'phonondb' ):
    # VDOS curves of output/vdos_<name>.txt as in a data file: element ->
    # (egrid, density).
    f = matutils.subdir( 'output' ) / f'vdos_{name}.txt'
    keys = f.read_text().splitlines()[2].split()[3:]
    return { el : phonons.ncmat_vdos( f, keys.index( el ) + 1 )
             for el in fractions }

def ta_scale():
    # Mean ratio of the measured TA energies to those of phonondb (2
    # decimals).
    zb = phonopy_results()['zone_boundary_meV']
    return round( float( np.mean( [ v / zb[k][0]
                                    for k, v in ta_measured.items() ] ) ), 2 )

def stretch( c, s, e2 ):
    # Curve c with energies below e1 scaled by s, linearly to no change at
    # e2 (the energy e1 goes to s*e1).
    return phonons.warped( c, lambda E: np.where(
        e2 > E, np.interp( E, ( 0.0, e1, e2 ), ( 0.0, s * e1, e2 ) ), E ) )

def entropy( c, t ):
    # Entropy per mol of atoms of the curves c (element -> curve).
    return sum( fractions[el] * compare.entropy( *compare.full_curve( *cur ),
                                                 t )
                for el, cur in c.items() )

def janaf_entropy( t ):
    T, _, S = compare.janaf( 'O-043' )
    return S[ np.argmin( np.abs( T - t ) ) ] / 3

def softening( c, t ):
    # Relative change of the phonon energies of the curves c implied by the
    # NIST-JANAF entropy at t (as compare.softening).
    s = janaf_entropy( t )
    return brentq( lambda f: entropy( c, t / ( 1 + f ) ) - s, -0.7, 2.0 )

def taper( s ):
    # Upper end (eV, 0.1meV) of the taper matching the NIST-JANAF entropy
    # at 298.15K.
    c = curves()
    return round( brentq( lambda e2: entropy(
        { el : stretch( v, s, e2 ) for el, v in c.items() }, 298.15 )
                          - janaf_entropy( 298.15 ), s * e1 + 1e-4, 0.1 ),
                  4 )

def proposed( s, e2 ):
    return { el : stretch( v, s, e2 ) for el, v in curves().items() }

def msd( comp ):
    info = comp.load( 'temp=293K;comp=bragg' ).info
    return { ai.atomData.displayLabel() : f'{ai.msd:.4f}'
             for ai in info.atominfos }

def with_curves( comp, c ):
    for el, v in c.items():
        comp.set_dyninfo_vdos( el, *v )
    return comp

def with_old_curves( comp ):
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    for di in old.dyninfos:
        comp.set_dyninfo_vdos( di.atomData.displayLabel(),
                               di.vdosOrigEgrid(), di.vdosOrigDensity() )
    return comp

def text( dyn, uij = uij_phonondb ):
    return header.replace( 'COMPATIBLE', '\n'.join(
        f'   {u}' for u in compatible ) ).replace( 'DYNAMICS', dyn ).replace(
            'UIJ', uij )

dyn_md = """\
The VDOS curves are effective harmonic phonons at 300K: force constants
fitted (as in TDEP [1], with symfc [2] and Phonopy [3]) to the forces and
displacements of {nsnap} snapshots of classical molecular dynamics at 300K
({ps:g}ps, {nat} atoms, cell fixed at the measured one) with the universal
machine-learned potential
   {model} [4] (trained on PBE data).
They include the anharmonic stiffening of the transverse acoustic modes of
rutile [5], but the optical modes of the potential are about 4% softer
than those of phonondb.
The mean squared displacements at 293K are {mti}Aa^2 (Ti) and {mo}Aa^2
(O), while neutron diffraction [6] gives 0.0061Aa^2 and 0.0046Aa^2.

References:
 [1]: Hellman, O., Abrikosov, I. A. and Simak, S. I., "Lattice dynamics of
      anharmonic solids from first principles", Physical Review B 84
      (2011) 180301, https://doi.org/10.1103/PhysRevB.84.180301
 [2]: Seko, A. and Togo, A., "Projector-based efficient estimation of
      force constants", Physical Review B 110 (2024) 214302,
      https://doi.org/10.1103/PhysRevB.110.214302
 [3]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [4]: Batatia, I. et al., "A foundation model for atomistic materials
      chemistry", arXiv:2401.00096, https://github.com/ACEsuit/mace-mp
 [5]: Lan, T. et al., "Phonon quarticity induced by changes in phonon-
      tracked hybridization during lattice expansion and its stabilization
      of rutile TiO2", Physical Review B 92 (2015) 054304,
      https://doi.org/10.1103/PhysRevB.92.054304
 [6]: Howard, C. J., Sabine, T. M. and Dickson, F., "Structural and
      thermal parameters for rutile and anatase", Acta Crystallographica B
      47 (1991) 462, https://doi.org/10.1107/S010876819100335X
"""

def write_md():
    # output/ file with the curves of the molecular dynamics (scripts/mlip.py).
    d = json.loads( ( matutils.subdir( 'output' ) / 'mlip.json' )
                    .read_text() )
    r = d['md_300K']
    c = curves( 'mlip_tdep300K' )
    m = msd( with_curves( composer( '' ), c ) )
    comp = with_curves( composer( text( dyn_md.format(
        nsnap = r['md']['snapshots'], ps = r['md']['production_ps'],
        nat = r['md']['atoms'], model = d['models'][r['model']]['name'],
        mti = m['Ti'], mo = m['O'] ), uij_phonondb_md ) ), c )
    matutils.write_ncmat( comp, fn.replace( '.ncmat', '_md300K.ncmat' ),
                          where = 'output' )

dyn_dfpt = """\
The VDOS curves were calculated for NCrystal with Phonopy [1] from Density
Functional Perturbation Theory (DFPT) as implemented in Quantum ESPRESSO
{qe}, with the {fu} functional and GBRV ultrasoft pseudopotentials [2]
(cutoffs {e0:g} and {e1:g} Ry, relaxed cell a={a:.4f}Aa and c={c:.4f}Aa,
volume {dv:.1%} below the measured one at 15K [3]), a {k} k-point mesh,
force constants from a {q} q-point grid, and the non-analytic term from
the calculated Born charges and dielectric tensor. {fu} was chosen over
PBEsol because its softest transverse acoustic energy, at (1/2,1/2,1/4),
is closer to the one measured at 20K [4] (by DFPT at that wave vector
{p0:.1f}meV against {p1:.1f}meV, measured 9.14meV). The transverse
acoustic modes are still too soft, as in other harmonic calculations of
rutile [4]: measured at 20K at 12.99meV (Z) and 9.14meV (1/2,1/2,1/4)
[4], {z:.2f}meV and {p:.2f}meV in these curves. The agreement at
(1/2,1/2,1/4) is partly by chance: the interpolation of the curves lifts
the mode by {dp:.1f}meV, a denser k-point mesh ({k2}) lowers the DFPT value
to {pk:.1f}meV, and the LDA calculation of [4] (another code, a cell
{dw:.1%} below the measured volume against {dv:.1%} here) gives about 4.5meV
there: this mode is very sensitive to the volume and to the details of the
calculation. The mean squared
displacements at 293K are {mti}Aa^2 (Ti) and {mo}Aa^2 (O), while neutron
diffraction [5] gives 0.0061Aa^2 and 0.0046Aa^2.

References:
 [1]: "First principles phonon calculations in materials science",
       Atsushi Togo and Isao Tanaka, Scr. Mater., 108, 1-5 (2015),
       https://doi.org/10.1016/j.scriptamat.2015.07.021
 [2]: Garrity, K. F., Bennett, J. W., Rabe, K. M. and Vanderbilt, D.,
      "Pseudopotentials for high-throughput DFT calculations",
      Computational Materials Science 81 (2014) 446,
      https://doi.org/10.1016/j.commatsci.2013.08.053
 [3]: Burdett, J. K. et al., "Structural-electronic relationships in
      inorganic solids: powder neutron diffraction studies of the rutile
      and anatase polymorphs of titanium dioxide at 15 and 295 K", J. Am.
      Chem. Soc. 109 (1987) 3639, https://doi.org/10.1021/ja00246a021
 [4]: Wehinger, B., Bosak, A. and Jochym, P. T., "Soft phonon modes in
      rutile TiO2", Physical Review B 93 (2016) 014303,
      https://doi.org/10.1103/PhysRevB.93.014303
 [5]: Howard, C. J., Sabine, T. M. and Dickson, F., "Structural and
      thermal parameters for rutile and anatase", Acta Crystallographica B
      47 (1991) 462, https://doi.org/10.1107/S010876819100335X
"""

def rewrapped( t ):
    # The first paragraph of t (with numbers filled in) wrapped again.
    p, rest = t.split( '\n\n', 1 )
    return textwrap.fill( ' '.join( p.split() ), 75 ) + '\n\n' + rest

def write_dfpt():
    # The proposed file in output/: curves and uij of the own DFPT
    # (scripts/dft.py).
    if not ( matutils.subdir( 'output' ) / 'dfpt.json' ).exists():
        raise SystemExit( 'output/dfpt.json missing: run scripts/dft.py'
                          ' (slow) for the proposed file' )
    d = dfpt_results()
    s = d['dft']
    c = curves( 'dfpt' )
    m = msd( with_curves( composer( '', res = d ), c ) )
    v15 = 4.58666**2 * 2.95407 # Burdett et al. 1987, Table I
    # LDA cell of Wehinger et al. 2016 (p. 2), TA at (1/2,1/2,1/4) about
    # 4.5 meV (Fig. 5a)
    vw = 4.574**2 * 2.944
    kg = s['tests']['LDA_kgrid']
    comp = with_curves( composer( text( rewrapped( dyn_dfpt.format(
        qe = s['code'].split()[-1], fu = s['functional'], e0 = s['ecut_ry'][0],
        e1 = s['ecut_ry'][1], a = s['a'], c = s['c'],
        dv = 1 - s['a']**2 * s['c'] / v15,
        k = 'x'.join( str( n ) for n in s['kgrid'] ),
        q = 'x'.join( str( n ) for n in s['qgrid'] ),
        p0 = s['tests'][s['functional']]['ta_meV']['P'],
        p1 = s['tests']['PBEsol']['ta_meV']['P'], z = d['ta_meV']['Z'],
        p = d['ta_meV']['P'], mti = m['Ti'], mo = m['O'],
        dp = d['check_off_grid']['P']['max_abs_difference_meV'],
        k2 = 'x'.join( str( n ) for n in kg['kgrid'] ),
        pk = kg['frequencies_meV']['P'][0], dw = 1 - vw / v15 ) ), uij_dfpt ),
                                  res = d ), c )
    matutils.write_ncmat( comp, fn, where = 'output' )

def main():
    d = dfpt_results()
    m = msd( with_old_curves( composer( '' ) ) )
    comp = with_old_curves( composer( text( dyn_old.format(
        mti = m['Ti'], mo = m['O'] ), uij_dfpt_old ), res = d ) )
    matutils.write_ncmat( comp, fn )
    s = ta_scale()
    e2 = taper( s )
    c, c0 = proposed( s, e2 ), curves()
    m, m0 = ( msd( with_curves( composer( '' ), x ) ) for x in ( c, c0 ) )
    # Softening from the entropy: largest |value| from 200 to 1000 K, the
    # value at 100 K, and the range from 200 to 1000 K of the curves.
    sdev = max( abs( softening( c, t ) ) for t in ( 200, 298.15, 500, 1000 ) )
    s0 = [ softening( c0, t ) for t in ( 200, 298.15, 500, 1000 ) ]
    comp = with_curves( composer( text( dyn_new.format(
        s = s, e1 = 1e3 * e1, e2 = 1e3 * e2, sd = f'{sdev:.1%}',
        sd100 = f'{-softening( c, 100 ):.1%}',
        sd0 = f'{100 * min( s0 ):.0f} to {max( s0 ):.0%}',
        sd0100 = f'{softening( c0, 100 ):.0%}', mti = m['Ti'], mo = m['O'],
        mti0 = m0['Ti'], mo0 = m0['O'] ) ) ), c )
    matutils.write_ncmat( comp, fn.replace( '.ncmat', '_tascaled.ncmat' ),
                          where = 'output' )
    comp = with_curves( composer( text( dyn_unscaled.format(
        mti = m0['Ti'], mo = m0['O'] ) ) ), c0 )
    matutils.write_ncmat( comp, fn.replace( '.ncmat', '_unscaled.ncmat' ),
                          where = 'output' )
    write_md()
    write_dfpt()

if __name__ == '__main__':
    main()
