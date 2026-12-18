# -*- coding: utf-8 -*-
'''
@author: Desoft Hlg
'''
from osv import fields, osv

class df_hr_workstation(osv.osv):
    """ Class that manages workstations """
    _name = "df.hr.workstation"
    _description = "Workstation"
    _columns = {
         'name': fields.char('Workstation', size=25),
         'description': fields.text('Description'),
         'local_id': fields.many2one('df.local', 'Local'),
         'contract_ids': fields.one2many('hr.contract', 'workstation_id', string='Contracts'),
    }
