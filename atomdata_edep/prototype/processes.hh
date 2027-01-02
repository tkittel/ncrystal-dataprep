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
#ifndef edep_processes_hh
#define edep_processes_hh

// NCrystal processes with energy dependent scattering lengths. The cross
// section of each is by definition the one in its table, so the table and the
// process always agree exactly.

#include "cubics.hh"
#include "NCrystal/interfaces/NCProcImpl.hh"

namespace edep {

  namespace PI = NCrystal::ProcImpl;

  // Like sumOfProducts, but tables of Bragg diffraction can have very many
  // energies, so the others are added up first. Where factors are constant,
  // the function of NCrystal is used.
  IsoXSTable sumOfProcesses( std::vector<std::pair<const IsoXSTable*,const Cubics*>>, double reltol,
                             double elow = 0.0 );

  // Sum of processes, where the cross section of each is multiplied by a function
  // of energy, optionally with an additional cross section from a second
  // process and function. What happens in a scattering is decided by the first.
  // Products are only calculated for the table of the sum. If the process of
  // NCrystal without resonances (and its components) is given, it is used for
  // everything at the energies where all functions still have their constant values,
  // if this is so up to more than 5 eV.
  class ScaledSum final : public PI::ScatterIsotropicMat {
  public:
    struct Term {
      std::shared_ptr<const PI::Process> proc;
      Cubics factor;
      std::shared_ptr<const PI::Process> other; // can be null
      Cubics otherfactor;
      double size = 0.0;
    };
    using Components = std::vector<std::pair<double,PI::ProcPtr>>;
    ScaledSum( std::vector<Term>, double reltol, std::shared_ptr<const PI::Process> orig = nullptr,
               const Components& origcomponents = {} );
    const char* name() const noexcept override { return "ScaledSum"; }
    NCrystal::EnergyDomain domain() const noexcept override
    {
      return { NCrystal::NeutronEnergy{ 0.0 }, NCrystal::NeutronEnergy{ NCrystal::kInfinity } };
    }
    NCrystal::CrossSect crossSectionIsotropic( NCrystal::CachePtr&, NCrystal::NeutronEnergy e ) const override
    {
      return NCrystal::CrossSect{ m_xs.eval( e.dbl() ) };
    }
    NCrystal::ScatterOutcomeIsotropic
    sampleScatterIsotropic( NCrystal::CachePtr&, NCrystal::RNG&, NCrystal::NeutronEnergy ) const override;
    NCrystal::Optional<IsoXSTable> createIsoXSTable() const override { return cloneIsoXSTable( m_xs.table() ); }
  private:
    std::vector<Term> m_terms; // largest first
    std::shared_ptr<const PI::Process> m_orig;
    double m_elow; // m_orig is used below
    NCrystal::IsoXSEvaluator m_xs;
  };

  // Powder diffraction where |F|^2 of each plane is a sum of terms, each a
  // number of the plane times a function of energy, given as one table of
  // e*xs = constant between the Bragg edges (cf. PowderBragg) per term. The
  // functions must have the same energies, or be constant.
  class BraggSum final : public PI::ScatterIsotropicMat {
  public:
    BraggSum( const std::vector<IsoXSTable>& tables, const std::vector<Cubics>& factors );
    const char* name() const noexcept override { return "BraggSum"; }
    NCrystal::EnergyDomain domain() const noexcept override
    {
      return { NCrystal::NeutronEnergy{ m_edges.front() }, NCrystal::NeutronEnergy{ NCrystal::kInfinity } };
    }
    NCrystal::CrossSect crossSectionIsotropic( NCrystal::CachePtr&, NCrystal::NeutronEnergy e ) const override
    {
      return NCrystal::CrossSect{ m_xs.eval( e.dbl() ) };
    }
    NCrystal::ScatterOutcomeIsotropic
    sampleScatterIsotropic( NCrystal::CachePtr&, NCrystal::RNG&, NCrystal::NeutronEnergy ) const override;
    NCrystal::Optional<IsoXSTable> createIsoXSTable() const override { return cloneIsoXSTable( m_xs.table() ); }
    std::size_t nEdges() const { return m_edges.size(); }
    std::size_t nTerms() const { return m_nterms; }
  private:
    IsoXSTable makeTable() const;
    std::size_t m_nterms;
    VectD m_edges, m_sums; // sums over planes: m_nterms numbers per edge
    VectD m_fe, m_fc, m_fbelow, m_fabove; // factors: 4*m_nterms numbers per interval
    NCrystal::LogGuideTable m_guide;
    NCrystal::IsoXSEvaluator m_xs;
  };
}

#endif
