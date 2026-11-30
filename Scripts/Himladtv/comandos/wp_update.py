import os
from Himladtv.config.config import HimladTVBaseConfig
import sims4
import sims4.commands
import sims4.importer

WipeFileExport = HimladTVBaseConfig.get_mod_folder()
Cheat01 = 'testingcheats true'
Cheat02 = 'testingcheats false'


@sims4.commands.Command ( 'wp.update', command_type = sims4.commands.CommandType.Live )
def Wipeexpress_Execute_Consolee_Update ( _connection=None ):
    output = sims4.commands.CheatOutput ( _connection )
    CheatList = WipeFileExport + 'CheatsList.ts4cheat'
    Bool = os.path.exists ( CheatList )
    if not Bool:
        Fx = open ( CheatList, 'w+' )
        Fx.write ( '#Si quieres desactivar algun codigo solo planta una # al inicio de la linea.\n' )
        Fx.write ( '#Tambien puedes editar el fichero con Notepad++ para a�adir o comentar las lineas.\n' )
        Fx.write ( 'testingcheats true\n' )
        Fx.write ( '#Profesiones:\n' )
        Fx.write ( 'stats.set_skill_level Major_Handiness 10\n' )
        Fx.write ( 'stats.set_skill_level Major_HomestyleCooking 10\n' )
        Fx.write ( 'stats.set_skill_level Major_GourmetCooking 10\n' )
        Fx.write ( 'stats.set_skill_level Major_Charisma 10\n' )
        Fx.write ( 'stats.set_skill_level Major_Logic 10\n' )
        Fx.write ( 'stats.set_skill_level Major_Gardening 10\n' )
        Fx.write ( 'stats.set_skill_level Major_Fishing 10\n' )
        Fx.write ( 'stats.set_skill_level Major_RocketScience 10\n' )
        Fx.write ( 'stats.set_skill_level Major_Baking 10\n' )
        Fx.write ( 'stats.set_skill_level VampireLore 15\n' )
        Fx.write ( 'stats.set_skill_level Major_Robotics 10\n' )
        Fx.write ( 'stats.set_skill_level Major_ResearchDebate 10\n' )
        Fx.write ( '#Universidad:\n' )
        Fx.write ( '#traits.equip_trait trait_University_PsychologyDegreeBSHonors\n' )
        Fx.write ( 'traits.equip_trait trait_University_PhysicsDegreeBSHonors\n' )
        Fx.write ( '#traits.equip_trait trait_University_VillainyDegreeBSHonors\n' )
        Fx.write ( 'testingcheats false\n' )
        Fx.close ( )
    else:
        File = open ( CheatList, 'r' )
        Lines = File.readlines ( )
        for Line in Lines:
            Bl = Line.find ( '#' )
            if Bl < 0:
                Line = Line.replace ( '\n', '' )
                sims4.commands.execute ( Line, _connection )
                output ( 'Ejecutado -> {} > Ok'.format ( Line ) )
        File.close ( )


@sims4.commands.Command ( 'wp.update.fisica', command_type = sims4.commands.CommandType.Live )
def Wipeexpress_Execute_Consolee_Update ( _connection=None ):
    output = sims4.commands.CheatOutput ( _connection )
    Skill01 = 'stats.set_skill_level Major_RocketScience 10'
    Skill02 = 'stats.set_skill_level Major_Logic 10'
    Skill03 = 'stats.set_skill_level Major_Charisma 10'
    Skill04 = 'stats.set_skill_level Major_ResearchDebate 10'
    Trait01 = 'traits.equip_trait trait_University_PhysicsDegreeBSHonors'
    sims4.commands.execute ( Cheat01, _connection )
    sims4.commands.execute ( Skill01, _connection )
    sims4.commands.execute ( Skill02, _connection )
    sims4.commands.execute ( Skill03, _connection )
    sims4.commands.execute ( Skill04, _connection )
    sims4.commands.execute ( Trait01, _connection )
    sims4.commands.execute ( Cheat02, _connection )
    output ( 'Ejecutado -> {} > Ok'.format ( Trait01 ) )


@sims4.commands.Command ( 'wp.update.poison', command_type = sims4.commands.CommandType.Live )
def Wipeexpress_Execute_Consolee_Update ( _connection=None ):
    output = sims4.commands.CheatOutput ( _connection )
    Trait01 = 'traits.equip_trait poison'
    sims4.commands.execute ( Cheat01, _connection )
    sims4.commands.execute ( Trait01, _connection )
    sims4.commands.execute ( Cheat02, _connection )
    output ( 'Que la paz llene su corazón' )


@sims4.commands.Command ( 'wp.update.repare', command_type = sims4.commands.CommandType.Live )
def Wipeexpress_Execute_Consolee_Update ( _connection=None ):
    output = sims4.commands.CheatOutput ( _connection )
    Trait01 = 'interactions.push 8650'
    sims4.commands.execute ( Cheat01, _connection )
    sims4.commands.execute ( Trait01, _connection )
    sims4.commands.execute ( Cheat02, _connection )
    output ( 'Dulce reparacion... o quizas no...' )
