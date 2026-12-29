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



# Harmonic phonons of bcc Cs from universal machine-learned potentials, as
# one more candidate beside the own DFPT (scripts/dft.py): finite
# displacements (0.01 Aa, plus and minus) with phonopy in a 4x4x4 supercell
# of the cubic cell (128 atoms), at the X-ray cell at 5K of Barrett 1956
# (a=6.045Aa) and at a=6.160Aa. Also the energy and pressure of the
# potential at cells from 5.9 to 6.4Aa, for its own equilibrium cell. Writes
# output/mlip_<model>/ with phonopy_params_<a>.yaml.xz (forces included)
# and result.json (pressures, equation of state, versions).
#
# Usage (in a Python environment with the model, phonopy and ase, as for
# materials/LiFePO4_sg62_LithiumIronPhosphate):
#   mlip.py <model>
# Models: mace-mpa-0, mace-omat-0, sevennet-omat. Not MatterSim v1 (5M): it
# gives no forces in bcc Cs, as its cutoff of 5Aa is below the distance of
# nearest neighbours, 5.24Aa.

import contextlib
import json
import lzma
import os
import pathlib
import sys
import time

os.environ.setdefault( 'OMP_NUM_THREADS', '1' )

import numpy as np

CELLS = ( 6.045, 6.160 )
N = 4

def calculator( model ):
    import torch
    torch.set_num_threads( 1 )
    if model.startswith( 'mace-' ):
        from mace.calculators import mace_mp
        name = { 'mace-mpa-0' : 'medium-mpa-0',
                 'mace-omat-0' : 'medium-omat-0' }[model]
        return mace_mp( model = name, default_dtype = 'float64',
                        device = 'cpu' )
    if model == 'sevennet-omat':
        from sevenn.calculator import SevenNetCalculator
        return SevenNetCalculator( '7net-mf-ompa', modal = 'omat24',
                                   device = 'cpu' )
    raise SystemExit( f'unknown model {model}' )

def bcc( a ):
    from ase.build import bulk
    return bulk( 'Cs', 'bcc', a = a, cubic = True )

def eos( calc ):
    # Energy (eV/atom) and pressure (GPa) on a grid of cells.
    res = []
    for a in np.round( np.arange( 5.90, 6.401, 0.025 ), 3 ):
        at = bcc( a )
        at.calc = calc
        res.append( { 'a' : float( a ),
                      'energy_eV_per_atom' : float(
                          at.get_potential_energy() / len( at ) ),
                      'pressure_GPa' : float( -at.get_stress()[:3].mean()
                                              / 0.006241509 ) } )
    return res

def phonons( calc, a, out ):
    from ase import Atoms
    from phonopy import Phonopy
    from phonopy.structure.atoms import PhonopyAtoms
    at = bcc( a )
    unit = PhonopyAtoms( symbols = at.get_chemical_symbols(),
                         cell = at.cell[:], scaled_positions =
                         at.get_scaled_positions() )
    ph = Phonopy( unit, supercell_matrix = np.diag( [ N ] * 3 ),
                  primitive_matrix = 'auto' )
    ph.generate_displacements( distance = 0.01, is_plusminus = True )
    forces = []
    for s in ph.supercells_with_displacements:
        sc = Atoms( s.symbols, cell = s.cell, scaled_positions =
                    s.scaled_positions, pbc = True )
        sc.calc = calc
        f = sc.get_forces()
        forces.append( f - f.mean( axis = 0 ) )
    ph.forces = np.array( forces )
    ph.produce_force_constants()
    ph.symmetrize_force_constants()
    fn = out / f'phonopy_params_{a:.3f}.yaml'
    ph.save( fn, settings = { 'force_sets' : True,
                              'force_constants' : False } )
    ( out / f'{fn.name}.xz' ).write_bytes( lzma.compress( fn.read_bytes() ) )
    fn.unlink()
    at.calc = calc
    return { 'pressure_GPa' : float( -at.get_stress()[:3].mean()
                                     / 0.006241509 ),
             'n_displacements' : len( forces ) }

def main():
    model = sys.argv[1]
    out = pathlib.Path( __file__ ).resolve().parent.parent / 'output' \
        / f'mlip_{model}'
    out.mkdir( parents = True, exist_ok = True )
    import phonopy
    t0 = time.process_time()
    calc = calculator( model )
    res = { 'model' : model, 'supercell' : [ N ] * 3,
            'cells' : { f'{a:.3f}' : phonons( calc, a, out )
                        for a in CELLS },
            'eos' : eos( calc ),
            'versions' : { 'phonopy' : phonopy.__version__ } }
    import importlib.metadata as md
    for p in ( 'torch', 'ase', 'mace-torch', 'sevenn' ):
        with contextlib.suppress( md.PackageNotFoundError ):
            res['versions'][p] = md.version( p )
    res['cpu_seconds'] = round( time.process_time() - t0 )
    ( out / 'result.json' ).write_text( json.dumps( res, indent = 1 )
                                        + '\n' )
    print( model, json.dumps( res['cells'] ), res['cpu_seconds'], 's CPU' )

if __name__ == '__main__':
    main()
