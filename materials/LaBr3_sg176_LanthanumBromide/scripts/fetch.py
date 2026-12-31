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


# Fetches the input files: the data file as it was, the CIF files of the
# structures compared (Kraemer et al. 1989, cited by the file, and the
# Materials Project entry), the phonons of phonondb (its NIMS entry, and its
# files of 2018-04-17, from which the VDOS curves of NCrystal 4.4.6 were
# made, as kept by the WMD group) and of the Materials Project (force
# constants, a further candidate, and the elastic tensor), measured total
# cross sections of La and Br (EXFOR, to check the element data), and
# values from the text and tables of publications. EXFOR has no
# measurement on LaBr3 and NIST-JANAF no table of it (see README.md). The
# Materials Project files need an API key: without one, earlier copies and
# their provenance are kept.

import json
import os

from ncdataprep import fetch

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

def mp_elasticity( p, mpid, note ):
    # Elastic tensor (GPa, IEEE convention, as calculated) and Voigt, Reuss
    # and Hill bulk and shear moduli of a Materials Project entry.
    from mp_api.client import MPRester
    with MPRester( os.environ['MATERIALSPROJECT_USER_API_KEY'] ) as m:
        d = m.materials.elasticity.search( material_ids = [ f'mp-{mpid}' ] )[0]
    out = { 'material_id' : f'mp-{mpid}',
            'elastic_tensor_raw_GPa' : [ list( r )
                                         for r in d.elastic_tensor.raw ],
            'bulk_modulus_GPa' : { k : getattr( d.bulk_modulus, k )
                                   for k in ( 'voigt', 'reuss', 'vrh' ) },
            'shear_modulus_GPa' : { k : getattr( d.shear_modulus, k )
                                    for k in ( 'voigt', 'reuss', 'vrh' ) } }
    p.add( f'mp-{mpid}_elasticity.json',
           origin = f'Materials Project elasticity of mp-{mpid}',
           url = f'https://www.materialsproject.org/materials/mp-{mpid}',
           terms = 'CC-BY-4.0',
           licence_stated_at = 'https://next-gen.materialsproject.org/about/'
           'terms', note = note ).write_text( json.dumps( out, indent = 1 )
                                               + '\n' )

# Values printed in the text of publications (not tables).

rycerz = """\
# L. Rycerz, E. Ingier-Stocka, B. Ziolek, S. Gadzuric and M. Gaune-Escard,
# Z. Naturforsch. A 59 (2004) 825, values from the text: heat capacity of
# solid LaBr3 measured by DSC (Setaram DSC 121, step method, 200 to 500 mg
# in sealed quartz cells, 300 to 1100 K), fitted as Cp = a + b 1e-3 T + c
# 1e5 / T^2 (J/(K mol), 298.15 to 1058 K, p. 826, using only the data with
# a smooth temperature dependence), and the melting point from heating
# curves (p. 826).
quantity,value,unit
cp_a,96.66,J/(K mol)
cp_b,19.94,1e-3 J/(K2 mol)
cp_c,-0.180,1e5 J K/mol
cp_tmin,298.15,K
cp_tmax,1058,K
T_fus,1058,K
"""

konings = """\
# R. J. M. Konings and A. Kovacs, Handbook on the Physics and Chemistry of
# Rare Earths 33 (2003) 147: selected melting point of LaBr3 (Table A.3),
# and its entropy at 298.15 K, estimated from the low temperature heat
# capacity of EuBr3 and trends along the series, not measured (Table 6 and
# section 3.3).
quantity,value,uncertainty,unit
T_fus,1060,3,K
S298_estimated,177.1,,J/(K mol)
"""

asawa = """\
# C. K. Asawa, Phys. Rev. 173 (1968) 869, Table I (p. 871): the six Raman
# active lines of LaBr3 at 77 K with their C6h assignments (multiply
# twinned crystals, 5145 Aa argon laser). The lines at 137.6 and 139.2
# cm-1 are accurate to about 0.5 cm-1 only (their separation better), and
# not resolved above 180 K (p. 870). No uncertainty is given for the
# others.
energy(cm^-1),representation,unsure
83,E2g,0
116,Ag,0
122,E1g,0
137.6,Ag,0
139.2,E2g,0
146,E2g,0
"""

doty = """\
# F. P. Doty, D. McGregor, M. Harrison, K. Findley and R. Polichar,
# "Structure and properties of lanthanide halides", presentation at
# Penetrating Radiation Systems and Applications VIII (2007), Sandia report
# SAND2007-5388C (OSTI 1147280), slide "Advanced Inorganic Scintillators":
# measured linear thermal expansion of LaBr3 single crystals along c and a
# (per degree C, with the uncertainties given).
quantity,value,uncertainty,unit
alpha_c,7.5e-6,0.6e-6,1/K
alpha_a,28.1e-6,0.1e-6,1/K
"""

# Table 1 of Kraemer et al. 1989 (transcribed from the page images).

kraemer = """\
# K. Kraemer, T. Schleid, M. Schulze, W. Urland and G. Meyer, Z. Anorg.
# Allg. Chem. 575 (1989) 61, Table 1: single crystal X-ray refinements of
# LaBr3 on two crystals (1: numerical absorption correction from the
# crystal faces, transmission 0.036 to 0.095, 543 independent reflections,
# R = 0.036, the cell and positions of COD 1540318, 2: psi-scan absorption
# correction, transmission 0.117 to 0.142, 239 reflections, R = 0.040),
# Mo-K alpha, mu = 317.57/cm, temperature not stated. Lattice constants in
# pm, anisotropic displacements U (pm^2) with their esds as printed (empty
# where none). By symmetry La (2c) has U22 = U11, U12 = U11/2, and both
# sites U13 = U23 = 0: the derived values are written out, without esd.
# The La position is printed once, for both crystals.
crystal,site,a,a_err,c,c_err,x,x_err,y,y_err,z,U11,U11_err,U22,U22_err,U33,U33_err,U12,U12_err
1,La,796.48,0.05,451.19,0.05,0.333333,,0.666667,,0.25,63,1,63,,81,2,31.5,
1,Br,796.48,0.05,451.19,0.05,0.38506,0.00006,0.29878,0.00006,0.25,94,2,68,2,122,2,33,1
2,La,797.13,0.04,452.16,0.04,0.333333,,0.666667,,0.25,231,5,231,,246,8,115.5,
2,Br,797.13,0.04,452.16,0.04,0.3849,0.0002,0.2988,0.0002,0.25,268,7,263,7,300,9,152,6
"""

# Tables VI and VIII of Richman et al. 1963 (transcribed from the page
# images).

richman6 = ( """\
# I. Richman, R. A. Satten and E. Y. Wong, J. Chem. Phys. 39 (1963) 1833,
# "Lattice vibrations of LaCl3 and LaBr3 from vibronic spectra".
# Table VI: Vibrational levels of LaBr3 (cm^-1). Printed p. 1844, PDF p. 13.
# Sample: single crystals; vibronic spectra of Pr3+ (1% and 10%) in LaCl3,
# Pr3+ (10%) in LaBr3, and pure PrCl3 and PrBr3; electronic levels (Tables V,
# VII) stated at 4.2 K.
# Footnotes: (a) all levels, unless otherwise noted, from transitions with
# the same polarization as the pure electronic transition; (b) from
# transitions which appeared in pi polarization only; (c) appeared in both
# polarizations. Footnote letters are in the flag columns.
# The 3P2 +-2 values 123.8 and 127.5 are printed between rows (20/21 and
# 21/22); they are given on separate rows. Empty = blank in print.
# Erratum: J. Chem. Phys. 40 (1964) 1451, doi 10.1063/1.1725336 (it corrects
# the text, not this table).
"""
         'f_i,3P0 mu=0 (cm^-1),3P0 mu=0 footnote,3P1 mu=0 (cm^-1),'
         '3P1 mu=0 footnote,3P1 mu=+-1 (cm^-1),3P1 mu=+-1 footnote,'
         '3P2 mu=+-1 (cm^-1),3P2 mu=+-1 footnote,3P2 mu=+-2 (cm^-1),'
         '3P2 mu=+-2 footnote,unsure\n'
         """4,24.9,,26.1,,,,23.5,,25.0,,0
6,39.0,,39.3,,33.1,,,,40.8,,0
8,49.8,,51.3,,50.3,,49.1,,50.1,,0
10,57.4,,59.7,,60.0,,57.4,,58.5,,0
11,68.2,,,,69.7,,66.3,,67.4,,0
13,80.8,,77.5,,82.6,,79.6,,81.7,,0
15,92.1,,93.9,,94.6,,91.0,,,,0
16,97.1,,98.4,,,,,,96.6,,0
17,104.7,c,,,,,,,104.5,,0
18,109.3,,,,111.9,,108.3,,109.0,,0
19,110.5,b,,,,,,,,,0
20,115.1,c,,,119.9,,113.0,,,,0
20/21 (offset),,,,,,,,,123.8,,0
21,126.1,,121.1,,125.7,,128.1,,,,0
21/22 (offset),,,,,,,,,127.5,,0
22,126.9,b,,,,,,,,,0
23,131.1,c,,,133.2,,131.5,,,,0
24,135.7,c,135.8,,137.2,c,137.0,,,,0
25,139.5,,,,,,140.3,,,,0
26,,,,,,,143.8,,,,0
27,148.8,,149.6,,150.2,,148.4,,146.2,,0
28,166.9,,,,,,166.8,,169.1,,0
29,181.7,,,,185.4,,,,,,0
""" )

richman8 = ( """\
# I. Richman, R. A. Satten and E. Y. Wong, J. Chem. Phys. 39 (1963) 1833,
# "Lattice vibrations of LaCl3 and LaBr3 from vibronic spectra".
# Table VIII: Correlation between vibrational levels of LaCl3 and LaBr3 and
# tentative identifications (energies from the 3P0 vibronic group). Printed
# p. 1844, PDF p. 13.
# Sample: single crystals; vibronic spectra of Pr3+ (1% and 10%) in LaCl3,
# Pr3+ (10%) in LaBr3, and pure PrCl3 and PrBr3; electronic levels (Tables V,
# VII) stated at 4.2 K.
# unsure=1 in table VIII marks printed inconsistencies (see comments), not
# doubtful digits.
# The first column (nu_i label) has no printed heading. Greek letters and
# subscripts written in ASCII.
# Row 1: printed ratio 1.21 but 49.6/39.0 = 1.27 (printed values re-read;
# inconsistency is in the paper). Row 3alpha: printed 1.15, 105.3/92.1 =
# 1.14.
# Row 9alpha: second irrep subscript is damaged; read as g (descender
# visible), i.e. E2g or Ag; Au not fully excluded.
# Erratum: J. Chem. Phys. 40 (1964) 1451, doi 10.1063/1.1725336: it exchanges
# the E2u and E1g of nu5alpha and nu6alpha in the text, so the table is
# right.
"""
         'nu_i,LaCl3 (cm^-1),LaBr3 (cm^-1),Freq. ratio,Assignment,'
         'unsure\n'
         """1,49.6,39.0,1.21,Bg,1
1alpha,55.0,49.8,1.10,,0
2,78.3,68.2,1.15,E2g,0
3,98.1,80.8,1.21,2nu1,0
3alpha,105.3,92.1,1.15,E2g,0
4,117.6,97.1,1.21,Bg,0
5,135.4,115.1,1.18,E1u,0
5alpha,158.0,110.5,1.43,E2u,1
6,164.4,126.1,1.30,E1u,0
6alpha,177.4,126.9,1.40,E1g,1
7,184.9,131.1,1.41,Ag or E2g,0
8,196.8,139.5,1.41,Bu,0
9,210.9,,,E2g or Ag and 2nu3alpha,0
9alpha,219.1,,,E2g or Ag,1
10,224.6,148.8,1.51,nu1+nu6alpha,0
11,248.2,166.9,1.49,Bu,0
""" )

def texts( p ):
    for fn, text, origin, doi, url, note in (
            ( 'rycerz2004_text.csv', rycerz, 'L. Rycerz, E. Ingier-Stocka, B.'
              ' Ziolek, S. Gadzuric and M. Gaune-Escard, Z. Naturforsch. A 59'
              ' (2004) 825', '10.1515/zna-2004-1117',
              'https://doi.org/10.1515/zna-2004-1117',
              'values from the text' ),
            ( 'konings2003_text.csv', konings, 'R. J. M. Konings and A.'
              ' Kovacs, Handbook on the Physics and Chemistry of Rare Earths 33'
              ' (2003) 147', '10.1016/S0168-1273(02)33003-4',
              'https://doi.org/10.1016/S0168-1273(02)33003-4',
              'two single values, from Tables A.3 and 6' ),
            ( 'asawa1968_table1.csv', asawa, 'C. K. Asawa, Phys. Rev. 173'
              ' (1968) 869', '10.1103/PhysRev.173.869',
              'https://doi.org/10.1103/PhysRev.173.869',
              'values transcribed from the table' ),
            ( 'doty2007_text.csv', doty, 'F. P. Doty, D. McGregor, M.'
              ' Harrison, K. Findley and R. Polichar, Structure and properties'
              ' of lanthanide halides, SAND2007-5388C (2007)', None,
              'https://www.osti.gov/biblio/1147280',
              'values from the text of a slide' ),
            ( 'kraemer1989_table1.csv', kraemer, 'K. Kraemer, T. Schleid, M.'
              ' Schulze, W. Urland and G. Meyer, Z. Anorg. Allg. Chem. 575'
              ' (1989) 61', '10.1002/zaac.19895750109',
              'https://doi.org/10.1002/zaac.19895750109',
              'Table 1, cells, positions and anisotropic displacements of'
              ' both crystals' ),
            *( ( f'richman1963_table{t}.csv', text, 'I. Richman, R. A.'
                 ' Satten and E. Y. Wong, J. Chem. Phys. 39 (1963) 1833',
                 '10.1063/1.1734539', 'https://doi.org/10.1063/1.1734539',
                 'values transcribed from the table' )
               for t, text in ( ( 'VI', richman6 ), ( 'VIII', richman8 ) ) )
            ):
        kw = { 'doi' : doi } if doi else {}
        p.add( fn, origin = origin, url = url, terms = 'publication-values',
               note = note, **kw ).write_text( text )

def main():
    p = fetch.Provenance()
    fetch.upstream_ncmat( p, 'LaBr3_sg176_LanthanumBromide.ncmat' )
    fetch.cod_cif( p, 1540318, note = ( 'Kraemer et al. 1989, single crystal'
                                        ' X-ray diffraction, crystal 1, cited'
                                        ' by the data file' ) )
    mp = ( 'mp-23263.cif', 'mp-23263_force_constants.json.xz',
           'mp-23263_born.json', 'mp-23263_elasticity.json' )
    if os.environ.get( 'MATERIALSPROJECT_USER_API_KEY' ):
        fetch.mp_cif( p, 23263, note = 'DFT relaxation (PBE)' )
        fetch.mp_force_constants( p, 23263, note = 'VDOS candidate' )
        fetch.mp_born( p, 23263 )
        mp_elasticity( p, 23263, note = ( 'DFT elastic constants (PBE), for '
                                          'the bulk modulus' ) )
    else:
        for f in mp:
            if f in p.old:
                p.entries[f] = p.old[f]
    fetch.phonondb( p, 23263, '76336d03-aa15-453a-b76f-7baa0e0fb6f8',
                    note = 'uij and VDOS candidates' )
    phonondb_2018( p, '23263-labr3-p6-3-m-176', 'source of the VDOS curves of'
                   ' NCrystal 4.4.6, compared with the NIMS entry' )
    fetch.exfor( p, [ '23613003', '21922008', '12065004', '11361008' ],
                 note = 'total cross section of La, to check the element data' )
    fetch.exfor( p, [ '21376002', '21842019' ],
                 note = 'total cross section of Br, to check the element data' )
    texts( p )
    p.write()

if __name__ == '__main__':
    main()
