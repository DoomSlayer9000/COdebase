""" Refactorized on May 10, 2014
Refactorization of df_webclient_translation.py

@autor: peterjunior
"""
from openerp.addons.web.common import http
from openerp.addons.df_base_tools.wraptools import replaces
import openerp
import ast
import os
import babel
from openerp import pooler

@replaces(openerp.addons.web.controllers.main.WebClient.translations)
@http.jsonrequest        
def translations(self, req, mods, lang):
    lang_model = req.session.model('res.lang')
    ids = lang_model.search([("code", "=", lang)])
    if ids:
        lang_obj = lang_model.read(ids[0], ["direction", "date_format", "time_format",
                                            "grouping", "decimal_point", "thousands_sep"])
    else:
        lang_obj = None

    if "_" in lang:
        separator = "_"
    else:
        separator = "@"
    langs = lang.split(separator)
    langs = [separator.join(langs[:x]) for x in range(1, len(langs) + 1)]
    
    pool = pooler.get_pool(req.session._db)
    cr = pooler.get_db(req.session._db).cursor()
    cr.autocommit(True)
    modobj = pool.get('ir.module.module')    
    ids = modobj.search(cr, 1, ['&', ('state', '=', 'installed'), '!', ('name', 'in', mods)])
    names = [str(item.get('name')) for item in modobj.read(cr, 1, ids, ['name'])]
    cr.close()
    mods += names
    
    transs = {}
    
    additional_paths = {}
    
    def search_path(module):
        for path in openerp.conf.addons_paths:
            manifest_path = os.path.join(path, module, '__openerp__.py')
            if os.path.isfile(manifest_path):
                return path
        return None
    
    for module in names:
        additional_paths[module] = search_path(module)
    
    for addon_name in mods:
        transl = {"messages":[]}
        transs[addon_name] = transl
        manifest = http.addons_manifest.get(addon_name, None) 
        if not manifest:
            addons_path = additional_paths[addon_name] 
        else:
            addons_path = manifest['addons_path']
        for l in langs:
            if addons_path and addon_name:
                f_name = os.path.join(addons_path, addon_name, "i18n", l + ".po")
                if not os.path.exists(f_name):
                    continue
                try:
                    with open(f_name) as t_file:
                        po = babel.messages.pofile.read_po(t_file)
                except Exception, ex:
                    continue
                for x in po:
                    if x.id and x.string and "openerp-web" in x.auto_comments:
                        transl["messages"].append({'id': x.id, 'string': x.string})
    return {"modules": transs,
            "lang_parameters": lang_obj}
