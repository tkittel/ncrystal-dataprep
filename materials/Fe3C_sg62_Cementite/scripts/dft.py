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


# Own phonon calculation for cementite with Quantum ESPRESSO: spin-polarised
# (collinear ferromagnet) DFPT, PBE, SG15 pseudopotentials (Fe with 3s and
# 3p semicore states, 16 electrons, C 4 electrons), at the measured cell at
# 300K of Wood et al. 2004 (neutron, COD 2300076), with the atoms relaxed in
# that cell. Non-magnetic DFT gives a volume about 7% too small (as quoted
# by Wood et al.), and so did a machine-learned potential (README.md), so
# the spin polarisation is essential. Settings:
# - 80 Ry: the SG15 potentials are optimised up to wave vectors of 8.56 (Fe)
#   and 8.59 (C) 1/bohr, i.e. 73 and 74 Ry (qcut in the UPF files).
# - Marzari-Vanderbilt smearing 0.02 Ry (a metal), starting magnetisation
#   0.3 on Fe.
# - k-points KGRID (unshifted), q-points QGRID: their choice is open, as all
#   sound settings take more than a day and a half on four cores (README.md,
#   Own calculation). Estimated from the DFPT runs of
#   materials/ZnS_sg216_Sphalerite (3.6 s per k-point and irreducible q) and
#   materials/Cs_sg229 (0.5 s), scaled by perturbations (48 against 6 and
#   3), bands (about 110 per spin, both spins, against 13 and 5), plane waves
#   (about 12650 against 3200) and projectors: 25 to 90 min, about 45 min,
#   per k-point and irreducible q. All q-points of a 2x2x2 or 2x1x2 grid are
#   zone-boundary points left invariant by the whole point group, so each
#   needs all irreducible k-points (48 for 6x4x6, 18 for 4x3x5). Totals
#   (plus a few hours for the relaxation and the k+q points):
#     q 2x2x2, k 6x4x6: about 300 hours (7 to 25 days)
#     q 2x1x2, k 6x4x6: about 150 hours (3.5 to 12 days)
#     q 2x1x2, k 4x3x5: about 57 hours (1.4 to 5 days), k-points untested
#   Finite displacements in a 2x1x2 supercell (64 atoms, 14 displaced
#   supercells, 15 to 19 irreducible k-points each on 3x4x3) cost about as
#   much as DFPT on q 2x1x2, and a 2x2x2 supercell (128 atoms) about 500
#   hours, so DFPT is used.
# Writes output/dfpt_fc.tar.xz (force constants of q2r and the SCF input),
# output/vdos_dfpt.txt (VDOS per element and per principal axis of the
# displacements of each site, as ncdataprep.phonons.write_curves) and
# output/dft.json (settings, relaxed positions, pressure, magnetisation,
# msd, mean energies and uij at 293.15K).

import json
import re
import tarfile

import numpy as np

from ncdataprep import matutils, phonons, qe

KGRID, QGRID, ECUT, DEGAUSS = ( 6, 4, 6 ), ( 2, 2, 2 ), 80.0, 0.02
CELL = ( 5.08395, 6.7558, 4.51728 )          # Aa, COD 2300076 (Pnma, 300K)
WYCKOFF = { 'Fe1' : ( 'Fe', ( 0.18459, 0.05938, 0.33402 ) ),     # 8d
            'Fe2' : ( 'Fe', ( 0.0346, 0.25, 0.83775 ) ),         # 4c
            'C' : ( 'C', ( 0.89836, 0.25, 0.44669 ) ) }          # 4c
MASSES = { 'Fe' : 55.845, 'C' : 12.0107 }    # as in NCrystal

def orbit( p ):
    # The positions of the Wyckoff orbit of p in Pnma (operations of the
    # CIF), the representative first.
    x, y, z = p
    out = []
    for s in ( ( x, y, z ), ( -x + .5, y + .5, z + .5 ), ( x, -y + .5, z ),
               ( -x + .5, -y, z + .5 ) ):
        for u in ( s, tuple( -v for v in s ) ):
            q = np.mod( u, 1.0 )
            if not any( np.allclose( ( q - o + 0.5 ) % 1.0 - 0.5, 0,
                                     atol = 1e-6 ) for o in out ):
                out.append( q )
    return out

def atoms():
    # All atoms, as (element, x, y, z), and the index of the representative
    # of each site.
    res, first = [], {}
    for label, ( el, p ) in WYCKOFF.items():
        first[label] = len( res )
        res += [ ( el, *( float( round( v, 6 ) ) for v in q ) )
                 for q in orbit( p ) ]
    assert len( res ) == 16
    return res, first

def last( pattern, text ):
    return float( re.findall( pattern, text )[-1] )

def main():
    inp = matutils.subdir( 'input' )
    at, first = atoms()
    r = qe.Run( 'Fe3C_sg62_Cementite', nprocs = 4, cell = np.diag( CELL ),
                pseudos = { el : ( m, inp / f'{el}_ONCV_PBE-1.2.upf' )
                            for el, m in MASSES.items() },
                atoms = at, kpts = KGRID,
                system = { 'ecutwfc' : ECUT, 'occupations' : 'smearing',
                           'smearing' : 'mv', 'degauss' : DEGAUSS,
                           'nspin' : 2, 'starting_magnetization(1)' : 0.3 } )
    p_relax = r.relax_atoms()
    r.dfpt( QGRID )
    out = matutils.subdir( 'output', create = True )
    with tarfile.open( out / 'dfpt_fc.tar.xz', 'w:xz' ) as t:
        for f in ( 'x.fc', 'scf.in' ):
            t.add( r.dir / f, arcname = f )
    scf = ( r.dir / 'scf.out' ).read_text()
    sites = { k : tuple( r.atoms[i][1:] ) for k, i in first.items() }
    res = { 'dft' : {
        'code' : f'Quantum ESPRESSO {r.version}', 'functional' : 'PBE',
        'spin' : 'collinear, spin-polarised',
        'pseudopotentials' : 'Fe_ONCV_PBE-1.2.upf, C_ONCV_PBE-1.2.upf (SG15)',
        'ecutwfc_ry' : ECUT, 'smearing' : f'Marzari-Vanderbilt {DEGAUSS} Ry',
        'kgrid' : list( KGRID ), 'qgrid' : list( QGRID ),
        'cell_aa' : list( CELL ) },
        'relaxed_sites' : { k : [ round( v, 5 ) for v in p ]
                            for k, p in sites.items() },
        'pressure_kbar' : last( r'P= *(\S+)', scf ),
        'pressure_relax_kbar' : p_relax,
        'total_magnetization_bohr_mag_per_cell' :
            last( r'total magnetization\s*=\s*(\S+)', scf ),
        'absolute_magnetization_bohr_mag_per_cell' :
            last( r'absolute magnetization\s*=\s*(\S+)', scf ) }
    ph = qe.phonopy_from_fc( r.dir, QGRID )
    a = phonons.analyse( ph, temperature = 293.15, sites = sites )
    phonons.write_curves( out / 'vdos_dfpt.txt', a,
                          'Fe3C, own spin-polarised DFPT (Quantum ESPRESSO, '
                          'PBE) at the cell of COD 2300076' )
    del a['curves']
    res.update( a )
    ( out / 'dft.json' ).write_text( json.dumps( res, indent = 1 ) + '\n' )
    matutils.record_versions( out, tools = True )

if __name__ == '__main__':
    main()
