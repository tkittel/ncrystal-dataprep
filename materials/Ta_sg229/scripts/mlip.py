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


# Harmonic phonons of bcc Ta from a universal machine-learned potential, at
# the cell of Mueller 1977 (COD 1541266, a=3.30256 Aa): finite displacements
# (0.01 Aa, plus and minus) in an n x n x n supercell of the cubic cell with
# phonopy. Writes output/mlip_<model>[_<n>]/ with phonopy_params.yaml.xz
# (forces included) and result.json (stress at that cell, versions). With
# the option eos, also the energy and pressure of the potential at cells
# from -2 to +2% of a (in result_eos.json), for the relaxed cell.
#
# Usage (in a Python environment with the model, phonopy and ase, as for
# materials/LiFePO4_sg62_LithiumIronPhosphate):
#   mlip.py <model> [n, default 6] [eos]
# Models: mace-mp-0, mace-mpa-0, mace-omat-0, chgnet, sevennet-0,
# sevennet-ompa, sevennet-omat, mattersim-5m.

import contextlib
import json
import lzma
import os
import pathlib
import sys
import time

os.environ.setdefault( 'OMP_NUM_THREADS', '1' )

import numpy as np

A = 3.30256

def calculator( model ):
    import torch
    torch.set_num_threads( 1 )
    if model.startswith( 'mace-' ):
        from mace.calculators import mace_mp
        name = { 'mace-mp-0' : 'medium', 'mace-mpa-0' : 'medium-mpa-0',
                 'mace-omat-0' : 'medium-omat-0' }[model]
        return mace_mp( model = name, default_dtype = 'float64',
                        device = 'cpu' )
    if model == 'chgnet':
        from chgnet.model import CHGNet
        from chgnet.model.dynamics import CHGNetCalculator
        return CHGNetCalculator( CHGNet.load( model_name = '0.3.0' ),
                                 use_device = 'cpu' )
    if model == 'sevennet-0':
        from sevenn.calculator import SevenNetCalculator
        return SevenNetCalculator( '7net-0', device = 'cpu' )
    if model == 'sevennet-ompa':
        from sevenn.calculator import SevenNetCalculator
        return SevenNetCalculator( '7net-mf-ompa', modal = 'mpa',
                                   device = 'cpu' )
    if model == 'sevennet-omat':
        from sevenn.calculator import SevenNetCalculator
        return SevenNetCalculator( '7net-mf-ompa', modal = 'omat24',
                                   device = 'cpu' )
    if model == 'mattersim-5m':
        from mattersim.forcefield import MatterSimCalculator
        return MatterSimCalculator( load_path = 'MatterSim-v1.0.0-5M.pth',
                                    device = 'cpu' )
    raise SystemExit( f'unknown model {model}' )

def bcc( a ):
    from ase.build import bulk
    return bulk( 'Ta', 'bcc', a = a, cubic = True )

def eos( calc ):
    # Energy (eV/atom) and pressure (GPa) at cells from -2 to +2% of A, and
    # the cell of zero pressure (interpolated).
    out = []
    for s in np.linspace( -0.02, 0.02, 9 ):
        at = bcc( A * ( 1 + s ) )
        at.calc = calc
        p = -np.trace( at.get_stress( voigt = False ) ) / 3 / 0.006241509
        out.append( ( float( A * ( 1 + s ) ),
                      float( at.get_potential_energy() / len( at ) ),
                      float( p ) ) )
    a, _, p = np.array( out ).T
    return { 'a_e_p' : out, 'a_zero_pressure' : float( np.interp(
        0.0, p[::-1], a[::-1] ) ) }

def main():
    model = sys.argv[1]
    n = int( sys.argv[2] ) if len( sys.argv ) > 2 else 6
    tag = model + ( '' if n == 6 else f'_{n}' )
    out = pathlib.Path( __file__ ).resolve().parent.parent / 'output' \
        / f'mlip_{tag}'
    out.mkdir( parents = True, exist_ok = True )
    import phonopy
    from ase import Atoms
    from phonopy import Phonopy
    from phonopy.structure.atoms import PhonopyAtoms
    t0 = time.process_time()
    calc = calculator( model )
    at = bcc( A )
    at.calc = calc
    stress = at.get_stress() / 0.006241509
    unit = PhonopyAtoms( symbols = at.get_chemical_symbols(),
                         cell = at.cell[:], scaled_positions =
                         at.get_scaled_positions() )
    ph = Phonopy( unit, supercell_matrix = np.diag( [ n ] * 3 ),
                  primitive_matrix = 'auto' )
    ph.generate_displacements( distance = 0.01, is_plusminus = True )
    forces = []
    for s in ph.supercells_with_displacements:
        a = Atoms( s.symbols, cell = s.cell, scaled_positions =
                   s.scaled_positions, pbc = True )
        a.calc = calc
        f = a.get_forces()
        forces.append( f - f.mean( axis = 0 ) )
    ph.forces = np.array( forces )
    ph.produce_force_constants()
    ph.symmetrize_force_constants()
    ph.save( out / 'phonopy_params.yaml', settings = {
        'force_sets' : True, 'force_constants' : False,
        'born_effective_charge' : False, 'dielectric_constant' : False } )
    raw = ( out / 'phonopy_params.yaml' ).read_bytes()
    ( out / 'phonopy_params.yaml.xz' ).write_bytes( lzma.compress( raw ) )
    ( out / 'phonopy_params.yaml' ).unlink()
    res = { 'model' : model, 'supercell' : [ n ] * 3, 'a' : A,
            'stress_GPa' : stress.round( 3 ).tolist(),
            'n_displacements' : len( forces ),
            'versions' : { 'phonopy' : phonopy.__version__ } }
    if 'eos' in sys.argv[3:]:
        res['eos'] = eos( calc )
    res['cpu_seconds'] = round( time.process_time() - t0 )
    import importlib.metadata as md
    for p in ( 'torch', 'ase', 'mace-torch', 'chgnet', 'sevenn',
               'mattersim' ):
        with contextlib.suppress( md.PackageNotFoundError ):
            res['versions'][p] = md.version( p )
    ( out / 'result.json' ).write_text( json.dumps( res, indent = 1 )
                                        + '\n' )
    print( f'{model} ({n}^3): stress {res["stress_GPa"]} GPa,'
           f' {len( forces )} displacements, {res["cpu_seconds"]} s CPU'
           + ( f', zero pressure at a={res["eos"]["a_zero_pressure"]:.4f}'
               if 'eos' in res else '' ) )

if __name__ == '__main__':
    main()
