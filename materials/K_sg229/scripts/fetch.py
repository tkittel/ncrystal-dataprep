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

COWLEY = ( '10.1103/PhysRev.150.487',
           'R. A. Cowley, A. D. B. Woods and G. Dolling, Phys. Rev. 150 '
           '(1966) 487' )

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
    'cowley1966_table1.csv' : ( *COWLEY, '''\
# Cowley, Woods and Dolling, Phys. Rev. 150 (1966) 487, Table I (p. 488):
# phonon frequencies of potassium measured by inelastic neutron scattering
# at 9K, in 10^12 cps (THz), with errors. The caption gives the reduced
# wave vector zeta "in units of (a/2pi)": read as 2pi/a (a the cubic
# cell), as in Fig. 1. q = (0,0,zeta), (zeta,zeta,zeta), (1/2,1/2,zeta),
# (zeta,zeta,0) or (zeta,zeta,1) in units of 2pi/a (column xi). Branch
# labels as printed (Lambda3_F3 is one column, F1 continues Lambda1 beyond
# zeta = 0.5). Digits printed as subscript 5 are written as a third
# decimal (0.02 with subscript 5 as 0.025). Entries printed as ... are
# left out. Columns: direction, xi, branch, frequency and error, unsure (0:
# read without doubt).
direction,xi,branch,nu_1e12cps,err_1e12cps,unsure
[00zeta],0.15,Delta1,0.66,0.04,0
[00zeta],0.20,Delta1,0.89,0.025,0
[00zeta],0.25,Delta1,1.08,0.05,0
[00zeta],0.30,Delta1,1.21,0.03,0
[00zeta],0.35,Delta1,1.35,0.04,0
[00zeta],0.40,Delta1,1.53,0.03,0
[00zeta],0.45,Delta1,1.63,0.03,0
[00zeta],0.50,Delta1,1.74,0.035,0
[00zeta],0.55,Delta1,1.81,0.04,0
[00zeta],0.60,Delta1,1.89,0.03,0
[00zeta],0.65,Delta1,1.96,0.06,0
[00zeta],0.70,Delta1,1.965,0.04,0
[00zeta],0.75,Delta1,2.085,0.03,0
[00zeta],0.80,Delta1,2.11,0.025,0
[00zeta],0.85,Delta1,2.15,0.03,0
[00zeta],0.90,Delta1,2.19,0.025,0
[00zeta],0.95,Delta1,2.21,0.025,0
[00zeta],1.00,Delta1,2.21,0.02,0
[00zeta],0.15,Delta5,0.52,0.03,0
[00zeta],0.20,Delta5,0.68,0.025,0
[00zeta],0.25,Delta5,0.82,0.03,0
[00zeta],0.30,Delta5,0.99,0.02,0
[00zeta],0.35,Delta5,1.15,0.03,0
[00zeta],0.40,Delta5,1.28,0.025,0
[00zeta],0.45,Delta5,1.44,0.03,0
[00zeta],0.50,Delta5,1.57,0.02,0
[00zeta],0.55,Delta5,1.69,0.02,0
[00zeta],0.60,Delta5,1.79,0.025,0
[00zeta],0.65,Delta5,1.89,0.02,0
[00zeta],0.70,Delta5,1.99,0.02,0
[00zeta],0.75,Delta5,2.07,0.03,0
[00zeta],0.80,Delta5,2.11,0.025,0
[00zeta],0.85,Delta5,2.19,0.04,0
[00zeta],0.90,Delta5,2.20,0.03,0
[00zeta],0.95,Delta5,2.21,0.04,0
[zetazetazeta],0.20,Lambda3_F3,0.77,0.05,0
[zetazetazeta],0.25,Lambda3_F3,1.00,0.06,0
[zetazetazeta],0.30,Lambda3_F3,1.20,0.06,0
[zetazetazeta],0.40,Lambda3_F3,1.53,0.05,0
[zetazetazeta],0.45,Lambda3_F3,1.68,0.04,0
[zetazetazeta],0.50,Lambda3_F3,1.785,0.02,0
[zetazetazeta],0.55,Lambda3_F3,1.91,0.04,0
[zetazetazeta],0.60,Lambda3_F3,2.00,0.04,0
[zetazetazeta],0.65,Lambda3_F3,2.05,0.06,0
[zetazetazeta],0.70,Lambda3_F3,2.09,0.03,0
[zetazetazeta],0.75,Lambda3_F3,2.12,0.04,0
[zetazetazeta],0.80,Lambda3_F3,2.16,0.03,0
[zetazetazeta],0.85,Lambda3_F3,2.19,0.03,0
[zetazetazeta],0.90,Lambda3_F3,2.18,0.025,0
[zetazetazeta],0.95,Lambda3_F3,2.22,0.03,0
[1/2 1/2 zeta],0.10,D1,1.52,0.04,0
[1/2 1/2 zeta],0.20,D1,1.62,0.04,0
[1/2 1/2 zeta],0.30,D1,1.69,0.04,0
[1/2 1/2 zeta],0.40,D1,1.72,0.04,0
[1/2 1/2 zeta],0.10,D3,2.35,0.06,0
[1/2 1/2 zeta],0.20,D3,2.30,0.035,0
[1/2 1/2 zeta],0.30,D3,2.20,0.05,0
[1/2 1/2 zeta],0.40,D3,2.01,0.04,0
[1/2 1/2 zeta],0.10,D4,0.70,0.03,0
[1/2 1/2 zeta],0.20,D4,0.97,0.03,0
[1/2 1/2 zeta],0.30,D4,1.27,0.03,0
[1/2 1/2 zeta],0.40,D4,1.55,0.04,0
[zetazeta0],0.10,Sigma1,0.74,0.02,0
[zetazeta0],0.15,Sigma1,1.08,0.03,0
[zetazeta0],0.20,Sigma1,1.41,0.02,0
[zetazeta0],0.25,Sigma1,1.69,0.05,0
[zetazeta0],0.30,Sigma1,1.94,0.03,0
[zetazeta0],0.35,Sigma1,2.08,0.05,0
[zetazeta0],0.40,Sigma1,2.25,0.035,0
[zetazeta0],0.45,Sigma1,2.33,0.06,0
[zetazeta0],0.50,Sigma1,2.40,0.04,0
[zetazeta0],0.15,Sigma3,0.67,0.03,0
[zetazeta0],0.20,Sigma3,0.93,0.03,0
[zetazeta0],0.25,Sigma3,1.11,0.03,0
[zetazeta0],0.30,Sigma3,1.23,0.03,0
[zetazeta0],0.35,Sigma3,1.36,0.03,0
[zetazeta0],0.40,Sigma3,1.44,0.025,0
[zetazeta0],0.45,Sigma3,1.49,0.05,0
[zetazeta0],0.50,Sigma3,1.50,0.025,0
[zetazetazeta],0.05,Lambda1,0.53,0.03,0
[zetazetazeta],0.10,Lambda1,0.95,0.02,0
[zetazetazeta],0.15,Lambda1,1.34,0.04,0
[zetazetazeta],0.20,Lambda1,1.695,0.02,0
[zetazetazeta],0.25,Lambda1,1.95,0.04,0
[zetazetazeta],0.30,Lambda1,2.10,0.025,0
[zetazetazeta],0.35,Lambda1,2.19,0.05,0
[zetazetazeta],0.40,Lambda1,2.15,0.025,0
[zetazetazeta],0.45,Lambda1,2.03,0.06,0
[zetazeta1],0.05,G1,2.22,0.05,0
[zetazeta1],0.10,G1,2.14,0.04,0
[zetazeta1],0.15,G1,2.01,0.06,0
[zetazeta1],0.20,G1,1.78,0.03,0
[zetazeta1],0.25,G1,1.55,0.04,0
[zetazeta1],0.30,G1,1.31,0.04,0
[zetazeta1],0.35,G1,1.07,0.04,0
[zetazeta1],0.40,G1,0.81,0.03,0
[zetazeta1],0.45,G1,0.61,0.03,0
[zetazeta1],0.50,G1,0.53,0.02,0
[zetazeta1],0.05,G3,2.18,0.05,0
[zetazeta1],0.10,G3,2.13,0.04,0
[zetazeta1],0.15,G3,2.10,0.035,0
[zetazeta1],0.20,G3,2.02,0.035,0
[zetazeta1],0.25,G3,1.895,0.03,0
[zetazeta1],0.30,G3,1.78,0.025,0
[zetazeta1],0.35,G3,1.70,0.04,0
[zetazeta1],0.40,G3,1.57,0.03,0
[zetazeta1],0.45,G3,1.53,0.04,0
[zetazetazeta],0.55,F1,1.55,0.04,0
[zetazetazeta],0.58,F1,1.38,0.05,0
[zetazetazeta],0.60,F1,1.24,0.03,0
[zetazetazeta],0.62,F1,1.17,0.03,0
[zetazetazeta],0.65,F1,1.04,0.025,0
[zetazetazeta],0.68,F1,1.005,0.025,0
[zetazetazeta],0.70,F1,1.02,0.03,0
[zetazetazeta],0.72,F1,1.06,0.03,0
[zetazetazeta],0.75,F1,1.20,0.03,0
[zetazetazeta],0.78,F1,1.36,0.03,0
[zetazetazeta],0.80,F1,1.47,0.02,0
[zetazetazeta],0.85,F1,1.77,0.03,0
[zetazetazeta],0.90,F1,1.99,0.03,0
[zetazetazeta],0.95,F1,2.19,0.04,0
''' ),
    'cowley1966_table2.csv' : ( *COWLEY, '''\
# Cowley, Woods and Dolling, Phys. Rev. 150 (1966) 487, Table II (p. 490):
# force constants of model A (axially symmetric, five neighbour shells,
# fitted to the phonons of Table I and the measured elastic constants), in
# dyn/cm: radial and tangential, and the Born-von Karman constants
# alpha_i and beta_i derived from them. Neighbours 1 to 5 at (1,1,1),
# (2,0,0), (2,2,0), (3,1,1) and (2,2,2) in units of a/2. beta_4 is printed
# -4, while the radial and tangential values give -3.4 (rounding, kept as
# printed). Columns: neighbour, radial, tangential, alpha, beta, unsure.
neighbor_i,radial_dyn_per_cm,tangential_dyn_per_cm,alpha_dyn_per_cm,beta_dyn_per_cm,unsure
1,2576,-109,786,895,0
2,432,29,432,29,0
3,-95,12,-41,12,0
4,3,-4,2,-4,0
5,15,2,6,4,0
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
