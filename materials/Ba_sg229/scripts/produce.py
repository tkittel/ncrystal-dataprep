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

# Writes results/Ba_sg229.ncmat: the cell of Wyckoff (1963, COD 9008529) at
# 300K, and a Debye model fitted to the Debye-Waller factors of Peng et al.
# (1996) at 280K. Also output/, for comparisons: the proposed file
# (Ba_sg229.ncmat), with the VDOS of the force constants that Mizuki et al.
# (1985) fitted to the phonons measured at 295K, the same Debye model with a
# header for the validation plots (Ba_sg229_debye.ncmat), the VDOS of the
# force constants Buchenau et al. (1984) fitted at 293K
# (Ba_sg229_buchenau.ncmat), the curve of own DFPT (Ba_sg229_dfpt.ncmat,
# scripts/dft.py), and the VDOS curve of the file in NCrystal 4.4.6 (Oli
# 1988, Ba_sg229_oli.ncmat).

import csv
import functools
import json
import tarfile
import tempfile
import textwrap

import NCrystal as NC
import numpy as np
from scipy.optimize import brentq

from ncdataprep import bvk, matutils, phonons, qe

fn = 'Ba_sg229.ncmat'
a = 5.025
mass = 137.327

# L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, Acta Cryst. A52 (1996)
# 456, Table 1, column Ba: Debye-Waller B factors (Aa^2) calculated from a
# phonon density of states of Ba compiled by Sears and Shelley (1991).
peng_T = [ 85, 90, 110, 120, 130, 140, 160, 170, 180, 190, 210, 220, 230,
           240, 260, 270, 280 ]
peng_B = [ 0.8961, 0.9488, 1.1591, 1.2641, 1.3691, 1.4739, 1.6833, 1.7878,
           1.8922, 1.9965, 2.2046, 2.3085, 2.4121, 2.5157, 2.7222, 2.8251,
           2.9279 ]

header = """
Barium (Ba, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 1000K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, body centered
    cubic, bcc, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008529
   https://www.crystallography.net/cod/9008529.html

That entry has a=5.025Aa at 300K. Entry 9012729 (Hirst et al. 1956) has
a=5.013Aa at 25C, the value adopted in [3].

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012729.html

The Debye temperature of {theta:.1f}K is fitted to the Debye-Waller factor
of Ba at 280K tabulated in [1] (the values from 85 to 280K give 89.5 to
90.5K), calculated there from a phonon density of states of Ba compiled in
[2] from the phonons measured by J. Mizuki et al. (Phys. Rev. B 32 (1985)
666). The model of [2] gives a mean squared displacement at 293K within 1%
of that of this Debye model. The measured entropies [3] correspond to
Debye temperatures of 101K at 50 to 100K, 99K at 200K and 96K at 298K
(where the mean squared displacement would be 13% smaller than with
{theta:.1f}K).

The site is cubic (m-3m), so its displacements are isotropic (no uij).

References:
 [1]: L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan, "Debye-Waller
      factors and absorptive scattering factors of elemental crystals",
      Acta Cryst. A52 (1996) 456, https://doi.org/10.1107/S010876739600089X
 [2]: V. F. Sears and S. A. Shelley, "Debye-Waller factor for elemental
      crystals", Acta Cryst. A47 (1991) 441,
      https://doi.org/10.1107/S0108767391002970
 [3]: C. B. Alcock, M. W. Chase and V. P. Itkin, "Thermodynamic
      properties of the group IIA elements", J. Phys. Chem. Ref. Data 22
      (1993) 1, https://doi.org/10.1063/1.555935
"""

structure = """
Barium (Ba, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 1000K.

Structure converted from:

   "Second edition. Interscience Publishers, New York, body centered
    cubic, bcc, structure"
   Wyckoff R W G (1963)
   Crystallography Open Database entry 9008529
   https://www.crystallography.net/cod/9008529.html

That entry has a=5.025Aa at 300K. Entry 9012729 (Hirst et al. 1956) has
a=5.013Aa at 25C.

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9012729.html

{dynamics}
The site is cubic (m-3m), so its displacements are isotropic (no uij).
"""

ref_mizuki = """\
   "Phonon dispersion curves of bcc Ba"
   J. Mizuki, Y. Chen, K.-M. Ho and C. Stassis, Phys. Rev. B 32 (1985) 666
   https://doi.org/10.1103/PhysRevB.32.666"""

ref_alcock = """\
C. B. Alcock, M. W. Chase and V. P. Itkin, J. Phys. Chem. Ref. Data 22
(1993) 1, https://doi.org/10.1063/1.555935"""

dyn_mizuki = f"""
The VDOS curve was calculated for NCrystal from the force constants of
the seventh-neighbour Born-von Karman model fitted to the phonon
dispersion measured on single crystals at 295K, Table II of:

{ref_mizuki}

Its branches are within {{rms}}% (rms) of the 71 phonon energies measured
there. No Debye-Waller factor of Ba has been measured. The mean squared
displacement at 293K is {{msd}}Aa^2, and the entropy at 298K is
{{s298}}% above the measured one ({ref_alcock}).
The phonons stiffen on cooling: the heat capacity of this curve is
{{c20}}% above the measured one at 20K and {{c10}}% at 10K.
"""

dyn_debye = f"""
The Debye temperature of {{theta}}K is fitted to the Debye-Waller factor
of Ba at 280K that L.-M. Peng, G. Ren, S. L. Dudarev and M. J. Whelan
(Acta Cryst. A52 (1996) 456, https://doi.org/10.1107/S010876739600089X)
calculated from a phonon density of states compiled from the force
constants of:

{ref_mizuki}

The mean squared displacement at 293K is {{msd}}Aa^2.
"""

dyn_buchenau = """
The VDOS curve was calculated for NCrystal from the force constants of
the third-neighbour Born-von Karman model fitted to neutron time-of-flight
spectra of polycrystals at 293K, Table III of:

   "Lattice dynamics of strontium and barium"
   U. Buchenau, M. Heiroth, H. R. Schober, J. Evers and G. Oehlinger,
   Phys. Rev. B 30 (1984) 3502
   https://doi.org/10.1103/PhysRevB.30.3502

The component printed as 2xy is used as 2yy (2xy is zero by symmetry).
The branches are {rms}% (rms) from the phonon energies measured on single
crystals by Mizuki et al. (Phys. Rev. B 32 (1985) 666,
https://doi.org/10.1103/PhysRevB.32.666), the longitudinal one along
[xi,0,0] up to {lmax}% too high. The mean squared displacement at 293K is
{msd}Aa^2.
"""

dyn_dfpt = """
The VDOS curve was calculated for NCrystal with Density Functional
Perturbation Theory (DFPT) as implemented in Quantum ESPRESSO {qe}, with
the PBE functional and an SG15 norm-conserving pseudopotential ({ecut:g} Ry
cutoff, Marzari-Vanderbilt smearing of {deg:g} Ry), for the relaxed cell
(a={arel}Aa), with a {k} k-point mesh and force constants from a {q}
q-point grid. The mean squared displacement at 293K is {msd}Aa^2, against
{msdsum}Aa^2 from the mode sum of the calculation (the smoothing of the
curve adds {smooth}%).
Converged further, the soft phonon modes would be about 2% lower and the
mean squared displacement up to 4% larger. The phonon energies are on
average 4.5% above those measured at 295K by Mizuki et al. (Phys. Rev. B
32 (1985) 666, https://doi.org/10.1103/PhysRevB.32.666).
"""

dyn_oli = f"""
The VDOS curve "at 295K" is that of the file of NCrystal 4.4.6, digitised
from a calculation (pseudopotential theory) of:

   "Microscopic theory of the phonon frequencies in bcc barium"
   B. A. Oli, ICTP report IC/88/322 (1988)

It is forced to E^2 below 2.4meV. The mean squared displacement at 293K
is {{msd}}Aa^2, about twice that of the force constants fitted to the
phonon dispersion measured by:

{ref_mizuki}
"""

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'Ba', 0, 0, 0 ) ] )
    return comp

def debye_msd( theta, t ):
    c = composer( '' )
    c.set_dyninfo_debyetemp( 'Ba', theta )
    return c.load( f'temp={t}K;comp=bragg' ).info.atominfos[0].msd

def theta_from_msd( t, msd ):
    return brentq( lambda th: debye_msd( th, t ) - msd, 30.0, 300.0 )

def theta():
    # Fitted to B at 280K (msd = B / (8 pi^2)), rounded to 0.1K.
    msd = peng_B[-1] / ( 8 * np.pi**2 )
    return round( theta_from_msd( peng_T[-1], msd ), 1 )

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

# Neighbours of the shells of a bcc lattice (units a/2), in the order of the
# tables of force constants.
neighbour = { '1' : ( 1, 1, 1 ), '2' : ( 2, 0, 0 ), '3' : ( 2, 2, 0 ),
              '4' : ( 3, 1, 1 ), '5' : ( 2, 2, 2 ), '6' : ( 4, 0, 0 ),
              '7' : ( 3, 3, 1 ) }

def mizuki_shells():
    # Force constant matrices (N/m) of the model of Mizuki et al., from
    # input/mizuki1985_table2.csv (dyn/cm, components as 1XX, 4YZ, ...).
    out = {}
    for r in table( 'mizuki1985_table2.csv' ):
        c = r['constant']
        if c[0].isdigit():
            out.setdefault( c[0], {} )[c[1:].lower()] = (
                1e-3 * float( r['value'] ) )
    return [ bvk.shell( neighbour[s], **c ) for s, c in sorted( out.items() ) ]

def buchenau_shells( t ):
    # Force constant matrices (N/m) of the model of Buchenau et al. at t (100
    # or 293K), from input/buchenau1984_table3.csv. The component printed as
    # 2xy, zero by symmetry for a neighbour at (2,0,0), is 2yy.
    out = {}
    for r in table( 'buchenau1984_table3.csv' ):
        c = r['constant']
        comp = 'yy' if c == '2xy' else c[1:]
        out.setdefault( c[0], {} )[comp] = float( r[f'T{t}K'] )
    return [ bvk.shell( neighbour[s], **c ) for s, c in sorted( out.items() ) ]

def shells( key ):
    # Force constants of a model: 'mizuki', 'buchenau293' or 'buchenau100'.
    if key == 'mizuki':
        return mizuki_shells()
    return buchenau_shells( int( key.removeprefix( 'buchenau' ) ) )

@functools.cache
def model( key, n = 64 ):
    # Mesh energies and weights of a model on an n^3 mesh (64 is enough for
    # sums such as the msd, the curves of the data files use 128 against the
    # noise of the histogram).
    return bvk.mesh_energies( shells( key ), mass, 'bcc', n, n // 8, 4 )

def dft_settings():
    # Settings and results of scripts/dft.py (output/phonons.json).
    return json.loads( ( matutils.subdir( 'output' ) / 'phonons.json'
                         ).read_text() )

@functools.cache
def dfpt_phonopy():
    # Phonopy object of the own DFPT force constants (output/dfpt_fc.tar.xz,
    # q-grid of scripts/dft.py).
    with tempfile.TemporaryDirectory() as d:
        with tarfile.open( matutils.subdir( 'output' ) / 'dfpt_fc.tar.xz' ) \
                as t:
            t.extractall( d, filter = 'data' )
        return qe.phonopy_from_fc( d, dft_settings()['dft']['qgrid'] )

HBAR2_2AMU = 1.054571817e-34**2 / ( 2 * 1.66053906660e-27 ) \
    / 1.602176634e-19 * 1e20 # eV Aa^2

@functools.cache
def dfpt_modesum( T = 293.15, n = 161 ):
    # msd (Aa^2) at T of the mode sum of the DFPT force constants on a
    # Gamma-centred n^3 mesh (modes below 0.05 THz left out). The msd of
    # output/phonons.json is that of the coarser mesh of phonons.analyse,
    # 1.3% lower: from 101^3 to 161^3, with or without a shift of half a
    # step, the sum stays within 0.4%.
    ph = dfpt_phonopy()
    ph.run_mesh( [ n ] * 3, is_mesh_symmetry = True,
                 with_eigenvectors = False, is_gamma_center = True )
    E = ph.mesh.frequencies * 4.135667696e-3 # eV
    w = np.repeat( ph.mesh.weights, E.shape[1] )
    E = E.ravel()
    good = E > 0.05 * 4.135667696e-3
    kT = 8.617333262e-5 * T
    s = ( w[good] / E[good] / np.tanh( E[good] / ( 2 * kT ) ) ).sum() \
        / ph.mesh.weights.sum()
    return float( HBAR2_2AMU / mass * s / 3 )

def fill( text ):
    # Paragraphs refilled to 74 columns, except indented ones (references).
    return '\n\n'.join( p if p.startswith( ' ' ) else textwrap.fill( p, 74 )
                        for p in text.strip( '\n' ).split( '\n\n' ) )

def write( dyn, name, set_dyn, **kw ):
    # A data file in output/ with the dynamics text dyn (formatted with kw).
    c = composer( structure.format( dynamics = fill( dyn.format( **kw ) )
                                    + '\n' ) )
    set_dyn( c )
    matutils.write_ncmat( c, name, where = 'output' )

# Numbers quoted in the headers of the files in output/ (printed by
# scripts/plots.py): msd at 293K (Aa^2), rms and largest deviation of the
# branches from the energies of Mizuki et al. (%), entropy at 298K and heat
# capacity at 20 and 10K against the measured ones (%).
quoted = { 'mizuki' : { 'msd' : '0.0367', 'rms' : '2.5', 's298' : '1.3',
                        'c20' : '11', 'c10' : '47' },
           'buchenau293' : { 'msd' : '0.0345', 'rms' : '12.7',
                             'lmax' : '41' },
           'debye' : { 'msd' : '0.0388' },
           'oli' : { 'msd' : '0.0706' },
           'dfpt' : { 'msd' : '0.0331' } }

def main():
    th = theta()
    comp = composer( header.format( theta = th ) )
    comp.set_dyninfo_debyetemp( 'Ba', th )
    matutils.write_ncmat( comp, fn )
    def vdos( key ):
        E, g = bvk.curve( model( key, 128 ) )
        return lambda c: c.set_dyninfo_vdos( 'Ba', ( E[0], E[-1] ), g )
    write( dyn_mizuki, fn, vdos( 'mizuki' ), **quoted['mizuki'] )
    write( dyn_debye, fn.replace( '.ncmat', '_debye.ncmat' ),
           lambda c: c.set_dyninfo_debyetemp( 'Ba', th ), theta = th,
           **quoted['debye'] )
    write( dyn_buchenau, fn.replace( '.ncmat', '_buchenau.ncmat' ),
           vdos( 'buchenau293' ), **quoted['buchenau293'] )
    old = NC.createInfo( str( matutils.subdir( 'input' ) / fn ) )
    di = old.dyninfos[0]
    write( dyn_oli, fn.replace( '.ncmat', '_oli.ncmat' ),
           lambda c: c.set_dyninfo_vdos( 'Ba', di.vdosOrigEgrid(),
                                         list( di.vdosOrigDensity() ) ),
           **quoted['oli'] )
    dft = dft_settings()['dft']
    msdsum = dfpt_modesum()
    smooth = 100 * ( float( quoted['dfpt']['msd'] ) / msdsum - 1 )
    # From 0.5meV: with the default 2meV, the E^2 extension below the
    # grid makes the msd 3% larger (the curve bends below 2meV).
    egrid, dens = phonons.ncmat_vdos( matutils.subdir( 'output' )
                                      / 'vdos_qe.txt', emin = 0.0005 )
    write( dyn_dfpt, fn.replace( '.ncmat', '_dfpt.ncmat' ),
           lambda c: c.set_dyninfo_vdos( 'Ba', egrid, dens ),
           qe = dft['code'].split()[-1], ecut = dft['ecutwfc_ry'],
           deg = float( dft['smearing'].split()[-2] ),
           arel = f"{dft['a_relaxed_aa']:.4f}",
           k = 'x'.join( map( str, dft['kgrid'] ) ),
           q = 'x'.join( map( str, dft['qgrid'] ) ), msdsum = f'{msdsum:.4f}',
           smooth = f'{smooth:.0f}',
           **quoted['dfpt'] )

if __name__ == '__main__':
    main()
