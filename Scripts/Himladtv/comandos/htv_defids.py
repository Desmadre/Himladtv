import os
import sims4
import sims4.tuning.instance_manager
import services
import build_buy
from objects.definition import Definition
from sims4.tuning import merged_tuning_manager
from services import definition_manager


def HimladTV_File_Serialization_W ( filename, data ):
    TxTFolder = os.path.expanduser ( os.path.join ( '~', 'Documents', 'Electronic Arts', 'Los Sims 4', 'Mods', 'Wipeexpress', 'txt' ) ) + os.sep + filename + '.txt'
    WpF = open ( TxTFolder, 'w' )
    WpF.write ( data )
    WpF.close ( )


@sims4.commands.Command ( 'htv.defids', command_type = sims4.commands.CommandType.Live )
def HimladTV_Definition_Ids_Command ( _connection=None ):
    output = sims4.commands.CheatOutput ( _connection )
    client = services.client_manager ( ).get ( _connection )
    sim = client.active_sim
    info = sim.sim_info
    householdid = info.household_id
    Int = ''
    OData = ''
    BuyObjects = build_buy.get_object_ids_in_household_inventory ( householdid )
    for object in BuyObjects:
        Did = build_buy.get_definition_id_in_household_inventory ( object, householdid )
        OD = build_buy._get_object_data_from_household_inventory ( object, householdid )
        OData += '{}\n'.format ( OD )
        Int += 'Did: {}\n'.format ( Did )
    HimladTV_File_Serialization_W ( 'HimladTV_Definition_Ids_Command', Int )
    HimladTV_File_Serialization_W ( 'HimladTV_ObjectManager', OData )
