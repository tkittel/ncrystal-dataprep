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
# structures compared, the heat capacity from the NIST-JANAF tables and the
# total cross sections of Joki et al. 1955 from EXFOR, and tables of
# publications (transcribed as printed, in CSV files). phonondb has no
# phonons of K, those of the Materials Project are not used (see README.md).

from ncdataprep import fetch

BEDNARZ = ( '10.1107/S0567739482000023',
            'B. Bednarz and D. W. Field, Acta Cryst. A38 (1982) 3' )

TABLES = {
    'bednarz1982_table2.csv' : ( *BEDNARZ, '''\
# Bednarz and Field, Acta Cryst. A38 (1982) 3, Table 2 (p. 7): parameters
# of the one-particle potential refined from the X-ray intensities of
# crystal 1 (207 to 308K), models 1 to 4 (gamma_G fixed at 1.34 or
# refined, gamma fixed at 0 or refined). alpha in eV/nm^2, gamma and delta
# in eV/nm^4, u_rms (3D) at 293K in nm, R and R' in %. The authors judge
# model 2 the best (p. 9). Columns: quantity, value and error per model,
# unsure (0: read without doubt).
quantity,model1,model1_sd,model2,model2_sd,model3,model3_sd,model4,model4_sd,unsure
gamma_G,1.34,,1.34,,1.80,,1.80,,0
alpha_0 (eV nm^-2),18.7,0.1,19.2,0.1,20.6,0.1,20.6,0.1,0
gamma (eV nm^-4),0.0,,-39,6,0.0,,0,5,0
delta (eV nm^-4),37,10,36,10,38,8,38,8,0
k_s,9540,300,10290,600,8980,200,8980,500,0
R (%),5.96,,5.29,,4.76,,4.76,,0
R' (%),6.62,,5.92,,5.52,,5.52,,0
alpha_293 (eV nm^-2),15.0,0.1,15.4,0.1,15.2,0.1,15.2,0.1,0
u_rms at 293 K (nm),0.0710,0.0002,0.0729,0.0006,0.0706,0.0002,0.0706,0.0002,0
r,1.667,,1.704,0.003,1.667,,1.667,0.003,0
''' ),
    'bednarz1982_table3.csv' : ( *BEDNARZ, '''\
# Bednarz and Field, Acta Cryst. A38 (1982) 3, Table 3 (p. 7): as Table 2,
# for crystal 2 (297 to 337K, absolute scale measured).
quantity,model1,model1_sd,model2,model2_sd,model3,model3_sd,model4,model4_sd,unsure
gamma_G,1.34,,1.34,,1.93,,1.93,,0
alpha_0 (eV nm^-2),18.6,0.1,18.4,0.1,21.0,0.1,21.0,0.1,0
gamma (eV nm^-4),0.0,,-51,8,0.0,,-22,8,0
delta (eV nm^-4),49,5,45,4,49,4,47,4,0
k_s,4040,120,5680,500,4050,100,4660,400,0
R (%),5.12,,4.04,,4.08,,3.86,,0
R' (%),9.47,,8.93,,8.90,,8.82,,0
alpha_293 (eV nm^-2),14.9,0.1,14.8,0.1,15.1,0.1,15.1,0.1,0
u_rms at 293 K (nm),0.0712,0.0002,0.0753,0.0008,0.0708,0.0002,0.0725,0.0011,0
r,1.667,,1.710,0.004,1.667,,1.691,0.001,0
''' ),
    'bednarz1982_text_values.csv' : ( *BEDNARZ, '''\
# Bednarz and Field, Acta Cryst. A38 (1982) 3, values stated in the text
# (abstract, p. 3, and p. 9). B is the harmonic B = 8 pi^2 <u^2>/3 of the
# mean alpha at 293K, the same as kT/alpha (0.1318 nm^2). The u_rms of the
# abstract does not match it (it would give 0.145 nm^2): it is the mean of
# the model 2 values of Tables 2 and 3, with the anharmonic term gamma.
quantity,value,sd,unit,page,unsure
gamma (average of two crystals),-45,5,eV nm^-4,3,0
delta (average of two crystals),41,5,eV nm^-4,3,0
alpha at 293 K (average),15.1,0.3,eV nm^-2,3,0
u_rms at 293 K,0.0741,0.0012,nm,3,0
B (harmonic),0.132,0.003,nm^2,9,0
Debye temperature (X-ray),81,1,K,9,0
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'K_sg229.ncmat' )
    fetch.cod_cif( p, 9011970, note = ( 'Liu 1986, bcc at zero pressure '
                                        '(room temperature), used' ) )
    fetch.cod_cif( p, 9008540, note = ( 'Wyckoff 1963, cited by the old '
                                        'file, 78K' ) )
    fetch.cod_cif( p, 9011007, note = 'Barrett 1956, 78K' )
    fetch.cod_cif( p, 9011005, note = 'Barrett 1956, 5K' )
    fetch.mp_cif( p, 58, note = 'DFT' )
    fetch.janaf( p, 'K-002', note = 'Cp of crystalline K' )
    fetch.exfor( p, [ '11443003' ] )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
