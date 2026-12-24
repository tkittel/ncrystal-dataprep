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


# Own phonon calculation for rutile with Quantum ESPRESSO (DFPT), see the
# section "Own calculation" of the README for the choices and checks.
# Pseudopotentials: GBRV ultrasoft (Ti with 3s and 3p semicore states), for
# LDA and PBEsol, downloaded into build/qe/TiO2_gbrv/ when this runs and
# checked by sha256 (GPL: nothing of them is kept in this repository).
# Steps: (0) SCF convergence at the measured cell; (1) for LDA and PBEsol:
# cell relaxed, then the softest transverse acoustic (TA) energy, at
# (1/2,1/2,1/4), by DFPT at that wave vector alone, against the one
# measured at 20K: the functional closer to it is used; (2) for it, also Z
# and (0,1/4,0), and the energies at (1/2,1/2,1/4) with a higher cutoff and
# a denser k-grid (convergence); (3) DFPT on a q-grid with Born charges and
# dielectric tensor, compared with the direct DFPT at (1/2,1/2,1/4) and
# (0,1/4,0), both off the grid (check of the interpolation). Analysed with
# phonopy as the other candidates.
# Writes output/dfpt_fc.tar.xz (force constants of q2r with and without the
# dipole part, SCF input with the relaxed cell), output/vdos_dfpt.txt and
# output/dfpt.json.

import hashlib
import json
import os
import re
import subprocess
import tarfile

import numpy as np
import phonons as rutile

from ncdataprep import fetch, matutils, paths, phonons, qe, tools

GBRV = 'https://www.physics.rutgers.edu/gbrv/'
UPF = {
    'LDA' : { 'Ti' : ( 'ti_lda_v1.4.uspp.F.UPF', '18f047b57989a89751f789f8fa'
                       '686e4e7184e863218d816c0db2b614789e7bca' ),
              'O' : ( 'o_lda_v1.2.uspp.F.UPF', 'a822b7eec2ababfdf0a5ed05c963'
                      'a5ccbf7cb600a61a040a0e8ce4b0de81a4f7' ) },
    'PBEsol' : { 'Ti' : ( 'ti_pbesol_v1.4.uspp.F.UPF', '9f50adf8d3f6a1b98981'
                          'd5fb94205e53a523f405883dcb060c06b5eb93805f69' ),
                 'O' : ( 'o_pbesol_v1.2.uspp.F.UPF', '620348559deb57850af3e'
                         'c7efa4637e45c251887b07d60988714ec122ac92f61' ) } }
MASSES = { 'Ti' : 47.867, 'O' : 15.999 }
# Cutoffs (Ry) for the wave functions and the density, k-grid, q-grid, and
# their higher values for the convergence tests.
ECUT, KGRID, QGRID = ( 50.0, 400.0 ), ( 4, 4, 6 ), ( 3, 3, 4 )
ECUT_TEST, KGRID_TEST = ( 65.0, 520.0 ), ( 6, 6, 9 )
# TA energies (meV) measured by inelastic X-ray scattering at 20K (Wehinger
# et al. 2016, Fig. 5a, digitised), at wave vectors in reduced units of the
# tetragonal reciprocal cell:
TA_20K = { 'Z' : ( ( 0, 0, 0.5 ), 12.99 ),
           'P' : ( ( 0.5, 0.5, 0.25 ), 9.14 ),
           'D' : ( ( 0, 0.25, 0 ), 8.46 ) }
SELECT_Q = ( 'P', ) # choice of the functional (the softest TA mode)
CHECK_Q = ( 'P', 'D' ) # off the q-grid
# Start of the relaxations: the cell of the data file.
A, C, X = rutile.cell['a'], rutile.cell['c'], rutile.sites['O'][0]

def pseudos( functional ):
    # GBRV files for the functional -> {element:(mass,path)}.
    d = paths.build / 'qe' / 'TiO2_gbrv'
    d.mkdir( parents = True, exist_ok = True )
    out = {}
    for el, ( fn, sha ) in UPF[functional].items():
        f = d / fn
        if not f.exists():
            f.write_bytes( fetch.download( GBRV + fn ) )
        if hashlib.sha256( f.read_bytes() ).hexdigest() != sha:
            f.unlink()
            raise SystemExit( f'{fn}: unexpected sha256' )
        out[el] = ( MASSES[el], f )
    return out

def atoms( x ):
    return [ ( 'Ti', 0.0, 0.0, 0.0 ), ( 'Ti', 0.5, 0.5, 0.5 ),
             ( 'O', x, x, 0.0 ), ( 'O', 1 - x, 1 - x, 0.0 ),
             ( 'O', 0.5 + x, 0.5 - x, 0.5 ), ( 'O', 0.5 - x, 0.5 + x, 0.5 ) ]

def run( name, functional, cell, x, ecut = ECUT, kgrid = KGRID ):
    return qe.Run( f'TiO2_sg136_Rutile_{name}', pseudos = pseudos(
        functional ), cell = cell, atoms = atoms( x ), kpts = kgrid,
                   system = { 'ecutwfc' : ecut[0], 'ecutrho' : ecut[1] } )

def relaxed( r ):
    # Relaxes r (cell and atoms updated) -> (a, c, x).
    r.relax()
    out = ( r.dir / 'relax.out' ).read_text()
    fin = out[ out.rindex( 'Begin final coordinates' ): ]
    x = float( re.search( r'\nO\s+(\S+)', fin ).group( 1 ) )
    r.atoms = atoms( x )
    return float( r.cell[0, 0] ), float( r.cell[2, 2] ), x

def pressure( r ):
    # SCF of r (needed by dfpt_at) -> pressure (kbar).
    out = r._exe( 'pw.x', r._pw_input( 'scf' ), 'scf' )
    return float( re.findall( r'P=\s*(\S+)', out )[-1] )

def scan():
    # Convergence of the SCF (LDA) at the measured cell: total energy (Ry)
    # and pressure (kbar) against the cutoffs (k-grid KGRID) and the k-grid
    # (cutoffs ECUT).
    out = []
    for ecut, kgrid in ( *( ( ( e, 8 * e ), KGRID ) for e in ( 40, 50, 60,
                                                              80 ) ),
                         ( ECUT, ( 3, 3, 4 ) ), ( ECUT, KGRID_TEST ) ):
        name = 'LDA_scan_e{:g}_k{}'.format( ecut[0], 'x'.join(
            str( n ) for n in kgrid ) )
        r = run( name, 'LDA', np.diag( [ A, A, C ] ), X, ecut, kgrid )
        o = r._exe( 'pw.x', r._pw_input( 'scf' ), 'scf' )
        out.append( {
            'ecut_ry' : list( ecut ), 'kgrid' : list( kgrid ),
            'energy_ry' : float( re.findall(
                r'!\s+total energy\s+=\s+(\S+)', o )[-1] ),
            'pressure_kbar' : float( re.findall( r'P=\s*(\S+)', o )[-1] ) } )
    return out

def dfpt_at( r, key ):
    # Frequencies (meV) by DFPT at the wave vector TA_20K[key] alone, after
    # the SCF of r.
    q = np.asarray( TA_20K[key][0], dtype = float )
    qc = q @ np.linalg.inv( r.cell ).T * np.linalg.norm( r.cell[0] )
    out = r._exe( 'ph.x', "phonons\n&inputph\n  prefix = 'x'\n"
                  "  outdir = './tmp'\n  tr2_ph = 1e-16\n"
                  f"  fildyn = '{key}.dyn'\n/\n"
                  + ' '.join( f'{v:.12f}' for v in qc ) + '\n', f'ph_{key}' )
    f = re.findall( r'freq \(\s*\d+\)\s*=\s*(\S+) \[THz\]', out )[-18:]
    return [ round( float( v ) * phonons.THZ2EV * 1e3, 3 ) for v in f ]

def rms_deviation( ta ):
    # rms relative deviation of TA energies {key:meV} from TA_20K.
    return float( np.sqrt( np.mean( [ ( v / TA_20K[k][1] - 1 )**2
                                      for k, v in ta.items() ] ) ) )

def tests():
    # Functionals and convergence: relaxed cell and TA energies (meV), and
    # the functional chosen, with its cell (a, c, x).
    res, cells, runs = { 'scan' : scan() }, {}, {}
    for fu in UPF:
        r = runs[fu] = run( f'{fu}', fu, np.diag( [ A, A, C ] ), X )
        a, c, x = relaxed( r )
        cells[fu] = ( a, c, x )
        res[fu] = { 'a' : round( a, 5 ), 'c' : round( c, 5 ),
                    'x' : round( x, 5 ), 'pressure_kbar' : pressure( r ),
                    'frequencies_meV' : { k : dfpt_at( r, k )
                                          for k in SELECT_Q } }
        res[fu]['rms_deviation'] = round( rms_deviation( {
            k : f[0] for k, f in res[fu]['frequencies_meV'].items() } ), 4 )
    fu = min( UPF, key = lambda f: res[f]['rms_deviation'] )
    for k in TA_20K:
        if k not in res[fu]['frequencies_meV']:
            res[fu]['frequencies_meV'][k] = dfpt_at( runs[fu], k )
    for f in UPF:
        res[f]['ta_meV'] = { k : v[0] for k, v
                             in res[f]['frequencies_meV'].items() }
    a, c, x = cells[fu]
    for key, ecut, kgrid in ( ( 'ecut', ECUT_TEST, KGRID ),
                              ( 'kgrid', ECUT, KGRID_TEST ) ):
        r = run( f'{fu}_{key}', fu, np.diag( [ a, a, c ] ), x, ecut, kgrid )
        p = pressure( r )
        f = dfpt_at( r, 'P' )
        res[f'{fu}_{key}'] = {
            'ecut_ry' : list( ecut ), 'kgrid' : list( kgrid ),
            'pressure_kbar' : p, 'frequencies_meV' : { 'P' : f },
            'max_abs_difference_meV' : round( float( np.abs(
                np.array( f ) - res[fu]['frequencies_meV']['P'] ).max() ),
                                              3 ) }
    return res, fu, cells[fu]

def strip_nac( text ):
    # Dynamical matrix file at Gamma without the dielectric tensor and Born
    # charges, so that q2r.x keeps the dipole part in the force constants
    # (as phonopy expects with its own non-analytic correction).
    return re.sub( r'\n *Dielectric Tensor:.*?(?=\n *(Dynamical  *Matrix|'
                   r'Diagonalizing))', '', text, flags = re.S )

def q2r_without_nac( rundir ):
    # Force constants without the dipole part removed: rundir/nonac/x.fc.
    d = rundir / 'nonac'
    d.mkdir( exist_ok = True )
    for f in rundir.glob( 'x.dyn*' ):
        t = f.read_text()
        ( d / f.name ).write_text( strip_nac( t ) if f.name == 'x.dyn1'
                                   else t )
    assert 'Dielectric' in ( rundir / 'x.dyn1' ).read_text()
    assert 'Dielectric' not in ( d / 'x.dyn1' ).read_text()
    ( d / 'q2r.in' ).write_text( "&input\n  fildyn = 'x.dyn'\n"
                                 "  zasr = 'crystal'\n  flfrc = 'x.fc'\n/\n" )
    with ( d / 'q2r.in' ).open() as fi, ( d / 'q2r.out' ).open( 'w' ) as fo:
        subprocess.run( [ str( tools.env() / 'bin' / 'q2r.x' ) ], stdin = fi,
                        stdout = fo, cwd = d, check = True,
                        env = dict( os.environ, OMP_NUM_THREADS = '1' ) )
    return d / 'x.fc'

def load( rundir, qgrid = QGRID ):
    # Phonopy object: force constants on a supercell of the q-grid (with the
    # dipole part), Born charges and dielectric tensor from ph.x for
    # phonopy's non-analytic correction. Also the reader of the Born charges.
    import phonopy
    from phonopy.interface.qe import PH_Q2R, read_pwscf
    from phonopy.physical_units import get_physical_units
    from phonopy.structure.atoms import PhonopyAtoms
    uc, _ = read_pwscf( str( rundir / 'scf.in' ) )
    nac = PH_Q2R( str( rundir / 'x.fc' ) )
    nac.run( uc )
    fc = PH_Q2R( str( rundir / 'nonac' / 'x.fc' ) )
    fc.run( uc )
    assert nac.borns is not None and fc.borns is None
    ph = phonopy.Phonopy(
        PhonopyAtoms( symbols = uc.symbols, masses = uc.masses,
                      cell = uc.cell * qe.BOHR,
                      scaled_positions = uc.scaled_positions ),
        supercell_matrix = list( qgrid ), primitive_matrix = 'P',
        log_level = 0 )
    ph.force_constants = fc.fc * ( qe.RY2EV / qe.BOHR**2 )
    ph.symmetrize_force_constants()
    u = get_physical_units()
    ph.nac_params = { 'born' : nac.borns, 'dielectric' : nac.epsilon,
                      'factor' : u.Hartree * u.Bohr }
    return ph, nac

def main():
    res, fu, ( a, c, x ) = tests()
    r = run( f'{fu}_ph', fu, np.diag( [ a, a, c ] ), x )
    r.dfpt( QGRID )
    q2r_without_nac( r.dir )
    ph, nac = load( r.dir )
    rot, shift = phonons.match_setting( ph, rutile.info() )
    out = phonons.analyse( ph, temperature = 293.0, sites = rutile.sites,
                           rotation = rot, shift = shift )
    out['zone_boundary_meV'] = rutile.zone_boundary( ph )
    out['bands'] = rutile.bands( ph )
    out['elastic_GPa'] = rutile.elastic( ph )
    ph.run_qpoints( [ TA_20K[k][0] for k in TA_20K ] )
    out['ta_meV'] = { k : round( float( f[0] ) * phonons.THZ2EV * 1e3, 3 )
                      for k, f in zip( TA_20K, ph.qpoints.frequencies,
                                       strict = True ) }
    # direct DFPT (same settings, from the tests) against interpolation
    out['check_off_grid'] = {}
    for k in CHECK_Q:
        direct = res[fu]['frequencies_meV'][k]
        ph.run_qpoints( [ TA_20K[k][0] ] )
        interp = [ float( v ) * phonons.THZ2EV * 1e3
                   for v in ph.qpoints.frequencies[0] ]
        out['check_off_grid'][k] = {
            'q' : list( TA_20K[k][0] ), 'direct_meV' : direct,
            'interpolated_meV' : [ round( v, 3 ) for v in interp ],
            'max_abs_difference_meV' : round( float( np.abs(
                np.array( direct ) - interp ).max() ), 3 ) }
    ph.run_qpoints( [ [ 0, 0, 0 ] ] )
    odir = matutils.subdir( 'output', create = True )
    with tarfile.open( odir / 'dfpt_fc.tar.xz', 'w:xz' ) as tf:
        for f, name in ( ( 'x.fc', 'x.fc' ), ( 'nonac/x.fc', 'x_nonac.fc' ),
                         ( 'scf.in', 'scf.in' ) ):
            tf.add( r.dir / f, arcname = name )
    phonons.write_curves( odir / 'vdos_dfpt.txt', out,
                          f'TiO2, own DFPT (Quantum ESPRESSO, {fu})' )
    del out['curves']
    out['dft'] = {
        'code' : f'Quantum ESPRESSO {r.version}', 'functional' : fu,
        'pseudopotentials' : { el : f'GBRV {fn}' for el, ( fn, _ )
                               in UPF[fu].items() },
        'ecut_ry' : list( ECUT ), 'kgrid' : list( KGRID ),
        'qgrid' : list( QGRID ), 'a' : round( a, 5 ), 'c' : round( c, 5 ),
        'x' : round( x, 5 ),
        'epsilon_inf' : np.round( nac.epsilon, 3 ).tolist(),
        'born' : np.round( nac.borns, 3 ).tolist(),
        'gamma_meV' : [ round( float( v ) * phonons.THZ2EV * 1e3, 3 )
                        for v in ph.qpoints.frequencies[0] ],
        'tests' : res }
    ( odir / 'dfpt.json' ).write_text( json.dumps( out, indent = 1 ) + '\n' )
    matutils.record_versions( odir, tools = True )

if __name__ == '__main__':
    main()
