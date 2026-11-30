import servicesimport sims4.commandsimport sims4.loglogger = sims4.log.Logger('FestivalNotificationsOptionsCommands', default_owner='pmatuck')
@sims4.commands.Command('festival_notification_options.sync_option', command_type=sims4.commands.CommandType.Live)
def festival_notification_options_sync_blacklist(disabled_option_key, is_checkbox_enabled, _connection=None):
    service = services.festival_notification_options_service()
    if service is None:
        logger.error('Festival Notification Options service is not available.')
        return False
    service.sync_option(disabled_option_key, is_checkbox_enabled)
    return True
