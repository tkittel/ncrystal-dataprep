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



# Fetches the input files: the data file as it is in NCrystal, the CIF files
# of the structures compared (COD 2107066 of Bowman and Arnold 1971, cited
# by the data file, COD 2310341 of Benz and Zachariasen 1966, and mp-467),
# the phonons of phonondb and the force constants of the Materials Project
# (VDOS candidates), the files of the 2018 version of phonondb from which
# the curves of NCrystal 4.4.6 were made (as kept by the WMD group), and the
# values taken from publications (with where they are printed). EXFOR has
# no cross sections of Th3N4 (see README.md). The Materials Project files
# need an API key: without one, earlier copies and their provenance are
# kept.

import json
import os

from ncdataprep import fetch

# Values from publications, with where they are printed. Table values are
# from independent transcriptions.
values = {
    'bowman1971' : {
        'source' : ( 'A. L. Bowman and G. P. Arnold, Acta Cryst. B 27 (1971)'
                     ' 243, text p. 243: neutron powder diffraction (Los '
                     'Alamos Omega West reactor, wavelength 1.3366 Aa), one '
                     'overall temperature factor B for all atoms, '
                     'temperature not stated; R = 0.090' ),
        'doi' : '10.1107/S0567740871001973',
        'B_AA2' : 0.9, 'B_err_AA2' : 0.2,
        'a_AA' : 3.875, 'a_err_AA' : 0.002, 'c_AA' : 27.39, 'c_err_AA' : 0.04 },
    'ono1973' : {
        'source' : ( 'F. Ono, M. Kanno and T. Mukaibo, J. Nucl. Sci. Technol.'
                     ' 10 (1973) 391, p. 394: heat capacity of Th3N4 (sample '
                     'Th3N3.93 with less than 2% ThO2) measured from 450 to '
                     '850 K in a double adiabatic calorimeter with ThO2 as '
                     'standard. Text: least squares fit Cp = a + b T + c T^-2 '
                     'in cal/(K mol). Table 1 (thermal functions, from the '
                     'fit, rows at 298.15, 400 and 900 K outside the measured '
                     'range): T, Cp, S and H-H298 in cal. Their S at 298.15 K '
                     'is derived from the Gibbs energy and enthalpy of '
                     'formation (text), not from calorimetry. Table 1 from an '
                     'independent transcription' ),
        'doi' : '10.1080/18811248.1973.9733036',
        'a_cal' : 41.30, 'b_cal' : 8.47e-3, 'c_cal' : -6.37e5,
        'tmin_K' : 450, 'tmax_K' : 850,
        'table1_T_K' : [ 298.15, 400, 500, 600, 700, 800, 900 ],
        'table1_cp_cal' : [ 36.65, 40.70, 42.98, 44.60, 45.92, 47.07, 48.13 ],
        'table1_S_cal' : [ 37.22, 48.60, 57.95, 65.93, 72.91, 79.12, 84.73 ],
        'table1_H_cal' : [ 0, 3963, 8155, 12538, 17066, 21717, 26478 ] },
    'konings2010' : {
        'source' : ( 'R. J. M. Konings, L. R. Morss and J. Fuger, '
                     '"Thermodynamic properties of actinides and actinide '
                     'compounds", in "The Chemistry of the Actinide and '
                     'Transactinide Elements" (Springer, 2010), Table 19.34: '
                     'S at 298.15 K of Th3N4, recommended (not marked as '
                     'estimated). The caption gives the IAEA reviews (Chiotti '
                     'et al. 1981, Holley et al. 1984) for the thorium '
                     'compounds, the text (p. 2201) names Rand (1975) for the '
                     'enthalpies of ThN and Th3N4 and notes low temperature '
                     'heat capacity measurements of Th3N4 (p. 2202). From an '
                     'independent transcription' ),
        'doi' : '10.1007/978-94-007-0211-0_19',
        'S298_J_per_K_mol' : 182.8, 'S298_err_J_per_K_mol' : 2.1 },
    'rand1975' : {
        'source' : ( 'M. H. Rand, in Atomic Energy Review, Special Issue 5 '
                     '(IAEA, 1975), as given by Konings et al. (2010), Table '
                     '19.35: Cp = a T^-2 + b + c T of Th3N4, marked as '
                     'estimated, valid up to 2000 K (a and c as printed times '
                     '1e6 and 1e-3, from the headers a (x10^-6) and c '
                     '(x10^3)). From an independent transcription' ),
        'doi' : '10.1007/978-94-007-0211-0_19',
        'cp_a' : -2.230e6, 'cp_b' : 164.557, 'cp_c' : 26.108e-3,
        'cp_tmax_K' : 2000 },
    'benz1967' : {
        'source' : ( 'R. Benz, C. G. Hoffman and G. N. Rupert, J. Am. Chem. '
                     'Soc. 89 (1967) 191, text p. 196: Th3N4 found (N:Th '
                     '1.28) after equilibration at 1960 C under 920 torr of '
                     'N2' ),
        'doi' : '10.1021/ja00978a001', 't_C' : 1960, 'p_torr' : 920 },
    'benz_balog1971' : {
        'source' : ( 'R. Benz and G. Balog (1971), hexagonal lattice '
                     'parameters of Th3N4 at 25 and 760 C (in vacuum), as '
                     'given by S. Peterson and C. E. Curtis, ORNL-4503 '
                     'Vol. II (1973), Table 6 (OSTI 4405583), from an '
                     'independent transcription' ),
        'url' : 'https://www.osti.gov/biblio/4405583',
        't_C' : [ 25, 760 ], 'a_AA' : [ 3.874, 3.891 ],
        'c_AA' : [ 27.392, 27.55 ] },
    'tagawa1970' : {
        'source' : ( 'H. Tagawa, J. At. Energy Soc. Japan 12 (1970) 658, '
                     'Table 1: ThN1.33 decomposes (d) at 1960 C under 1 atm, '
                     'from an independent transcription' ),
        'doi' : '10.3327/jaesj.12.658', 't_C' : 1960, 'p_atm' : 1 } }

def phonondb_2018( p, name, note ):
    # The files of an entry of phonondb of 2018-04-17 (VASP inputs,
    # FORCE_SETS, BORN), as archived in https://github.com/WMD-group/phonondb.
    fn = f'materials-id-{name}.tar.lzma'
    url = ( 'https://raw.githubusercontent.com/WMD-group/phonondb/HEAD/'
            f'phonon_db_tarred/{fn}' )
    p.add( f'phonondb_2018_{fn}', origin = (
        'phonondb (A. Togo), version 2018-04-17, as archived by the WMD group'
        ' (Imperial College London)' ), url = url, terms = 'CC-BY-4.0',
           licence_stated_at = 'https://github.com/WMD-group/phonondb',
           note = note ).write_bytes( fetch.download( url ) )

def mp_elasticity( p, mpid ):
    # Bulk and shear moduli (GPa) of the elastic tensor of a Materials
    # Project entry (needs MATERIALSPROJECT_USER_API_KEY).
    from mp_api.client import MPRester
    with MPRester( os.environ['MATERIALSPROJECT_USER_API_KEY'] ) as m:
        d = m.materials.elasticity.search( material_ids = [ f'mp-{mpid}' ] )
    out = { 'material_id' : f'mp-{mpid}',
            'bulk_modulus_GPa' : dict( d[0].bulk_modulus ),
            'shear_modulus_GPa' : dict( d[0].shear_modulus ) }
    p.add( f'mp-{mpid}_elasticity.json', origin = ( 'Materials Project '
           f'elastic tensor of mp-{mpid}' ),
           url = f'https://www.materialsproject.org/materials/mp-{mpid}',
           terms = 'CC-BY-4.0',
           licence_stated_at = 'https://next-gen.materialsproject.org/about/terms',
           note = 'bulk modulus for the estimate of Cp-Cv' ).write_text(
               json.dumps( out, indent = 1 ) + '\n' )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'Th3N4_sg166_ThoriumNitride.ncmat' )
    fetch.cod_cif( p, 2107066, note = ( 'Bowman and Arnold 1971 (neutron '
                                        'powder diffraction), cited by the '
                                        'data file' ) )
    fetch.cod_cif( p, 2310341, note = ( 'Benz and Zachariasen 1966 (X-ray '
                                        'powder diffraction), compared' ) )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        fetch.mp_cif( p, 467, note = 'DFT, compared' )
        fetch.mp_force_constants( p, 467, note = ( 'VDOS candidate (pheasy, '
                                                   'at its relaxed cell)' ) )
        fetch.mp_born( p, 467 )
        mp_elasticity( p, 467 )
    else:
        for f in ( 'mp-467.cif', 'mp-467_force_constants.json.xz',
                   'mp-467_born.json', 'mp-467_elasticity.json' ):
            if f in p.old:
                p.entries[f] = p.old[f]
    fetch.phonondb( p, 467, 'dadeedff-7e62-47ef-b592-8fb73e4ab494',
                    note = 'VDOS candidate' )
    phonondb_2018( p, '467-th3n4-r-3m-166', 'source of the VDOS curves of '
                   'NCrystal 4.4.6, compared with the NIMS entry' )
    v = p.add( 'values.json', origin = 'values from publications (see '
               'their sources)', url = 'https://doi.org/10.1007/978-94-007-'
               '0211-0_19', terms = 'publication-values', note = (
                   'values transcribed from the texts and tables named in the'
                   ' file' ) )
    v.write_text( json.dumps( values, indent = 1 ) + '\n' )
    p.write()

if __name__ == '__main__':
    main()
