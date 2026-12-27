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



# Phonons of the shell model II of G. Dolling, H. G. Smith, R. M. Nicklow, P. R.
# Vijayaraghavan and M. K. Wilkinson, Phys. Rev. 168 (1968) 970, fitted to their
# inelastic neutron scattering data of 7LiF at 298K (parameters from their Table
# III), with ncdataprep.rocksalt: frequencies at the symmetry points (7Li, to
# check against their Table IV), VDOS per element and msd (natural Li). Also
# phonondb at the same points.


from ncdataprep import matutils, rocksalt

# Table III, model II (A2, B2: F-F forces, Li rigid), with the lattice
# parameter of 7LiF at 25C of J. Thewlis, Acta Cryst. 8 (1955) 36.
model = { 'el1' : 'Li', 'el2' : 'F', 'a' : 4.0263, 'A' : 6.797, 'B' : -0.653,
          'A1' : 0.0, 'B1' : 0.0, 'A2' : 1.048, 'B2' : -0.049, 'Z' : 0.902,
          'alpha1' : 0.0, 'd1' : 0.0, 'alpha2' : 0.0420, 'd2' : 0.1083,
          'm1' : 7.016, 'm2' : 18.998 }

def main():
    rocksalt.write( model, 'dolling',
                    'LiF from shell model II of Dolling et al. 1968',
                    matutils.subdir( 'input' )
                    / 'phonondb_mp-1138_phonopy_params.yaml.xz',
                    rocksalt.symmetry_points( model['a'] ) )

if __name__ == '__main__':
    main()
