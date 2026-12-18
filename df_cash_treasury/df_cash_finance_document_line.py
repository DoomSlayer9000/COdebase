#-*- coding:utf-8 -*-
from osv import fields, osv, orm
from tools.translate import _
from lxml import etree
from openerp.addons.df_finance.df_finance_commons import DOCUMENT_GROUP


class df_cash_finance_document_line(osv.osv):
    _inherit = 'df.finance.document.line'

    def fields_view_get(self, cr, user, view_id=None, view_type='form',
                        context=None, toolbar=False, submenu=False):
        if context is None:
            context = {}
        res = super(df_cash_finance_document_line, self).\
                                    fields_view_get(cr, user,
                                          view_id, view_type, context,
                                          toolbar=toolbar,
                                          submenu=submenu)

        if view_type in ['form']:
            if 'type_id' in context and 'nature' in context:
                context['not_adv'] = True
                context['not_fund'] = True
                context['op_r'] = True
                doc = etree.XML(res['arch'])
                nodes = doc.xpath("//field[@name='concept_id']")
                nodes1 = doc.xpath("//field[@name='fund_id']")
                pool_module = self.pool.get('ir.module.module')
                module_ids = pool_module.search(cr, user,
                                  [('name', '=', 'df_payment_order_treasury'),
                                   ('state', 'in', ['installed'])])
                flag = False
                if context['type_id'] == DOCUMENT_GROUP['treasury'][0] and \
                                                'partner_id' in context and \
                                                  context['partner_id']:
                    obj_partner = self.pool.get('res.partner').browse(cr, user,
                                                      context['partner_id'],
                                                      context=context)
                    if obj_partner and obj_partner.employee == True and \
                                                context['nature'] == 'debit':
                        flag = True
                if context['type_id'] != DOCUMENT_GROUP['treasury'][0]:
                    context['not_adv'] = False
                    if len(module_ids):
                        context['not_adv'] = True
                else:
                    context['op_r'] = False
                    context['not_adv'] = False
                    if len(module_ids):
                        context['not_fund'] = False
                        context['not_adv'] = True
                        context['op_r'] = True

                if flag and len(module_ids):
                    for node in nodes:
                        node.set('invisible', "True")
                        node.set('required', "False")
                        orm.setup_modifiers(node, None, context=context,
                                            in_tree_view=False)
                    for node in nodes1:
                        node.set('invisible', "False")
                        node.set('required', "True")
                        context['not_fund'] = False
                        orm.setup_modifiers(node, None, context=context,
                                            in_tree_view=False)
                elif flag and len(module_ids) == 0:
                    if context['type_id'] == DOCUMENT_GROUP['bank'][2]:
                        for node in nodes:
                            node.set('invisible', "False")
                            orm.setup_modifiers(node, None,
                                    context=context, in_tree_view=False)
                    else:
                        for node in nodes:
                            node.set('invisible', "True")
                            node.set('required', "False")
                            orm.setup_modifiers(node, None,
                                    context=context, in_tree_view=False)
                    for node in nodes1:
                        node.set('invisible', "False")
                        node.set('required', "True")
                        context['not_fund'] = False
                        orm.setup_modifiers(node, None, context=context,
                                            in_tree_view=False)
                else:
                    if context['type_id'] == DOCUMENT_GROUP['bank'][2]:
                        for node in nodes:
                            node.set('invisible', "False")
                            orm.setup_modifiers(node, None,
                                    context=context, in_tree_view=False)
                    else:
                        for node in nodes:
                            node.set('invisible', "False")
                            node.set('required', "True")
                            orm.setup_modifiers(node, None,
                                    context=context, in_tree_view=False)
                    for node in nodes1:
                        node.set('invisible', "True")
                        orm.setup_modifiers(node, None, context=context,
                                            in_tree_view=False)
                res['arch'] = etree.tostring(doc)

        return res

    _columns = {
            'fund_id':
                fields.many2one('df.cash.fund', 'Cash Fund',
                    domain="[('fund_type', 'in', ['reimbursement', 'mixed', 'payroll']), ('fund_state', 'in', ['draft', 'constituted']), ('journal_id', '!=', False)]",
                    help="It is used for accounting for this document"),
        }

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
                        obj.pay_ord_line_id.payment_order_id.provenance in \
                                                        ['cash', 'treasury']:
                wiz = self.pool.get('df.finance.document.line.update2').\
                                    browse(cr, uid, ids[0], context=context)
                detail_line_id = obj.id
                wiz_view = wiz.open_financial_document_line_update2(
                                                               detail_line_id,
                                                               context=context)
                return wiz_view
            else:
                return super(df_cash_finance_document_line, self).\
                    show_update_detail_line_wizard(cr, uid, ids,
                                                   context=context)

df_cash_finance_document_line()


class df_cash_finance_document(osv.osv):
    _inherit = 'df.finance.document'

    def document_transit(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        obj = self.browse(cr, uid, ids[0], context=context)
        for line in obj.line_ids:
            if line.pay_ord_line_id and \
                line.pay_ord_line_id.payment_order_id.provenance in \
                                            ['payroll', 'cash', 'treasury']:
                if line.fund_id:
                    obj_fund = self.pool.get('df.cash.fund').browse(cr, uid,
                                                            line.fund_id.id,
                                                            context=context)
                    approved_amount = obj_fund.approved_amount
                    if approved_amount == False:
                        approved_amount = 0.00
                    if obj_fund.fund_type in ['reimbursement', 'mixed']:
                        if obj_fund.fund_state == 'draft':
                            obj_fund.write({'approved_amount': line.amount,
                                            'fund_state': 'constituted'})
                    elif obj_fund.fund_type == 'payroll':
                        obj_fund.write({'approved_amount': \
                                                approved_amount + line.amount})

        return super(df_cash_finance_document, self).document_transit(cr,
                                                             uid, ids,
                                                             context=context)

    def document_annulled(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids[0], context=context)
        for line in obj.line_ids:
            if line.pay_ord_line_id:
                if line.pay_ord_line_id.payment_order_id.provenance == \
                                                                    'treasury':
                    if line.fund_id:
                        obj_fund = self.pool.get('df.cash.fund').browse(cr,
                                        uid, line.fund_id.id, context=context)
                        obj_fund.write({'approved_amount': 0.00,
                                        'fund_state': 'draft'})
                elif line.pay_ord_line_id.payment_order_id.provenance == \
                                                                    'payroll':
                    if line.fund_id:
                        obj_fund = self.pool.get('df.cash.fund').browse(cr,
                                        uid, line.fund_id.id, context=context)
                        obj_fund.write({'approved_amount': \
                                    obj_fund.approved_amount - line.amount})

        return super(df_cash_finance_document, self).document_annulled(cr,
                                                             uid, ids,
                                                             context=context)

    def document_expired(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids[0], context=context)
        for line in obj.line_ids:
            if line.pay_ord_line_id:
                if line.pay_ord_line_id.payment_order_id.provenance == \
                                                                    'treasury':
                    if line.fund_id:
                        obj_fund = self.pool.get('df.cash.fund').browse(cr,
                                        uid, line.fund_id.id, context=context)
                        obj_fund.write({'approved_amount': 0.00,
                                        'fund_state': 'draft'})
                elif line.pay_ord_line_id.payment_order_id.provenance == \
                                                                    'payroll':
                    if line.fund_id:
                        obj_fund = self.pool.get('df.cash.fund').browse(cr,
                                        uid, line.fund_id.id, context=context)
                        obj_fund.write({'approved_amount': \
                                    obj_fund.approved_amount - line.amount})

        return super(df_cash_finance_document, self).document_expired(cr,
                                                             uid, ids,
                                                             context=context)

    def document_cancelled(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        obj = self.browse(cr, uid, ids[0], context=context)
        for line in obj.line_ids:
            if line.pay_ord_line_id:
                if line.pay_ord_line_id.payment_order_id.provenance == \
                                                                    'treasury':
                    if line.fund_id:
                        obj_fund = self.pool.get('df.cash.fund').browse(cr,
                                        uid, line.fund_id.id, context=context)
                        obj_fund.write({'approved_amount': 0.00,
                                        'fund_state': 'draft'})
                elif line.pay_ord_line_id.payment_order_id.provenance == \
                                                                    'payroll':
                    if line.fund_id:
                        obj_fund = self.pool.get('df.cash.fund').browse(cr,
                                        uid, line.fund_id.id, context=context)
                        obj_fund.write({'approved_amount': \
                                    obj_fund.approved_amount - line.amount})

        return super(df_cash_finance_document, self).document_cancelled(cr,
                                                             uid, ids,
                                                             context=context)

    def _account_select(self, cr, uid, doc_id, old_state, new_state,
                        context=None):
        if context is None:
            context = {}
        if doc_id and old_state and new_state:
            doc_obj = self.browse(cr, uid, doc_id, context=context)
            pool_module = self.pool.get('ir.module.module')
            module_ids = pool_module.search(cr, uid,
                              [('name', '=', 'df_payment_order_treasury'),
                               ('state', 'in', ['installed'])])
            if doc_obj.type == DOCUMENT_GROUP['treasury'][0] and module_ids \
                                            and doc_obj.partner_id.employee:
                #      case 1
                data = self._case1(cr, uid, doc_id, old_state, new_state,
                                context=context)
                if not data:
                    data = {}

                if 'bank_account' in data and not data['bank_account']:
                    raise osv.except_osv(_("Error!"), _("You must define the "
                                                            "bank account."))
#                Recorrer el DF e ir creando las lineas
                move_data_lines = []
                if 'bank_account' in data and data['bank_account']:
                    move_line = {}
                    move_line['name'] = doc_obj.code or '/'
                    if data['bank_account_creditor']:
                        move_line['credit'] = 0.00
                        move_line['debit'] = doc_obj.amount
                    else:
                        move_line['debit'] = 0.00
                        move_line['credit'] = doc_obj.amount
                    move_line['account_id'] = data['bank_account']
                    move_line['partner_id'] = doc_obj.partner_id.id
                    move_line['date_maturity'] = doc_obj.due_date
                    move_data_lines.append(move_line)

                if 'operation' in data and data['operation']:
                    for line in doc_obj.line_ids:
                        move_line = {}
                        move_line['name'] = doc_obj.code or '/'
                        if data['account_for_lines_creditor']:
                            move_line['credit'] = 0.00
                            move_line['debit'] = line.amount
                        else:
                            move_line['debit'] = 0.00
                            move_line['credit'] = line.amount
                        if line.pay_ord_line_id.payment_order_id.provenance in\
                                            ['payroll', 'cash', 'treasury']:
                            if line.fund_id:
                                if line.fund_id.journal_id:
                                    if not line.fund_id.journal_id.default_debit_account_id.id or \
                                        not line.fund_id.journal_id.default_credit_account_id.id:
                                        raise osv.except_osv(_("Error!"),
                                                     _("You must define cash account "
                                                       "associated to fund journal."))
                                    if data['account_for_lines_creditor']:
                                        move_line['account_id'] = line.fund_id.journal_id.default_debit_account_id.id
                                    else:
                                        move_line['account_id'] = line.fund_id.journal_id.default_credit_account_id.id
                                else:
                                    raise osv.except_osv(_("Error!"),
                                                     _("You must define journal "
                                                       "associated to fund."))
                            else:
                                raise osv.except_osv(_("Error!"),
                                                     _("You must define fund "
                                                       "associated to line."))
                        else:
                            if line.concept_id.property_account_id:
                                move_line['account_id'] = line.concept_id.\
                                                        property_account_id.id
                            else:
                                raise osv.except_osv(_("Error!"),
                                                     _("You must define the "
                                                       "operation account."))
                        move_line['partner_id'] = doc_obj.partner_id.id
                        move_line['date_maturity'] = doc_obj.due_date
                        move_line['analytic_account_id'] =\
                                                        line.analytic_id.id
                        move_line['indicator_id'] = line.indicator_id.id
                        move_data_lines.append(move_line)
                return move_data_lines
            else:
                move_data_lines = super(df_cash_finance_document, self).\
                                    _account_select(cr, uid, doc_id, old_state,
                                           new_state, context=context)
                return move_data_lines

df_cash_finance_document()
