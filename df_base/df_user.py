# -*- coding: utf-8 -*-

import re
from tools.translate import _
from osv import osv, fields
from datetime import datetime
from lxml import etree

def name_selection_groups(ids): return 'sel_groups_' + '_'.join(map(str, ids))

class res_users_view(osv.osv):
    _inherit = "res.users"  
    
    def search(self, cr, uid, args, offset=0, limit=None, order=None, context=None, count=False):
        if uid != 1:
            args = [('id','!=',1)] + args
            return super(res_users_view, self).search(cr, uid, args, offset, limit, order, context, count)
        return super(res_users_view, self).search(cr, uid, args, offset, limit, order, context, count)
             
    def fields_get(self, cr, uid, allfields=None, context=None, write_access=True):
        res = super(res_users_view, self).fields_get(cr, uid, allfields, context, write_access)
        # add reified groups fields
        for app, kind, gs in self.pool.get('res.groups').get_groups_by_application(cr, uid, context):
            if kind == 'selection':
                # selection group field
                cad = _('Displays the list of roles that can be assigned:')
                tips = ['%s %s' % (g.name, g.comment or '') for g in gs]              
                res[name_selection_groups(map(int, gs))] = {
                    'type': 'selection',
                    'string': app and app.name or _('Other'),
                    'selection': [(False, '')] + [(g.id, g.name) for g in gs],
                    'help': cad +'\n' + '\n'.join(tips),               
                }
        return res
    
    def view_header_get(self, cr, uid, view_id, view_type, context=None):
        if context is None:
            context = {}
        action_obj = self.pool.get('ir.actions.act_window')
        id_list_actions = action_obj.search(cr, uid, [('name', '=', 'Users'), 
                                                      ('res_model', '=', 'res.users')], context=context)
        values = {}
        for id in id_list_actions:
            record_action = action_obj.browse(cr, uid, id, context=context)
            values.update({'name': None})
        action_obj.write(cr, uid, id_list_actions, values, context=context)
        return None
    
    def unlink(self, cr, uid, ids, context=None):
        if uid != 1 and uid in ids:
            raise osv.except_osv(_('Warning'), _("You can not delete the login user.") % ())
        else:
            return super(res_users_view, self).unlink(cr, uid, ids, context)
        
    def _get_group(self,cr, uid, context=None):
        result = super(res_users_view, self)._get_group(cr, uid, context)
        group = self.pool.get('res.groups').search(cr, uid, [('name','=',"Partner Manager")])
        if group[0] in result:
            result.remove(result[result.index(group[0], )]) 
        return result     
    
    _defaults = {
        'groups_id': _get_group
    }   
       
res_users_view()

class res_groups_view(osv.osv):
    _inherit = "res.groups"  
    
    ''' Hiding groups - Technical Features and those Hidden category '''
    def search(self, cr, uid, args, offset=0, limit=None, order=None, context=None, count=False):
        args1 = []
        data_obj = self.pool.get('ir.model.data')
        data_group_id = data_obj._get_id(cr, uid, 'base', 'group_no_one')
        group_id = data_obj.browse(cr, uid, data_group_id, context=context).res_id
        if group_id:
            args1.append(('id','!=' ,group_id))  

        data_category_id = data_obj._get_id(cr, uid, 'base', 'module_category_hidden')
        category_id = data_obj.browse(cr, uid, data_category_id, context=context).res_id
        if category_id:
            args1.append('|')
            args1.append(('category_id','!=' ,category_id))
            args1.append(('category_id','=' ,False))
        
        args = args + args1           
        return super(res_groups_view, self).search(cr, uid, args, offset, limit, order, context, count)             
   
res_groups_view()
