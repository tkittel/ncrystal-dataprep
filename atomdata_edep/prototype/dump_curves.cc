////////////////////////////////////////////////////////////////////////////////
//                                                                            //
//  This file is part of NCrystal (see https://mctools.github.io/ncrystal/)   //
//                                                                            //
//  Copyright 2015-2026 NCrystal developers                                   //
//                                                                            //
//  Licensed under the Apache License, Version 2.0 (the "License");           //
//  you may not use this file except in compliance with the License.          //
//  You may obtain a copy of the License at                                   //
//                                                                            //
//      http://www.apache.org/licenses/LICENSE-2.0                            //
//                                                                            //
//  Unless required by applicable law or agreed to in writing, software       //
//  distributed under the License is distributed on an "AS IS" BASIS,         //
//  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.  //
//  See the License for the specific language governing permissions and       //
//  limitations under the License.                                            //
//                                                                            //
////////////////////////////////////////////////////////////////////////////////
// Curves of elements, for scripts/check_prototype.py.
//
// Usage: dump_curves [upper|load] < input
//
// Input has lines with: Z, b (sqrt(barn)), incoherent and absorption cross
// sections (barn), temperature (K), upper end (eV), number of energies, and the
// energies. Output has three lines per energy: from ResonanceSums, from cubics
// between the energies of AtomTables, and from Element::direct. Each has values and
// slopes of absorption times sqrt(E), real and imaginary parts of b, and the
// coherent, incoherent, remaining, and total scattering cross sections. The number
// of energies in the table and the time to make it are written to stderr.
//
// With "upper", output has one line per energy instead, from the table which goes
// on above the upper end, for scripts/check_upper_end.py.
//
// With "load", input is pairs of Z and A, and output the time to read the data of
// each (ms), including the products of resonances.

#include "tables.hh"
#include <chrono>
#include <cstdio>
#include <iostream>

using namespace edep;

namespace {
  using Curve = VD Values::*;
  const Curve curves[] = { &Values::abs, &Values::re, &Values::im, &Values::coh, &Values::inc, &Values::rest, &Values::tot };

  Values interpolated( const AtomTables& t, double e )
  {
    const std::size_t j = std::upper_bound( t.E.begin(), t.E.end(), e ) - t.E.begin();
    const std::size_t i = std::min( j ? j - 1 : 0, t.E.size() - 2 );
    const double w = t.E[i+1] - t.E[i], u = ( e - t.E[i] )/w;
    Values v;
    for ( auto k : curves ) {
      double c[4];
      hermite( w, t.v[i].*k, t.v[i+1].*k, c );
      v.*k = { c[0] + u*( c[1] + u*( c[2] + u*c[3] ) ), ( c[1] + u*( 2*c[2] + 3*u*c[3] ) )/w };
    }
    return v;
  }

  void print( const Values& v )
  {
    for ( auto k : curves )
      std::printf( "%.12g %.12g ", ( v.*k ).v, ( v.*k ).d );
    std::printf( "\n" );
  }
}

int main( int argc, char** argv )
{
  auto now = []
  {
    return std::chrono::duration<double,std::milli>( std::chrono::steady_clock::now().time_since_epoch() ).count();
  };
  const std::string mode = argc > 1 ? argv[1] : "";
  unsigned Z;
  if ( mode == "load" ) {
    for ( unsigned A; std::cin >> Z >> A; ) {
      const double t0 = now();
      Nuclide::load( Z, A );
      std::printf( "%.4g\n", now() - t0 );
    }
    return 0;
  }
  Reference r;
  double t, emax;
  std::size_t n;
  while ( std::cin >> Z >> r.b >> r.inc >> r.abs >> t >> emax >> n ) {
    VectD en( n );
    for ( auto& x : en )
      std::cin >> x;
    if ( mode == "upper" ) {
      const Element el( Z, 0, r );
      AtomTables tab( el, t, emax, UpperEnd::start( emax ) );
      UpperEnd( el, t, emax ).apply( tab );
      for ( double e : en )
        print( interpolated( tab, e ) );
      continue;
    }
    Element( Z, 0, r ); // reads files
    double time = 1e9;
    std::size_t npoints = 0;
    for ( int rep = 0; rep < 5; ++rep ) {
      const double t0 = now();
      npoints = AtomTables( Element( Z, 0, r ), t, emax, emax ).E.size();
      time = std::min( time, now() - t0 );
    }
    const Element el( Z, 0, r );
    const ResonanceSums sums( el, t, emax );
    const AtomTables tab( el, t, emax, emax );
    for ( double e : en ) {
      ResonanceSums::Sums s;
      sums( e, s );
      print( el.adjusted( s.v[0], s.v[1], s.v[2], s.v[3], s.rest, e ) );
      print( interpolated( tab, e ) );
      print( el.direct( t, e ) );
    }
    std::fprintf( stderr, "%u %zu %zu %.4g\n", Z, el.nPoles(), npoints, time );
  }
}
