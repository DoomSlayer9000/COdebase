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
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_GROUP


class df_treasury_transfer(osv.osv):
    _name = 'df.finance.document'
    _description = 'Transfer'

    _inherit = 'df.finance.document'
    
    # Define the states for transfer that will be visible in the status bar
    def _status_bar(self, cr, user, context=None):
        if context is None:
            context = {}
        res = super(df_treasury_transfer, self)._status_bar(cr, user, context)
        if context.get('type', False) == 'transfer':
            returned_state = res.pop(len(res) - 1)
            # If the nature of the transfer is credit
            if context.get('nature', False) == 'credit':
                res.insert(1, ('confirmed', _('Confirmed')))
                if 'account' not in context and 'date_ec' not in context:
                    res.append(('cancelled', _('Cancelled')))
            # If the nature of the transfer is debit
            if context.get('nature', False) == 'debit':
                res.insert(1, ('pend_signature', _('Pending of Signature')))
                res.insert(2, ('transit', _('Transit')))
                res.append(('annulled', _('Annulled')))
                res.append(('cancelled', _('Cancelled')))
                res.append(('expired', _('Expired')))
            res.append(returned_state)

        return res

    def onchange_company_data2(self, cr, uid, ids, company_id,
                              company_bank_account_id, internal_transfer,
                              context=None):
        res = {}
        domain = []
        if context is None:
            context = {}
        partner_ids = []
        res['partner_id'] = None
        
        if internal_transfer:
            res['partner_account'] = False
            company_pool = self.pool.get('res.company')
            domain = [('id', '=', -1)]
            campany_ids = company_pool.search(cr, uid,
                          [('parent_id', '=', company_id)], context=context)
            for company in company_pool.browse(cr, uid, campany_ids,
                                               context=context):
                partner_ids.append(company.partner_id.id)
            if len(partner_ids):
                res['partner_id'] = partner_ids[0]
                domain.append(('id', 'in', partner_ids))

        return {'value': res, 'domain': {'partner_id': domain}}

    def onchange_partner_data(self, cr, uid, ids, partner_id, company_id,
                                    partner_bank_account_id, context=None):
        if context is None:
            context = {}
        value = super(df_treasury_transfer, self).onchange_partner_data(cr,
                                    uid, ids, partner_id, company_id,
                                    partner_bank_account_id, context=context)
        if 'internal_transfer' in context and context['internal_transfer']:
            partner_ids = []
            company_pool = self.pool.get('res.company')
            domain = [('id', '=', -1)]
            campany_ids = company_pool.search(cr, uid,
                          [('parent_id', '=', company_id)], context=context)
            for company in company_pool.browse(cr, uid, campany_ids,
                                               context=context):
                partner_ids.append(company.partner_id.id)
            if len(partner_ids):
                value['value']['partner_id'] = partner_ids[0]
                domain.append(('id', 'in', partner_ids))
                value['domain']['partner_id'] = domain

        return {'value': value['value'], 'domain': value['domain']}

    _columns = {
                'status_bar': fields.selection(_status_bar, 'Status Bar'),
                'internal_transfer': fields.boolean('Internal Transfer',
                                                    translate=True),
    }

df_treasury_transfer()
