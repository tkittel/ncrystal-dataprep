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
#include "processes.hh"
#include "NCrystal/internal/utils/NCSpan.hh"
#include <algorithm>

using namespace edep;
namespace NC = NCrystal;

namespace {
  struct SumCache final : public NC::CacheBase {
    std::vector<NC::CachePtr> c;
    void invalidateCache() override { for ( auto& x : c ) if ( x ) x->invalidateCache(); }
  };
  double partXS( const PI::Process& p, NC::CachePtr& c, NC::NeutronEnergy e )
  {
    return p.domain().contains( e ) ? p.crossSectionIsotropic( c, e ).dbl() : 0.0;
  }
}

IsoXSTable edep::sumOfProcesses( std::vector<std::pair<const IsoXSTable*,const Cubics*>> in, double reltol, double elow )
{
  auto merged = []( const std::vector<std::pair<const IsoXSTable*,const Cubics*>>& v )
  {
    std::vector<std::pair<double,const IsoXSTable*>> scaled;
    for ( auto& x : v )
      scaled.emplace_back( x.second->below, x.first );
    return NC::mergeIsoXSTables( scaled );
  };
  auto constant = []( const auto& x ) { return x.second->isConstant(); };
  if ( std::all_of( in.begin(), in.end(), constant ) )
    return merged( in );
  std::sort( in.begin(), in.end(), []( const auto& a, const auto& b ) { return a.first->E.size() < b.first->E.size(); } );
  if ( in.size() < 3 || in.back().first->E.size() < 2000 )
    return sumOfProducts( in, reltol, elow );
  const auto largest = in.back();
  in.pop_back();
  const IsoXSTable others = sumOfProducts( in, reltol, elow );
  const Cubics unity = Cubics::constant( 1.0 );
  if ( constant( largest ) && !( elow > 0.0 ) )
    return merged( { { &others, &unity }, largest } );
  return sumOfProducts( { { &others, &unity }, largest }, reltol, elow );
}

ScaledSum::ScaledSum( std::vector<Term> terms, double reltol, std::shared_ptr<const PI::Process> orig,
                      const Components& origcomponents )
  : m_terms( std::move( terms ) ),
    m_orig( std::move( orig ) ),
    m_elow( [&]
    {
      if ( !m_orig )
        return 0.0;
      double e = NC::kInfinity;
      for ( auto& t : m_terms )
        for ( auto f : { &t.factor, &t.otherfactor } )
          if ( !f->isConstant() )
            e = std::min( e, f->E.front() );
      // Not worth it for a small part of the energies
      return e < NC::kInfinity && e > 5.0 ? e : 0.0;
    }() ),
    m_xs( [&]
    {
      for ( auto& t : m_terms ) {
        NC::CachePtr c;
        double e = std::max( 1e-4, m_elow );
        for ( int i = 0; i < 11; ++i, e *= 3.0 )
          t.size += partXS( *t.proc, c, NC::NeutronEnergy{ e } )*t.factor( e );
      }
      std::sort( m_terms.begin(), m_terms.end(), []( const Term& a, const Term& b ) { return a.size > b.size; } );
      // Tables of large crystals are copied as few times as possible
      std::vector<IsoXSTable> origtab, tab;
      std::vector<std::pair<double,const IsoXSTable*>> origin;
      origtab.reserve( origcomponents.size() );
      for ( std::size_t i = 0; m_elow > 0.0 && i < origcomponents.size(); ++i ) {
        auto& c = origcomponents[i];
        origtab.push_back( std::move( c.second->createIsoXSTable().value() ) );
        origin.emplace_back( c.first, &origtab.back() );
      }
      tab.reserve( 2*m_terms.size() );
      auto table = [&]( const PI::Process& p )
      {
        for ( std::size_t i = 0; i < origtab.size(); ++i )
          if ( origcomponents[i].second.get() == &p )
            return &origtab[i];
        tab.push_back( std::move( p.createIsoXSTable().value() ) );
        return &tab.back();
      };
      std::vector<std::pair<const IsoXSTable*,const Cubics*>> in;
      for ( auto& t : m_terms ) {
        in.emplace_back( table( *t.proc ), &t.factor );
        if ( t.other )
          in.emplace_back( table( *t.other ), &t.otherfactor );
      }
      auto sum = sumOfProcesses( in, reltol, m_elow );
      if ( !( m_elow > 0.0 ) )
        return sum;
      return joined( NC::mergeIsoXSTables( origin ), sum );
    }() )
{
}

NC::ScatterOutcomeIsotropic ScaledSum::sampleScatterIsotropic( NC::CachePtr& cp, NC::RNG& rng, NC::NeutronEnergy ekin ) const
{
  const std::size_t n = m_terms.size();
  auto& cache = accessCache<SumCache>( cp );
  if ( cache.c.size() != 2*n+1 )
    cache.c.resize( 2*n+1 );
  if ( ekin.dbl() < m_elow )
    return m_orig->sampleScatterIsotropic( cache.c[2*n], rng, ekin );
  const double target = rng.generate()*m_xs.eval( ekin.dbl() );
  double sum = 0.0;
  std::size_t k = 0;
  for ( ; k + 1 < n; ++k ) {
    const auto& t = m_terms[k];
    sum += partXS( *t.proc, cache.c[2*k], ekin )*t.factor( ekin.dbl() );
    if ( t.other )
      sum += partXS( *t.other, cache.c[2*k+1], ekin )*t.otherfactor( ekin.dbl() );
    if ( target < sum )
      break;
  }
  return m_terms[k].proc->sampleScatterIsotropic( cache.c[2*k], rng, ekin );
}

BraggSum::BraggSum( const std::vector<IsoXSTable>& tables, const std::vector<Cubics>& factors )
  : m_nterms( tables.size() ),
    m_xs( [&]
    {
      const std::size_t n = m_nterms;
      VectD tmp;
      for ( auto& t : tables )
        if ( m_edges.empty() ) {
          m_edges = t.E;
        } else if ( m_edges != t.E ) {
          tmp.clear();
          std::set_union( m_edges.begin(), m_edges.end(), t.E.begin(), t.E.end(), std::back_inserter( tmp ) );
          m_edges.swap( tmp );
        }
      m_sums.resize( n*m_edges.size() );
      for ( std::size_t k = 0; k < n; ++k ) {
        const auto& t = tables[k];
        std::size_t j = 0; // edges of t up to the present one
        for ( std::size_t i = 0; i < m_edges.size(); ++i ) {
          while ( j < t.E.size() && t.E[j] <= m_edges[i] )
            ++j;
          m_sums[n*i+k] = j == 0 ? 0.0 : j == t.E.size() ? t.tail[2] : t.p.empty() ? 0.0 : t.p[4*j-4];
        }
      }
      for ( auto& f : factors ) {
        m_fbelow.push_back( f.below );
        m_fabove.push_back( f.above );
        if ( !f.isConstant() )
          m_fe = f.E;
      }
      if ( m_fe.empty() )
        m_fe = { 1.0, 2.0 };
      m_fc.resize( 4*n*( m_fe.size() - 1 ) );
      for ( std::size_t k = 0; k < n; ++k )
        for ( std::size_t i = 0; i + 1 < m_fe.size(); ++i )
          for ( int l = 0; l < 4; ++l )
            m_fc[4*(n*i+k)+l] = factors[k].isConstant() ? ( l ? 0.0 : factors[k].below ) : factors[k].c[4*i+l];
      m_guide = NC::LogGuideTable( m_fe.data(), m_fe.size() );
      return makeTable();
    }() )
{
}

IsoXSTable BraggSum::makeTable() const
{
  // Constants times cubics, so exact. All energies are edges, or energies of
  // the factors above the first edge. Only where the sum of the terms is
  // almost zero might it be negative, so it is limited there.
  const std::size_t n = m_nterms, ne = m_edges.size(), nf = m_fe.size();
  IsoXSTable t;
  t.E.reserve( ne + nf );
  t.p.reserve( 4*( ne + nf ) );
  std::size_t i = 0, j = std::upper_bound( m_fe.begin(), m_fe.end(), m_edges.front() ) - m_fe.begin();
  double lo = m_edges.front();
  while ( i + 1 < ne || j < nf ) {
    const double hi = std::min( i + 1 < ne ? m_edges[i+1] : NC::kInfinity, j < nf ? m_fe[j] : NC::kInfinity );
    double P[4] = { 0 };
    const double* s = &m_sums[n*i];
    if ( j == 0 || j == nf ) {
      for ( std::size_t k = 0; k < n; ++k )
        P[0] += s[k]*( j ? m_fabove : m_fbelow )[k];
    } else {
      double c[4] = { 0 };
      const double* f = &m_fc[4*n*(j-1)];
      for ( std::size_t k = 0; k < n; ++k )
        for ( int l = 0; l < 4; ++l )
          c[l] += s[k]*f[4*k+l];
      const double w = m_fe[j] - m_fe[j-1], a = ( lo - m_fe[j-1] )/w, b = ( hi - lo )/w;
      P[0] = c[0] + a*( c[1] + a*( c[2] + a*c[3] ) );
      P[1] = b*( c[1] + a*( 2*c[2] + 3*a*c[3] ) );
      P[2] = b*b*( c[2] + 3*a*c[3] );
      P[3] = b*b*b*c[3];
      if ( std::min( { P[0], P[0] + P[1]/3, P[0] + ( 2*P[1] + P[2] )/3, P[0] + P[1] + P[2] + P[3] } ) < 0.0 ) {
        const double v0 = std::max( 0.0, P[0] ), v1 = std::max( 0.0, P[0] + P[1] + P[2] + P[3] );
        const double d0 = std::max( P[1], -3*v0 ), d1 = std::min( P[1] + 2*P[2] + 3*P[3], 3*v1 );
        P[0] = v0;
        P[1] = d0;
        P[2] = 3*( v1 - v0 ) - 2*d0 - d1;
        P[3] = d0 + d1 - 2*( v1 - v0 );
      }
    }
    t.E.push_back( lo );
    t.p.insert( t.p.end(), P, P + 4 );
    i += i + 1 < ne && m_edges[i+1] == hi;
    j += j < nf && m_fe[j] == hi;
    lo = hi;
  }
  t.E.push_back( lo );
  for ( std::size_t k = 0; k < n; ++k )
    t.tail[2] += m_sums[n*(ne-1)+k]*m_fabove[k];
  return t;
}

NC::ScatterOutcomeIsotropic BraggSum::sampleScatterIsotropic( NC::CachePtr&, NC::RNG& rng, NC::NeutronEnergy ekin ) const
{
  const double e = ekin.dbl();
  if ( !( e >= m_edges.front() ) )
    return { ekin, NC::CosineScatAngle{ 1.0 } };
  const std::size_t n = m_nterms;
  NC::SmallVector<double,10> f;
  if ( e < m_fe.front() || !( e < m_fe.back() ) ) {
    for ( auto x : ( e < m_fe.front() ? m_fbelow : m_fabove ) )
      f.push_back( x );
  } else {
    const std::size_t i = m_guide.upperBoundIdxScan( m_fe.data(), m_fe.size(), e ) - 1;
    const double u = ( e - m_fe[i] )/( m_fe[i+1] - m_fe[i] );
    const double* c = &m_fc[4*n*i];
    for ( std::size_t k = 0; k < n; ++k, c += 4 )
      f.push_back( c[0] + u*( c[1] + u*( c[2] + u*c[3] ) ) );
  }
  auto sum = [&]( std::size_t i )
  {
    double s = 0.0;
    for ( std::size_t k = 0; k < n; ++k )
      s += f[k]*m_sums[n*i+k];
    return s;
  };
  // Sums only increase, apart from the precision of the factors
  std::size_t hi = NC::fastUpperBoundIdx( m_edges.data(), m_edges.size(), e ) - 1, lo = 0;
  const double target = rng.generate()*sum( hi );
  while ( lo < hi ) {
    const std::size_t mid = ( lo + hi )/2;
    if ( sum( mid ) < target )
      lo = mid + 1;
    else
      hi = mid;
  }
  return { ekin, NC::CosineScatAngle{ NC::ncclamp( 1.0 - 2.0*m_edges[lo]/e, -1.0, 1.0 ) } };
}
