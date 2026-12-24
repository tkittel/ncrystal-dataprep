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

# Anharmonic dynamics of rutile at 300K from molecular dynamics (MD) with a
# universal machine-learned interatomic potential (MACE, MIT licence), at the
# measured cell (Meagher and Lager 1979). First a harmonic check (phonopy
# finite displacements) for each model in MODELS, then classical MD at 300K
# with the model md_model: VDOS per element from the velocity
# autocorrelation, and effective harmonic force constants fitted to forces
# and displacements of MD snapshots (as in TDEP, with phonopy and symfc),
# from which phonopy gives smooth VDOS curves and uij. Results in output/
# (mlip.json, vdos_mlip_*.txt).
#
# The calculations (scripts/mlip_run.py) run in build/mlip/ with the Python
# of build/tools/mlip, which is not made by "ncdataprep tools" (for now):
#
#   python3.13 -m venv build/tools/mlip
#   build/tools/mlip/bin/pip install torch \
#       --index-url https://download.pytorch.org/whl/cpu
#   build/tools/mlip/bin/pip install mace-torch phonopy
#
# The models are downloaded into build/tools/mlip/models/. The MD takes
# hours on 2 cores, and resumes where it stopped when rerun.

import hashlib
import json
import subprocess
import urllib.request

import numpy as np
from phonons import bands, cell, elastic, info, sites, zone_boundary

from ncdataprep import matutils, paths, phonons

MLIP = paths.tools / 'mlip'
_rel = 'https://github.com/ACEsuit/mace-mp/releases/download/'
# name, address, SHA-256 of the models (all MIT licence):
MODELS = {
    'mpa-0' : (
        'MACE-MPA-0 medium', _rel + 'mace_mpa_0/mace-mpa-0-medium.model',
        '75428afe3a1d7d8062e19bcaabd5c433623cabf308242ec9fb493e38604fb638' ),
    'mp-0b3' : (
        'MACE-MP-0b3 medium', _rel + 'mace_mp_0b3/mace-mp-0b3-medium.model',
        '2f2be696351ac9e94fbe01cdfb6f017679acdbd2db7645209ef55fec9826b012' ),
    'mp-0a-small' : (
        'MACE-MP-0a small',
        _rel + 'mace_mp_0/2023-12-10-mace-128-L0_energy_epoch-249.model',
        '2ddb079cee0e131eaaf6912ba581b394551ead283e95c99cfe78c605d10b5736' ),
}
md_model = 'mp-0b3'
x0 = sites['O'][0]
# Supercells for the harmonic check (even, so that the zone boundary points
# are commensurate) and for the MD:
harmonic_supercell = ( 4, 4, 6 )  # 576 atoms
supercell = ( 2, 2, 4 )  # 96 atoms, as phonondb
md_settings = {
    'temperature' : 300.0,
    'dtype' : 'float32',
    'compile_mode' : 'default',  # torch.compile: 25% faster
    # O-Ti stretching modes reach 105 meV (period 39 fs): 2 fs gives about 20
    # steps per period (conserved energy checked in mlip.json):
    'timestep_fs' : 2.0,
    'chunk_steps' : 1000,
    'equil_chunks' : 2,       # Langevin, 4 ps
    'friction_per_fs' : 0.01,
    'prod_chunks' : 8,        # Nose-Hoover chain, 16 ps
    'tdamp_fs' : 500.0,
    'snapshot_stride' : 25,   # positions and forces every 50 fs for the fit
}
threads = 2

def model_path( key ):
    # The model file, downloaded if missing, checked by its SHA-256.
    _, url, sha = MODELS[key]
    f = MLIP / 'models' / url.rsplit( '/', 1 )[1]
    if not f.is_file():
        f.parent.mkdir( parents = True, exist_ok = True )
        urllib.request.urlretrieve( url, f )
    if hashlib.sha256( f.read_bytes() ).hexdigest() != sha:
        raise SystemExit( f'{f}: unexpected SHA-256' )
    return f

def workdir( key ):
    return paths.build / 'mlip' / matutils.material_dir().name / key

def config( key, task, wd, **extra ):
    # The configuration file for scripts/mlip_run.py.
    cfg = { 'model' : str( model_path( key ) ), 'workdir' : str( wd ),
            'a' : cell['a'], 'c' : cell['c'], 'x0' : x0,
            'supercell' : supercell, 'threads' : threads,
            'dtype' : 'float64', **extra }
    wd.mkdir( parents = True, exist_ok = True )
    f = wd / f'cfg_{task}.json'
    f.write_text( json.dumps( cfg, indent = 1 ) + '\n' )
    return f

def run( key, task, wd, **extra ):
    # Runs scripts/mlip_run.py with the Python of build/tools/mlip.
    py = MLIP / 'bin' / 'python'
    if not py.is_file():
        raise SystemExit( f'missing {py} (see the comments of mlip.py)' )
    f = config( key, task, wd, **extra )
    subprocess.run( [ str( py ), '-B', 'scripts/mlip_run.py', str( f ),
                      task ], check = True )

def analyse( ph ):
    # phonons.analyse at 293K in the setting of the data file.
    rot, shift = phonons.match_setting( ph, info() )
    return phonons.analyse( ph, temperature = 293.0, sites = sites,
                            rotation = rot, shift = shift )

def harmonic( key ):
    import phonopy
    wd = workdir( key )
    if not ( wd / 'relax.json' ).is_file():
        run( key, 'relax', wd )
    if not ( wd / 'harmonic.yaml' ).is_file():
        run( key, 'harmonic', wd, supercell = harmonic_supercell )
    ph = phonopy.load( wd / 'harmonic.yaml', log_level = 0 )
    ph.produce_force_constants()
    ph.symmetrize_force_constants()
    res = analyse( ph )
    res.update( json.loads( ( wd / 'relax.json' ).read_text() ) )
    res['zone_boundary_meV'] = zone_boundary( ph )
    return res

def md_chunks( wd ):
    n = md_settings['equil_chunks'] + md_settings['prod_chunks']
    fs = sorted( wd.glob( 'chunk_*.npz' ) )
    assert len( fs ) == n, f'{wd}: {len( fs )} of {n} chunks'
    return [ np.load( f ) for f in fs[md_settings['equil_chunks']:] ]

def vacf_vdos( v, symbols, egrid, sigma ):
    # VDOS per element (normalised on egrid, eV) from the velocities v
    # (steps, atoms, 3) with a Hann window over the whole run: power spectra
    # of the velocities summed over the atoms of an element (the Fourier
    # transform of the windowed velocity autocorrelation), smoothed by a
    # Gaussian of sigma (eV).
    dt = md_settings['timestep_fs'] * 1e-15
    n = len( v )
    w = np.hanning( n )[:, None, None]
    nfft = 4 * n
    E = np.fft.rfftfreq( nfft, dt ) * phonons.THZ2EV * 1e-12
    k = np.exp( -0.5 * ( ( egrid[:, None] - E[None, :] ) / sigma ) ** 2 )
    out = {}
    for el in dict.fromkeys( symbols ):
        sel = np.array( symbols ) == el
        p = ( np.abs( np.fft.rfft( v[:, sel, :] * w, n = nfft, axis = 0 ) )
              ** 2 ).sum( axis = ( 1, 2 ) )
        g = k @ p
        out[el] = g / np.trapezoid( g, egrid )
    return out

def tdep( chunks, ph0, symbols ):
    # phonopy object (cell of ph0, supercell of the MD) with force constants
    # fitted (symfc) to the displacements and forces of the MD snapshots
    # (atoms in the order of symbols), and the relative rms of the force
    # residuals.
    import phonopy
    pos = np.concatenate( [ c['snap_positions'] for c in chunks ] )
    frc = np.concatenate( [ c['snap_forces'] for c in chunks ] )
    ph = phonopy.Phonopy( ph0.unitcell, supercell_matrix = np.diag( supercell ),
                          primitive_matrix = ph0.primitive_matrix,
                          log_level = 0 )
    sc = ph.supercell
    L = sc.cell
    # Atoms of the MD in the order of phonopy (by their mean positions):
    d = pos.mean( axis = 0 )[:, None, :] - sc.positions[None, :, :]
    df = d @ np.linalg.inv( L )
    dist = np.linalg.norm( ( df - np.round( df ) ) @ L, axis = 2 )
    order = np.argmin( dist, axis = 0 )
    assert len( set( order ) ) == len( order ) \
        and dist.min( axis = 0 ).max() < 0.3 \
        and [ symbols[i] for i in order ] == list( sc.symbols ), \
        'MD atoms do not match the supercell of phonopy'
    u = pos[:, order, :] - sc.positions[None]
    uf = u @ np.linalg.inv( L )
    u = ( uf - np.round( uf ) ) @ L
    u -= u.mean( axis = 1, keepdims = True )
    f = frc[:, order, :]
    f -= f.mean( axis = 1, keepdims = True )
    ph.dataset = { 'displacements' : u, 'forces' : f }
    ph.produce_force_constants( fc_calculator = 'symfc' )
    fc = ph.force_constants
    r = f + np.einsum( 'iajb,sjb->sia', fc.transpose( 0, 2, 1, 3 ), u )
    return ph, float( np.sqrt( np.mean( r ** 2 ) / np.mean( f ** 2 ) ) )

def md( key ):
    import phonopy
    wd = workdir( key ) / 'md_300K'
    run( key, 'md', wd, **md_settings )
    chunks = md_chunks( wd )
    ph0 = phonopy.load( workdir( key ) / 'harmonic.yaml', log_level = 0 )
    v = np.concatenate( [ c['velocities'] for c in chunks ] )
    # The MD has the atom order of the unit cell repeated as by ASE:
    symbols = list( ph0.unitcell.symbols ) * int( np.prod( supercell ) )
    egrid = np.arange( 0.0, 0.1205, 0.0005 )
    g = vacf_vdos( v, symbols, egrid, 0.0003 )
    T = np.concatenate( [ c['temperature'] for c in chunks ] )
    ec = np.concatenate( [ c['econs'] for c in chunks ] )
    ph, rms = tdep( chunks, ph0, symbols )
    res = analyse( ph )
    res['zone_boundary_meV'] = zone_boundary( ph )
    res['bands'] = bands( ph )
    res['elastic_GPa'] = elastic( ph )
    pos = np.concatenate( [ c['snap_positions'] for c in chunks ] )
    sel = { el : np.array( symbols ) == el for el in dict.fromkeys( symbols ) }
    du = pos - pos.mean( axis = 0 )
    du -= du.mean( axis = 1, keepdims = True )
    tps = md_settings['timestep_fs'] / 1000
    res['md'] = {
        **md_settings, 'atoms' : len( symbols ),
        'production_ps' : len( v ) * tps,
        'snapshots' : len( pos ),
        'mean_temperature' : float( T.mean() ),
        'conserved_energy_drift_meV_per_atom_per_ps' : float(
            np.polyfit( np.arange( len( ec ) ) * tps, ec, 1 )[0]
            / len( symbols ) * 1e3 ),
        'classical_msd' : { el : float( np.mean( du[:, s] ** 2 ) )
                            for el, s in sel.items() },
        'fit_relative_rms_force_residual' : rms }
    return res, { 'egrid' : egrid, **g }

def main():
    out = matutils.subdir( 'output', create = True )
    res = { 'models' : { k : { 'name' : v[0], 'url' : v[1], 'sha256' : v[2] }
                         for k, v in MODELS.items() },
            'harmonic_supercell' : list( harmonic_supercell ),
            'supercell' : list( supercell ), 'harmonic' : {} }
    for key in MODELS:
        r = harmonic( key )
        phonons.write_curves( out / f'vdos_mlip_harmonic_{key}.txt', r,
                              f'TiO2 harmonic, {MODELS[key][0]} at the '
                              'measured cell' )
        del r['curves']
        res['harmonic'][key] = r
    r, vac = md( md_model )
    name = MODELS[md_model][0]
    phonons.write_curves( out / 'vdos_mlip_tdep300K.txt', r,
                          f'TiO2, effective harmonic at 300K from MD with '
                          f'{name}' )
    phonons.write_curves( out / 'vdos_mlip_md300K.txt', { 'curves' : vac },
                          f'TiO2, velocity autocorrelation of MD at 300K with '
                          f'{name}' )
    del r['curves']
    res['md_300K'] = { 'model' : md_model, **r }
    ( out / 'mlip.json' ).write_text( json.dumps( res, indent = 1 ) + '\n' )
    vers = subprocess.run( [ str( MLIP / 'bin' / 'python' ), '-c',
                             'import importlib.metadata as m, json; print( '
                             'json.dumps( { p : m.version( p ) for p in ( '
                             '"torch", "mace-torch", "e3nn", "ase", '
                             '"phonopy", "symfc", "numpy" ) } ) )' ],
                           check = True, capture_output = True, text = True )
    matutils.record_versions( out, extra = {
        'mlip_env' : json.loads( vers.stdout ) } )

if __name__ == '__main__':
    main()
