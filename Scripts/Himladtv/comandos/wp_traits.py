from sims4.commands import Command, CommandType, CheatOutputimport sysimport os
@Command('wp.modules', command_type=CommandType.Live)
def HimladTV_Module_Viewer():
    WipeFolderExport = os.path.expanduser(os.path.join('~', 'Documents', 'Electronic Arts', 'Los Sims 4', 'Mods', 'Wipeexpress')) + os.sep + 'log' + os.sep
    ModuleValue = WipeFolderExport + 'sys.modules.values.txt'
    f = open(ModuleValue, 'a')
    for _module in sys.modules.values():
        f.write('{}\n'.format(_module))
    f.close()
    ModuleKey = WipeFolderExport + 'sys.modules.keys.txt'
    f = open(ModuleKey, 'a')
    for _module in sys.modules.keys():
        f.write('{}\n'.format(_module))
    f.close()
    ModuleItem = WipeFolderExport + 'sys.modules.items.txt'
    f = open(ModuleItem, 'a')
    for (k, v) in sys.modules.items():
        if k.find('334277'):
            pass
        else:
            f.write('{}\n'.format(v))
    f.close()
