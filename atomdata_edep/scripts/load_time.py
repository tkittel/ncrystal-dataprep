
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
"""Extra loading time in NCrystal itself, for the materials of the standard
library: effective temperatures (part of the Info object) and absorption.

Usage: load_time.py <without resonances> <with resonances>

Both are prototype/load_time.cc, compiled with the two versions of NCrystal.
They run at the same time, so that other work on the computer affects both.
"""

import statistics
import subprocess
import sys

def start(program):
    return subprocess.Popen([program], stdout=subprocess.PIPE, text=True)


def times(process):
    res = {}
    for line in process.communicate()[0].splitlines():
        name, *values = line.split()
        res[name] = [float(v) for v in values]
    return res


def show(title, values, unit):
    v = sorted(values)
    print(f'{title:<38}{statistics.median(v):8.2f}'
          f'{v[int(0.9 * len(v))]:8.2f}{v[-1]:8.2f} {unit}')


def main():
    processes = [start(p) for p in sys.argv[1:3]]
    before, after = [times(p) for p in processes]
    # Gases load in less than 1 ms, and are listed separately:
    gases = [n for n in before if sum(before[n]) < 1.0]
    solids = [n for n in before if n not in gases]
    extra = {n: [a - b for a, b in zip(after[n], before[n],
                                            strict=True)] for n in before}
    both = {n: extra[n][0] + extra[n][1] for n in before}
    total = {n: sum(before[n]) for n in before}
    print(f'Extra loading time of {len(solids)} solids and liquids\n')
    print(f'{"":<38}{"median":>8}{"90%":>8}{"largest":>8}')
    show('Effective temperatures', [extra[n][0] for n in solids], 'ms')
    show('Absorption', [extra[n][1] for n in solids], 'ms')
    show('Both', [both[n] for n in solids], 'ms')
    show('Both, relative to loading everything',
         [100 * both[n] / total[n] for n in solids], '%')
    show('(Loading everything, no resonances)',
         [total[n] for n in solids], 'ms')
    print('\nLargest (ms):')
    for n in sorted(solids, key=both.get)[:-9:-1]:
        print(f'  {n:<46}{extra[n][0]:8.2f}{extra[n][1]:8.2f}')
    print('\nGases (ms):')
    for n in gases:
        print(f'  {n:<46}{extra[n][0]:8.2f}{extra[n][1]:8.2f}')


if __name__ == '__main__':
    main()
