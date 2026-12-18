# -*-coding:utf-8-*-

from osv import osv, fields
from tools.translate import _


class df_reimbursement2po_wizard(osv.osv_memory):
    _name = 'df.reimbursement2po.wizard'

    _columns = {
        'employee_id': fields.many2one('res.partner', 'Employee',
                                       required=True,
                                       help='Supplier who is making ' \
                                       'the request for payment.',
                                       domain=[('employee', '=', True)]),
        'bank_account_id': fields.many2one('res.partner.bank',
                                           'Bank account', required=True,
                                    help='Company Bank account prognosis.'),
        'company_id': fields.many2one('res.company'),
        'authorization_date':
                fields.date('Authorization date',
                            help="Select the date it was authorized",
                            invisible=True),
        'emission_date':
                    fields.date('Emission date', required=True,
                                help="Emission date of document",
                                invisible=True),
        'partner_company_id':
                    fields.integer('Partner company', store=False,
                                   invisible=True),

        }

    def _set_partner_company_id(self, cr, uid, context=None):
        user_obj = self.pool.get('res.users').browse(cr, uid, uid,
                                                     context=context)
        return user_obj.company_id.partner_id.id

    _defaults = {
        'company_id':
          lambda s, cr, uid, c: s.pool.get('res.company')._company_default_get(
                cr, uid, 'df.reimbursement2po.wizard', context=c),
        'partner_company_id': _set_partner_company_id,
        }

    def default_get(self, cr, uid, fields, context=None):
        """
        This function gets default values
        @param self: The object pointer
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param fields: List of fields for default value
        @param context: A standard dictionary for contextual values

        @return : default values of fields.
        """
        reimbursement_obj = self.pool.get('df.cash.document')
        data = context and context.get('active_ids', []) or []
        res = super(df_reimbursement2po_wizard, self).default_get(
                                                          cr, uid, fields,
                                                          context=context)
        for reimbursement in reimbursement_obj.browse(cr, uid, data,
                                                      context=context):
#            if 'rel_act_name' in fields:
#                res.update({'rel_lead_name': act_approve.rel_act_name})
            if 'employee_id' in fields:
                suppliers = self.pool.get('res.partner').search(
                                                    cr,
                                                    uid,
                                                    [('employee', '=', True)],
                                                    limit=1,
                                                    context=context)
                if suppliers:
                    res.update({'employee_id': suppliers[0]})
            if 'bank_account_id' in fields:
                bank_accounts = self.pool.get('res.partner.bank').search(
                                     cr,
                                     uid, [
                                         ('company_id',
                                          '=',
                                          reimbursement.company_id.id), '|',
                                         ('partner_id', '=',
                                      self._defaults['company_id'](self, cr,
                                                               uid, context)),
                                         ('partner_id', '=', False),
                                         ],
                                     limit=1,
                                     context=context)
                if bank_accounts:
                    res.update({'bank_account_id': bank_accounts[0]})
            if 'authorization_date' in fields:
                res.update({'authorization_date': \
                                            reimbursement.authorization_date})
            if 'emission_date' in fields:
                res.update({'emission_date': reimbursement.emission_date})
        return res

    def action_cancel(self, cr, uid, ids, context=None):
        """
        Closes Reimbursement to payment order form
        @param self: The object pointer
        @param cr: the current row, from the database cursor,
        @param uid: the current user’s ID for security checks,
        @param ids: List of Lead to Partner's IDs
        @param context: A standard dictionary for contextual values

        """
        return {'type': 'ir.actions.act_window_close'}

    def action_apply(self, cr, uid, ids, context=None):
        """
        This create a payment order from a reimbursement
        @param ids: ids of the reimbursement to pay

        @return : View dictionary opening the Payment Order form view
        """
        # get the current reimbursement from with to generate de payment
        record_id = context and context.get('active_id') or False
        if not record_id:
            return {'type': 'ir.actions.act_window_close'}

        models_data = self.pool.get('ir.model.data')
        reimbursements = self.pool.get('df.cash.document')
        reimbursement = reimbursements.browse(cr, uid, record_id,
                                                        context=context)

        # get the data from the wizard to create a payment order
        for this in self.browse(cr, uid, ids, context=context):
            vals = {
                'partner_id': this.employee_id.id,
                'bank_account_id': this.bank_account_id.id,
                'reimbursement_id': reimbursement.id,
#                'authorization_date': reimbursement.authorization_date,
                'emission_date': this.emission_date,
                'state': 'draft',
                'is_debit': True,
                'detail_lines_ids': [
                    (0, 0, {
                        'reference': 'RE-%s' % reimbursement.code,
                        'financial_id': line.indicator_id.id,
                        'amount': line.amount_used,
                        'account_analytic_id': line.analytic_id.id,
                        }) for line in reimbursement.line_ids]
                }
            # create a payment order
            po_id = self.pool.get('df.cash.payment.request').create(cr, uid,
                                                             vals,
                                                             context=context)
            inherit_request_id = \
                self.pool.get('df.cash.payment.request').browse(cr, uid,
                                po_id, context=context).inherit_order_id.id
            self.pool.get('df.cash.payment.request').payment_request_open(cr,
                                              uid, [po_id], context=context)

#            # update the reimbursement
#            reimbursements.write(cr, uid, [record_id],
#                          {'cash_payment_order_id': po_id}, context=context)

        # Get Payment Order views
        form_view = models_data.get_object_reference(cr, uid,
                                             'df_payment_request',
                                             'df_payment_request_form_view')
        tree_view = models_data.get_object_reference(cr, uid,
                                             'df_payment_request',
                                             'df_payment_request_tree_view')
        # return the payment order view for modification
        return {
            'name': _('Cash Payment Request'),
            'view_type': 'form',
            'view_mode': 'tree,form',
            'res_model': 'df.payment.request',
            'res_id': int(inherit_request_id),
            'view_id': False,
            'views': [
                  (form_view and form_view[1] or False, 'form'),
                  (tree_view and tree_view[1] or False, 'tree'),
                  ],
            'type': 'ir.actions.act_window',
            }

df_reimbursement2po_wizard()
