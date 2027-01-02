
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

"""Download the neutron files of ENDF/B-VIII.1 (344 MB, 1.3 GB unpacked) to
the build/ folder of the repository. With --sr88 only Sr88 from ENDF/B-VIII.0
(310 MB to download), for a figure of the note."""

import hashlib
import sys
import tarfile
import urllib.request
import zipfile

import endfres

URL = ( 'https://www.nndc.bnl.gov/endf-releases/releases/B-VIII.1/neutrons/'
        'neutrons-version.VIII.1.tar.gz' )
SHA256 = 'decff90016bfb5c25c8d4c7fb8d81f94ff2f104853165f0fe6a21bf61c4164e4'

SR88 = ( 'https://www.nndc.bnl.gov/endf-releases/releases/B-VIII.0/neutrons/'
         'ENDF-B-VIII.0_neutrons.zip' )
SR88_SHA256 = 'a1cced11710eb36690c5ad7b64d414465c5849f5428904049c864e9beca28894'

def download( url, sha256, path ):
    path.parent.mkdir( parents = True, exist_ok = True )
    if not path.exists():
        print( f'Downloading {url}' )
        tmp = path.with_suffix( '.part' )
        urllib.request.urlretrieve( url, tmp )
        tmp.rename( path )
    with path.open( 'rb' ) as fh:
        if hashlib.file_digest( fh, 'sha256' ).hexdigest() != sha256:
            raise SystemExit( f'Unexpected contents of {path}' )
    return path

def main():
    if '--sr88' in sys.argv:
        path = download( SR88, SR88_SHA256, endfres.workdir / 'b80.zip' )
        with zipfile.ZipFile( path ) as z:
            name = next( n for n in z.namelist()
                         if n.endswith( endfres.sr88_b80.name ) )
            endfres.sr88_b80.write_bytes( z.read( name ) )
        return
    tgz = download( URL, SHA256, endfres.workdir / 'neutrons.tar.gz' )
    endfres.endfdir.mkdir( parents = True, exist_ok = True )
    with tarfile.open( tgz ) as t:
        t.extractall( endfres.endfdir, filter = 'data' )
    print( f'{len(endfres.endf_files())} nuclides in {endfres.endfdir}' )

if __name__ == '__main__':
    main()
