from osv import fields, osv
import decimal_precision as dp
import time
import netsvc
from tools.translate import _
from datetime import datetime, date, timedelta
from tools import DEFAULT_SERVER_DATE_FORMAT, DEFAULT_SERVER_DATETIME_FORMAT, float_compare
from openerp import SUPERUSER_ID
from openerp.addons.df_contract import df_contract
from lxml import etree


class df_contract_finance(osv.osv):

    _inherit = 'df.contract'

    def fields_view_get(self, cr, uid, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        res = super(df_contract_finance, self).fields_view_get(cr, uid,
                       view_id, view_type, context, toolbar=toolbar,
                       submenu=submenu)

        doc = etree.XML(res['arch'])
        for node in doc.xpath("//field[@name='payment_instrument']"):
            if 'cpurchases' in context:
                node.set('domain', "[('type','in',['check','transfer','change_letter','be_payment','credit_letter']), ('nature','=','debit')]")
            else:
                node.set('domain', "[('type','in',['check','transfer','change_letter','be_payment','credit_letter']), ('nature','=','credit')]")

        res['arch'] = etree.tostring(doc)
        res['arch'] = res['arch'].encode('utf-8')
        return res

    _columns = {
        'payment_instrument':
            fields.many2many('df.finance.document.category',
                             'contract_payment_instrument_rel', 'contract_id',
                             'payment_instrument_id', 'Category document',
                             help="Financial Document through which payments "
                                "will be made in the bills associated with "
                                "the contract."),
    }

    def case_open(self, cr, uid, ids, *args):
        res = super(df_contract_finance, self).case_open(cr, uid, ids, *args)
        for obj in self.browse(cr, uid, ids):
            if not obj.payment_instrument:
                message = _("Could not open in proform, the contract must "
                            "have at least one payment instrument.")
                raise osv.except_osv(_("Error"), message)
        return res

df_contract_finance()
