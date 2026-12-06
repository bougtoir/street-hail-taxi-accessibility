%TITLE Search-space effects and external validation in street-hail relocation: evidence from Tokyo, New York City and Singapore

%ABSTRACT
Mobility decision-support tools rank the locations a traveler can reach and recommend the best one. Improvement in the tool's own score then arises partly from search: if an origin and \(k\) exchangeable candidates are compared, a candidate beats the origin with probability \(k/(k+1)\), whatever the score means. Using street-hail relocation, in which a traveler walks to a nearby street segment before hailing a taxi, we separate this search effect from information that survives into independently observed transport outcomes. A proxy for street-level taxi opportunity was built in Tokyo from public inputs and frozen before being applied in New York City and Singapore. In Tokyo, where no street-level outcome exists, the selector improved its own score for {{tokyo/by_radius/100/self_improve|pct0}}–{{tokyo/by_radius/500/self_improve|pct1}} of origins, close to the expectation computed from reconstructed candidate counts and to a permutation null. In New York City, selected segments had higher realized yellow-taxi pickup intensity (net improvement {{nyc/by_radius/100/net_improve|f2}}–{{nyc/by_radius/500/net_improve|f2}} across 100–500 m search radii); in Singapore, they had more observed vacant taxis (net improvement {{singapore/by_radius/100/net|f2}}–{{singapore/by_radius/500/net|f2}}). Random feasible choices and permuted scores searching the same reachable sets gave values near zero (one-sided permutation p = {{nyc/by_radius/100/perm_net_p|f3}} at every radius in both cities). External gains rose with search radius at diminishing rates while selected walking distances rose, and road hierarchy carried much of the signal. Self-improvement under the constructing score is an internal property of optimization, not evidence of transport usefulness. Independent outcomes, compared against search-matched nulls, test whether useful spatial information survives beyond the search effect.
%END

%KEYWORDS street-hail taxi; spatial search; external validation; walking distance; road hierarchy; null models; urban mobility

# 1 Introduction

Many tools that support everyday mobility decisions work by search. A traveler, operator or planner faces a set of locations that can be reached through the street network, a score ranks those locations, and the tool recommends the highest-ranked one. Taxi recommender systems suggest where drivers should cruise and where passengers should wait [@yuan2011; @tfinder; @powell2011], accessibility indices rank places by the opportunities reachable from them [@hansen1959; @geurs2004], and location models search a feasible set for the best site [@hakimi1964; @church1974; @murray2010]. What can be reached, and therefore what can be chosen, is defined geographically: by a distance or time threshold, by the density and hierarchy of the network, and by how access points are represented [@pereira2019; @lahoorpoor2020].

Once a score is optimized over a reachable set, improvement in that score is almost guaranteed: by order statistics, the maximum over several candidates usually beats the starting point [@david2003], whether or not the score reflects anything about mobility. The same structure is known as the optimizer's curse [@smith2006], the winner's curse [@capen1971; @thaler1988; @ioannidis2008], selection bias after model selection [@varma2006; @efron2011; @andrews2024] and circular analysis [@kriegeskorte2009]. In transport geography it means that searching farther, on a denser network or with a looser access rule, makes a recommendation look better under its own score whether or not it helps anyone travel.

Spatial results depend on zoning, scale and representation [@openshaw1984; @fotheringham1991; @kwan2012], on propagated data errors [@heuvelink1989; @devillers2010] and on analytic choices [@steegen2016; @simonsohn2020]. Spatial prediction models that look accurate under random validation often perform poorly against spatially independent data [@roberts2017; @meyer2021], and different mobility datasets can tell different stories about the same city [@zhang2018]. These literatures do not answer a practical question about spatial selectors for mobility: when a selector improves its own score, how much of the gain is information about transport opportunity and how much is the consequence of searching more reachable candidates?

This paper separates the two, using street-hail relocation: a traveler on a street segment can walk to another segment before hailing a taxi, and a constructed proxy recommends where to go. The reachable set is explicit, the cost of a larger search is walking distance, and taxi activity is strongly concentrated along particular streets and around activity centers [@liu2012; @liu2015; @yang2018]. The proxy was built in Tokyo, where no street-level taxi outcome was available, so Tokyo is the search-space and internal case. New York City provides independently recorded realized pickups, which combine demand, supply and matching. Singapore provides independently observed positions of vacant taxis, which reflect supply only. The cities are used as complementary urban transport outcomes rather than as nominal replications.

The paper makes four contributions. It shows how the size of the reachable set determines the apparent gain of a spatial selector, using candidate counts reconstructed from the Tokyo network. It tests the frozen selector against independent outcomes in two other cities, with comparators that search the same reachable sets. It shows how network representation and geographic feasibility, including walk-network attachment and barrier-aware access, change the candidate sets and the estimated effects. It describes how external gains and walking burden change with search radius, distinguishing the radius searched from the walking distance chosen.

# 2 Conceptual framework

## 2.1 Self-optimization within a reachable set

Let \(A(x)\) be a constructed score for location \(x\), let \(o\) be the origin and let \(C_r(o)\) be the set of feasible candidates reachable on the walk network within a distance \(r\). The selector chooses the location with the highest score among the origin and the reachable alternatives, and the self-improvement is the score gain of that choice:

[[EQ:selection]]

Suppose that \(C_r(o)\) contains \(k\) alternatives and that the \(k+1\) scores are exchangeable and continuous. Each location is then equally likely to hold the maximum, and the origin is beaten with probability

[[EQ:kk1]]

This is a standard order-statistics result, not a new theorem [@david2003]. It gives a reference that depends only on the size of the reachable set. With five alternatives the expected share of origins that self-improve is already 83%; with 50 it is 98%. Because \(k\) is set by the radius, the density of the street network and the rules that decide which segments are feasible, the reference is geographic: the same score searched over a dense central grid and over a sparse arterial network will show different self-improvement for reasons that have nothing to do with the score.

The expression is a zero-order reference, not a model of real candidate sets. Scores of nearby segments are spatially dependent, reachable sets overlap and vary in size, and ties occur. We use it to interpret the order of magnitude of self-improvement and rely for inference on permutation nulls, which keep the actual reachable sets and redistribute the scores [@besag1977; @manly2007; @wagner2015].

## 2.2 Evidence hierarchy for spatial selectors

We distinguish six levels of evidence (Figure 1). Level 0 is representational and computational correctness: the network, reachable sets and code implement what is described. Level 1 is self-optimization: the selector increases its own score. Level 2 compares that gain with a search-space null that keeps the search but removes the score's spatial meaning. Level 3 is internal structure: how components and specifications contribute to the score. Level 4 is independent outcome validation: chosen locations are better on a transport outcome that was not used to build, tune or select the score. Level 5 is operational or causal validity: following the recommendation improves real trips, for example by shortening waits.

[[FIG:fig1]]

Levels 1–3 use the score alone and cannot show that it is useful for travel. Level 4 requires an outcome independent of the score, a selector fixed before the outcome was examined, and nulls that search the same reachable sets. Level 5 requires interventions or behavioral data and is not addressed here. Validation research in other fields draws the same line between internal checks and external tests in new settings [@altman2000; @steyerberg2016; @wenger2012].

## 2.3 Search radius, walking distance and mobility cost

In relocation problems a larger search is bought with movement. A larger radius adds reachable candidates, which raises both the mechanical self-improvement and the chance of reaching a location that is better on an external outcome, and it raises the walking burden. The radius is a property of the search; the walking distance is a property of the choice, because a selector may stay or choose a nearby candidate even when farther ones are reachable. We therefore report external improvement against the walking distance actually selected and describe marginal changes between radii. How far people are willing to walk varies with trip purpose, built environment and person [@daniels2013; @wang2017; @willberg2023], so no single threshold is assumed.

With walking speed \(v\), a walk to candidate \(j\) is worthwhile if the expected reduction in waiting time exceeds \(d(o,j)/v\); waiting times were not observed, so this condition only frames the distance results. Walking toward the destination \(q\) may also not be a pure cost; the excess detour of candidate \(j\) is

[[EQ:detour]]

and a candidate on the way to the destination has \(D_j\) close to zero. The trip records used here contain the pickup location but not where a passenger started walking, so \(D_j\) could not be estimated.
