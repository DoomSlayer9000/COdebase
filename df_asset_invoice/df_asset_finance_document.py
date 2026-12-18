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


class df_asset_finance_document(osv.osv):
    _name = 'df.finance.document'
    _description = 'Asset integration'

    _inherit = 'df.finance.document'

    def _case1(self, cr, uid, doc_id, old_state, new_state, context=None):
        if context is None:
            context = {}
        result = super(df_asset_finance_document, self)._case1(cr, uid, doc_id, old_state, new_state, context=None)
        doc_obj = self.browse(cr, uid, doc_id, context=context)
        for line in doc_obj.line_ids:
            if line.pay_ord_line_id.payment_order_id.provenance == 'asset_sale':
                result['account_for_lines'] = doc_obj.partner_id.property_account_various_receivable.id
        return result


df_asset_finance_document()
