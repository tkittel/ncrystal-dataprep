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
# README.md).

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
