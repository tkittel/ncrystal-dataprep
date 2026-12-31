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

# Writes results/Ta_sg229.ncmat (a new file): the cell of Mueller 1977 (COD
# 1541266) and the VDOS of a third-neighbour Born-von Karman model fitted
# here to measured phonon frequencies at the zone boundary (H and N, as
# tabulated by Savrasov and Savrasov 1996 from Landolt-Boernstein III/13a)
# and to the elastic constants of Katahara et al. 1976 (as quoted by
# Thompson et al. 2015). Also output/, for comparisons: the same fit with
# the elastic constants of Featherston and Neighbours 1963
# (Ta_sg229_fn.ncmat), and the harmonic phonons of the machine-learned
# potentials MACE-OMAT-0 and SevenNet-MF-ompa (OMat24 head)
# (Ta_sg229_mace-omat-0.ncmat, Ta_sg229_sevennet-omat.ncmat, from
# scripts/mlip.py and scripts/phonons.py).

import csv
import functools
import textwrap

import NCrystal as NC
import numpy as np

from ncdataprep import bvk, matutils, phonons

fn = 'Ta_sg229.ncmat'
a = 3.30256
mass = 180.948 # NCrystal's mass of natural Ta

def table( name ):
    # Rows of a CSV table in input/ (comment lines skipped), as dicts.
    lines = ( matutils.subdir( 'input' ) / name ).read_text().splitlines()
    return list( csv.DictReader( r for r in lines
                                 if not r.startswith( '#' ) ) )

# The force constants of the model: shells of a bcc lattice (neighbour in
# units of a/2) and the independent components of their matrices (N/m).
SHELLS = { '1' : ( ( 1, 1, 1 ), ( 'xx', 'xy' ) ),
           '2' : ( ( 2, 0, 0 ), ( 'xx', 'yy' ) ),
           '3' : ( ( 2, 2, 0 ), ( 'xx', 'zz', 'xy' ) ) }
PARAMS = [ ( s, c ) for s, ( _, cs ) in SHELLS.items() for c in cs ]

# Polarisations of the zone boundary phonons fitted (wave vector in units
# of 2pi/a): H (threefold), and at N the L, T1 (along [1,-1,0]) and T2
# (along [0,0,1]) branches.
POINTS = { ( 'H', 'LT' ) : ( ( 1, 0, 0 ), ( 1, 0, 0 ) ),
           ( 'N', 'L' ) : ( ( .5, .5, 0 ), ( 1, 1, 0 ) ),
           ( 'N', 'T1' ) : ( ( .5, .5, 0 ), ( 1, -1, 0 ) ),
           ( 'N', 'T2' ) : ( ( .5, .5, 0 ), ( 0, 0, 1 ) ) }

def shells( p ):
    # Shell matrices (for bvk) of the parameter values p (N/m, in the order
    # of PARAMS).
    out = {}
    for ( s, c ), v in zip( PARAMS, p, strict = True ):
        out.setdefault( s, {} )[c] = v
    return [ bvk.shell( SHELLS[s][0], **c ) for s, c in out.items() ]

def omega2( sh, q, e ):
    # e.D(q).e (rad/s)^2 for the polarisation e (an eigenvector by symmetry).
    rs, phis = bvk.neighbours( sh )
    w = 1.0 - np.cos( np.pi * np.asarray( q, dtype = float ) @ rs.T )
    D = np.einsum( 'n,nij->ij', w, phis ) / ( mass * bvk.AMU )
    e = np.asarray( e, dtype = float ) / np.linalg.norm( e )
    return e @ D @ e

def observables( sh ):
    # Elastic constants c11, c12, c44 (GPa, from the slopes of the acoustic
    # branches) and the squared frequencies (THz^2) of POINTS: all linear in
    # the force constants.
    rho = 2 * mass * bvk.AMU / ( a * 1e-10 )**3
    xi = 1e-4
    k2 = ( 2 * np.pi * xi / ( a * 1e-10 ) )**2
    c11 = rho * omega2( sh, ( xi, 0, 0 ), ( 1, 0, 0 ) ) / k2 / 1e9
    c44 = rho * omega2( sh, ( xi, 0, 0 ), ( 0, 1, 0 ) ) / k2 / 1e9
    cp = rho * omega2( sh, ( xi, xi, 0 ), ( 1, -1, 0 ) ) / ( 2 * k2 ) / 1e9
    nu2 = [ omega2( sh, q, e ) / ( 2e12 * np.pi )**2
            for q, e in POINTS.values() ]
    return np.array( [ c11, c11 - 2 * cp, c44, *nu2 ] )

def targets( elastic ):
    # Measured values for the fit: the elastic constants of the row of
    # input/thompson2015_elastic.csv whose source starts with elastic, and
    # the frequencies of Table I of Savrasov and Savrasov (squared).
    r = next( r for r in table( 'thompson2015_elastic.csv' )
              if r['source'].startswith( elastic ) )
    nu = { ( t['point'], t['branch'] ) : float( t['exp_THz'] )
           for t in table( 'savrasov1996_table1.csv' ) }
    return np.array( [ float( r['c11_GPa'] ), float( r['c12_GPa'] ),
                       float( r['c44_GPa'] ),
                       *( nu[k]**2 for k in POINTS ) ] )

@functools.cache
def fit( elastic ):
    # Force constants (N/m, order of PARAMS) reproducing the seven measured
    # values exactly (seven parameters).
    A = np.array( [ observables( shells( np.eye( len( PARAMS ) )[i] ) )
                    for i in range( len( PARAMS ) ) ] ).T
    return np.linalg.solve( A, targets( elastic ) )

@functools.cache
def model( elastic, n = 64 ):
    # Mesh energies and weights of a fit on an n^3 mesh (64 for sums such as
    # the msd, 128 for the curves of the data files).
    return bvk.mesh_energies( shells( fit( elastic ) ), mass, 'bcc', n,
                              n // 8, 4 )

structure = """
Tantalum (Ta, bcc, cubic, SG-229 / Im-3m)

Under usual conditions this phase exists from 0 to 3258K.

Structure converted from:

   "The lattice parameter of tantalum"
   M. H. Mueller, Scripta Metall. 11 (1977) 693
   DOI: https://dx.doi.org/10.1016/0036-9748(77)90141-7
   Crystallography Open Database entry 1541266
   https://www.crystallography.net/cod/1541266.html

This crystal structure is also compatible with structure obtained from:

   https://www.crystallography.net/cod/9008552.html
   https://www.materialsproject.org/materials/mp-50

{dynamics}
The site is cubic (m-3m), so its displacements are isotropic (no uij).

{absorption}
"""

ref_savrasov = """\
   S. Y. Savrasov and D. Y. Savrasov, Phys. Rev. B 54 (1996) 16487,
   https://doi.org/10.1103/PhysRevB.54.16487"""

ref_thompson = """\
   A. P. Thompson et al., J. Comput. Phys. 285 (2015) 316,
   https://doi.org/10.1016/j.jcp.2014.12.018"""

ref_butt = """\
N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44
(1988) 396, https://doi.org/10.1107/S0108767387011929"""

ref_sears = """\
V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441,
https://doi.org/10.1107/S0108767391002970"""

ref_woods = """\
A. D. B. Woods, Phys. Rev. 136 (1964) A781,
https://doi.org/10.1103/PhysRev.136.A781"""

dyn_bvk = f"""
The VDOS curve was calculated for NCrystal from a third-neighbour
Born-von Karman model of seven force constants, fitted to the phonon
frequencies at the zone boundary points H and N measured by neutron
scattering at room temperature, as tabulated (Table I) in:

{ref_savrasov}

and to the elastic constants {{elastic}} quoted in:

{ref_thompson}

The mean squared displacement at 293K is {{msd}}Aa^2 (B={{b}}Aa^2),
{{butt}}% below the B=0.32(1)Aa^2 measured by X-ray diffraction and
recommended by {ref_butt}. The phonon spectrum of the long-range force
constants fitted to the full measured dispersion ({ref_woods}) gives
B=0.32Aa^2 too, by the model of {ref_sears}: its moments <E^-2> and <E^-1>,
which set the msd at high and low temperatures, are {{fm2}}% and {{fm1}}%
above those of this curve. The entropy is {{s298}} that of NIST-JANAF
(an evaluation) at 298K. Below 100K the curve lacks low energy modes:
against the heat capacity of the normal state of R. J. Corruccini and J.
J. Gniewek, NBS Monograph 21 (1960), less gamma T, its Cv is {{cv10}}% below
from 10 to 30K and {{cv30}}% below from 30 to 60K, and its Debye
temperature at 0K is {{th0}}K, against {{th0m}}K measured. Harmonic
phonons of universal machine-learned potentials (e.g. MACE-OMAT-0) give
40% more msd: their transverse acoustic branches are far too soft (c44
below half the measured one).
"""

dyn_fn = f"""
The VDOS curve was calculated for NCrystal from a third-neighbour
Born-von Karman model of seven force constants, fitted to the phonon
frequencies at the zone boundary points H and N measured by neutron
scattering at room temperature, as tabulated (Table I) in:

{ref_savrasov}

and to the elastic constants of Featherston and Neighbours 1963 (c11, c12,
c44 = 266.3, 158.2, 87.4GPa), quoted in:

{ref_thompson}

The mean squared displacement at 293K is {{msd}}Aa^2 (B={{b}}Aa^2).
"""

dyn_mlip = """
The VDOS curve was calculated for NCrystal from the harmonic phonons of
the universal machine-learned potential {pot} at the measured cell
(a=3.30256Aa), with finite displacements in a supercell of {n}x{n}x{n}
cubic cells (phonopy). The mean squared displacement at 293K is
{msd}Aa^2, {butt}% above the B=0.32(1)Aa^2 measured by X-ray diffraction
(Butt et al., Acta Cryst. A44 (1988) 396). The elastic constants of the
potential (c11, c12, c44 = {c11}, {c12}, {c44}GPa from the acoustic
branches) are far from the measured ones (about 266, 160, 85GPa): the
transverse acoustic branches are too soft, which the zone boundary
frequencies (within {zb}% of the measured ones) do not show.
"""

absorption = """
NCrystal takes absorption as proportional to 1/v (20.6 barn at 2200m/s).
The resonances of 181Ta (the lowest at 4.28eV, and one below zero energy)
make the capture cross section of ENDF/B-VIII.0 rise above 1/v by {a1}% at
{e1}eV, {a2}% at 0.1eV, {a3}% at 0.2eV, {a4}% at 0.5eV and {a5}% at 1eV,
so above about 0.1eV the absorption of this file is too low (a nuclear
data library should be used there).
"""

def composer( text ):
    comp = NC.NCMATComposer()
    comp.add_comments( [ '<<disableautotitle>>', '',
                         *text.strip( '\n' ).split( '\n' ) ] )
    comp.set_cellsg_cubic( a, spacegroup = 229 )
    comp.set_atomsites( [ ( 'Ta', 0, 0, 0 ) ] )
    return comp

def fill( text ):
    # Paragraphs refilled to 74 columns (not at hyphens), except indented
    # ones (references).
    return '\n\n'.join(
        p if p.startswith( ' ' )
        else textwrap.fill( p, 74, break_on_hyphens = False,
                            break_long_words = False )
        for p in text.strip( '\n' ).split( '\n\n' ) )

def write( dyn, name, set_dyn, where = 'output', **kw ):
    # A data file with the dynamics text dyn (formatted with kw).
    c = composer( structure.format(
        dynamics = fill( dyn.format( **kw ) ) + '\n',
        absorption = fill( absorption.format( **quoted['absorption'] ) ) ) )
    set_dyn( c )
    matutils.write_ncmat( c, name, where = where )

# Numbers quoted in the headers (printed by scripts/plots.py).
quoted = {
    'bvk' : { 'elastic' : 'of Katahara et al. 1976 (c11, c12, c44 = 266,'
              ' 161.1, 82.5GPa)', 'msd' : '0.00396', 'b' : '0.313',
              'butt' : '2.2', 'fm2' : '2.6', 'fm1' : '2.7',
              's298' : '1.1% below', 'cv10' : '26', 'cv30' : '12',
              'th0' : '259', 'th0m' : '250' },
    'fn' : { 'msd' : '0.00392', 'b' : '0.309' },
    'mace-omat-0' : { 'pot' : 'MACE-OMAT-0', 'n' : 6, 'msd' : '0.00572',
                      'butt' : '41', 'c11' : '223', 'c12' : '176',
                      'c44' : '33', 'zb' : '5' },
    'sevennet-omat' : { 'pot' : 'SevenNet-MF-ompa (OMat24 head)', 'n' : 5,
                        'msd' : '0.00568', 'butt' : '40', 'c11' : '212',
                        'c12' : '123', 'c44' : '42', 'zb' : '5' },
    'absorption' : { 'a1' : '1', 'e1' : '0.05', 'a2' : '2', 'a3' : '5',
                     'a4' : '16', 'a5' : '42' } }

# The machine-learned potentials written as data files, with the supercell
# used (output/mlip_<tag>).
MLIPS = { 'mace-omat-0' : 'mace-omat-0', 'sevennet-omat' : 'sevennet-omat_5' }

def main():
    def vdos( elastic ):
        E, g = bvk.curve( model( elastic, 128 ) )
        return lambda c: c.set_dyninfo_vdos( 'Ta', ( E[0], E[-1] ), g )
    write( dyn_bvk, fn, vdos( 'Katahara' ), where = 'results',
           **quoted['bvk'] )
    write( dyn_fn, fn.replace( '.ncmat', '_fn.ncmat' ), vdos( 'Featherston' ),
           **quoted['fn'] )
    for name, tag in MLIPS.items():
        egrid, dens = phonons.ncmat_vdos( matutils.subdir( 'output' )
                                          / f'vdos_{tag}.txt' )
        write( dyn_mlip, fn.replace( '.ncmat', f'_{name}.ncmat' ),
               lambda c, e = egrid, d = dens: c.set_dyninfo_vdos( 'Ta', e, d ),
               **quoted[name] )

if __name__ == '__main__':
    main()
