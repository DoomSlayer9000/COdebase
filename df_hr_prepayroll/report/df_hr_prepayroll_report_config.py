# -*- coding: utf-8 -*-

from osv import fields, osv
import addons
import re
import os
from tools.translate import _
from df_hr_base.df_hr_utils import _check_unique

class df_hr_prepayroll_report_wizard(osv.osv_memory):
    """
    Wizard for prepayroll's report
    """
        
    _name = 'df.hr.prepayroll.report.wizard'
    
df_hr_prepayroll_report_wizard() 

class df_hr_prepayroll_report_config(osv.osv):
    """
    Report definitions
    """
    
    _name = 'df.hr.prepayroll.report.config'
    _description = 'Reports Definitions' 
        
    _columns = {
        'name':fields.char('Name', size=256, required=True, help='The name just admit letters and blanks.'),
        'service_name':fields.char('Reference', size=256, required=True, help='The reference just admit letters, numbers and underscore.'),
        'prepayroll_id':fields.many2one('df.hr.prepayroll', 'Prepayroll', required=True),
        'reason_ids':fields.one2many('df.hr.prepayroll.crosstab', 'report_id', 'Attendance Causes'),
        
        'title': fields.char('Report Title', size=200),                
        'rml_header': fields.text('RML Header'),
        'active_change': fields.boolean('Active'),        
        
        'action_id': fields.integer(string='Action id asociated.'),
        'menuitem_id': fields.integer(string='Menuitem id asociated.'),
        
    } 
    
    def create(self, cr, uid, vals, context=None):
                    
        report_id = super(df_hr_prepayroll_report_config, self).create(cr, uid, vals, context=context)
        
        #Creating the action
        val = {
               'name': vals['name'],
               'res_model': 'df.hr.prepayroll.report.wizard',
               'view_type': 'form',
               'view_mode': 'form',
               'context': {'reference': report_id},
               'target' : 'new',
        }
        action_id = self.pool.get('ir.actions.act_window').create(cr, uid,val,context = context)
        
        #Creating menuitem for the action
        menu_pool = self.pool.get('ir.ui.menu')
        
        model_data_obj = self.pool.get('ir.model.data')
        model,parent_id = model_data_obj.get_object_reference(cr, uid, 'df_hr_prepayroll', 'df_hr_prepayroll_report_menu')
                
        if parent_id:
            menuitem_id = menu_pool.create(cr, uid, {
                    'name': vals['name'],
                    'parent_id': parent_id,
                    'action': 'ir.actions.act_window,%d' % (action_id,),
                }, context = context)
            
            self.write(cr, uid, report_id, {'action_id':action_id,
                                            'menuitem_id':menuitem_id},
                       context = context)
        
        self.pool.get('ir.actions.report.xml').create(cr, uid,{'auto':False,
                        'header':"internal landscape",
                        'model':'df.hr.prepayroll.report.wizard',
                        'name':vals['name'],
                        'report_rml':'df_hr_prepayroll/report/df_hr_prepayroll_report_columns.rml',
                        'report_name': vals['service_name'],
                        },context = context)

        return report_id
  
    def unlink(self, cr, uid, ids, context=None, check=True):
        
        menu_pool = self.pool.get('ir.ui.menu')
        action_pool = self.pool.get('ir.actions.act_window')
        
        for report in self.browse(cr, uid, ids, context=context):
            if report.menuitem_id != 0:
                menu_pool.unlink(cr, uid, [report.menuitem_id], context=context)
            
            if report.action_id != 0:
                action_pool.unlink(cr, uid, [report.action_id], context=context)
                
            rep_act_ids = self.pool.get('ir.actions.report.xml').search(cr, uid, 
                            [('report_rml', '=', 'df_hr_prepayroll/report/df_hr_prepayroll_report_columns.rml'),
                             ('report_name', '=', _('%s report')%report.name),
                             ], context=context)
            self.pool.get('ir.actions.report.xml').unlink(cr, uid, rep_act_ids, context=context)
            
        return super(df_hr_prepayroll_report_config, self).unlink(cr, uid, ids, context=context)
    
    def write(self, cr, uid, ids, vals, context=None):                      
        menu_pool = self.pool.get('ir.ui.menu')
        action_pool = self.pool.get('ir.actions.act_window')
        if type(ids)is list:       
            report = self.browse(cr, uid, ids[0], context=context)
        else: 
            report = self.browse(cr, uid, ids, context=context)            
        if report.menuitem_id != 0:
            menu_pool.write(cr, uid, [report.menuitem_id],vals ,context=context)
        
        if report.action_id != 0:
            action_pool.write(cr, uid, [report.action_id],vals,context=context)
        return super(df_hr_prepayroll_report_config, self).write(cr, uid, ids, vals, context=context)       
    
    def _check_report_unique_service_name(self, cr, uid, ids, context=None):
        """
            It verifies that the service name of the report is unique
            
            :param self: the self object of class Python,            
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False
        """
        asset = self.browse(cr, uid, ids[0], context=context)
        count = self.search(cr, uid, [('service_name', '=', asset.service_name),], context=None, count=True)
        return count == 1

    def _check_report_service_name(self, cr, uid, ids, context=None):
        """
            It verifies that the service name of the report this composed for letters or numbers 
            and the sign _.
            
            :param self: the self object of class Python,            
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False
        """
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.service_name != False:
            if re.match("^[a-zA-Z0-9_]+$", obj.service_name):
                return True
            else:
                return False
            
    def _check_report_name_spaces(self, cr, uid, ids, context=None):
        """
            It verifies that the name of the report does not contain spaces.
            
            :param self: the self object of class Python,            
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False
        """
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            if obj.name.isspace():
                return False
            else:
                return True
    
    def _check_report_name(self, cr, uid, ids, context=None):
        """
            It verifies that the name of the report this composed for letters.
            
            :param self: the self object of class Python,            
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False
        """
        obj = self.browse(cr, uid, ids[0], context=context)
        if obj.name != False:
            #if re.match("^[a-zA-Z ]+$", obj.name):
            if re.match("^[a-zA-Z u'\xc1'u'\xe1'u'\xc9'u'\xe9'u'\xcd'u'\xed'u'\xd3'u'\xf3'u'\xda'u'\xfa'u'\xdc'u'\xd1'u'\xf1'u'\xf2']+$", obj.name):    
                return True
            else:
                return False
            
    def _check_number_reason(self, cr, uid, ids, context=None):
        """
            It verifies that the number of keys to include in the report is smaller of 10.
            
            :param self: the self object of class Python,            
            :param cr: the current row, from the database cursor,
            :param uid: the current user’s ID. This parameter is currently not used as every
                operation to get data is made as super admin. Though, it could be usefull later. 
            :param ids: ids that referenced in the view.                                 
            :param context: additional data from the view.
            
            :return: True or False
        """
        obj = self.browse(cr, uid, ids[0], context=context)
        if len(obj.reason_ids) > 10:            
            return False
        else:
            return True
                        
    _constraints = [
        (_check_report_name, _('The name just admit letters and blanks.'),
            ['name']),
        (_check_report_name_spaces, _('The name must have at least one letter.'),
            ['name']),                              
        (_check_report_unique_service_name, _('The reference must be unique.'),
            ['service_name']),
        (_check_report_service_name, _('The reference just admit letters, numbers and underscore.'),
            ['service_name']),
        ]

    _constraints = [
        (_check_unique, 'The name must be unique !', ['name'])
    ]

    _sql_constraints = [('name_uniq', 'unique (name)', 'The name must be unique !')]
    
df_hr_prepayroll_report_config()


class df_hr_prepayroll_crosstab(osv.osv):        
        """
        Report Crosstab
        """    
        _name = 'df.hr.prepayroll.crosstab'
        _description = 'Reason' 
            
        _columns = {
            'reason_id':fields.many2one('ir.model.fields', 'Reason', required=True, ondelete='cascade',
                                      domain="[('model','=','df.hr.employee.payslip.worked.days'),('ttype','=','float')]"),
            'leaded':fields.char('Leaded', size=11, required=True),
            'order':fields.integer('Order'),
            'report_id':fields.many2one('df.hr.prepayroll.report.config', 'No Report', ondelete='cascade'),
            }
        
        def _check_unique_leaded(self, cr, uid, ids, context=None):
            """
                It verifies that the leaded of the keys in the report is unique.
            
                :param self: the self object of class Python,            
                :param cr: the current row, from the database cursor,
                :param uid: the current user’s ID. This parameter is currently not used as every
                    operation to get data is made as super admin. Though, it could be usefull later. 
                :param ids: ids that referenced in the view.                                 
                :param context: additional data from the view.
                
                :return: True or False
            """
            asset = self.browse(cr, uid, ids[0], context=context)
            count = self.search(cr, uid, [('leaded', '=', asset.leaded),('report_id', '=', asset.report_id.id)], context=None, count=True)
            return count == 1
        
        def _check_unique_order(self, cr, uid, ids, context=None):
            """
                It verifies that the order of the keys in the report is unique.
            
                :param self: the self object of class Python,            
                :param cr: the current row, from the database cursor,
                :param uid: the current user’s ID. This parameter is currently not used as every
                    operation to get data is made as super admin. Though, it could be usefull later. 
                :param ids: ids that referenced in the view.                                 
                :param context: additional data from the view.
                
                :return: True or False
            """
            asset = self.browse(cr, uid, ids[0], context=context)
            count = self.search(cr, uid, [('order', '=', asset.order),('report_id', '=', asset.report_id.id)], context=None, count=True)
            return count == 1
        
        _constraints = [                                      
        (_check_unique_leaded, _('The leaded must be unique.'),
            ['leaded']),
        (_check_unique_order, _('The order must be unique.'),
            ['order']),
        ]
             
df_hr_prepayroll_crosstab()


class ir_model_fields(osv.osv):
    """
        Class Fields of Desofts that he inherits for extension of the class OpenERP's Fields 
        and add translate = True at 'field_description'.
    """
    _inherit = 'ir.model.fields'     
    
    _columns = {
            'field_description': fields.char('Field Label', required=True, size=256, translate=True),
                    }