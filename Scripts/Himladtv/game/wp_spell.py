import sims4.commandsfrom sims4.resources import Typesfrom server_commands.argument_helpers import OptionalSimInfoParam, get_optional_target, TunableInstanceParam
@sims4.commands.Command('wp.spell', command_type=sims4.commands.CommandType.Live)
def Wipeexpress_unlock_spell(spell_type:TunableInstanceParam(sims4.resources.Types.SPELL), opt_target:OptionalSimInfoParam=None, _connection=None):
    target = get_optional_target(opt_target, _connection, target_type=OptionalSimInfoParam)
    if target is None:
        return False
    unlock_tracker = target.unlock_tracker
    if unlock_tracker is None:
        return False
    unlock_tracker.add_unlock(spell_type, None, mark_as_new=True)
