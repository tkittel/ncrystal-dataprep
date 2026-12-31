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



# Own phonon calculation for Cu2MnAl (L2_1) with Quantum ESPRESSO: DFPT,
# PBE, spin-polarised (collinear ferromagnet), SG15 pseudopotentials (Cu 19,
# Mn 15 and Al 11 valence electrons, semicore states included), at the
# measured cell a=5.95Aa (Wyckoff 1931, COD 5910083, the cell of the data
# file), in the primitive cell of 4 atoms. Settings:
# - 80 Ry: the SG15 potentials are optimised up to wave vectors of 8.82
#   (Cu), 7.86 (Mn) and 10.30 (Al, 2s) 1/bohr, i.e. 78, 62 and 106 Ry, and
#   materials/Al_sg225 uses 80 Ry with the same Al potential.
# - Marzari-Vanderbilt smearing 0.02 Ry, k-points 6x6x6 (unshifted, 864
#   per atom of the cell, as k-points 9.5^3 for one atom).
# - q-points 4x4x4 (8 irreducible), which hold X, L, the midpoints of
#   Gamma-X and Gamma-L, and (1/2,1/2,0)2pi/a along Gamma-K. A 2x2x2 grid
#   would fold force constants beyond about 4Aa (Mn-Mn distance 4.2Aa).
# - starting moment on Mn only. The SCF must give a total moment of 3.0 to
#   4.2 Bohr magnetons per cell (measured 3.6 at 4K by Neubauer et al.
#   2012, mp-3574 3.50 at a=5.922Aa), else the script stops before ph.x.
# Run time on four cores, estimated from the k-points ph.x uses per
# irreducible q (k and k+q, from spglib with the little group of each q:
# 16, 112, 64, 96, 252, 150, 60 and 82, total 832), calibrated on
# materials/ZnS_sg216_Sphalerite (2 atoms, 80 Ry, 13 bands, about 3.6 s per
# k-point) and materials/Ba_sg229 (1 atom, 50 Ry, 0.54 s per k-point): per
# k-point 12 perturbations against 6, about 35 bands per spin against 13,
# 1.33 times the plane waves, and two spins, so 50 to 67 s. Total about 14
# hours (12 to 16), above the aim of 12 hours: the next smaller choices,
# k-points 6x6x6 with q-points 2x2x2 (140 k-points, about 2.5 hours) or
# k-points 8x8x8 with q-points 2x2x2 (277, about 5 hours), give too coarse
# force constants, and k-points 8x8x8 with q-points 4x4x4 (1795) would take
# about 30 hours. Writes output/dfpt_fc.tar.xz (force constants of q2r and
# the SCF input), output/vdos_dfpt.txt (VDOS per element) and
# output/dft.json (settings, pressure, moments, msd and mean energies).

import json
import re
import tarfile

import NCrystal as NC
import numpy as np

from ncdataprep import matutils, phonons, qe

KGRID, QGRID, ECUT, DEGAUSS = ( 6, 6, 6 ), ( 4, 4, 4 ), 80.0, 0.02
A = 5.95
MOMENT_RANGE = ( 3.0, 4.2 )  # Bohr magnetons per cell, checked before ph.x
# Sites in the conventional cell (Al 4a, Mn 4b, Cu 8c) and in the primitive
# cell of the calculation (vectors a/2 (0,1,1), (1,0,1), (1,1,0)).
SITES = { 'Al' : ( 0, 0, 0 ), 'Mn' : ( 0.5, 0.5, 0.5 ),
          'Cu' : ( 0.25, 0.25, 0.25 ) }
ATOMS = [ ( 'Al', 0.0, 0.0, 0.0 ), ( 'Mn', 0.5, 0.5, 0.5 ),
          ( 'Cu', 0.25, 0.25, 0.25 ), ( 'Cu', 0.75, 0.75, 0.75 ) ]

def scf_results( out ):
    # Pressure (kbar), total and absolute magnetisation (Bohr magnetons per
    # cell) of the last SCF iteration, and the moments in the spheres around
    # the atoms (in the order of ATOMS), from the pw.x output.
    mag = re.findall( r'total magnetization\s*=\s*(\S+)', out )
    absmag = re.findall( r'absolute magnetization\s*=\s*(\S+)', out )
    sites = re.findall( r'atom\s+\d+\s+\(R=[^)]*\)\s+charge=\s*\S+\s+'
                        r'magn=\s*(\S+)', out )
    return { 'pressure_kbar' : float( re.findall( r'P= *(\S+)', out )[-1] ),
             'total_magnetization' : float( mag[-1] ),
             'absolute_magnetization' : float( absmag[-1] ),
             'site_moments' : [ [ el, float( m ) ] for ( el, *_ ), m in
                                zip( ATOMS, sites[-len( ATOMS ):],
                                     strict = True ) ] }

def main():
    inp = matutils.subdir( 'input' )
    pseudos = { el : ( NC.atomDB( el ).averageMassAMU(),
                       inp / f'{el}_ONCV_PBE-1.2.upf' )
                for el in ( 'Cu', 'Mn', 'Al' ) }
    r = qe.Run( 'Cu2MnAl_sg225_HeuslerAlloy', nprocs = 4,
                cell = 0.5 * A * np.array( [ [ 0, 1, 1 ], [ 1, 0, 1 ],
                                             [ 1, 1, 0 ] ] ),
                pseudos = pseudos, atoms = ATOMS, kpts = KGRID,
                system = { 'ecutwfc' : ECUT, 'occupations' : 'smearing',
                           'smearing' : 'mv', 'degauss' : DEGAUSS,
                           'nspin' : 2, 'starting_magnetization(2)' : 0.3 } )
    scf = scf_results( r._exe( 'pw.x', r._pw_input( 'scf' ), 'scf' ) )
    m = scf['total_magnetization']
    if not MOMENT_RANGE[0] <= m <= MOMENT_RANGE[1]:
        raise SystemExit( f'total magnetisation {m} Bohr magnetons per cell,'
                          f' outside {MOMENT_RANGE}: check before ph.x' )
    r.dfpt( QGRID )
    out = matutils.subdir( 'output', create = True )
    with tarfile.open( out / 'dfpt_fc.tar.xz', 'w:xz' ) as t:
        for f in ( 'x.fc', 'scf.in' ):
            t.add( r.dir / f, arcname = f )
    res = { 'dft' : {
        'code' : f'Quantum ESPRESSO {r.version}',
        'functional' : 'PBE, spin-polarised (collinear)',
        'pseudopotentials' : ', '.join( f'{el}_ONCV_PBE-1.2.upf'
                                        for el in pseudos ) + ' (SG15)',
        'ecutwfc_ry' : ECUT, 'smearing' : f'Marzari-Vanderbilt {DEGAUSS} Ry',
        'kgrid' : list( KGRID ), 'qgrid' : list( QGRID ), 'cell_aa' : A } }
    res.update( scf )
    a = phonons.analyse( qe.phonopy_from_fc( r.dir, QGRID ),
                         temperature = 293.0, sites = SITES,
                         cell = A * np.eye( 3 ) )
    # Cubic sites: the displacements are isotropic, so no curves per axis.
    for k in [ k for k in a['curves'] if '[' in k ]:
        del a['curves'][k]
    for s in a['sites'].values():
        del s['axes']
    phonons.write_curves( out / 'vdos_dfpt.txt', a,
                          'Cu2MnAl, own DFPT (Quantum ESPRESSO, PBE, '
                          f'spin-polarised) at a={A}Aa' )
    del a['curves']
    res.update( a )
    ( out / 'dft.json' ).write_text( json.dumps( res, indent = 1 ) + '\n' )
    matutils.record_versions( out, tools = True )

if __name__ == '__main__':
    main()
