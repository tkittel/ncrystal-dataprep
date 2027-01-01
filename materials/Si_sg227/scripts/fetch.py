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
# structure (COD 9008565, cited by the data file, and Materials Project
# mp-149), the phonons of phonondb (mp-149, PBEsol) and the force constants
# of the Materials Project (mp-149, pheasy), the heat capacity and
# entropy of the NIST-JANAF tables, the total cross sections compared in
# README.md from EXFOR, and tables of publications (transcribed as printed,
# in CSV files), and the points of Fig. 1 of Kim et al. 2015, extracted
# from the vector graphics of its preprint.

from ncdataprep import fetch

TABLES = {
    'flensburg1999_table1.csv' : ( '10.1103/PhysRevB.60.284', (
        'C. Flensburg and R. F. Stewart, Phys. Rev. B 60 (1999) 284' ), """\
# Flensburg and Stewart, Phys. Rev. B 60 (1999) 284, Table I (p. 286):
# force constants of their sixth-neighbour Born-von Karman model of Si,
# fitted to measured phonon frequencies, elastic constants and the Raman
# frequency. Columns: neighbour shell, symbol, value and esd (N/m).
shell,symbol,value (N/m),esd (N/m)
1,alpha,46.50,0.70
,beta,41.01,0.48
2,mu,2.89,0.29
,nu,5.07,0.33
,lambda,-6.74,0.48
,delta,2.10,0.32
3,mu',1.54,0.32
,nu',-1.78,0.30
,lambda',-3.44,0.42
,delta',-1.64,0.18
4,mu'',-1.60,0.42
,lambda'',2.88,0.61
5,mu''',1.59,0.22
,nu''',0.92,0.29
,lambda''',6.52,0.48
,delta''',2.39,0.20
6,mu'''',0.43,0.14
,nu'''',0.54,0.15
,lambda'''',-0.43,0.18
,delta'''',-0.20,0.14
,gamma'''',0.27,0.12
""" ),
    'flensburg1999_table2.csv' : ( '10.1103/PhysRevB.60.284', (
        'C. Flensburg and R. F. Stewart, Phys. Rev. B 60 (1999) 284' ), """\
# Flensburg and Stewart, Phys. Rev. B 60 (1999) 284, Table II (p. 287):
# equivalent Debye frequencies nu_D(n) of Si (THz), column A from the
# frequency distribution of their model, with esd, column B from
# thermodynamic data (their ref. 16, a dash where none is printed).
n,nu_D A (THz),esd A,nu_D B (THz)
-3,13.398,0.033,13.44
-2,10.974,0.021,11.07
-1,11.434,0.018,11.50
0,12.454,0.021,12.46
1,13.451,0.028,13.37
2,14.181,0.035,14.0
3,14.651,0.039,
4,14.943,0.042,14.8
5,15.124,0.044,
6,15.239,0.045,15.0
7,15.313,0.046,
8,15.362,0.047,
""" ),
    'flensburg1999_table3.csv' : ( '10.1103/PhysRevB.60.284', (
        'C. Flensburg and R. F. Stewart, Phys. Rev. B 60 (1999) 284' ), """\
# Flensburg and Stewart, Phys. Rev. B 60 (1999) 284, Table III (p. 288):
# numerical derivatives of the Debye-Waller factor B of Si at 293K with
# respect to the force constants of Table I, in Aa^2 per N/m (printed as
# m A^2/N).
force constant,dB/dP (m A^2/N)
alpha,-0.0241
beta,0.0223
mu,-0.0700
nu,0.0187
lambda,-0.0418
delta,-0.0040
mu',-0.0937
nu',-0.0085
lambda',-0.0453
delta',0.0028
mu'',-0.0514
lambda'',-0.0237
mu''',-0.0904
nu''',0.0228
lambda''',-0.0505
delta''',0.0266
mu'''',-0.2181
nu'''',0.0060
lambda'''',-0.1036
delta'''',0.0190
gamma'''',0.0164
""" ),
    'nilsson1972_table1.csv' : ( '10.1103/PhysRevB.6.3777', (
        'G. Nilsson and G. Nelin, Phys. Rev. B 6 (1972) 3777' ), """\
# Nilsson and Nelin, Phys. Rev. B 6 (1972) 3777, Table I (p. 3779): phonon
# frequencies of Si at 300K measured by inelastic neutron scattering on a
# single crystal, against the reduced wave vector (a/pi)(qx,qy,qz) with a
# half the lattice constant (so in units of 2pi/a). Columns: branch (block
# heading), qx, qy, qz, frequency and error (THz), dimensionless frequency
# Omega and error.
block,qx,qy,qz,nu (THz),nu error,Omega,Omega error
Delta5(A),0.1,0.0,0.0,1.07,0.02,0.302,0.006
Delta5(A),0.2,0.0,0.0,2.02,0.03,0.571,0.009
Delta5(A),0.3,0.0,0.0,2.82,0.03,0.797,0.009
Delta5(A),0.4,0.0,0.0,3.47,0.01,0.981,0.003
Delta5(A),0.5,0.0,0.0,3.94,0.02,1.114,0.006
Delta5(A),0.6,0.0,0.0,4.22,0.01,1.193,0.003
Delta5(A),0.7,0.0,0.0,4.38,0.01,1.238,0.003
Delta5(A),0.8,0.0,0.0,4.47,0.02,1.263,0.006
Delta5(A),0.9,0.0,0.0,4.50,0.02,1.272,0.006
Delta5(A),1.0,0.0,0.0,4.51,0.02,1.275,0.006
Lambda3(A),0.1,0.1,0.1,1.54,0.02,0.435,0.006
Lambda3(A),0.2,0.2,0.2,2.63,0.02,0.743,0.006
Lambda3(A),0.3,0.3,0.3,3.19,0.03,0.902,0.009
Lambda3(A),0.4,0.4,0.4,3.37,0.02,0.953,0.006
Lambda3(A),0.5,0.5,0.5,3.41,0.02,0.964,0.006
Sigma4,0.1,0.1,0.0,1.22,0.01,0.345,0.003
Sigma4,0.2,0.2,0.0,2.28,0.01,0.644,0.003
Sigma4,0.3,0.3,0.0,3.15,0.01,0.890,0.003
Sigma4,0.4,0.4,0.0,3.80,0.01,1.074,0.003
Sigma4,0.5,0.5,0.0,4.24,0.01,1.198,0.003
Sigma4,0.6,0.6,0.0,4.49,0.01,1.269,0.003
Sigma4,0.7,0.7,0.0,4.54,0.02,1.283,0.006
Sigma4,0.8,0.8,0.0,4.57,0.01,1.292,0.003
Sigma4,0.9,0.9,0.0,4.53,0.01,1.280,0.003
Sigma4,1.0,1.0,0.0,4.51,0.02,1.275,0.006
Sigma3(A),0.1,0.1,0.0,1.53,0.01,0.432,0.003
Sigma3(A),0.2,0.2,0.0,2.91,0.01,0.823,0.003
Sigma3(A),0.3,0.3,0.0,4.12,0.01,1.165,0.003
Sigma3(A),0.4,0.4,0.0,5.16,0.01,1.458,0.003
Sigma3(A),0.5,0.5,0.0,6.03,0.02,1.704,0.006
Sigma3(A),0.6,0.6,0.0,6.66,0.02,1.882,0.006
Sigma3(A),0.7,0.7,0.0,6.76,0.06,1.911,0.017
Sigma3(A),0.8,0.8,0.0,6.23,0.02,1.761,0.006
Sigma3(A),0.9,0.9,0.0,5.16,0.02,1.458,0.006
Sigma3(A),1.0,1.0,0.0,4.51,0.02,1.275,0.006
""" ),
    'nilsson1972_table2.csv' : ( '10.1103/PhysRevB.6.3777', (
        'G. Nilsson and G. Nelin, Phys. Rev. B 6 (1972) 3777' ), """\
# Nilsson and Nelin, Phys. Rev. B 6 (1972) 3777, Table II (p. 3781): other
# phonon frequencies of Si at 300 and 80K (units as in Table I, "..." where
# none is printed). The label of the last row is printed as "1".
branch,qx,qy,qz,nu300 (THz),err,Omega300,err,nu80 (THz),err,Omega80,err
Delta1,0.4,0.0,0.0,6.02,0.03,1.701,0.009,6.06,0.02,1.712,0.006
X3,1.0,0.0,0.0,...,...,...,...,4.56,0.02,1.288,0.006
X1,1.0,0.0,0.0,12.44,0.03,3.516,0.009,12.51,0.03,3.535,0.009
Lambda3(A),0.4,0.4,0.4,...,...,...,...,3.39,0.02,0.958,0.006
Lambda1(0),0.4,0.4,0.4,13.40,0.04,3.787,0.011,...,...,...,...
L3,0.5,0.5,0.5,...,...,...,...,3.43,0.02,0.969,0.006
Sigma3(0),0.6,0.6,0.0,11.92,0.03,3.369,0.009,...,...,...,...
Sigma2,0.5,0.5,0.0,14.39,0.05,4.067,0.014,...,...,...,...
1,0.7,0.4,0.0,5.09,0.05,1.439,0.014,...,...,...,...
""" ),
    'flubacher1959_appendix_si.csv' : ( '10.1080/14786435908233340', (
        'P. Flubacher, A. J. Leadbetter and J. A. Morrison, Phil. Mag. 4'
        ' (1959) 273' ), """\
# Flubacher, Leadbetter and Morrison, Phil. Mag. 4 (1959) 273, Appendix I
# (p. 293): measured heat capacity of pure Si, Cp in cal/(g atom K)
# (thermochemical calorie, 4.1840 J), against T (K), in the printed order
# (15.527 is printed before 15.302, 287.71 before 287.68). Results below
# 7.7K are not given (adsorption of exchange gas).
T,Cp
7.720,0.0008235
8.122,0.0009686
8.465,0.001090
9.001,0.001330
9.471,0.001541
9.941,0.001814
10.455,0.002133
10.894,0.002439
11.501,0.002889
11.908,0.003274
12.435,0.003671
12.592,0.003926
12.649,0.004151
12.927,0.004176
12.995,0.004283
13.032,0.004467
13.618,0.005165
14.590,0.006620
14.941,0.007559
15.527,0.008367
15.302,0.008035
15.420,0.008216
16.256,0.01004
16.505,0.01050
17.221,0.01262
17.529,0.01330
17.694,0.01380
18.489,0.01641
18.686,0.01737
19.543,0.02038
19.551,0.02058
19.606,0.02094
20.253,0.02416
21.967,0.03348
22.101,0.03465
22.959,0.04054
23.058,0.04111
25.17,0.05811
26.47,0.07150
28.48,0.09537
29.80,0.1121
31.62,0.1387
32.90,0.1594
34.67,0.1903
36.15,0.2175
37.75,0.2490
39.43,0.2841
40.88,0.3140
42.59,0.3519
43.96,0.3827
45.75,0.4249
46.92,0.4522
48.63,0.4957
49.80,0.5241
50.50,0.5380
51.96,0.5741
54.38,0.6315
55.43,0.6575
58.09,0.7271
59.01,0.7488
61.66,0.8136
62.71,0.8396
65.10,0.9001
66.27,0.9309
68.67,0.9852
69.74,1.008
72.16,1.069
73.32,1.101
75.57,1.152
76.82,1.180
80.40,1.269
83.95,1.359
86.29,1.413
89.73,1.502
93.20,1.579
96.71,1.662
100.07,1.740
101.46,1.772
103.46,1.819
106.87,1.902
110.15,1.977
113.53,2.054
117.02,2.137
120.39,2.214
123.85,2.293
124.65,2.311
128.05,2.388
131.42,2.463
134.75,2.537
138.00,2.603
141.16,2.677
144.42,2.744
147.78,2.815
151.05,2.879
154.26,2.944
157.51,3.010
159.72,3.052
160.81,3.076
162.97,3.116
166.35,3.178
169.87,3.243
173.16,3.300
176.39,3.358
179.72,3.423
183.00,3.470
184.61,3.492
186.40,3.526
188.08,3.550
189.94,3.582
191.49,3.607
193.25,3.631
194.86,3.655
196.69,3.684
198.18,3.707
200.08,3.738
201.45,3.760
203.42,3.787
204.95,3.804
206.71,3.827
208.67,3.862
210.03,3.877
212.34,3.921
213.38,3.924
216.88,3.970
220.56,4.017
224.19,4.063
227.78,4.107
231.26,4.149
231.33,4.147
234.77,4.186
238.24,4.230
241.68,4.264
245.09,4.309
248.64,4.338
252.36,4.379
256.03,4.418
259.68,4.460
263.29,4.489
266.88,4.521
270.43,4.558
273.77,4.582
277.38,4.621
280.85,4.646
283.36,4.652
284.30,4.680
287.71,4.696
287.68,4.712
291.08,4.735
292.90,4.733
294.69,4.767
295.52,4.770
296.63,4.770
296.73,4.764
298.41,4.785
300.33,4.790
300.45,4.796
""" ),
    'flubacher1959_table2_si.csv' : ( '10.1080/14786435908233340', (
        'P. Flubacher, A. J. Leadbetter and J. A. Morrison, Phil. Mag. 4'
        ' (1959) 273' ), """\
# Flubacher, Leadbetter and Morrison, Phil. Mag. 4 (1959) 273, Table 2
# (p. 279), silicon columns: smoothed Cp and Cp-Cv in cal/(g atom K) at
# rounded temperatures (K). Values in brackets are extrapolated.
T (K),Cp,Cp-Cv
2.5,(0.0000271),
5,(0.000219),
10,0.001845,
15,0.007300,
20,0.02265,
25,0.05702,
30,0.1149,
35,0.1962,
40,0.2957,
50,0.5272,
60,0.7725,
70,1.019,
80,1.261,
90,1.502,
100,1.739,
120,2.205,
140,2.650,
160,3.057,
180,3.420,0.001
200,3.735,0.001
220,4.009,0.001
240,4.246,0.002
260,4.455,0.002
280,4.638,0.003
300,4.796,0.004
""" ),
    'flubacher1959_table3_si.csv' : ( '10.1080/14786435908233340', (
        'P. Flubacher, A. J. Leadbetter and J. A. Morrison, Phil. Mag. 4'
        ' (1959) 273' ), """\
# Flubacher, Leadbetter and Morrison, Phil. Mag. 4 (1959) 273, Table 3
# (p. 284), silicon column: coefficients of the low temperature expansions
# of Cv (a T^3 + b T^5 + c T^7) and of the frequency spectrum, and the
# Debye temperatures at 0K.
quantity,units,Silicon
a,cal g atom^-1 deg^-4,1.73+-0.04x10^-6
b,cal g atom^-1 deg^-6,5+-5x10^-10
c,cal g atom^-1 deg^-8,6.0+-1.4x10^-12
alpha,sec^3,3.71+-0.08x10^-39
beta,sec^5,9+-9x10^-65
gamma,sec^7,4.4+-1.0x10^-89
Theta_0 (previous work),deg,658
Theta_0 (present work),deg,645+-5
Theta(elastic),deg,647.8
""" ),
    'flubacher1959_table5_si.csv' : ( '10.1080/14786435908233340', (
        'P. Flubacher, A. J. Leadbetter and J. A. Morrison, Phil. Mag. 4'
        ' (1959) 273' ), """\
# Flubacher, Leadbetter and Morrison, Phil. Mag. 4 (1959) 273, Table 5
# (p. 285), silicon row: entropy at 298.15K (from the measured Cp) and zero
# point energy.
material,S at 298.15 K (cal/g atom deg),Zero point energy (cal/g atom)
Silicon,4.497+-0.009,1435+-5
""" ),
}

def tables( p ):
    # Tables of publications, transcribed as printed (see the headers).
    for fn, ( doi, origin, text ) in TABLES.items():
        p.add( fn, origin = origin, url = f'https://doi.org/{doi}', doi = doi,
               terms = 'publication-values',
               note = 'values transcribed from the table' ).write_text( text )

EXFOR = [ '10943002', '10943003', '10943004', '13733004', '22007002',
          '22007003', '30528003', '30469002', '11145005', '11595002',
          '10779002', '41382007', '20857018' ]

# Fig. 1 of Kim et al. 2015 in the preprint of 8 October 2014 (OSTI
# 1185765, the submitted version): a vector graphic (the form XObject of the
# included file si_arcs), each curve a polyline with a dashed baseline.
KIM_URL = 'https://www.osti.gov/servlets/purl/1185765'
KIM_HEADER = """\
# Kim, Smith, Niedziela, Li, Abernathy and Fultz, Phys. Rev. B 91 (2015)
# 014307, https://doi.org/10.1103/PhysRevB.91.014307, Fig. 1, taken from the
# preprint of 8 October 2014 (p. 2, OSTI 1185765),
# {url}:
# phonon DOS of silicon powder (99.9999%) measured by inelastic neutron
# scattering (ARCS, incident energy 97.5 meV) at 100, 200 and 300K in a
# closed-cycle refrigerator and at 301, 600, 900 and 1000 to 1500K in a
# furnace, with background, multiple and multiphonon scattering removed and
# averaged over 10 1/Aa of momentum transfer (pp. 1 and 2), normalised to
# unity by the authors. The energy resolution is not given.
# Extracted by scripts/fetch.py from the vector graphics of the figure (all
# vertices of each curve: every 1 meV from 0 to 71 meV and one at 80 meV
# closing the zero tail), not by eye. Energy from the {nx} major ticks (0 to
# 80 meV, residuals at most {rx:.1g} meV), DOS from the {ny} major ticks (0 to
# 0.35 1/meV, residuals at most {ry:.1g} 1/meV), temperatures from the labels
# of the curves. The offset of each curve (its dashed baseline, 0.030 1/meV
# per curve) is removed, the values are not renormalised (trapezoid areas
# {amin:.3f} to {amax:.3f}).
# Columns: T_K (K), energy_meV (meV), dos_per_meV (1/meV).
T_K,energy_meV,dos_per_meV
"""

def pdf_objects( pdf ):
    # {number: bytes} of the objects of a PDF, those in object streams
    # included.
    import re
    objs = { int( m.group( 1 ) ) : m.group( 2 ) for m in re.finditer(
        rb'(\d+) 0 obj(.*?)endobj', pdf, re.S ) }
    for v in list( objs.values() ):
        if b'/ObjStm' in v[:300]:
            h, d = pdf_stream( v )
            n = int( re.search( rb'/N (\d+)', h ).group( 1 ) )
            first = int( re.search( rb'/First (\d+)', h ).group( 1 ) )
            nums = [ int( x ) for x in d[:first].split() ]
            offs = [ *nums[1::2], len( d ) - first ]
            for i in range( n ):
                objs[nums[2 * i]] = d[first + offs[i]:first + offs[i + 1]]
    return objs

def pdf_stream( obj ):
    # Dictionary and (inflated) stream of a PDF object.
    import re
    import zlib
    m = re.search( rb'stream\r?\n', obj )
    d = obj[m.end():]
    d = d[:d.rfind( b'endstream' )]
    if b'/FlateDecode' in obj[:m.start()]:
        d = zlib.decompress( d )
    return obj[:m.start()], d

def stroked_paths( content ):
    # Stroked polylines (line width, dashed, [(x, y)]) of a PDF content
    # stream, and the texts shown with Tj or TJ, in order. Only m, l and h
    # build the paths taken: those with curves (glyph outlines) are dropped,
    # and no cm applies between paths (checked).
    import re
    tok = re.compile( rb'\((?:\\.|[^\\)])*\)|\[|\]|/[^\s/\[\]()]+'
                      rb'|[-+]?(?:\d+\.?\d*|\.\d+)|[A-Za-z*\']+' )
    stack, paths, texts = [], [], []
    width, dashed, path, ok, arr = 1.0, False, [], True, None
    cms = 0
    for t in tok.findall( content ):
        if t == b'[':
            arr = []
        elif t == b']':
            stack.append( arr )
            arr = None
        elif arr is not None:
            arr.append( t )
        elif t[:1] in b'(/' or re.fullmatch( rb'[-+.\d]+', t ):
            stack.append( t )
        else:
            op, args, stack = t, stack, []
            if op == b'm':
                path.append( [ ( float( args[0] ), float( args[1] ) ) ] )
            elif op == b'l':
                path[-1].append( ( float( args[0] ), float( args[1] ) ) )
            elif op in ( b'c', b'v', b'y', b're' ):
                ok = False
            elif op == b'w':
                width = float( args[0] )
            elif op == b'd':
                dashed = bool( args[0] )
            elif op == b'cm':
                cms += 1
            elif op == b'BT':
                cms = 0
            elif op in ( b'S', b's' ):
                assert cms <= 1, 'transformed path'
                if ok:
                    paths += [ ( width, dashed, p ) for p in path ]
                path, ok = [], True
            elif op in ( b'f', b'F', b'f*', b'B', b'B*', b'b', b'b*', b'n' ):
                path, ok = [], True
            elif op in ( b'Tj', b'TJ' ):
                strs = args[0] if isinstance( args[0], list ) else args
                texts.append( b''.join( s[1:-1] for s in strs
                                        if s[:1] == b'(' ).decode() )
    return paths, texts

def kim_fig1():
    # Rows (T in K, energy in meV, DOS in 1/meV) of Fig. 1 of Kim et al.
    # 2015 from the vector graphics of the preprint, and the numbers of the
    # header.
    import re

    import numpy as np
    objs = pdf_objects( fetch.download( KIM_URL ) )
    fig = [ v for v in objs.values()
            if b'/PTEX.FileName (./si_arcs-eps-converted-to.pdf)' in v ]
    assert len( fig ) == 1
    paths, texts = stroked_paths( pdf_stream( fig[0] )[1] )
    # the curves (thick polylines), each followed by its dashed baseline
    i = [ k for k, ( w, d, p ) in enumerate( paths )
          if w == 40 and not d and len( p ) > 50 ]
    curves = [ paths[k][2] for k in i ]
    assert all( paths[k + 1][1] and len( paths[k + 1][2] ) == 2 for k in i )
    bases = [ paths[k + 1][2][0][1] for k in i ]
    # major ticks: 40 units long, from the bottom (energy) or left (DOS)
    # frame line
    x0, y0 = curves[0][0]
    def tick( p, dx, dy ):
        return len( p ) == 2 and np.allclose( np.subtract( p[1], p[0] ),
                                              ( dx, dy ) )
    xt = sorted( { p[0][0] for w, d, p in paths
                   if tick( p, 0, 40 ) and abs( p[0][1] - y0 ) < 1e-6 } )
    yt = sorted( { p[0][1] for w, d, p in paths
                   if tick( p, 40, 0 ) and abs( p[0][0] - x0 ) < 1e-6 } )
    assert len( xt ) == 9 and len( yt ) == 8, ( xt, yt )
    fx = np.polyfit( xt, np.arange( 0, 81, 10 ), 1 )
    fy = np.polyfit( yt, np.arange( 8 ) * 0.05, 1 )
    rx = np.abs( np.polyval( fx, xt ) - np.arange( 0, 81, 10 ) ).max()
    ry = np.abs( np.polyval( fy, yt ) - np.arange( 8 ) * 0.05 ).max()
    temps = [ int( m.group( 1 ) ) for t in texts
              if ( m := re.fullmatch( r'\s*(\d+)\s*K\s*', t ) ) ]
    assert len( curves ) == len( bases ) == len( temps ) == 12
    # the labels go upwards, as the curves and their baselines:
    assert all( abs( c[0][1] - b ) < 1e-6 for c, b in zip(
        curves, bases, strict = True ) ) and bases == sorted( bases )
    rows, areas = [], []
    for t, c, b in zip( temps, curves, bases, strict = True ):
        e = np.polyval( fx, [ x for x, _ in c ] )
        g = fy[0] * ( np.array( [ y for _, y in c ] ) - b )
        rows += [ ( t, ei, gi ) for ei, gi in zip( e, g, strict = True ) ]
        areas.append( np.trapezoid( g, e ) )
    return rows, { 'nx' : len( xt ), 'ny' : len( yt ), 'rx' : rx, 'ry' : ry,
                   'amin' : min( areas ), 'amax' : max( areas ) }

def digitised( p ):
    # Points extracted from the vector graphics of a figure (see the header
    # of the file).
    doi = '10.1103/PhysRevB.91.014307'
    rows, h = kim_fig1()
    p.add( 'kim2015_fig1.csv', origin = 'D. S. Kim, H. L. Smith, J. L.'
           ' Niedziela, C. W. Li, D. L. Abernathy and B. Fultz, Phys. Rev. B 91'
           ' (2015) 014307, preprint of 8 October 2014 (OSTI 1185765)',
           url = KIM_URL, doi = doi, terms = 'publication-values',
           note = 'points of Fig. 1, extracted from the vector graphics of'
           ' the preprint by scripts/fetch.py, see the header of the file'
           ).write_text( KIM_HEADER.format( url = KIM_URL, **h ) + ''.join(
               f'{t},{round( e, 3 ) + 0.0:.3f},{round( g, 6 ) + 0.0:.6f}\n'
               for t, e, g in rows ) )

def main():
    p = fetch.Provenance()
    # keep the entry of the note written by ncdataprep mpsearch:
    if 'materialsproject.md' in p.old:
        p.entries['materialsproject.md'] = p.old['materialsproject.md']
    fetch.upstream_ncmat( p, 'Si_sg227.ncmat' )
    fetch.cod_cif( p, 9008565, note = ( 'Wyckoff 1963 (AMCSD 0011243), cited '
                                        'by the data file, used' ) )
    fetch.mp_cif( p, 149, note = 'DFT' )
    fetch.phonondb( p, 149, '634c64a4-2849-47ae-9011-f53d1cf6bcac',
                    note = 'DFT (VASP, PBEsol), at its relaxed cell' )
    fetch.mp_force_constants( p, 149, note = ( 'DFT (VASP, pheasy), at its '
                                               'relaxed cell' ) )
    fetch.mp_born( p, 149 )
    fetch.janaf( p, 'Si-001', note = 'Cp and S of crystalline Si' )
    fetch.exfor( p, EXFOR )
    tables( p )
    digitised( p )
    p.write()

if __name__ == '__main__':
    main()
