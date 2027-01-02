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
// Cost of separate structure factors for groups of elements in the list of planes,
// as needed for Bragg diffraction in compounds with a resonant element.
//
// Usage: plane_sums
//
// The loops are like those of NCrystal (NCFillHKL_FMA.hh): phases move one step
// along l and are summed per kind of atom. With groups, |F|^2 is needed for each
// group and each pair of them, instead of one number.

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <random>
#include <vector>

#if defined( __x86_64__ ) && defined( __GNUC__ )
#  define DISPATCH __attribute__((target_clones("default","fma")))
#else
#  define DISPATCH
#endif

namespace {
  double now()
  {
    return std::chrono::duration<double,std::nano>( std::chrono::steady_clock::now().time_since_epoch() ).count();
  }

  // Adds |F|^2 of all, and for ngroups>1 also the terms of the pairs to out.
  template<unsigned ngroups>
  DISPATCH double plane( std::vector<double>& phre, std::vector<double>& phim, const std::vector<double>& stepc,
                         const std::vector<double>& steps, const std::vector<double>& factors,
                         const std::vector<unsigned>& npos, const std::vector<unsigned>& group, double* out )
  {
    const std::size_t n = phre.size();
    double *a = phre.data(), *b = phim.data();
    const double *c = stepc.data(), *s = steps.data();
    for ( std::size_t j = 0; j < n; ++j ) {
      const double re = a[j], im = b[j];
      a[j] = std::fma( re, c[j], -( im*s[j] ) );
      b[j] = std::fma( re, s[j], im*c[j] );
    }
    double re[ngroups] = {}, im[ngroups] = {};
    for ( std::size_t i = 0; i < npos.size(); ++i ) {
      double cs = 0.0, ss = 0.0;
      for ( unsigned j = 0; j < npos[i]; ++j ) {
        cs += a[j];
        ss += b[j];
      }
      a += npos[i];
      b += npos[i];
      const unsigned g = ngroups > 1 ? group[i] : 0;
      re[g] = std::fma( factors[i], cs, re[g] );
      im[g] = std::fma( factors[i], ss, im[g] );
    }
    double r = 0.0, i = 0.0;
    for ( unsigned g = 0; g < ngroups; ++g ) {
      r += re[g];
      i += im[g];
      for ( unsigned h = g; h < ngroups && ngroups > 1; ++h )
        *(out++) = std::fma( re[g], re[h], im[g]*im[h] );
    }
    return std::fma( r, r, i*i );
  }
}

int main()
{
  struct Case { const char* name; std::vector<unsigned> npos, group; };
  const std::vector<Case> cases = {
    { "UO2 (U4 O8)", { 4, 8 }, { 0, 1 } },
    { "HfO2 (Hf4 O4 O4)", { 4, 4, 4 }, { 0, 1, 1 } },
    { "Dy2O3 (Dy8 Dy24 O48)", { 8, 24, 48 }, { 0, 0, 1 } },
    { "Lu2SiO5 (Lu8 Lu8 Si8 O8x5)", { 8, 8, 8, 8, 8, 8, 8, 8 }, { 0, 0, 1, 1, 1, 1, 1, 1 } }
  };
  std::mt19937 rng( 1 );
  std::uniform_real_distribution<double> uniform;
  std::printf( "Time per plane (ns) for one structure factor, and for two groups of elements:\n\n" );
  for ( auto& c : cases ) {
    std::vector<double> a, b, stepc, steps, f;
    for ( auto n : c.npos ) {
      f.push_back( uniform( rng ) );
      for ( unsigned j = 0; j < n; ++j ) {
        const double x = 6.283*uniform( rng ), y = 6.283*uniform( rng );
        a.push_back( std::cos( x ) );
        b.push_back( std::sin( x ) );
        stepc.push_back( std::cos( y ) );
        steps.push_back( std::sin( y ) );
      }
    }
    const int n = 100000;
    constexpr unsigned nterms = 3;
    std::vector<double> store( nterms*n );
    double t1 = 1e9, t2 = 1e9, sum = 0.0;
    for ( int rep = 0; rep < 9; ++rep ) {
      double t = now();
      for ( int i = 0; i < n; ++i )
        store[i] = plane<1>( a, b, stepc, steps, f, c.npos, c.group, nullptr );
      t1 = std::min( t1, ( now() - t )/n );
      t = now();
      for ( int i = 0; i < n; ++i )
        sum += plane<2>( a, b, stepc, steps, f, c.npos, c.group, &store[nterms*i] );
      t2 = std::min( t2, ( now() - t )/n );
    }
    std::printf( "%-28s %6.1f %6.1f   extra for 80000 planes: %.1f ms\n", c.name, t1, t2, ( t2 - t1 )*0.08 );
    if ( !std::isfinite( sum + store[0] ) )
      return 1;
  }
  return 0;
}
