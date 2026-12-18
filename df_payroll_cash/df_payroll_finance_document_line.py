#-*- coding:utf-8 -*-
from osv import fields, osv, orm
from tools.translate import _
from lxml import etree
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_GROUP


class df_payroll_finance_document_line(osv.osv):
    _inherit = 'df.finance.document.line'

    def show_update_detail_line_wizard(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        pool_module = self.pool.get('ir.module.module')
        module_ids = pool_module.search(cr, uid,
                                  [('name', '=', 'df_payment_order_treasury'),
                                   ('state', 'in', ['installed'])])
        if ids and module_ids:
            obj = self.browse(cr, uid, ids[0], context=context)
            if obj.pay_ord_line_id and \
                obj.pay_ord_line_id.payment_order_id.provenance == 'payroll':
                wiz = self.pool.get('df.finance.document.line.update1').\
                                    browse(cr, uid, ids[0], context=context)
                detail_line_id = obj.id
                wiz_view = wiz.open_financial_document_line_update1(
                                                               detail_line_id,
                                                               context=context)
                return wiz_view
            else:
                return super(df_payroll_finance_document_line, self).\
                    show_update_detail_line_wizard(cr, uid, ids,
                                                   context=context)

df_payroll_finance_document_line()
