import interactions.utils.deathimport servicesimport sims4.commandsimport sims.sim_spawnerimport re
@sims4.commands.Command('wp.summon', command_type=sims4.commands.CommandType.Live)
def SummonGhosts(*args, _connection=None):
    output = sims4.commands.CheatOutput(_connection)
    GhostsCount = 0
    for SimInfo in services.sim_info_manager().get_all():
        if SimInfo.first_name is not None and (len(SimInfo.first_name) > 0 and SimInfo.last_name is not None) and len(SimInfo.last_name) > 0:
            trait_tracker = SimInfo.trait_tracker
            if trait_tracker is not None:
                for trait in trait_tracker.equipped_traits:
                    if re.search('ghost_', trait.__name__, re.IGNORECASE) is not None and GhostsCount <= 5:
                        output('Summoning {} {}'.format(SimInfo.first_name, SimInfo.last_name))
                        sims.sim_spawner.SimSpawner.load_sim(SimInfo.sim_id)
                        GhostsCount += 1
    output('Done, summoned {} ghosts'.format(GhostsCount))
    return True

@sims4.commands.Command('htv.death', command_type=sims4.commands.CommandType.Live)
def death_toggle(enabled:bool=None, _connection=None):
    output = sims4.commands.CheatOutput(_connection)
    interactions.utils.death.toggle_death(enabled=enabled)
    output('Toggling death, Enabled: {}'.format(interactions.utils.death._is_death_enabled))
