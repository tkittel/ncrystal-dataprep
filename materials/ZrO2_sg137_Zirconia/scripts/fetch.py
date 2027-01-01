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


# Fetches the input files: the data file as it is in NCrystal, CIF files of
# the structures compared, the phonons of phonondb and the force constants of
# the Materials Project (VDOS candidates and uij), the NIST-JANAF table of
# ZrO2 and the EXFOR data of Koester et al. (1981) on Zr (a check of the
# element data of NCrystal). Also writes the values transcribed from tables
# of Igawa et al. (1993), Igawa and Ishii (2001) and Kuwabara et al. (2005),
# and the tetragonal phase in the deposited supplements of Boysen et al.
# (1991) and Frey et al. (1990).

from ncdataprep import fetch

# Values from independent transcriptions of the tables, checked against the
# page images.

# N. Igawa, Y. Ishii, T. Nagasaki, Y. Morii, S. Funahashi and H. Ohno, J.
# Am. Ceram. Soc. 76 (1993) 2673, Table I (p. 2674, model 2) and Table II
# (p. 2675, temperature 298 K of the present work).
igawa1993 = """\
# N. Igawa et al., J. Am. Ceram. Soc. 76 (1993) 2673, Table I, model 2:
# neutron powder diffraction at room temperature (298 K in Table II), Zr
# (with 1 at.% Hf) at 2a (0,0,0), O at 4d (0,1/2,z) of P4_2/nmc (origin
# choice 1), equivalent B in Aa^2, anisotropic temperature factors beta_ij
# (dimensionless). beta12 = beta23 = 0 for both sites and beta13 = 0 for
# Zr, as printed. The uncertainties of the beta_ij are printed as e.g.
# "3.84 x 10^-3 +- 0.001": read as absolute (0.001), since a share of the
# power of ten would give 0.03%, far below what a powder refinement gives.
quantity,value,err
a_nm,0.3591,0.0001
c_nm,0.5169,0.0001
Zr_B,0.40,
Zr_b11,3.84e-3,0.001
Zr_b22,3.84e-3,0.001
Zr_b33,7.60e-3,0.001
O_z,0.204,0.004
O_B,0.44,
O_b11,5.66e-3,0.002
O_b22,6.23e-3,0.002
O_b33,6.71e-3,0.001
O_b13,4.54e-3,0.002
Rwp,8.0,
Rp,6.3,
RB,1.9,
"""

# N. Igawa and Y. Ishii, J. Am. Ceram. Soc. 84 (2001) 1169, Table I.
igawa2001 = """\
# N. Igawa and Y. Ishii, J. Am. Ceram. Soc. 84 (2001) 1169, Table I
# (p. 1170): Zr (with 1 at.% Hf) at 2a (0,0,0), O at 4d (0,1/2,z),
# equivalent isotropic B in Aa^2 (printed without uncertainties).
T_K,a_nm,a_err,c_nm,c_err,O_z,O_z_err,Zr_B,O_B,Rwp,Rp,RB
773,0.3612,0.0001,0.5212,0.0001,0.201,0.004,0.993,1.840,13.2,9.7,6.1
973,0.3626,0.0002,0.5235,0.0004,0.199,0.010,1.027,2.152,12.9,9.4,5.4
1273,0.3642,0.0001,0.5275,0.0001,0.198,0.005,1.680,2.423,13.8,10.1,6.7
1473,0.3646,0.0001,0.5285,0.0001,0.196,0.003,1.950,3.090,13.7,9.9,6.5
"""

# A. Kuwabara, T. Tohei, T. Yamamoto and I. Tanaka, Phys. Rev. B 71 (2005)
# 064301, Tables II and III, rows of t-ZrO2.
kuwabara2 = """\
# A. Kuwabara et al., Phys. Rev. B 71 (2005) 064301, Table II, t-ZrO2:
# frequencies (cm-1) of the IR active modes, the present calculation, the
# calculations a, b, c and the experiment d (Pecharroman et al. 1996), the
# LO modes in the row after their TO mode. Footnotes of Table II: a Ref.
# 47 (Zhao and Vanderbilt 2002), b Ref. 51 (Rignanese et al. 2001), c Ref.
# 54 (Mirgorodsky et al. 1999), d Ref. 55 (Pecharroman et al., printed
# as J. Appl. Phys. 80, 15 (1996), which is 80 (1996) 3479, doi
# 10.1063/1.363218).
present_invcm,present_sym,calc_a,calc_b,calc_c,expt_d
76,Eu,154,152.7,146,164
,,,270.5 (LO),,232 (LO)
325,A2u,334,338.5,274,339
,,,663.8 (LO),,354 (LO)
435,Eu,437,449.4,446,467
,,,734.1 (LO),,650 (LO)
"""

kuwabara3 = """\
# A. Kuwabara et al., Phys. Rev. B 71 (2005) 064301, Table III, t-ZrO2:
# frequencies (cm-1) of the Raman active modes, the present calculation,
# the calculations a and b and the experiments c (Merle et al. 2002), d
# (Bouvier and Lucazeau 2000) and e (Kjerulf-Jensen et al. 1996), other
# assignments in brackets. Footnotes of Table III: a Ref. 51 (Rignanese
# et al. 2001), b Ref. 54 (Mirgorodsky et al. 1999), c Ref. 58, d Ref. 59,
# e Ref. 60.
present_invcm,present_sym,calc_a,calc_b,expt_c,expt_d,expt_e
126,Eg,146.7,191,146,149,148
286,B1g,259.1 (A1g),242,318,269 (Eg),265
290,A1g,330.5 (B1g),282,270,319 (B1g),322
411,Eg,473.7,483,458,461,466
569,B1g,607.0,589,602,602 (A1g),609
625,Eg,659.2,659,648,648 (B1g),642
"""

# Tables of the deposited supplements of Boysen et al. (1991) and Frey et al.
# (1990), transcribed as printed (see the headers).
BOYSEN = ( 'H. Boysen, F. Frey and T. Vogt, Acta Cryst. B47 (1991) 881',
           '10.1107/S010876819100856X' )
FREY = ( 'F. Frey, H. Boysen and T. Vogt, Acta Cryst. B46 (1990) 724',
         '10.1107/S0108768190007509' )

TABLES = {
    'boysen1991_lattice_tetragonal.csv' : ( *BOYSEN, '''\
# H. Boysen, F. Frey and T. Vogt, Acta Cryst. B47 (1991) 881, deposited
# supplement SUP 54414, p. 6 (pages not numbered): lattice constants a and c
# (Aa, unit not printed) of the tetragonal phase of undoped ZrO2 in the
# C-centred cell (a = sqrt(2) times that of the primitive cell), neutron
# powder diffraction (D2B, ILL) on cooling from 1900 to 1100 K. _sd:
# standard deviations as printed.
T,a,a_sd,c,c_sd,unsure
1900,5.17266,.00018,5.30475,.00024,0
1600,5.15549,.00016,5.28497,.00020,0
1550,5.15297,.00014,5.28172,.00019,0
1450,5.14747,.00014,5.27454,.00018,0
1380,5.14349,.00013,5.26957,.00017,0
1270,5.13746,.00010,5.26189,.00012,0
1220,5.13757,.00011,5.26166,.00015,0
1190,5.13624,.00017,5.25943,.00026,0
1150,5.13080,.00081,5.24932,.00143,0
1100,5.12388,.00157,5.24127,.00283,0
''' ),
    'boysen1991_positions_tetragonal.csv' : ( *BOYSEN, '''\
# H. Boysen, F. Frey and T. Vogt, Acta Cryst. B47 (1991) 881, deposited
# supplement SUP 54414, p. 3: positions in the primitive cell (origin choice
# 2, Zr at 3/4,1/4,3/4, O at 1/4,1/4,z), isotropic temperature factor B
# (Aa^2, unit not printed) and occupation N (Zr at half weight, O fixed), as
# printed. _sd: standard deviations.
site,T,x,x_sd,y,y_sd,z,z_sd,B,B_sd,N,N_sd,unsure
O,1900,.2500,0.0000,.2500,0.0000,.4459,.0003,4.0819,.1137,1.0000,0.0000,0
O,1600,.2500,0.0000,.2500,0.0000,.4466,.0003,3.4344,.1056,1.0000,0.0000,0
O,1550,.2500,0.0000,.2500,0.0000,.4468,.0003,3.2912,.1055,1.0000,0.0000,0
O,1450,.2500,0.0000,.2500,0.0000,.4469,.0003,3.0768,.1017,1.0000,0.0000,0
O,1380,.2500,0.0000,.2500,0.0000,.4471,.0003,2.9264,.1033,1.0000,0.0000,0
O,1270,.2500,0.0000,.2500,0.0000,.4475,.0002,2.7613,.0888,1.0000,0.0000,0
O,1220,.2500,0.0000,.2500,0.0000,.4476,.0003,2.6647,.1013,1.0000,0.0000,0
O,1190,.2500,0.0000,.2500,0.0000,.4472,.0004,2.7103,.1739,1.0000,0.0000,0
O,1150,.2500,0.0000,.2500,0.0000,.4469,.0014,2.6531,.7012,1.0000,0.0000,0
O,1100,.2500,0.0000,.2500,0.0000,.4494,.0022,3.2234,.9035,1.0000,0.0000,0
Zr,1900,.7500,0.0000,.2500,0.0000,.7500,0.0000,2.4251,.0693,.4760,.0040,0
Zr,1600,.7500,0.0000,.2500,0.0000,.7500,0.0000,2.0150,.0688,.4760,.0040,0
Zr,1550,.7500,0.0000,.2500,0.0000,.7500,0.0000,2.0052,.0650,.4750,.0040,0
Zr,1450,.7500,0.0000,.2500,0.0000,.7500,0.0000,1.9182,.0648,.4790,.0040,0
Zr,1380,.7500,0.0000,.2500,0.0000,.7500,0.0000,1.7966,.0647,.4760,.0040,0
Zr,1270,.7500,0.0000,.2500,0.0000,.7500,0.0000,1.5948,.0538,.4710,.0030,0
Zr,1220,.7500,0.0000,.2500,0.0000,.7500,0.0000,1.6047,.0610,.4730,.0040,0
Zr,1190,.7500,0.0000,.2500,0.0000,.7500,0.0000,1.4830,.0968,.4700,0.0000,0
Zr,1150,.7500,0.0000,.2500,0.0000,.7500,0.0000,1.2560,.3651,.4700,0.0000,0
Zr,1100,.7500,0.0000,.2500,0.0000,.7500,0.0000,1.2925,.5000,.4700,0.0000,0
''' ),
    'boysen1991_tempfactors_tetragonal.csv' : ( *BOYSEN, '''\
# H. Boysen, F. Frey and T. Vogt, Acta Cryst. B47 (1991) 881, deposited
# supplement SUP 54414, p. 5: anisotropic temperature factors beta_ij of O
# and Zr (B12, B13 and B23 printed as zero), for the primitive cell (a =
# A/sqrt(2) of p. 6): 4/3 (B11 a^2 + B22 a^2 + B33 c^2) gives the B of p. 3.
# B22 of O at 1100 K is negative as printed (minority tetragonal phase,
# large standard deviations at 1150 and 1100 K). _sd: standard deviations.
site,T,B11,B11_sd,B22,B22_sd,B33,B33_sd,B12,B12_sd,B13,B13_sd,B23,B23_sd,unsure
O,1900,.1199,.0028,.0452,.0021,.0303,.0007,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
O,1600,.0991,.0026,.0405,.0021,.0258,.0006,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
O,1550,.0945,.0026,.0391,.0021,.0249,.0006,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
O,1450,.0884,.0025,.0358,.0020,.0238,.0006,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
O,1380,.0832,.0025,.0357,.0021,.0224,.0006,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
O,1270,.0754,.0021,.0381,.0019,.0207,.0005,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
O,1220,.0750,.0024,.0328,.0021,.0208,.0006,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
O,1190,.0687,.0041,.0399,.0039,.0217,.0009,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
O,1150,.0644,.0167,.0246,.0153,.0297,.0038,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
O,1100,.1229,.0241,-.0034,.0135,.0309,.0067,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
Zr,1900,.0420,.0011,.0420,.0011,.0247,.0008,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
Zr,1600,.0350,.0011,.0350,.0011,.0208,.0008,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
Zr,1550,.0351,.0011,.0351,.0011,.0205,.0007,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
Zr,1450,.0334,.0011,.0334,.0011,.0199,.0007,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
Zr,1380,.0312,.0011,.0312,.0011,.0188,.0007,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
Zr,1270,.0278,.0009,.0278,.0009,.0167,.0006,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
Zr,1220,.0285,.0010,.0285,.0010,.0163,.0007,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
Zr,1190,.0257,.0016,.0257,.0016,.0157,.0011,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
Zr,1150,.0227,.0059,.0227,.0059,.0125,.0043,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
Zr,1100,.0251,.0079,.0251,.0079,.0113,.0061,0.0000,0.0000,0.0000,0.0000,0.0000,0.0000,0
''' ),
    'frey1990_lattice_tetragonal.csv' : ( *FREY, '''\
# F. Frey, H. Boysen and T. Vogt, Acta Cryst. B46 (1990) 724, deposited
# supplement SUP 53479, pp. 4-5 (poor microfilm scan): lattice constants a
# and c (Aa, unit not printed) of the tetragonal phase of undoped ZrO2 in
# the C-centred cell, neutron powder diffraction (D2B, ILL) on heating from
# 1100 to 1800 K. Temperatures as printed. unsure = 1: a doubtful digit in
# the row. _sd: standard deviations.
T_K,a,a_sd,c,c_sd,unsure
1120,5.12019,.00247,5.33030,.00497,1
1214,5.12084,.00243,5.34402,.00411,0
1340,5.13840,.00157,5.33332,.00297,0
1391,5.15215,.00054,5.28334,.00107,0
1445,5.15337,.00023,5.28188,.00043,0
1444,5.15272,.00021,5.28136,.00039,0
1483,5.15419,.00011,5.28197,.00019,0
1487,5.15400,.00011,5.28168,.00019,0
1553,5.15550,.00008,5.28348,.00014,0
1599,5.15587,.00011,5.28492,.00016,0
1670,5.15716,.00010,5.28566,.00013,1
1683,5.15761,.00010,5.28641,.00014,0
1716,5.15857,.00011,5.28784,.00014,0
1805,5.16243,.00013,5.29283,.00016,0
''' ),
    'frey1990_tempfactors_tetragonal_O.csv' : ( *FREY, '''\
# F. Frey, H. Boysen and T. Vogt, Acta Cryst. B46 (1990) 724, deposited
# supplement SUP 53479, p. 4: anisotropic temperature factors beta_ij of O
# in the tetragonal phase, for the primitive cell (zeros as printed,
# isotropic B only below 1445 K). Temperatures are the nominal labels of the
# summary table, which differ from those of the listings. unsure = 1: a
# doubtful digit in the row. _sd: standard deviations.
site,T_label_K,b11,b11_sd,b22,b22_sd,b33,b33_sd,b12,b12_sd,b13,b13_sd,b23,b23_sd,unsure
O,1100,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,0
O,1200,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,0
O,1340,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,0
O,1380,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,.0000,0
O,1445,.0236,.0052,.1088,.0094,.0238,.0019,.0000,.0000,.0000,.0000,.0000,.0000,1
O,1450,.0296,.0052,.1103,.0089,.0240,.0017,.0000,.0000,.0000,.0000,.0000,.0000,0
O,1490,.0726,.0033,.0490,.0036,.0231,.0008,.0000,.0000,.0000,.0000,.0000,.0000,0
O,1500,.0708,.0032,.0484,.0036,.0225,.0008,.0000,.0000,.0000,.0000,.0000,.0000,1
O,1545,.0823,.0020,.0378,.0019,.0222,.0005,.0000,.0000,.0000,.0000,.0000,.0000,0
O,1590,.0787,.0023,.0457,.0024,.0243,.0005,.0000,.0000,.0000,.0000,.0000,.0000,0
O,1590,.0782,.0023,.0453,.0023,.0236,.0005,.0000,.0000,.0000,.0000,.0000,.0000,0
O,1635,.0853,.0016,.0383,.0015,.0231,.0004,.0000,.0000,.0000,.0000,.0000,.0000,0
O,1680,.0876,.0017,.0385,.0016,.0233,.0004,.0000,.0000,.0000,.0000,.0000,.0000,0
O,1710,.0882,.0017,.0385,.0015,.0239,.0004,.0000,.0000,.0000,.0000,.0000,.0000,0
O,1800,.0944,.0016,.0407,.0015,.0248,.0004,.0000,.0000,.0000,.0000,.0000,.0000,0
''' ),
    'frey1990_tempfactors_tetragonal_Zr.csv' : ( *FREY, '''\
# F. Frey, H. Boysen and T. Vogt, Acta Cryst. B46 (1990) 724, deposited
# supplement SUP 53479, pp. 6-23 (computer listings): anisotropic
# temperature factors beta_ij of Zr in the tetragonal phase, for the
# primitive cell (b12 = b13 = b23 = 0). Runs: four listings at 1599 K, on
# pp. 15, 16, 17 and 18 (the last two labelled 1590 K by the program, with
# no handwritten temperature). The b11 at 1716 K reads .0335 or .0338.
# unsure = 1: a doubtful digit in the row. _sd: standard deviations.
atom,T_K,run,b11,b11_sd,b22,b22_sd,b33,b33_sd,b12,b12_sd,b13,b13_sd,b23,b23_sd,unsure
Zr,1445,,.0153,.0026,.0153,.0026,.0117,.0020,.0000,.0000,.0000,.0000,.0000,.0000,0
Zr,1483,,.0270,.0014,.0270,.0014,.0160,.0009,.0000,.0000,.0000,.0000,.0000,.0000,0
Zr,1487,faint,.0272,.0014,.0272,.0014,.0156,.0009,.0000,.0000,.0000,.0000,.0000,.0000,1
Zr,1553,,.0305,.0009,.0305,.0009,.0171,.0006,.0000,.0000,.0000,.0000,.0000,.0000,0
Zr,1599,p15,.0302,.0010,.0302,.0010,.0186,.0007,.0000,.0000,.0000,.0000,.0000,.0000,0
Zr,1599,p16,.0300,.0010,.0300,.0010,.0184,.0007,.0000,.0000,.0000,.0000,.0000,.0000,0
Zr,1599,p17,.0333,.0009,.0333,.0009,.0191,.0007,.0000,.0000,.0000,.0000,.0000,.0000,1
Zr,1599,p18,.0298,.0010,.0298,.0010,.0182,.0007,.0000,.0000,.0000,.0000,.0000,.0000,0
Zr,1670,,.0329,.0007,.0329,.0007,.0183,.0005,.0000,.0000,.0000,.0000,.0000,.0000,0
Zr,1683,,.0336,.0008,.0336,.0008,.0183,.0005,.0000,.0000,.0000,.0000,.0000,.0000,0
Zr,1716,,.0335,.0007,.0335,.0007,.0187,.0005,.0000,.0000,.0000,.0000,.0000,.0000,1
Zr,1800,,.0352,.0007,.0352,.0007,.0200,.0005,.0000,.0000,.0000,.0000,.0000,.0000,0
''' ),
}

def tables( p ):
    for fn, ( origin, doi, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the deposited supplement'
               ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'ZrO2_sg137_Zirconia.ncmat' )
    fetch.cod_cif( p, 2300612, note = ( 'Lutterotti and Scardi 1990, X-ray'
                                        ' powder, cited by the data file' ) )
    fetch.cod_cif( p, 1526427, note = ( 'Igawa and Ishii 2001, neutron'
                                        ' powder at 773K, compared' ) )
    fetch.cod_cif( p, 1539831, note = ( 'Bondars et al. 1995, compared' ) )
    fetch.cod_cif( p, 9015117, note = ( 'Howard et al. 1988, Y-doped'
                                        ' tetragonal zirconia, compared' ) )
    fetch.mp_cif( p, 2574, note = 'DFT, compared' )
    fetch.phonondb( p, 2574, 'c83522d9-dd7e-4f0c-991c-f8e4c90cf312',
                    note = 'VDOS candidate and uij' )
    fetch.mp_phonon_dos( p, 2574, note = 'total phonon DOS' )
    fetch.mp_force_constants( p, 2574, note = ( 'force constants (pheasy),'
                                                ' VDOS candidate and uij' ) )
    fetch.mp_born( p, 2574 )
    fetch.janaf( p, 'O-052', note = ( 'ZrO2, monoclinic to 1478K, then'
                                      ' tetragonal (phase II)' ) )
    fetch.exfor( p, [ '21842023', '21842032' ], note = ( 'Koester et al.'
                                                         ' 1981, Zr at 1.26'
                                                         ' and 5.19 eV' ) )
    for fn, text, origin, doi in (
            ( 'igawa1993_table1.csv', igawa1993, 'N. Igawa et al., J. Am.'
              ' Ceram. Soc. 76 (1993) 2673',
              '10.1111/j.1151-2916.1993.tb03999.x' ),
            ( 'igawa2001_table1.csv', igawa2001, 'N. Igawa and Y. Ishii,'
              ' J. Am. Ceram. Soc. 84 (2001) 1169',
              '10.1111/j.1151-2916.2001.tb00808.x' ),
            ( 'kuwabara2005_table2.csv', kuwabara2, 'A. Kuwabara et al.,'
              ' Phys. Rev. B 71 (2005) 064301', '10.1103/PhysRevB.71.064301' ),
            ( 'kuwabara2005_table3.csv', kuwabara3, 'A. Kuwabara et al.,'
              ' Phys. Rev. B 71 (2005) 064301',
              '10.1103/PhysRevB.71.064301' ) ):
        note = 'values transcribed from the tables'
        if fn == 'igawa1993_table1.csv':
            note += ( ', uncertainties of beta_ij read as absolute (see the'
                      ' header of the file)' )
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values', note = note ).write_text( text )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
