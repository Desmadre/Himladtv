from __future__ import annotationsfrom typing import TYPE_CHECKINGif TYPE_CHECKING:
    from typing import *
    from sims.sim import Sim
    from sims.sim_info import SimInfofrom event_testing.resolver import SingleSimResolver, DoubleSimResolverfrom event_testing.tests import TunableTestSetfrom sims4.tuning.tunable import HasTunableSingletonFactory, AutoFactoryInit, TunableList, TunableTuple, Tunable, TunableInterval
class SimsPrioritySelection(HasTunableSingletonFactory, AutoFactoryInit):
    FACTORY_TUNABLES = {'maximum_sims_number': Tunable(description='\n            The number of sims that will be selected. \n            -1 being infinite\n            ', tunable_type=int, default=-1), 'criteria_list': TunableList(description='\n            Contain the tests that the sims need to validate to receive a score. The biggest the score, the more chance to sim to be selected\n            ', tunable=TunableTuple(tests=TunableTestSet(description='\n                    A set of tests. If the test pass, the sim will add the random value score\n                    Actor being the sim that is evaluated by the test\n                    Target being the current Active Sim\n                    '), random_score=TunableInterval(description='\n                    Value that will be added to the sim score, increasing his chance to be selected\n                    ', tunable_type=float, default_upper=1.0, default_lower=1.0))), 'remove_negative_score': Tunable(description='\n            Sim with negative score will be remove from selection\n            ', tunable_type=bool, default=False)}

    def order_sims_by_priority(self, sims:'List[Sim]', active_sim:'SimInfo') -> 'List[Sim]':
        active_sim_position = active_sim.get_sim_instance().transform.translation
        sims_scores = []
        for sim in sims:
            if not sim.is_sim:
                pass
            elif sim.sim_id == active_sim.sim_id:
                pass
            else:
                sim_score = self._compute_sim_score(active_sim, sim)
                if not sim_score >= 0:
                    if not self.remove_negative_score:
                        distance = (sim.transform.translation - active_sim_position).magnitude() + abs(sim.transform.translation.y - active_sim_position.y)
                        sims_scores.append((sim, sim_score, distance))
                distance = (sim.transform.translation - active_sim_position).magnitude() + abs(sim.transform.translation.y - active_sim_position.y)
                sims_scores.append((sim, sim_score, distance))
        sims_scores = sorted(sims_scores, key=lambda x: (x[1], -x[2]), reverse=True)
        ordered_sims = [x[0] for x in sims_scores]
        nb_sims = len(ordered_sims)
        max_available_sims = min(nb_sims, self.maximum_sims_number if self.maximum_sims_number >= 0 else nb_sims)
        return ordered_sims[0:max_available_sims]

    def _compute_sim_score(self, active_sim:'Sim', sim:'Sim') -> 'float':
        sim_resolver = None
        if active_sim is None:
            sim_resolver = SingleSimResolver(sim.sim_info)
        else:
            sim_resolver = DoubleSimResolver(sim.sim_info, active_sim.sim_info)
        score = 0.0
        for criteria in self.criteria_list:
            if criteria.tests.run_tests(sim_resolver):
                score += criteria.random_score.random_float()
        return score
