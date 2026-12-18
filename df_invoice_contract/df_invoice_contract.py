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

import pooler
from osv import fields, osv, orm
from tools.translate import _
from lxml import etree


class df_contract1(osv.osv):
    _inherit = 'df.contract'

    _columns = {
        'invoice_ids': fields.one2many('account.invoice', 'contract_id', 'Invoice Reference'),

    }


df_contract1()


class df_invoice_contract(osv.osv):
    _name = "account.invoice"
    _inherit = 'account.invoice'
    _description = 'Invoice'

    def fields_view_get(self, cr, uid, view_id=None, view_type="form",
                        context=None, toolbar=False, submenu=False):
        '''
        Function fields_view_get: This function is responsible for creating the
                                  view for account.invoice model.
        @pararm view_id: Model View.

        @pararm view_type: Model Type View.

        @return: Returns a dict that contains the model view.
                 type: dict
        '''
        res = super(df_invoice_contract, self).fields_view_get(cr, uid, view_id, view_type, context, toolbar, submenu)
        
        return res

    def _get_domain_contract(self, cr, uid, type, partner_id=False, context=None):
        res = {}
        upd_domain = None
        obj_ctto = self.pool.get('df.contract').search(cr, uid, [('state', 'in', ['open'])], 0, 1, 'number desc',
                                                       context)
        if type in ['in_invoice', 'in_refund']:
            upd_domain = ('purchases', '=', 'True')
        else:
            upd_domain = ('sales', '=', 'True')
        domain = [('state', '=', 'active'), ('partner_id', '=', partner_id), ('contract_ids', '=', False),
                  ('supplement_ids', '=', False), ('supplement_amount', '!=', 'reduction')]

        #        domain = partner_id and [('partner_id', '=', partner_id),('state', '=', 'active'), ('pricelist_id','=',pricelist_id), upd_domain,('contract_ids','=',False), ('supplement_ids','=',False), ('supplement_amount','!=','reduction')] \
        #                 or [('state', '=', 'active'), upd_domain,('contract_ids','=',False), ('supplement_ids','=',False), ('supplement_amount','!=','reduction')]

        if not 'domain' in res:
            res.update({'domain': {}})
        res['domain'].update({'contract_id': domain})

        return res

    def _get_contract(self, cr, uid, context=None):
        contract_id = False
        if context:
            contract_id = context.get('contract_id', False)
        return contract_id

    def _get_payment_instrument(self, cr, uid, context=None):
        payment_instrument = False
        if context and 'contract_id' in context and context['contract_id']:
            contract_id = context.get('contract_id', False)
            contract_obj = self.pool.get('df.contract').browse(cr, uid, contract_id, context=context)
            try:
                payment_instrument = contract_obj.payment_instrument
            except:
                pass

        return payment_instrument

    def onchange_partner_id(self, cr, uid, ids, type, partner_id, \
                            date_invoice=False, payment_term=False, partner_bank_id=False, company_id=False,
                            context=None):
        res = super(df_invoice_contract, self).onchange_partner_id(cr, uid, ids, type, partner_id, date_invoice,
                                                                   payment_term, partner_bank_id, company_id)

        #        upd_domain = None
        #        if type in ['in_invoice', 'in_refund']:
        #            upd_domain = ('purchases', '=', 'True')
        #        else:
        #            upd_domain = ('sales', '=', 'True')
        #
        #        domain = partner_id and [('partner_id', '=', partner_id),('state', '=', 'active'), upd_domain,"|",('type', '=', 'contract'),('type', '=', 'supplement') ] or [('state', '=', 'active'), upd_domain,"|",('type', '=', 'contract'),('type', '=', 'supplement')]
        #
        #        if not 'domain' in res:
        #            res.update({'domain':{}})
        #        res['domain'].update({'contract_id': domain})

        result = self._get_domain_contract(cr, uid, type, partner_id, context)
        res.update(result)
        res['value'].update({'contract_id': []})
        return res


    def onchange_partner_contract_purchase(self, cr, uid, _, partner_id, context=None):
        domain = partner_id and [('partner_id', '=', partner_id), ('state', '=', 'active'),
                                 ('purchases', '=', 'True')] or []
        return {'domain': {'contract_id': domain}, 'value': {'contract_id': []}}

    #    def _check_contract_id(self,cr,uid,ids,context=None):
    #        for inv in self.browse(cr, uid, ids, context):
    #            if not inv.contract_id:
    #                    return False
    #        return True

    def onchange_contract(self, cr, uid, _, contract_id, partner_id, currency_id, context={}):
        value = {}
        domain={}
        payment_instrument = False
        contract_domain = [('state', '=', 'active'), ('partner_id', '=', partner_id), ('contract_ids', '=', False),
                           ('supplement_ids', '=', False), ('supplement_amount', '!=', 'reduction')]
        payment_inst_domain = []

        if contract_id:
            value.update({'contract_id': contract_id})

            #             contract_obj = self.pool.get('df.contract').browse(cr, uid, contract_id, context=context)
            #             payment_instrument = contract_obj.payment_instrument
            # #            payment_instrument = contract_obj.payment_instrument_oc
            context.update({'contract_id': contract_id})
            payment_instrument = self._get_payment_instrument(cr, uid, context)
            payment_inst_domain = [('id', 'in', [p.id for p in payment_instrument])]
            contract_obj = self.pool.get('df.contract').browse(cr, uid, contract_id)
            if contract_obj.bank_ids:
                if currency_id:
                    bank_currency_ids = [bank_id.id for bank_id in contract_obj.bank_ids
                                         if bank_id.currency.id == currency_id]
                else:
                    bank_currency_ids = [bank_id.id for bank_id in contract_obj.bank_ids]
                value.update({'partner_bank_id':bank_currency_ids and bank_currency_ids[0] or False})
                partner_bank_domain = [('id', 'in', bank_currency_ids)]
                domain.update({'partner_bank_id': partner_bank_domain})
            else:
                if partner_id:
                    partner_bank_domain = [('partner_id', '=', partner_id)]
                    domain.update({'partner_bank_id': partner_bank_domain})

        value.update({'payment_instrument':
                          contract_id and payment_instrument and payment_instrument[0].id or False})
        domain.update({'contract_id': contract_domain, 'payment_instrument': payment_inst_domain})
        return {'value': value, 'domain': domain}

    def _check_date_invoice_in_contract(self, cr, uid, ids, context=None):

        if context is None:
            context = {}
            res_users_obj = self.pool.get('res.users')
            user = res_users_obj.browse(cr, uid, uid, context)
            context.update({'lang': user.context_lang})

        obj_ctto = self.pool.get('df.contract')
        for inv in self.browse(cr, uid, ids, context):
            ctto = obj_ctto.browse(cr, uid, inv.contract_id.id, context)
            if inv.contract_id:
                if inv.emission_date_invoice:
                    if inv.emission_date_invoice < ctto.filing_date or inv.emission_date_invoice > ctto.current_date:
                        return False
                if inv.date_invoice:
                    if inv.date_invoice < ctto.filing_date or inv.date_invoice > ctto.current_date:
                        return False
        return True

    def _refund_cleanup_lines(self, cr, uid, lines):
        for line in lines:
            field = 'contract_line_id'
            if line.get(field, False):
                line[field] = line[field][0]
        return super(df_invoice_contract, self)._refund_cleanup_lines(cr, uid, lines)

    _columns = {
        'contract_id': fields.many2one('df.contract', 'Contract Reference', help="Number of contract to associate."),
    }

    _defaults = {
        'contract_id': _get_contract,
        'payment_instrument': _get_payment_instrument
    }

    _constraints = [
        #        (_check_contract_id, 'The contract is required.', ['contract_id']),
        (_check_date_invoice_in_contract, _("Emission date and date invoice must be into contract period."),
         ['date_invoice', 'emission_date_invoice', 'contract_id']),
    ]


df_invoice_contract()
# vim:expandtab:smartindent:tabstop=4:softtabstop=4:shiftwidth=4:
