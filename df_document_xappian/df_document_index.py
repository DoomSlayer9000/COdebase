'''
Created on 10/05/2012

@author: jose
'''
import os, sys
from osv import osv
from tools.translate import _
from tools import config
from subprocess import Popen, PIPE
from df_xappian_search import df_xappian_search 

class df_document_index(osv.osv):
    _description = 'Modelo encargado de redefinir la busqueda'
    _inherit = 'ir.attachment'

    def _check_execs_posix_win(self, progs):
        """Check if the program is installed.
    
        Returns one  dictionary with 1+n pair of key/values:
    
        A fixed key/value:
    
        "WinOS" -- (boolean) True it's a Windows OS, False it's a *nix OS
    
        for each program in progs a key/value like this:
    
        "program"  -- (str or boolean) The Windows executable path if founded else 
                                       '' if it's Windows OS. If it's a *NIX OS True
                                       if founded else False
    
        """
        execs = {'WinOS':True if sys.platform != 'linux2' else False}
        # get all the drive unit letters if the OS is Windows
        windows_drives = findall(r'(\w:)\\',
                                 Popen('fsutil fsinfo drives', stdout=PIPE).
                                 communicate()[0]) if execs['WinOS'] else None
    
        progs = [progs] if isinstance(progs, str) else progs
        for prog in progs:
            if execs['WinOS']:
                # Set all commands to search the executable in all drives
                win_cmds = ['dir /B /S {0}\*{1}.exe'.format(letter, prog) for
                            letter in windows_drives]
                # Get the first location (usually in C:) where the executable exists
                for cmd in win_cmds:
                    execs[prog] = (Popen(cmd, stdout=PIPE, stderr=PIPE, shell=True).
                                   communicate()[0].split(os.linesep)[0])
                    if execs[prog]:
                        break
            else:
                try:
                    Popen([prog, '--help'], stdout=PIPE, stderr=PIPE)
                    execs[prog] = True
                except OSError:
                    execs[prog] = False
        return execs

    def to_index(self, cr, uid, context=None):
        model_storage = self.pool.get('document.storage');
        storage_ids = self.pool.get('document.storage').search(cr, uid, [('type', '=', 'filestore')])
        storage = model_storage.browse(cr, uid, storage_ids)
   
        for v in storage:            
            os.system('omindex --url %s --db %s %s' 
                      % ('/',os.path.abspath(
                            os.path.join(config.get_misc('xappian', 'path_db'), 
                                         config.get_misc('xappian', 'name_db'))), 
                         v.path))
            

    def search(self, cr, uid, args, offset=0, limit=None, order=None, context=None, count=False):
        arg = []
        index_content = None
        for v in args:
            if v[0] != 'index_content':
                arg.append(v)
            else:
                index_content = v

        args = arg
        params = []
        
        if index_content and not count:
            try:
                params = df_xappian_search.search(index_content[2])
                args.append(('store_fname', 'in', params))
                print "Search from xapian database"                
            except:
                print "Search from postgres database"
                args.append(index_content)

        ids = super(df_document_index, self).search(cr, uid, args, offset=offset,
                                                limit=limit, order=order,
                                                context=context, count=False)
        if not ids:
            return 0 if count else []

        return len(ids) if count else ids


