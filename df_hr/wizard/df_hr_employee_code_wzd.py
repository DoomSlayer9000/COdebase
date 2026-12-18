#-*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
from tools.translate import _
from osv import fields, osv, orm
from datetime import datetime, timedelta, date
import time
import openerp.tools as tools
from df_hr_base import df_hr_employee
import addons

class df_hr_employee_code_wzd( osv.osv_memory):
    """ Wizard to configure data of the employee """
    _name = 'df.hr.employee.code.wzd'

    _columns = {
        'employee_id' : fields.many2one('hr.employee', 'Employee',),
        'photo' : fields.binary('Photo',),
        'otherid': fields.char('Other Id', size=64),
        'code': fields.char('Code', size=16),

        'code_length': fields.integer(string='Code Info'),
        'code_equal_id_card': fields.boolean(string='Code Info'),
        'code_from_id_number': fields.boolean(string='Code Info'),
        'use_id_card': fields.boolean(string='Code Info'),
        'id_card_length': fields.integer(string='Code Info'),
    }

    def onchange_code(self, cr, uid, ids, employee_id,code, id_card, code_length, equal_code_id_card, context=None):
        """ Updates field values at view when user changes the code """
        res = {}
        id_card = code if equal_code_id_card else id_card
        res['otherid'] = id_card if id_card and len(id_card) else None
        return {'value': res}

    def onchange_other_id(self, cr, uid, ids, employee_id,code, id_card, equal_code_id_card, context=None):
        """ Updates field values at view when user changes the other identification """
        res = {}
        code = id_card if equal_code_id_card else code
        res['code'] = code
        return {'value': res}

    def set_code( self, cr, uid, ids, context = None ):
        """ Sets a new code and/or other identification to the employee
        :raise ValidateError: If the code is already been used by other employee
        :raise ValidateError: If the other identification is already been used by other employee
        :return: A dict that represents a wizard
        """
        reads = self.read(cr,uid,ids[0])
        if not context:
            context = {}
        if reads['code']:
           cr.execute("select e.id from hr_employee e,resource_resource r where e.resource_id = r.id AND e.active = TRUE AND r.code = %s",(reads['code'],))
           employee_ids = cr.fetchall()
           if employee_ids:
               raise osv.except_osv('Error', _("There is another employee with the same code. The code must be unique per employee."))
           self.pool.get('hr.employee').write(cr,uid,[reads['employee_id'][0]],{'code':reads['code']}, context=context)
        if reads['otherid']:
           cr.execute("select e.id from hr_employee e where e.active = TRUE AND e.otherid = %s",(reads['otherid'],))
           employee_ids = cr.fetchall()
           if employee_ids:
               raise osv.except_osv('Error', _("There is another employee with the same id card. The id card must be unique per employee."))
           self.pool.get('hr.employee').write(cr,uid,[reads['employee_id'][0]],{'otherid':reads['otherid']}, context=context)

        return {
                  'type': 'ir.actions.act_window',
                  'view_type': 'form',
                  'view_mode': 'form',
                  'res_model': 'hr.employee',
                  'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_base', 'df_hr_base_employee_item_menu')[1]
               }

    def cancel( self, cr, uid, ids, context = None ):
        """ Cancels process of change employee data
        :return: A dict that represents a wizard
        """
        return {
                  'type': 'ir.actions.act_window',
                  'view_type': 'form',
                  'view_mode': 'form',
                  'res_model': 'hr.employee',
                  'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'df_hr_base', 'df_hr_base_employee_item_menu')[1]
               }

df_hr_employee_code_wzd()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
