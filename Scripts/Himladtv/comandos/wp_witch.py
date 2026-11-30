import os
from Himladtv.config.config import HimladTVBaseConfig
import sims4
import sims4.commands




WipeFileExport = HimladTVBaseConfig.get_mod_folder()

@sims4.commands.Command ( 'wp.witch', command_type = sims4.commands.CommandType.Live )
def Wipeexpress_Execute_Witch_Command ( _connection=None ):
    output = sims4.commands.CheatOutput ( _connection )
    CheatList = WipeFileExport + 'WitchOccult.ts4cheat'
    Bool = os.path.exists ( CheatList )
    if not Bool:
        Fx = open ( CheatList, 'w+' )
        Fx.write ( '# Si quieres desactivar algun codigo solo planta una # al inicio de la linea.\n' )
        Fx.write ( '# Tambien puedes editar el fichero con Notepad++ para a�adir o comentar las lineas.\n' )
        Fx.write ( 'testingcheats true\n' )
        Fx.write ( '# Hechiceria:\n' )
        Fx.write ( 'traits.equip_trait trait_Occult_WitchOccult\n' )
        Fx.write ( 'stats.set_stat rankedStatistic_WitchOccult_WitchXP 2350\n' )
        Fx.write ( '# Magia Practica\n' )
        Fx.write ( 'wp.spell spells_Practical_1_Repair\n' )
        Fx.write ( 'wp.spell spells_Practical_1_Clean\n' )
        Fx.write ( 'wp.spell spells_Practical_2_Food\n' )
        Fx.write ( 'wp.spell spells_Practical_2_Garden\n' )
        Fx.write ( 'wp.spell spells_Practical_3_Teleport\n' )
        Fx.write ( 'wp.spell spells_Practical_3_Duplicate\n' )
        Fx.write ( 'wp.spell spells_Practical_4_GrowPlant\n' )
        Fx.write ( 'wp.spell spells_Practical_4_Transport\n' )
        Fx.write ( 'wp.spell spells_Practical_5_ConvertToWitch\n' )
        Fx.write ( '# Magia Pilla\n' )
        Fx.write ( 'wp.spell spells_Mischief_1_Sadness\n' )
        Fx.write ( 'wp.spell spells_Mischief_1_Confuse\n' )
        Fx.write ( 'wp.spell spells_Mischief_2_Fight\n' )
        Fx.write ( 'wp.spell spells_Mischief_2_Love\n' )
        Fx.write ( 'wp.spell spells_Mischief_3_Steal\n' )
        Fx.write ( 'wp.spell spells_Mischief_4_Transform\n' )
        Fx.write ( 'wp.spell spells_Mischief_5_ChangeAppearance\n' )
        Fx.write ( '# Magia Indomita\n' )
        Fx.write ( 'wp.spell spells_Untamed_1_Fire\n' )
        Fx.write ( 'wp.spell spells_Untamed_2_Lightning\n' )
        Fx.write ( 'wp.spell spells_Untamed_2_SummonGhost\n' )
        Fx.write ( 'wp.spell spells_Untamed_3_Freeze\n' )
        Fx.write ( 'wp.spell spells_Untamed_3_MindControl\n' )
        Fx.write ( 'wp.spell spells_Untamed_4_Resurrect\n' )
        Fx.write ( 'wp.spell spells_Untamed_4_RemoveCurse\n' )
        Fx.write ( 'wp.spell spells_Untamed_5_CloneSelf\n' )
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
