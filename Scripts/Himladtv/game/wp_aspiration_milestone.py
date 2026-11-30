import sims4.commandsfrom server_commands.argument_helpers import OptionalTargetParam, get_optional_target, get_tunable_instance, OptionalSimInfoParamfrom protocolbuffers.DistributorOps_pb2 import SetWhimBucks
@sims4.commands.Command('wp.aspiration.milestone', command_type=sims4.commands.CommandType.Live)
def complete_current_milestone(opt_sim:OptionalTargetParam=None, _connection=None):
    sim = get_optional_target(opt_sim, _connection)
    if sim is not None:
        track_id = sim.sim_info.primary_aspiration.guid64 if sim.sim_info.primary_aspiration is not None else 0
        if track_id == 0:
            sims4.commands.output("{} doesn't have a primary aspiration.".format(sim), _connection)
            return
        track = get_tunable_instance(sims4.resources.Types.ASPIRATION_TRACK, track_id)
        for (_, track_aspriation) in track.get_aspirations():
            if not sim.sim_info.aspiration_tracker.milestone_completed(track_aspriation):
                for objective_type in track_aspriation.objectives:
                    if not sim.sim_info.aspiration_tracker.objective_completed(objective_type):
                        sim.sim_info.aspiration_tracker.complete_objective(objective_type, track_aspriation)
                sim.sim_info.aspiration_tracker.complete_milestone(track_aspriation, sim.sim_info)
                sims4.commands.output('Complete {} on {}'.format(track_aspriation, sim), _connection)
                sim.sim_info.aspiration_tracker.send_if_dirty()
                return
        sims4.commands.output('{} has completed all milestones in {}.'.format(sim, track), _connection)

@sims4.commands.Command('htv.gspoint', command_type=sims4.commands.CommandType.Live)
def give_satisfaction_points(satisfaction_points:int=0, opt_sim:OptionalSimInfoParam=None, _connection=None):
    sim_info = get_optional_target(opt_sim, target_type=OptionalSimInfoParam, _connection=_connection)
    if sim_info is not None:
        sim_info.add_whim_bucks(satisfaction_points, SetWhimBucks.COMMAND)
        return True
    return False
