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


# Fetches the input files: the data file as it was, CIF files of the
# structures compared (with the TmxY2-xO3 series of the cited study, for its
# lattice parameters), the phonons of phonondb and the phonon DOS of the
# Materials Project, and measured total cross sections of Tm from a Tm2O3
# sample (EXFOR, oxygen subtracted). NIST-JANAF has no table of Tm2O3, and
# EXFOR no total cross sections of Tm2O3 itself (see README.md). Also, in
# TABLES, the thermal cross sections of Zimmerman et al. 1967, transcribed.

from ncdataprep import fetch

ZIMMERMAN = ( '10.1016/0375-9474(67)90861-5',
              'R. L. Zimmerman, L. Q. Amaral, R. Fulfaro, M. C. Mattos, M.'
              ' Abreu and R. Stasiulevicius, Nucl. Phys. A 95 (1967) 683' )

TABLES = {
    'zimmerman1967_table1.csv' : ( *ZIMMERMAN, '''\
# R. L. Zimmerman, L. Q. Amaral, R. Fulfaro, M. C. Mattos, M. Abreu and R.
# Stasiulevicius, "Neutron cross sections of Pr, Yb, Lu, Er, Ho and Tm",
# Nucl. Phys. A 95 (1967) 683, Table 1 (p. 692): thermal (0.025 eV) total
# cross section measured by transmission on high purity oxide powders at
# room temperature, with the absorption and nuclear scattering derived from
# its energy dependence (0.001 to 1 eV), in barn per rare earth atom
# (natural element, O subtracted). The rest of the total, for Ho, Tm, Er and
# Yb, is paramagnetic scattering. The Er scattering, printed in brackets, is
# assumed (scattering_assumed 1, p. 689). The partial cross sections have
# larger errors, and the scattering includes interference with resonance
# scattering, so it is not necessarily the potential scattering (p. 691).
element,total_b,total_err,absorption_b,absorption_err,scattering_b,scattering_err,scattering_assumed
Pr,17.6,0.5,11.5,1.0,3,1,0
Yb,64,2,37,5,22,5,0
Lu,82,3,74,3,8,2,0
Er,192,6,150,8,15,5,1
Ho,98,2,60,2,10,2,0
Tm,134,2,106,3,12,2,0
''' ) }

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Tm2O3_sg206_ThuliumOxide.ncmat' )
    fetch.cod_cif( p, 1520870, note = 'Blanusa et al. 2000, Tm2O3, used' )
    for codid, x in ( ( 1520859, '0.1' ), ( 1520861, '0.4' ),
                      ( 1520863, '0.6' ), ( 1520865, '1' ),
                      ( 1520866, '1.4' ), ( 1520869, '1.8' ) ):
        fetch.cod_cif( p, codid, note = f'Blanusa et al. 2000, TmxY2-xO3, '
                       f'x={x}' )
    fetch.mp_cif( p, 1767, note = 'DFT' )
    fetch.phonondb( p, 1767, '28c01bc3-718c-42a2-ab7a-5a2e7cac943b' )
    fetch.mp_phonon_dos( p, 1767, note = ( 'DFT (VASP, pheasy), at its '
                                           'relaxed cell' ) )
    fetch.exfor( p, [ '30224013' ], note = ( 'Zimmerman et al. 1967, Tm2O3 '
                                            'powder, O subtracted' ) )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
