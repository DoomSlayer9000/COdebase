from datetime import date, time, datetime, timedelta
from tools.translate import _
from addons.crm.crm import crm_case
from addons.crm.crm_lead import crm_lead 
from addons.mail.mail_message import to_email
from osv import fields, osv
from string import count
from openerp import SUPERUSER_ID
from lxml import etree

class product_product(osv.osv):
    _inherit = 'product.product'

    def search(self, cr, user, args, offset=0, limit=None, order=None, context=None, count=False):

        if context is None:
            context = {}

        domain = []

        type_contract_filter = context.get('type_contract_filter', False)
        if type_contract_filter:
            type_contract_suplement = context.get('type_contract_suplement', False)
            if type_contract_filter == 'supplement' and type_contract_suplement == 'execution' or type_contract_suplement == 'reduction':
                contract_parent_id = context.get('contract_parent_id', False)
                if contract_parent_id:
                    contract = self.pool.get('df.contract').browse(cr, user, contract_parent_id, context)
                    detail_lines = contract.lines_ids
                    line_ids = map(lambda x: x.id, detail_lines)
                    if line_ids:
                        product = [l.line_product.id for l in self.pool.get('df.contract.detail_line').browse(cr, user, line_ids, context)]
                        domain.extend([('id', 'in', product)])

        return super(product_product, self).search(cr, user, domain+args, offset, limit, order, context, count)

product_product()

