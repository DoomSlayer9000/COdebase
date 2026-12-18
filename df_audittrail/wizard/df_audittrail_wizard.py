# -*- coding: utf-8 -*-
##############################################################################
#
#    OpenERP, Open Source Management Solution
#    Copyright (C) 2004-2010 Tiny SPRL (<http://tiny.be>).
#
#    This program is free software: you can redistribute it and/or modify
#    it under the terms of the GNU Affero General Public License as
#    published by the Free Software Foundation, either version 3 of the
#    License, or (at your option) any later version.
#
#    This program is distributed in the hope that it will be useful,
#    but WITHOUT ANY WARRANTY; without even the implied warranty of
#    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#    GNU Affero General Public License for more details.
#
#    You should have received a copy of the GNU Affero General Public License
#    along with this program.  If not, see <http://www.gnu.org/licenses/>.
#
##############################################################################

from osv import fields, osv
from tools.translate import _


class df_audittrail_wizard_step1(osv.osv_memory):

    _name = "df.audittrail.wizard.step1"
    _description = "Define rule parameters."

    _columns = {
                "name": fields.char("Rule Name", size=32, required=True),
                "subscribe": fields.boolean('Subscribe?', help="Select this "
                                            "if you want subscribe the rules"),
                "log_read": fields.boolean("Log Reads", help="Select this if "
                                           "you want to keep track of "
                                           "read/open on any record of the "
                                           "object of this rule"),
                "log_write": fields.boolean("Log Writes", help="Select this "
                                            "if you want to keep track of "
                                            "modification on any record of "
                                            "the object of this rule"),
                "log_unlink": fields.boolean("Log Deletes", help="Select this "
                                             "if you want to keep track of "
                                             "deletion on any record of the "
                                             "object of this rule"),
                "log_create": fields.boolean("Log Creates", help="Select this "
                                             "if you want to keep track of "
                                             "creation on any record of the "
                                             "object of this rule"),
                "log_action": fields.boolean("Log Action", help="Select this "
                                             "if you want to keep track of "
                                             "actions on the object of this "
                                             "rule"),
                "log_workflow": fields.boolean("Log Workflow", help="Select "
                                               "this if you want to keep "
                                               "track of workflow on any "
                                               "record of the object of this "
                                               "rule"),
               }

    _defaults = {
        'subscribe': 0,
        'log_create': 1,
        'log_unlink': 1,
        'log_write': 1,
    }
    
    def go_next(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        step1 = self.browse(cr, uid, ids, context=context)[0]
        return {
                'name': _("Rule's parameters"),
                'view_mode': 'form',
                'view_type': 'form',
                'res_model': 'df.audittrail.wizard.step2',
                'type': 'ir.actions.act_window',
                'target': 'new',
                'domain': '[]',
                'context': {'name': step1.name,
                            'subscribe': step1.subscribe,
                            'log_read': step1.log_read,
                            'log_write': step1.log_write,
                            'log_unlink': step1.log_unlink,
                            'log_create': step1.log_create,
                            'log_action': step1.log_action,
                            'log_workflow': step1.log_workflow,
                            }
            }

df_audittrail_wizard_step1()


class df_audittrail_wizard_step2(osv.osv_memory):

    _name = "df.audittrail.wizard.step2"
    _description = "Define users and objects."

    _columns = {
                'object_ids':fields.many2many('ir.model', string='Objects',
                                             help="if Object is not added "
                                             "then it will applicable for all "
                                             "objects"),
                
                "user_ids": fields.many2many('res.users', string='Users',
                                             help="if  User is not added then "
                                             "it will applicable for all "
                                             "users"),
               }
    
    def create_rules(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        
        name = context.get('name', False)
        subscribe = context.get('subscribe', False)
        log_read = context.get('log_read', False)
        log_write = context.get('log_write', False)
        log_unlink = context.get('log_unlink', False)
        log_create = context.get('log_create', False)
        log_action = context.get('log_action', False)
        log_workflow = context.get('log_workflow', False)                    
        
        step2 = self.browse(cr, uid, ids, context=context)[0]
        rule_pool = self.pool.get('audittrail.rule')
        rule_ids = []
        #si no se seleccionó un modelo es pq se quiere aplicar la misma regla
        # a todos los modelos
        if len(step2.object_ids) == 0:
            object_pool = self.pool.get('ir.model')
            object_ids = object_pool.search(cr, uid, [('osv_memory','=',
                                                       False)])
            rule_objects = object_pool.browse(cr, uid, object_ids)
        else:
            rule_objects = step2.object_ids
        for rule_object in rule_objects:
              rule = {'name': name,
                      'object_id': rule_object.id,
                      'user_id': step2.user_ids,
                      'log_read': log_read,
                      'log_write': log_write,
                      'log_unlink': log_unlink,
                      'log_create': log_create,
                      'log_action': log_action,
                      'log_workflow': log_workflow,
                      }
              rule_id = rule_pool.create(cr, uid, rule, context=context)
              rule_ids.append(rule_id)
              
        if subscribe:
            rule_pool.subscribe(cr, uid, rule_ids, context)
        
        return {'view_type': 'form',
                "view_mode": 'tree,form',
                'res_model': 'audittrail.rule',
                'type': 'ir.actions.act_window',
                }

df_audittrail_wizard_step2()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
