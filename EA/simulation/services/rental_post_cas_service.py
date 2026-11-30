import servicesimport sims4from business.business_enums import BusinessTypefrom sims4.service_manager import Servicelogger = sims4.log.Logger('Rental Post CAS Service')
class RentalPostCasService(Service):

    def __init__(self):
        super().__init__()
        self._pending = set()

    def defer_fix(self, household_id, zone_id):
        if household_id and zone_id:
            self._pending.add((household_id, zone_id))

    def on_all_households_and_sim_infos_loaded(self, client):
        if not self._pending:
            return
        current_zone_id = services.current_zone_id()
        if not current_zone_id:
            return
        ready = [(household_id, zone_id) for (household_id, zone_id) in self._pending if zone_id == current_zone_id]
        if not ready:
            return
        persistence_service = services.get_persistence_service()
        if persistence_service is None:
            logger.warn('Persistence Service is None.')
            return
        owner_household_id = persistence_service.get_household_id_from_zone_id(current_zone_id)
        if owner_household_id is None:
            logger.info('Zone owner household is not available yet.')
            return
        if owner_household_id not in {household_id for (household_id, _) in ready}:
            logger.info('No pending household matches the committed zone owner for zone {}.', current_zone_id)
            return
        business_service = services.business_service()
        if business_service is None:
            logger.warn('Business Service is None.')
            return
        business_manager = business_service.get_business_manager_for_zone(current_zone_id)
        if business_manager is None:
            logger.warn('Business Manager is None.')
            return
        if business_manager.business_type != BusinessType.RENTAL_UNIT:
            logger.info('Business type is not a RENTAL UNIT.')
            return
        if not business_manager.is_open:
            business_manager.set_open(True)
        multi_unit_ownership_service = services.get_multi_unit_ownership_service()
        if multi_unit_ownership_service is not None:
            multi_unit_ownership_service.refresh_relationships(current_zone_id)
        door_service = services.get_door_service()
        if door_service is not None:
            door_service.fix_up_doors(True)
        for item in ready:
            self._pending.discard(item)
