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
# structures compared, the phonons of phonondb and of the Materials Project,
# the heat capacities and entropies measured by Gurevich et al. (2016) from
# the ThermoML archive of NIST TRC, the SG15 pseudopotentials of Zn and S
# (for scripts/dft.py), and tables of publications (transcribed as printed,
# in CSV files).

from ncdataprep import fetch

VAGELATOS = ( '10.1063/1.1681581', 'N. Vagelatos, D. Wehe and J. S. King,'
              ' J. Chem. Phys. 60 (1974) 3613' )
MOSS = ( '10.1063/1.439845', 'B. Moss, R. K. McMullan and T. F. Koetzle,'
         ' J. Chem. Phys. 73 (1980) 495' )
REID = ( '10.1107/S010876738300001X', 'J. S. Reid, Acta Cryst. A39 (1983) 1' )

TABLES = {
    'vagelatos1974_table2.csv' : ( *VAGELATOS, 'the table', '''\
# N. Vagelatos, D. Wehe and J. S. King, "Phonon dispersion and phonon
# densities of states for ZnS and ZnTe", J. Chem. Phys. 60 (1974) 3613,
# https://doi.org/10.1063/1.1681581, Table II (p. 3613): phonon frequencies
# of ZnS measured by inelastic neutron scattering (triple axis, constant Q)
# at room temperature, acoustic branches on a twin-free natural crystal,
# optic ones on a twinned vapour grown crystal. Columns: direction of the
# wave vector ([00z], [zzz] and [zz0], z for zeta), q/qmax as printed
# (qmax: X=(0,0,1), L=(1/2,1/2,1/2) and (1,1,0) in units of 2pi/a, the last
# equivalent to X, reached through K at q/qmax=0.75), branch as printed
# (Sigma1A2 for the Greek Sigma with subscripts), frequency and its
# statistical error (THz, empty where none is printed). The zone centre
# rows are printed in each direction. All rows and digits as printed,
# transcribed twice independently from the page image and compared (no
# difference).
direction,q_over_qmax,branch,nu_THz,err_THz
[00z],0.0,TO,8.30,0.10
[00z],0.0,LO,10.44,0.15
[00z],0.2,TA,1.18,0.02
[00z],0.2,LA,1.94,0.04
[00z],0.2,TO,8.40,0.10
[00z],0.2,LO,10.46,0.10
[00z],0.3,TA,1.66,0.02
[00z],0.3,LA,2.80,0.03
[00z],0.4,TA,2.05,0.03
[00z],0.4,LA,3.57,0.03
[00z],0.4,TO,8.63,0.10
[00z],0.4,LO,10.31,0.10
[00z],0.5,TA,2.33,0.03
[00z],0.5,LA,4.31,0.03
[00z],0.6,TA,2.50,0.04
[00z],0.6,LA,4.98,0.03
[00z],0.6,TO,9.00,0.10
[00z],0.6,LO,10.11,0.10
[00z],0.7,TA,2.62,0.05
[00z],0.7,LA,5.55,0.04
[00z],0.8,TA,2.67,0.05
[00z],0.8,LA,6.02,0.06
[00z],0.8,TO,9.25,0.10
[00z],0.8,LO,9.98,0.10
[00z],0.9,TA,2.68,0.04
[00z],0.9,LA,6.30,0.05
[00z],1.0,TA,2.69,0.04
[00z],1.0,LA,6.34,0.10
[00z],1.0,TO,9.47,0.10
[00z],1.0,LO,9.90,0.10
[zzz],0.0,TO,8.30,0.10
[zzz],0.0,LO,10.44,0.15
[zzz],0.2,TA,0.80,0.02
[zzz],0.2,LA,1.80,0.04
[zzz],0.2,TO,8.36,0.10
[zzz],0.2,LO,10.46,0.15
[zzz],0.3,TA,1.16,0.02
[zzz],0.3,LA,2.68,0.04
[zzz],0.4,TA,1.45,0.02
[zzz],0.4,LA,3.49,0.05
[zzz],0.4,TO,8.50,0.10
[zzz],0.4,LO,10.40,0.10
[zzz],0.5,TA,1.68,0.03
[zzz],0.5,LA,4.24,0.04
[zzz],0.6,TA,1.85,0.04
[zzz],0.6,LA,4.80,0.03
[zzz],0.6,TO,8.58,0.10
[zzz],0.6,LO,10.28,0.10
[zzz],0.7,TA,1.97,0.04
[zzz],0.7,LA,5.24,0.05
[zzz],0.8,TA,2.08,0.05
[zzz],0.8,LA,5.65,0.06
[zzz],0.8,TO,8.63,0.10
[zzz],0.8,LO,10.12,0.15
[zzz],0.9,TA,2.10,0.04
[zzz],0.9,LA,5.80,0.08
[zzz],1.0,TA,2.10,0.04
[zzz],1.0,LA,5.85,0.08
[zzz],1.0,TO,8.67,0.10
[zzz],1.0,LO,10.10,0.25
[zz0],0.0,Sigma1O2,8.30,0.10
[zz0],0.0,Sigma1O1,10.44,0.15
[zz0],0.2,TA,1.16,
[zz0],0.2,Sigma1A2,1.72,
[zz0],0.2,Sigma1A1,2.85,0.04
[zz0],0.2,Sigma1O2,8.49,0.10
[zz0],0.2,Sigma1O1,10.41,0.15
[zz0],0.3,TA,1.64,
[zz0],0.3,Sigma1A2,2.34,
[zz0],0.3,Sigma1A1,3.85,0.04
[zz0],0.4,TA,2.05,
[zz0],0.4,Sigma1A2,2.95,
[zz0],0.4,Sigma1A1,4.61,0.04
[zz0],0.4,Sigma1O2,9.03,0.10
[zz0],0.4,Sigma1O1,10.30,0.15
[zz0],0.5,TA,2.38,
[zz0],0.5,Sigma1A2,3.30,0.04
[zz0],0.5,Sigma1A1,5.15,0.06
[zz0],0.6,TA,2.53,
[zz0],0.6,Sigma1A2,3.56,0.06
[zz0],0.6,Sigma1A1,5.50,0.06
[zz0],0.6,Sigma1O2,9.22,0.10
[zz0],0.6,Sigma1O1,10.06,0.20
[zz0],0.65,Sigma1A1,5.55,0.06
[zz0],0.7,TA,2.61,
[zz0],0.7,Sigma1A2,3.60,0.06
[zz0],0.7,Sigma1A1,5.67,0.08
[zz0],0.75,Sigma1A1,5.83,0.07
[zz0],0.8,TA,2.65,
[zz0],0.8,Sigma1A2,3.35,0.05
[zz0],0.8,Sigma1A1,5.92,0.07
[zz0],0.8,Sigma1O2,9.05,0.15
[zz0],0.8,Sigma1O1,9.90,0.10
[zz0],0.9,TA,2.69,
[zz0],0.9,Sigma1A2,2.90,0.04
[zz0],0.9,Sigma1A1,6.24,0.08
[zz0],1.0,TA,2.69,0.04
[zz0],1.0,Sigma1A2,2.69,0.04
[zz0],1.0,Sigma1A1,6.34,0.10
[zz0],1.0,Sigma1O2,9.47,0.10
[zz0],1.0,Sigma1O1,9.90,0.10
''' ),
    'moss1980_tables1_3.csv' : ( *MOSS, 'the tables', '''\
# B. Moss, R. K. McMullan and T. F. Koetzle, "Temperature dependence of
# thermal vibrations in cubic ZnS: A comparison of anharmonic models",
# J. Chem. Phys. 73 (1980) 495, https://doi.org/10.1063/1.439845: single
# crystal neutron diffraction (natural sphalerite, 0.8218 Aa, corrected for
# absorption, extinction and thermal diffuse scattering). Lattice parameter
# a0 from Table I (p. 498), and the one-particle potential (OPP)
# refinements of Table III (p. 499): harmonic parameters alpha of Zn and S
# (units 1e-12 erg/Aa^2) and B=8pi^2 kT/alpha of Zn and S (Aa^2). Rows:
# refinement (OPP: the columns without a mark, QS: quantum form of Mair and
# Wilkins, M: Matsubara's formalism), temperature and its estimated error
# (K), a0, alpha and B with the standard deviations printed in parentheses
# (a0 empty where it is not printed). All rows and digits as printed,
# transcribed twice independently from the page images and compared (no
# difference).
refinement,T_K,T_err_K,a0_AA,a0_err_AA,alpha_Zn,alpha_Zn_err,alpha_S,alpha_S_err,B_Zn_AA2,B_Zn_err_AA2,B_S_AA2,B_S_err_AA2
OPP,285,1,5.4107,0.0015,3.688,0.025,4.601,0.039,0.842,0.006,0.675,0.006
QS,285,1,,,3.800,0.026,4.740,0.041,0.818,0.006,0.655,0.006
M,285,1,,,3.692,0.025,4.604,0.039,0.842,0.006,0.675,0.006
OPP,473,4,5.4200,0.0014,3.644,0.016,4.755,0.026,1.415,0.006,1.084,0.006
OPP,676,5,5.4290,0.0016,3.510,0.028,4.658,0.045,2.099,0.017,1.582,0.015
OPP,871,4,5.4394,0.0015,3.433,0.022,4.576,0.029,2.757,0.018,2.075,0.013
OPP,1070,5,5.4491,0.0015,3.284,0.030,4.363,0.040,3.539,0.032,2.644,0.025
OPP,1173,5,5.4586,0.0015,3.105,0.034,4.290,0.043,4.118,0.045,2.981,0.030
''' ),
    'reid1983_fig9.csv' : ( *REID, 'the table in the figure', '''\
# J. S. Reid, "Debye-Waller factors of zinc-blende-structure materials -
# a lattice dynamical comparison", Acta Cryst. A39 (1983) 1,
# https://doi.org/10.1107/S010876738300001X, the table in Fig. 9 (p. 7):
# Debye-Waller factors B=8pi^2<u^2> of ZnS calculated (harmonic, fixed
# cell) from the valence shell model VSM(Ia) that Vagelatos, Wehe and King
# (1974) fitted to their measured phonons, the reference model of the
# publication. A calculation, not a measurement. Columns: temperature (K),
# B of Zn and of S (Aa^2). All rows and digits as printed, transcribed
# twice independently from the page image and compared (no difference).
T_K,B_Zn_AA2,B_S_AA2
1.0,0.1728,0.2004
5.0,0.1730,0.2006
10.0,0.1739,0.2015
15.0,0.1756,0.2031
20.0,0.1783,0.2055
30.0,0.1872,0.2129
40.0,0.2007,0.2235
50.0,0.2176,0.2363
60.0,0.2370,0.2508
70.0,0.2582,0.2665
80.0,0.2807,0.2832
90.0,0.3042,0.3007
100.0,0.3285,0.3189
150.0,0.4570,0.4173
200.0,0.5915,0.5237
250.0,0.7288,0.6345
295.0,0.8537,0.7363
300.0,0.8676,0.7477
350.0,1.0072,0.8626
400.0,1.1473,0.9784
500.0,1.4287,1.2120
600.0,1.7108,1.4472
700.0,1.9933,1.6833
800.0,2.2762,1.9199
900.0,2.5592,2.1570
1000.0,2.8424,2.3943
''' ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, what, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = f'values transcribed from {what}' ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'ZnS_sg216_Sphalerite.ncmat' )
    fetch.cod_cif( p, 9000107, note = ( 'Skinner 1961, synthetic ZnS, '
                                        'a=5.4093 at 25C, used' ) )
    fetch.cod_cif( p, 1100043, note = ( 'Jumpertz 1955, a=5.4145(90), cited '
                                        'by the file of NCrystal 4.4.6' ) )
    fetch.cod_cif( p, 1538617, note = 'Juza et al. 1956' )
    fetch.mp_cif( p, 10695, note = 'DFT' )
    fetch.phonondb( p, 10695, 'e55ae1b3-b556-49b8-a1bd-83a061435410' )
    fetch.mp_phonon_dos( p, 10695, note = 'total phonon DOS' )
    fetch.thermoml( p, '10.1016/j.tca.2016.08.006',
                    'gurevich2016_thermoml.json',
                    'Gurevich et al., Thermochim. Acta 641 (2016) 14,'
                    ' sphalerite (99.99% ZnS), vacuum adiabatic calorimetry:'
                    ' data set 1 the measured Cp (75 points, 13.23 to 312.85'
                    ' K), 2 to 4 the smoothed Cp, entropy and enthalpy (1 to'
                    ' 320 K), per mol of ZnS, with expanded uncertainties'
                    ' (95%) evaluated by NIST TRC.' )
    fetch.sg15( p, 'Zn' )
    fetch.sg15( p, 'S' )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
