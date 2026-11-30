from objects.definition import Definitionfrom sims4.tuning.tunable import HasTunableSingletonFactory, AutoFactoryInitfrom tag import TunableTags
def is_definition_valid_for_creation(definition:Definition) -> bool:
    if not definition:
        return False
    elif any(tag in ObjectCreationUtils.OBJECT_CREATION_FORBIDDEN_TAGS for tag in definition.get_tags()):
        return False
    return True

def is_definition_valid_for_purchase(definition:Definition) -> bool:
    if not definition:
        return False
    elif any(tag in ObjectCreationUtils.OBJECT_PURCHASE_FORBIDDEN_TAGS for tag in definition.get_tags()):
        return False
    return True

class ObjectCreationUtils(HasTunableSingletonFactory, AutoFactoryInit):
    OBJECT_CREATION_FORBIDDEN_TAGS = TunableTags(description='\n        Tags that prevent an object from being created.\n        This will filter out objects that have any of these tags when creating objects from a tags/random list\n        ', filter_prefixes=('func',))
    OBJECT_PURCHASE_FORBIDDEN_TAGS = TunableTags(description='\n    Tags that prevent an object from being purchased.\n    This will filter out objects that have any of these tags when purchasing objects from a tags/random list\n    ', filter_prefixes=('func',))
