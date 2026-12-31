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

# Fetches the input files: the CIF files of the two bcc entries of Ta in COD,
# the structure of Materials Project mp-50 (which has no phonons), the heat
# capacity and entropy of NIST-JANAF, total cross sections from EXFOR,
# the resolved resonance parameters of 181Ta of ENDF/B-VIII.0 (to quantify
# where absorption departs from 1/v), and numbers printed in publications
# (transcribed as printed, in CSV files), among them the heat capacity from
# 1 to 300K of Corruccini and Gniewek 1960. phonondb has no entry for Ta (see
# README.md). Also the phonon dispersion and force constants of Woods 1964,
# the elastic constants against temperature of Featherston and Neighbours
# 1963 and the lattice parameter of Mueller 1977 (closed access, numbers
# transcribed).

import io
import json
import urllib.request
import zipfile

from ncdataprep import fetch

BUTT = ( '10.1107/S0108767387011929', (
    'N. M. Butt, J. Bashir, B. T. M. Willis and G. Heger, Acta Cryst. A44'
    ' (1988) 396' ) )
SEARS = ( '10.1107/S0108767391002970', (
    'V. F. Sears and S. A. Shelley, Acta Cryst. A47 (1991) 441' ) )
SAVRASOV = ( '10.1103/PhysRevB.54.16487', (
    'S. Y. Savrasov and D. Y. Savrasov, Phys. Rev. B 54 (1996) 16487' ) )
CORRUCCINI = ( '10.6028/NBS.MONO.21', (
    'R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960)' ) )
THOMPSON = ( '10.1016/j.jcp.2014.12.018', (
    'A. P. Thompson, L. P. Swiler, C. R. Trott, S. M. Foiles and G. J.'
    ' Tucker, J. Comput. Phys. 285 (2015) 316' ) )

WOODS = ( '10.1103/PhysRev.136.A781', (
    'A. D. B. Woods, Phys. Rev. 136 (1964) A781' ) )
FEATHERSTON = ( '10.1103/PhysRev.130.1324', (
    'F. H. Featherston and J. R. Neighbours, Phys. Rev. 130 (1963) 1324' ) )
MUELLER = ( '10.1016/0036-9748(77)90141-7', (
    'M. H. Mueller, Scripta Metall. 11 (1977) 693' ) )

# Free copies (arXiv preprints of the publications).
URL = { SAVRASOV[0] : 'https://arxiv.org/abs/cond-mat/9604124',
        THOMPSON[0] : 'https://arxiv.org/abs/1409.3880' }

TABLES = {
    'butt1988_table1.csv' : ( *BUTT, '''\
# Butt, Bashir, Willis and Heger, Acta Cryst. A44 (1988) 396, Table 1 (p.
# 397), row Tantalum: recommended Debye-Waller factor B (Aa^2) at 293K, rms
# displacement (Aa) and Debye temperature (K). Table 2 gives one source for
# Ta: Behr, Keppler, Steyrer, Metzger and Peisl (1983). The other rows left
# out.
element,B_AA2,u_rms_AA,theta_K
Ta,0.32(1),0.110(1),245(3)
''' ),
    'sears1991_tables.csv' : ( *SEARS, '''\
# Sears and Shelley, Acta Cryst. A47 (1991) 441, row Ta of Table 1 (p. 444):
# coefficients of their model of the Debye-Waller factor (nu_m: the largest
# phonon frequency in THz, T_m in K, alpha: f(x) = alpha x^2 at small x, f_n:
# moments of x^n of the reduced density of states f(x), x = nu/nu_m), from
# the phonon density of states of reference (kk), Woods, Phys. Rev. 136
# (1964) A781; and of Table 2 (p. 445): B (Aa^2) at 293K of the model and
# measured (Butt et al. 1988). The other rows left out.
element,M,nu_m_THz,T_m_K,alpha,f_m2,f_m1,f_2,B293_model,B293_measured
Ta,180.95,5.12,246,2.324,3.061,1.573,0.514,0.32(1),0.32(1)
''' ),
    'savrasov1996_table1.csv' : ( *SAVRASOV, '''\
# Savrasov and Savrasov, Phys. Rev. B 54 (1996) 16487 (arXiv
# cond-mat/9604124), Table I, column Ta: phonon frequencies (THz) at the
# points H and N of the bcc zone, calculated (LMTO linear response, LDA, at
# V/V0 = 0.974) and experimental, the latter from their reference 34,
# Landolt-Boernstein New Series III/13a (1981). Columns: point, branch,
# theory, experiment.
point,branch,theory_THz,exp_THz
H,LT,5.13,5.03
N,L,4.54,4.35
N,T1,2.65,2.63
N,T2,4.18,4.35
''' ),
    'savrasov1996_table2.csv' : ( *SAVRASOV, '''\
# Savrasov and Savrasov, Phys. Rev. B 54 (1996) 16487 (arXiv
# cond-mat/9604124), Table II, column Ta: the measured electronic heat
# capacity coefficient gamma (mJ/(K^2 mol)), from their reference 54, K. A.
# Gschneidner, Solid State Physics 16 (1964) 275.
element,gamma_mJ_per_K2_mol
Ta,5.84
''' ),
    'corruccini1960_tantalum.csv' : ( *CORRUCCINI, '''\
# R. J. Corruccini and J. J. Gniewek, NBS Monograph 21 (1960), Table 4
# (printed p. 13), columns Tantalum: smoothed specific heat Cp (J/(g K))
# and enthalpy H-H0 (J/g) of the normal state from 1 to 300K (the rows of
# the superconducting state at 1 to 4.39K, the transition temperature, left
# out), from Kelley 1940 and White, Chou and Johnston 1958. Stated accuracy
# at best about 1% up to 20K and 0.2% above 40K. Table 3 (printed p. 6)
# gives Cp = gamma T + alpha T^3 below 4K, with gamma = 5.7 mJ/(K^2 g-atom)
# and the Debye temperature at 0K 250K.
T (K),Cp (J/(g K)),H-H0 (J/g)
1,.000032,.000016
2,.000068,.000065
3,.000112,.000155
4,.000171,.000295
4.39,.000201,.000368
6,.000333,.000776
8,.000648,.00173
10,.00117,.00352
15,.00360,.0145
20,.00823,.0432
25,.0153,.102
30,.0240,.202
40,.0430,.540
50,.0604,1.06
60,.0754,1.74
70,.0879,2.56
80,.0976,3.49
90,.105,4.50
100,.111,5.58
120,.119,7.88
140,.125,10.4
160,.128,12.9
180,.131,15.5
200,.134,18.1
220,.136,20.8
240,.137,23.6
260,.138,26.3
280,.139,29.1
300,.140,31.9
''' ),
    'thompson2015_elastic.csv' : ( *THOMPSON, '''\
# Thompson, Swiler, Trott, Foiles and Tucker, J. Comput. Phys. 285 (2015)
# 316 (arXiv 1409.3880, p. 14 of the preprint): experimental elastic
# constants of Ta (GPa) quoted from Featherston and Neighbours, Phys. Rev.
# 130 (1963) 1324, and Katahara, Manghnani and Fisher, J. Appl. Phys. 47
# (1976) 434. Temperatures not stated there. Columns: source, c11, c12,
# c44.
source,c11_GPa,c12_GPa,c44_GPa
Featherston and Neighbours 1963,266.3,158.2,87.4
Katahara et al. 1976,266,161.1,82.5
''' ),
    'woods1964_table1a.csv' : ( *WOODS, '''\
# Woods, Phys. Rev. 136 (1964) A781, Table I, upper block (p. A782):
# frequencies (1e12 Hz) of the phonons of tantalum measured by inelastic
# neutron scattering at 296K, with their errors, along [00z] (L, T) and [zzz]
# (L, T), z in units of 2pi/a (H at z=1). Empty: not measured (printed ...).
z,L100,L100_err,T100,T100_err,L111,L111_err,T111,T111_err
0.10,1.23,0.06,,,2.24,0.05,0.98,0.04
0.20,2.28,0.05,1.28,0.04,3.75,0.07,1.73,0.04
0.30,3.10,0.05,1.88,0.04,4.38,0.10,2.48,0.04
0.40,3.82,0.06,2.60,0.04,4.30,0.08,3.28,0.05
0.50,4.20,0.08,3.37,0.05,3.78,0.06,3.78,0.06
0.60,4.25,0.08,4.03,0.07,3.03,0.06,3.80,0.10
0.70,4.45,0.08,4.63,0.08,2.70,0.06,4.20,0.15
0.80,4.68,0.08,4.85,0.08,3.70,0.10,4.48,0.15
0.90,4.98,0.10,5.03,0.08,4.78,0.10,4.90,0.10
1.00,5.03,0.07,5.03,0.07,5.03,0.07,5.03,0.07
''' ),
    'woods1964_table1b.csv' : ( *WOODS, '''\
# Woods, Phys. Rev. 136 (1964) A781, Table I, lower block (p. A782): as the
# upper block, along [zz0]: L, T1 (polarised along [1,-1,0]) and T2 (along
# [0,0,1]), N at z=0.5. Empty: not measured (printed ...).
z,L110,L110_err,T1_110,T1_110_err,T2_110,T2_110_err
0.10,1.65,0.10,,,0.96,0.04
0.20,3.10,0.10,,,1.95,0.04
0.25,3.51,0.07,,,,
0.30,3.95,0.08,,,2.97,0.05
0.35,4.15,0.08,,,3.51,0.05
0.40,4.24,0.08,,,3.97,0.06
0.41,4.28,0.08,,,,
0.45,4.32,0.08,,,4.24,0.06
0.50,4.35,0.08,2.63,0.08,4.35,0.06
''' ),
    'woods1964_table2.csv' : ( *WOODS, '''\
# Woods, Phys. Rev. 136 (1964) A781, Table II (p. A782): Born-von Karman
# force constants (dyn/cm) of tantalum fitted to Table I, of a general model
# to the seventh neighbours and an axially symmetric model to the tenth
# (neighbours (3,3,3) and (5,1,1), which are at the same distance).
# Neighbour positions in units of a/2, notation of Woods et al., Phys. Rev.
# 128 (1962) 1112. Formulas (the constraints of axial symmetry) and empty
# cells (printed ...) as printed.
neighbour,constant,general7,axial10
"(1,1,1)",alpha1,16983,16762
"(1,1,1)",beta1,11201,11433
"(2,0,0)",alpha2,1182,-915
"(2,0,0)",beta2,1423,320
"(2,2,0)",alpha3,3546,1470
"(2,2,0)",beta3,-5427,-2672
"(2,2,0)",gamma3,1943,alpha3-beta3
"(3,1,1)",alpha4,3577,3337
"(3,1,1)",beta4,-718,275
"(3,1,1)",gamma4,-1728,(alpha4-beta4)/8
"(3,1,1)",delta4,983,3(alpha4-beta4)/8
"(2,2,2)",alpha5,-493,-571
"(2,2,2)",beta5,812,-2162
"(4,0,0)",alpha6,-3705,-888
"(4,0,0)",beta6,134,-3178
"(1,3,3)",alpha7,558,-1003
"(1,3,3)",beta7,-237,-469
"(1,3,3)",gamma7,106,-9(alpha7-beta7)/8
"(1,3,3)",delta7,-683,-3(alpha7-beta7)/8
"(4,2,0)",alpha8,,1379
"(4,2,0)",beta8,,394
"(4,2,0)",gamma8,,-(alpha8-4beta8)/3
"(4,2,0)",delta8,,2(alpha8-beta8)/3
"(4,2,2)",alpha9,,-739
"(4,2,2)",beta9,,572
"(4,2,2)",gamma9,,(alpha9-beta9)/3
"(4,2,2)",delta9,,2(alpha9-beta9)/3
"(3,3,3)",alpha10,,33
"(3,3,3)",beta10,,-301
"(5,1,1)",alpha11,,alpha10+16beta10/9
"(5,1,1)",beta11,,alpha10-8beta10/9
"(5,1,1)",gamma11,,beta10/9
"(5,1,1)",delta11,,5beta10/9
''' ),
    'featherston1963_table2.csv' : ( *FEATHERSTON, '''\
# Featherston and Neighbours, Phys. Rev. 130 (1963) 1324, Table II (p.
# 1326): elastic constants of tantalum (1e12 dyn/cm^2) against temperature
# (K), from smooth curves through ultrasonic measurements (one crystal,
# propagation 8 degrees from [110], perturbation method). The digits show
# internal consistency only, the absolute error of the tantalum values is
# estimated as 1.0% (p. 1326).
# Columns: T, c11, c12, c44, (c11-c12)/2, B=(c11+2c12)/3, c12-c44.
T_K,c11,c12,c44,cprime,B,c12_c44
0,2.6632,1.5816,0.8736,0.5408,1.9421,0.7080
20,2.6633,1.5823,0.8728,0.5405,1.9426,0.7095
40,2.6641,1.5844,0.8709,0.5398,1.9443,0.7135
60,2.6649,1.5870,0.8682,0.5390,1.9463,0.7188
80,2.6652,1.5896,0.8647,0.5378,1.9481,0.7249
100,2.6638,1.5912,0.8609,0.5363,1.9487,0.7303
120,2.6603,1.5909,0.8564,0.5347,1.9474,0.7345
140,2.6562,1.5900,0.8522,0.5331,1.9454,0.7378
160,2.6518,1.5888,0.8480,0.5315,1.9431,0.7408
180,2.6467,1.5875,0.8436,0.5296,1.9406,0.7439
200,2.6412,1.5860,0.8393,0.5276,1.9377,0.7467
220,2.6350,1.5840,0.8352,0.5255,1.9343,0.7488
240,2.6286,1.5818,0.8309,0.5234,1.9307,0.7509
260,2.6221,1.5794,0.8266,0.5214,1.9270,0.7528
280,2.6155,1.5768,0.8224,0.5194,1.9230,0.7544
300,2.6091,1.5743,0.8182,0.5174,1.9192,0.7561
''' ),
    'featherston1963_table7.csv' : ( *FEATHERSTON, '''\
# Featherston and Neighbours, Phys. Rev. 130 (1963) 1324, Table VII (p.
# 1333), rows of tantalum: Debye temperatures at 0K (K), from the elastic
# constants at 0K (this work) and from calorimetry (references as printed).
theta0_K,source
261.9,This work (elastic)
255,a (White et al. 1958)
246.5,b (Keesom and Desirant 1941)
245,c (Wolcott 1956)
231.0,d (Worley et al. 1955)
''' ),
    'mueller1977_text.csv' : ( *MUELLER, '''\
# Mueller, Scripta Metall. 11 (1977) 693 (p. 693, text, no table): lattice
# parameter (Aa) of a tantalum single crystal (decarburised, annealed at
# 2600 C), Bond method, at 22.8 C, on the scale of CuKa1 = 1.54051 Aa and on
# that of 1.540598 Aa, and the check on Si (444 reflection, 26 C).
material,a_AA,esd_AA,T_C,CuKa1_AA
Ta,3.30256,0.00005,22.8,1.54051
Ta,3.30276,0.00005,22.8,1.540598
Si (instrument check),5.43010,0.00005,26,1.54051
''' ),
}

def tables( p ):
    # Numbers of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        url = URL.get( doi, f'https://doi.org/{doi}' )
        p.add( fn, origin = origin, url = url, doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the publication'
               ).write_text( text )

# ENDF/B-VIII.0 neutron sublibrary of the NNDC (one zip, read in parts).
ENDF_ZIP = 'https://www.nndc.bnl.gov/endf-b8.0/zips/ENDF-B-VIII.0_neutrons.zip'
ENDF_MEMBER = 'ENDF-B-VIII.0_neutrons/n-073_Ta_181.endf'
ENDF_EMAX = 60.0 # eV, resonances kept

class _Remote( io.RawIOBase ):
    # A remote file read with HTTP range requests.
    def __init__( self, url ):
        self.url, self.pos = url, 0
        with urllib.request.urlopen( urllib.request.Request(
                url, method = 'HEAD' ), timeout = 120 ) as r:
            self.size = int( r.headers['Content-Length'] )
    def seekable( self ):
        return True
    def readable( self ):
        return True
    def tell( self ):
        return self.pos
    def seek( self, o, w = 0 ):
        self.pos = ( o, self.pos + o, self.size + o )[w]
        return self.pos
    def readinto( self, b ):
        n = min( len( b ), self.size - self.pos )
        if n <= 0:
            return 0
        req = urllib.request.Request( self.url, headers = {
            'Range' : f'bytes={self.pos}-{self.pos + n - 1}' } )
        with urllib.request.urlopen( req, timeout = 300 ) as r:
            d = r.read()
        b[:len( d )] = d
        self.pos += len( d )
        return len( d )

def _endf_float( s ):
    s = s.strip()
    for i in range( len( s ) - 1, 0, -1 ):
        if s[i] in '+-' and s[i - 1] not in 'eE':
            return float( s[:i] + 'e' + s[i:] )
    return float( s )

def endf_resonances( p ):
    # The resolved resonance parameters of 181Ta (MF2, MT151) below
    # ENDF_EMAX, with the energy range, spin, scattering radius and
    # formalism of the evaluation, as a CSV file. Only this part is kept.
    z = zipfile.ZipFile( io.BufferedReader( _Remote( ENDF_ZIP ), 1 << 20 ) )
    lines = [ ln for ln in z.read( ENDF_MEMBER ).decode().splitlines()
              if ln[70:72] == ' 2' and ln[72:75] == '151' ]
    f = lambda ln, i: _endf_float( ln[11 * i:11 * i + 11] ) # noqa: E731
    i = lambda ln, k: int( ln[11 * k:11 * k + 11] ) # noqa: E731
    el, eh, lru, lrf = f( lines[2], 0 ), f( lines[2], 1 ), i( lines[2], 2 ), \
        i( lines[2], 3 )
    spi, ap = f( lines[3], 0 ), f( lines[3], 1 )
    assert ( lru, lrf ) == ( 1, 2 ), 'expected MLBW resolved resonances'
    assert i( lines[3], 4 ) == 1, 'expected one l value'
    awri, lval, nrs = f( lines[4], 0 ), i( lines[4], 2 ), i( lines[4], 5 )
    assert lval == 0
    rows = []
    for ln in lines[5:5 + nrs]:
        er, aj, gt, gn, gg, gf = ( f( ln, k ) for k in range( 6 ) )
        if er <= ENDF_EMAX:
            rows.append( f'{er:g},{aj:g},{gt:g},{gn:g},{gg:g},{gf:g}' )
    text = f'''\
# ENDF/B-VIII.0, 181Ta (MAT 7328), file 2, MT 151: resolved resonance
# parameters (multi-level Breit-Wigner, LRF=2), l=0, of the resonances up to
# {ENDF_EMAX:g} eV (of {nrs}, range {el:g} to {eh:g} eV). Target spin
# {spi:g}, scattering radius {ap:g} (1e-12 cm), AWRI {awri:g}. File 3 has
# no background for capture (MT102) below {eh:g} eV. Energies and widths
# in eV (GT total, GN neutron, GG capture, GF fission width at the resonance
# energy), AJ the spin of the resonance.
ER,AJ,GT,GN,GG,GF
''' + '\n'.join( rows ) + '\n'
    p.add( 'endf8_ta181_resonances.csv', origin = (
        'ENDF/B-VIII.0 evaluated nuclear data library, 181Ta (D. A. Brown et'
        ' al., Nucl. Data Sheets 148 (2018) 1)' ),
           url = 'https://www.nndc.bnl.gov/endf-b8.0/download.html',
           doi = '10.1016/j.nds.2018.02.001', terms = 'publication-values',
           note = ( 'resonance parameters of file 2 copied by'
                    ' scripts/fetch.py from n-073_Ta_181.endf' ) ).write_text(
                        text )

# Total cross sections of Ta in EXFOR (see README.md for the search).
EXFOR = [ '11634005', '30123002', '12183002', '31575002', '23614002',
          '13733009', '12169002', '31550004', '40152002' ]

def main():
    p = fetch.Provenance()
    pf = p.d / 'provenance.json'
    if pf.exists():
        old = json.loads( pf.read_text() )
        if 'materialsproject.md' in old:
            p.entries['materialsproject.md'] = old['materialsproject.md']
    fetch.cod_cif( p, 1541266, note = ( 'Mueller 1977, precision lattice'
                                        ' parameter, used' ) )
    fetch.cod_cif( p, 9008552, note = 'Wyckoff 1963' )
    fetch.mp_cif( p, 50, note = 'DFT, relaxed cell' )
    fetch.janaf( p, 'Ta-002', note = 'Cp and S of crystalline Ta' )
    fetch.exfor( p, EXFOR )
    endf_resonances( p )
    tables( p )
    p.write()

if __name__ == '__main__':
    main()
