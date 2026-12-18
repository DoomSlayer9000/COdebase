# -*- coding: utf-8 -*-
from osv import fields, osv
import time
import datetime
from tools.translate import _
import pooler

class df_hr_init_config(osv.osv_memory):
    """ Wizard to configure general params of the company related to
    human resources operations. This wizard is automatically launched
    when human resources module is installed.
    """
    _name = 'df.hr.init.config'
    _inherit = 'res.config'

    _columns = {
        'company_id': fields.many2one('res.company', 'Company', required=True),
        'use_id_card':fields.boolean('Use Id Card'),
        'code_equal_id_card':fields.boolean('Code and Id Card are Equals'),
        'code_from_id_number':fields.boolean('Code from Identification Number'),
        'code_length':fields.integer('Employee\'s Code Length', help="Numbers of digits of the Employee's Code."),
        'id_card_length':fields.integer('Employee\'s Id Card Length', help="Numbers of digits of the Employee's Id Card."),
        'company_type':fields.selection([('productive', 'Productive'), ('non_productive', 'Non Productive')], 'Company Type'),
        'formula_p2_calculation':fields.selection([('aprob_ant', 'Previous approved'), ('aprob_cub', 'Approved cover')], 'Formula for calculation of P2 difference'),
        'start_date':fields.date('Start Date'),
    }

    def _default_company(self, cr, uid, context=None):
        """ Return the default company """
        user = self.pool.get('res.users').browse(cr, uid, uid, context=context)
        return user.company_id and user.company_id.id or False

    _defaults = {
        'company_id': _default_company,
        'company_type':'productive',
        'formula_p2_calculation':'aprob_ant',
        'code_length':3,
        'id_card_length':3,
        'start_date':lambda *a: time.strftime('%Y-01-01'),
    }

    def onchange_company(self, cr, uid, ids, company_id, context=None):
        """ Updates several fields in the view related to the company """
        if company_id:
            company = self.pool.get('res.company').browse(cr, uid, company_id, context=context)
            vals = {}
            vals['company_type'] = company.company_type
            vals['formula_p2_calculation'] = company.formula_p2_calculation
            vals['use_id_card'] = company.use_id_card
            vals['code_equal_id_card'] = company.code_equal_id_card
            vals['code_from_id_number'] = company.code_from_id_number
            vals['code_length'] = company.code_length
            vals['id_card_length'] = company.id_card_length
            vals['start_date'] = company.start_date
            return {'value':vals}
        else:
            return {'value':{}}


    def onchange_use_id_card(self, cr, uid, ids, use_id_card, context=None):
        """ Updates code_equal_id_card field (the same of use_id_card in params) """
        if not use_id_card:
            return {'value':{'code_equal_id_card':use_id_card}}
        else:
            return {'value':{}}

    def onchange_code_equal_id_card(self, cr, uid, ids, code_equal_id_card, code_length, context=None):
        """ Updates lenght of id card according to company's code lenght """
        if code_equal_id_card:
            return {'value':{'id_card_length':code_length}}
        else:
            return {'value':{}}

    def onchange_code_length(self, cr, uid, ids, code_equal_id_card, code_length, context=None):
        """ Updates lenght of id card according to company's code lenght """
        if code_equal_id_card:
            return {'value':{'id_card_length':code_length}}
        else:
            return {'value':{}}

    def onchange_id_card_length(self, cr, uid, ids, code_equal_id_card, id_card_length, context=None):
        """ Updates lenght of code in the view """
        if code_equal_id_card:
            return {'value':{'code_length':id_card_length}}
        else:
            return {'value':{}}

    def update_company(self, cr, uid, ids, context=None):
        """ Sets to the company all fields specified in the wizard """
        obj= self.browse(cr,uid,ids[0])
        vals = {}
        vals['company_type'] = obj.company_type
        vals['formula_p2_calculation'] = obj.formula_p2_calculation
        vals['use_id_card'] = obj.use_id_card
        vals['code_equal_id_card'] = obj.code_equal_id_card
        vals['code_from_id_number'] = obj.code_from_id_number
        vals['code_length'] = obj.code_length
        vals['id_card_length'] = obj.id_card_length
        vals['start_date'] = obj.start_date
        self.pool.get('res.company').write(cr,uid,[obj.company_id.id],vals, context=context)

    def execute(self, cr, uid, ids, context=None):
        """ Executes the update operation and returns an action to human resources board """
        self.update_company(cr,uid,ids,context = context)
        action = {
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'board.board',
            'view_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'hr', 'board_hr_form')[1],
            'menu_id': self.pool.get('ir.model.data').get_object_reference(cr, uid, 'hr', 'menu_hr_root')[1]
        }
        return action

df_hr_init_config()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
