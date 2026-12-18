# -*- coding: utf-8 -*-

from osv import fields, osv
from tools.translate import _
from openerp.addons.df_finance.df_finance_document import CASH_DOCUMENTS


class df_reimbursement_payment_request(osv.osv):
    _name = 'df.cash.document'
    _inherit = 'df.cash.document'

    def _cant_be_payed(self, cr, uid, ids, field_name, args, context=None):

        result = dict.fromkeys(ids, False)
        reimbursement_ids = self.search(cr, uid, [
                                           ('type', '=', 'reimbursement'),
                                           ('id', 'in', ids)
                                       ]) or []

        for document in self.browse(cr, uid, reimbursement_ids,
                                    context=context):

            if not document.cash_payment_request_ids and \
                            document.state == 'pend_confirm':
                                result[document.id] = True
        return result

    _columns = {
        'cash_payment_request_ids': fields.one2many('df.cash.payment.request',
                                                  'reimbursement_id',
                                                  'Cash Payment Request'),
        'cant_be_payed':
            fields.function(_cant_be_payed, string='Cant be payed',
                            type='boolean',
                            method=True,
                       help="Sum of the amounts of all detail lines "
                            "of financial document."),
        }

    def doc_cancel(self, cr, uid, ids, context=None):
        for doc in self.browse(cr, uid, ids, context=context):
            if doc.type == 'reimbursement' and doc.cash_payment_order_ids:
                raise osv.except_osv(_('Error:'),
                        _("You can not cancel the document because it has "
                          "a payment request associated."))
        return super(df_reimbursement_payment_request, self).doc_cancel(cr,
                                                            uid, ids, context)

    def doc_pend_confirm(self, cr, uid, ids, context=None):
        global CASH_DOCUMENTS
        reimbursement_ids = self.search(cr, uid, [
                                           ('type', '=', 'reimbursement'),
                                           ('id', 'in', ids)
                                       ]) or []
        # call to parent method
        res = super(df_reimbursement_payment_request, self).doc_pend_confirm(
                                                                 cr, uid, ids,
                                                              context=context)
        if reimbursement_ids:
            return self.make_payment_request(
                       cr,
                       uid,
                       reimbursement_ids,
                       context=context)
        return  res

    def make_payment_request(self, cr, uid, ids, context=None):
        global CASH_DOCUMENTS
        reimbursement_ids = self.search(cr, uid, [
                                           ('type', '=', 'reimbursement'),
                                           ('id', 'in', ids)
                                       ])
        lang = context['lang']
        value = {}
        if reimbursement_ids:
            #call a wizard to request needed payment order data
            #if context is None:
            context = {}
            context.update({'active_ids': reimbursement_ids, 'lang': lang})
            # obtain the view model
            data_obj = self.pool.get('ir.model.data')
            data_id = data_obj._get_id(cr, uid,
                                       'df_payment_order_cash',
                                       'df_reimbursement2po_wizard_form_view')
            # retrieve the associated view
            view_id = False
            if data_id:
                view_id = data_obj.browse(cr, uid,
                                          data_id,
                                          context=context).res_id
            # create the respective action wizard that must be launched
            for case in self.browse(cr, uid, reimbursement_ids):
                context.update({'active_id': case.id})
                value = {
                    'name': _('Reimbursements Payment Request'),
                    'view_type': 'form',
                    'view_mode': 'form,tree',
                    'res_model': 'df.reimbursement2po.wizard',
                    'view_id': False,
                    'context': context,
                    'views': [(view_id, 'form')],
                    'type': 'ir.actions.act_window',
                    'target': 'new',
                    'nodestroy': True
                    }
            return value

        return  value

df_reimbursement_payment_request()


class cash_payment_request(osv.osv):
    _name = 'df.cash.payment.request'
    _inherits = {'df.payment.request': "inherit_order_id"}

    _rec_name = 'payment_request_number'

    _defaults = {
        'provenance': 'cash',
        }

    def onchange_check_emission_date(self, cr, uid, ids, emission_date,
                                     context=None):
        inherit_ids = [instance['inherit_order_id'][0]
                         for instance in self.read(cr, uid, ids,
                                                   ['inherit_order_id'])] or []
        return self.pool.get('df.payment.request').\
            onchange_check_emission_date(cr, uid, inherit_ids, emission_date,
                                                           context=context)

    def onchange_check_reception_date(self, cr, uid, ids, emission_date,
                                             reception_date, context=None):
        inherit_ids = [instance['inherit_order_id'][0]
                         for instance in self.read(cr, uid, ids,
                                                   ['inherit_order_id'])] or []
        return self.pool.get('df.payment.request').\
            onchange_check_reception_date(cr, uid, inherit_ids, emission_date,
                                                           reception_date,
                                                           context=context)

    def onchange_company_id(self, cr, uid, ids, company_id, context=None):
        inherit_ids = [instance['inherit_order_id'][0]
                         for instance in self.read(cr, uid, ids,
                                                   ['inherit_order_id'])] or []
        return self.pool.get('df.payment.request').onchange_company_id(
                                                       cr, uid, inherit_ids,
                                                           company_id,
                                                           context=context)

    _columns = {
        'inherit_order_id': fields.many2one('df.payment.request',
                                            ondelete='cascade',
                                            required=True),
       'reimbursement_id': fields.many2one('df.cash.document',
                                           help='Reimbursement associated ' \
                                             ' with the payment order.',
                                            domain=[
                                            ('type', '=', 'reimbursement'),
                                                 ],
                                             string='Reimbursements'),
        }

    def payment_request_open(self, cr, uid, ids, context=None):
        inherit_ids = [instance['inherit_order_id'][0]
                         for instance in self.read(cr, uid, ids,
                                                   ['inherit_order_id'])] or []

        return self.pool.get('df.payment.request').payment_request_open(cr,
                                                            uid, inherit_ids,
                                                            context=context)

    def unlink(self, cr, uid, ids, context=None):
        payment_ids = self.search(cr, uid, [('id', 'in', ids),
                                            ('provenance', '=', 'cash')],
                                        context=context, count=True)
        if payment_ids:
            raise osv.except_osv(_('Error'),
                                 _("You can not delete a payment "
                                   "request with provenace from cash."))
        return super(cash_payment_request, self).unlink(cr, uid, ids,
                                                        context=context)

cash_payment_request()


class cash_payment_request_extension(osv.osv):
    _inherit = 'df.payment.request'

    def __init__(self, pool, cr):
        t = tuple(['cash', _('Cash')])

        if t not in self._columns['provenance'].selection:
            self._columns['provenance'].selection.append(t)

        super(cash_payment_request_extension, self).__init__(pool, cr)

    def payment_request_paid(self, cr, uid, ids, context=None):
        if context is None:
            context = {}
        if isinstance(ids, (int, long)):
            ids = [ids]
        _ids = [instance.id for instance in self.browse(cr, uid, ids,
                                                        context=context)
                    if instance.provenance == 'cash'] or []
        super(cash_payment_request_extension, self).payment_request_paid(
                                                     cr, uid, ids,
                                                     context=context)
        if _ids:
            cpo = self.pool.get('df.cash.payment.request')
            rpo_ids = cpo.search(cr, uid, [('inherit_order_id', 'in', _ids)],
                                 context=context)
            for po in cpo.browse(cr, uid, rpo_ids, context=context):
                if po.reimbursement_id:
                    self.pool.get('df.cash.document').doc_reimbursement(
                                                    cr, uid,
                                                    [po.reimbursement_id.id],
                                                     context=context)
        return True

cash_payment_request_extension()


class cash_payment_order_extension(osv.osv):
    _inherit = 'df.payment.order'

    def __init__(self, pool, cr):
        t = tuple(['cash', _('Cash')])

        if t not in self._columns['provenance'].selection:
            self._columns['provenance'].selection.append(t)

        super(cash_payment_order_extension, self).__init__(pool, cr)
        return True

cash_payment_order_extension()
